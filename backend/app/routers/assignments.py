from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.assignment import Assignment, AssignmentSubmission
from app.models.curriculum import Topic
from app.models.user import User
from app.routers.deps import get_current_user
from app.schemas import AssignmentOut, AssignmentSubmissionOut, AssignmentSubmitRequest
from app.services.grader_service import grade_submission
from app.services.progression_service import log_activity, recompute_user_topic_graph

router = APIRouter(prefix="/assignments", tags=["assignments"])


def _to_assignment_out(a: Assignment, topic: Topic, subs: list[AssignmentSubmission]) -> AssignmentOut:
    if any(s.status == "passed" for s in subs):
        st = "passed"
    elif any(s.status == "pending_verification" for s in subs):
        st = "pending_verification"
    elif subs:
        st = "attempted"
    else:
        st = "not_started"
    best_passed = max((s.tests_passed for s in subs), default=0)
    return AssignmentOut(
        id=a.id,
        slug=a.slug,
        topic_id=a.topic_id,
        topic_slug=topic.slug,
        topic_title=topic.title,
        title=a.title,
        difficulty=a.difficulty,
        order_index=a.order_index,
        is_capstone=a.is_capstone,
        xp_reward=a.xp_reward,
        language=a.language,
        description=a.description,
        requirements=a.requirements or [],
        constraints=a.constraints or [],
        acceptance_criteria=a.acceptance_criteria or [],
        starter_files=a.starter_files or {},
        test_cases=a.test_cases or [],
        code_review_rubric=a.code_review_rubric or [],
        github_dir=a.github_dir,
        status=st,
        best_tests_passed=best_passed,
        tests_total=len(a.test_cases or []),
    )


@router.get("", response_model=list[AssignmentOut])
def list_assignments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assignments = list(db.scalars(select(Assignment).order_by(Assignment.order_index)).all())
    topics = {t.id: t for t in db.scalars(select(Topic)).all()}
    subs = list(
        db.scalars(select(AssignmentSubmission).where(AssignmentSubmission.user_id == user.id)).all()
    )
    subs_by_a: dict[int, list[AssignmentSubmission]] = {}
    for s in subs:
        subs_by_a.setdefault(s.assignment_id, []).append(s)
    return [_to_assignment_out(a, topics[a.topic_id], subs_by_a.get(a.id, [])) for a in assignments]


@router.get("/{slug}/submissions", response_model=list[AssignmentSubmissionOut])
def list_submissions(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assignment = db.scalars(select(Assignment).where(Assignment.slug == slug)).first()
    if assignment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")
    subs = list(
        db.scalars(
            select(AssignmentSubmission)
            .where(
                AssignmentSubmission.user_id == user.id,
                AssignmentSubmission.assignment_id == assignment.id,
            )
            .order_by(desc(AssignmentSubmission.created_at))
            .limit(20)
        ).all()
    )
    return [AssignmentSubmissionOut.model_validate(s) for s in subs]


@router.post("/{slug}/submit", response_model=AssignmentSubmissionOut)
def submit_assignment(
    slug: str,
    payload: AssignmentSubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assignment = db.scalars(select(Assignment).where(Assignment.slug == slug)).first()
    if assignment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    already_passed = db.scalars(
        select(AssignmentSubmission.id).where(
            AssignmentSubmission.user_id == user.id,
            AssignmentSubmission.assignment_id == assignment.id,
            AssignmentSubmission.status == "passed",
        )
    ).first() is not None

    result = grade_submission(assignment, payload.files)

    submission = AssignmentSubmission(
        user_id=user.id,
        assignment_id=assignment.id,
        files=payload.files,
        status=result["status"],
        tests_passed=result["tests_passed"],
        tests_total=result["tests_total"],
        test_results=result["test_results"],
        review_feedback=result["review_feedback"],
        stdout=result["stdout"],
        stderr=result["stderr"],
    )
    db.add(submission)
    db.flush()

    # Award XP strictly when ALL automated tests actually pass inside sandbox (never on mere submission!)
    if result["status"] == "passed" and not already_passed:
        topic = db.get(Topic, assignment.topic_id)
        log_activity(
            db,
            user,
            "assignment",
            assignment.xp_reward,
            topic.slug if topic else None,
            f"Passed assignment: {assignment.title}",
        )
        recompute_user_topic_graph(db, user)

    db.commit()
    db.refresh(submission)
    return AssignmentSubmissionOut.model_validate(submission)
