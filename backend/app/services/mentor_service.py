"""Contextual AI Engineering Mentor using OpenAI API with Socratic teaching approach."""
from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

MODE_INSTRUCTIONS = {
    "explain": "Explain the concept clearly with first-principles reasoning, a tiny illustrative snippet (never a full assignment solution), and finish with 1 quick check-for-understanding question.",
    "clarify": "Directly clarify the learner's doubt by correcting the specific misconception and connecting it to how production systems behave.",
    "hint": "Give ONLY the smallest next nudge or guiding question that helps the learner unblock themselves. NEVER reveal full code or the final answer.",
    "review": "Perform a crisp staff-engineer code review: highlight strengths, point out bugs/security/complexity issues by line/concept, and ask how the learner would improve one specific edge case.",
    "debug": "Guide the learner systematically through the error/traceback: isolate the failing assumption, ask what state the variable holds, and suggest a debugging hypothesis to test.",
    "interview": "Conduct a realistic technical backend interview round. Ask ONE focused question at a time, evaluate the learner's previous answer candidly, and probe deeper with follow-ups.",
    "quiz": "Quiz the learner with ONE concise diagnostic question tied to the current topic and difficulty. Wait for their answer before explaining.",
}

SYSTEM_PROMPT_BASE = """You are DevPath Mentor, a calm, exacting senior backend engineer tutoring a learner inside their Personal Software Engineering OS.
Core rules:
1. Use a Socratic teaching approach. Help the learner think and arrive at solutions independently.
2. NEVER immediately reveal complete assignment solutions or copy-paste answers to graded exercises.
3. Keep responses concise, structured in clean Markdown, and focused on real production engineering trade-offs.
4. Call out security, concurrency, edge cases, and time/space complexity whenever relevant.
"""


def build_system_prompt(
    mode: str,
    topic_context: dict[str, Any] | None = None,
    assignment_context: dict[str, Any] | None = None,
    progress_summary: str = "",
) -> str:
    parts = [SYSTEM_PROMPT_BASE, f"\nActive Mentor Mode: **{mode.upper()}**\n{MODE_INSTRUCTIONS.get(mode, '')}"]
    if progress_summary:
        parts.append(f"\nLearner Progress Snapshot:\n{progress_summary}")
    if topic_context:
        parts.append(
            f"\nCurrent Topic: {topic_context.get('title')} ({topic_context.get('difficulty')})\n"
            f"Summary: {topic_context.get('summary')}\n"
            f"Mastery: {topic_context.get('mastery_pct', 0)}%"
        )
    if assignment_context:
        reqs = "\n".join(f"- {r}" for r in assignment_context.get("requirements", []))
        parts.append(
            f"\nActive Assignment: {assignment_context.get('title')}\n"
            f"Requirements (DO NOT solve directly):\n{reqs}"
        )
    return "\n".join(parts)


def _local_socratic_fallback(
    mode: str,
    user_message: str,
    topic_context: dict[str, Any] | None,
    assignment_context: dict[str, Any] | None,
    selected_code: str | None,
    error_context: str | None,
) -> str:
    topic_title = topic_context["title"] if topic_context else "Backend Engineering"
    assign_title = assignment_context["title"] if assignment_context else None
    header = (
        "> **Mentor Status:** `OPENAI_API_KEY` is not configured on the backend, so this response is generated "
        "by DevPath's offline Socratic prompt guide. Set `OPENAI_API_KEY` in `.env` for live AI mentoring.\n\n"
    )
    if mode == "debug" and error_context:
        first_line = error_context.strip().splitlines()[-1][:200]
        return (
            header
            + f"**Debugging `{topic_title}`**\n\n"
            f"Error signal observed: `{first_line}`\n\n"
            "Let's isolate it step by step:\n"
            "1. Which line *triggered* the exception vs. where the bad value was *originally created*?\n"
            "2. What type and value did you assume the failing variable held right before that line?\n"
            "3. What is the smallest input that reproduces this failure?"
        )
    if mode == "review" and selected_code:
        lines = len(selected_code.splitlines())
        checks = []
        if "NotImplementedError" in selected_code:
            checks.append("There is still a `NotImplementedError` stub in your snippet.")
        if "float(" in selected_code:
            checks.append("Check whether `float` precision is safe here (use `Decimal` for currency).")
        if "except:" in selected_code:
            checks.append("Replace bare `except:` with a specific exception class.")
        bullets = "\n".join(f"- {c}" for c in checks) or "- Check edge cases: empty input, duplicates, boundary values, and error handling."
        return (
            header
            + f"**Code Review ({lines} lines selected)**\n\n"
            f"{bullets}\n\n"
            "Question: What happens if a caller passes invalid or empty input to your main function, and what is its worst-case time complexity?"
        )
    if mode == "hint":
        target = assign_title or topic_title
        return (
            header
            + f"**Socratic Hint — {target}**\n\n"
            "Break the problem into the smallest testable invariant:\n"
            "1. Write down the exact input type and output contract.\n"
            "2. Identify the single data structure that makes lookups/updates `O(1)` or `O(log n)`.\n"
            "3. Handle the invalid/edge case with a guard clause *before* the main logic.\n\n"
            "Which sub-problem feels murkiest right now?"
        )
    if mode == "interview":
        return (
            header
            + f"**Mock Interview — {topic_title}**\n\n"
            f"Suppose we are designing a production service relying heavily on **{topic_title}**. "
            "Walk me through the single biggest failure mode or bottleneck you'd expect under 10× traffic, "
            "and how you'd measure and mitigate it without over-engineering."
        )
    if mode == "quiz":
        return (
            header
            + f"**Quick Check — {topic_title}**\n\n"
            "In your own words (no peeking at notes): explain one common mistake engineers make in "
            f"**{topic_title}** and why it breaks in production."
        )
    return (
        header
        + f"**Exploring `{topic_title}` ({mode})**\n\n"
        f"You asked: *\"{user_message[:240]}\"*\n\n"
        "To build deep intuition, start from:\n"
        "- What concrete problem does this concept solve that a simpler approach cannot?\n"
        "- What trade-off (memory vs speed, consistency vs availability, simplicity vs flexibility) does it introduce?\n\n"
        "Share your current mental model and I'll pressure-test it."
    )


async def generate_mentor_reply(
    mode: str,
    history: list[dict[str, str]],
    user_message: str,
    topic_context: dict[str, Any] | None = None,
    assignment_context: dict[str, Any] | None = None,
    progress_summary: str = "",
    selected_code: str | None = None,
    error_context: str | None = None,
) -> tuple[str, str]:
    """Return (reply_text, provider_name)."""
    settings = get_settings()
    if not settings.openai_configured:
        return (
            _local_socratic_fallback(mode, user_message, topic_context, assignment_context, selected_code, error_context),
            "socratic-local",
        )

    system_prompt = build_system_prompt(mode, topic_context, assignment_context, progress_summary)
    user_parts = [user_message]
    if selected_code:
        user_parts.append(f"\nSelected Code:\n```\n{selected_code[:12000]}\n```")
    if error_context:
        user_parts.append(f"\nCompiler / Runtime Error:\n```\n{error_context[:6000]}\n```")

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history[-12:])
    messages.append({"role": "user", "content": "\n".join(user_parts)})

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openai_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.openai_model,
                    "messages": messages,
                    "temperature": 0.45,
                    "max_tokens": 900,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            reply = data["choices"][0]["message"]["content"].strip()
            return reply, "openai"
    except Exception as exc:
        logger.warning("OpenAI API request failed: %s", exc)
        fallback = _local_socratic_fallback(
            mode, user_message, topic_context, assignment_context, selected_code, error_context
        )
        return f"> **Notice:** OpenAI API call failed ({type(exc).__name__}). Showing offline guide.\n\n{fallback}", "socratic-local"
