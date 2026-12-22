"""Assignment grading service.

Never marks an assignment complete merely because code was submitted.
Runs real test cases strictly inside the isolated Docker sandbox and generates
structured code review feedback tied to the assignment rubric.
"""
from __future__ import annotations

import json
import textwrap
from typing import Any

from app.models.assignment import Assignment
from app.services.sandbox_service import run_in_docker_sandbox


def _generate_heuristic_review(assignment: Assignment, files: dict[str, str], passed_all: bool) -> str:
    combined = "\n".join(files.values())
    notes: list[str] = []

    if "NotImplementedError" in combined:
        notes.append("- Unfinished stub detected: replace remaining `raise NotImplementedError` blocks.")
    if "except:" in combined or "except Exception:\n        pass" in combined:
        notes.append("- Avoid bare `except:` or silently swallowing exceptions; handle explicit error types.")
    if assignment.slug == "expense-tracker" and "float(" in combined:
        notes.append("- Detected `float(...)`: use `decimal.Decimal` for exact monetary arithmetic.")
    if assignment.slug == "auth-service" and "compare_digest" not in combined:
        notes.append("- Security check: use `hmac.compare_digest` for constant-time secret verification.")
    if assignment.slug == "url-shortener" and "javascript" not in combined and "http" not in combined:
        notes.append("- Security check: validate URL scheme allows only `http` and `https`.")
    if "shell=True" in combined:
        notes.append("- Security warning: avoid `shell=True` in subprocess calls.")
    if len(combined.splitlines()) > 12 and "def " in combined:
        notes.append("- Good modular structure detected using explicit function definitions.")

    rubric_lines = "\n".join(f"  [ ] {item}" for item in assignment.code_review_rubric)
    verdict = (
        "Automated tests PASSED. Review the rubric below before pushing to GitHub."
        if passed_all
        else "NOT COMPLETE — DevPath requires all automated sandbox tests to pass."
    )
    findings = "\n".join(notes) if notes else "- No static anti-patterns flagged."
    return f"{verdict}\n\nStatic Review Findings:\n{findings}\n\nSelf-Review Rubric:\n{rubric_lines}"


def grade_submission(assignment: Assignment, files: dict[str, str]) -> dict[str, Any]:
    test_cases = assignment.test_cases or []
    tests_total = len(test_cases)
    if not files:
        return {
            "status": "failed",
            "tests_passed": 0,
            "tests_total": tests_total,
            "test_results": [],
            "stdout": "",
            "stderr": "No source files submitted.",
            "review_feedback": "Submit your implementation files before running verification.",
        }

    # Build isolated test harness script importing the user's module symbols
    module_names = [
        name[:-3] for name in files if name.endswith(".py") and not name.startswith("_")
    ]
    imports_block = "\n".join(f"from {m} import *" for m in module_names)
    cases_json = json.dumps(test_cases)

    harness = textwrap.dedent(
        f"""
        import json, traceback
        {imports_block}

        _CASES = json.loads({cases_json!r})
        _RESULTS = []
        for _case in _CASES:
            try:
                exec(compile(_case["code"], _case["name"], "exec"), globals())
                _RESULTS.append({{"name": _case["name"], "passed": True, "error": ""}})
            except Exception as _exc:
                _RESULTS.append({{"name": _case["name"], "passed": False, "error": f"{{type(_exc).__name__}}: {{_exc}}"}})

        print("__DEVPATH_RESULTS__" + json.dumps(_RESULTS))
        """
    )

    sandbox_res = run_in_docker_sandbox("python", harness, files=files)
    if sandbox_res["status"] == "sandbox_unavailable":
        review = _generate_heuristic_review(assignment, files, passed_all=False)
        return {
            "status": "pending_verification",
            "tests_passed": 0,
            "tests_total": tests_total,
            "test_results": [
                {"name": c["name"], "passed": False, "error": "Docker sandbox unavailable — cannot verify safely."}
                for c in test_cases
            ],
            "stdout": "",
            "stderr": sandbox_res["message"],
            "review_feedback": (
                "Submission saved as PENDING VERIFICATION (NOT marked complete). "
                "Start Docker with the DevPath sandbox image to run automated grading safely.\n\n" + review
            ),
        }

    marker = "__DEVPATH_RESULTS__"
    stdout = sandbox_res.get("stdout", "")
    stderr = sandbox_res.get("stderr", "")
    test_results: list[dict[str, Any]] = []
    if marker in stdout:
        prefix, raw_json = stdout.rsplit(marker, 1)
        stdout = prefix.strip()
        try:
            test_results = json.loads(raw_json.strip().splitlines()[0])
        except Exception:
            test_results = []
    elif sandbox_res["status"] != "ok":
        test_results = [
            {"name": c["name"], "passed": False, "error": stderr.strip()[:300] or "Import/runtime error"}
            for c in test_cases
        ]

    tests_passed = sum(1 for r in test_results if r.get("passed"))
    passed_all = tests_total > 0 and tests_passed == tests_total and len(test_results) == tests_total
    review = _generate_heuristic_review(assignment, files, passed_all=passed_all)

    return {
        "status": "passed" if passed_all else "failed",
        "tests_passed": tests_passed,
        "tests_total": tests_total,
        "test_results": test_results,
        "stdout": stdout,
        "stderr": stderr,
        "review_feedback": review,
    }
