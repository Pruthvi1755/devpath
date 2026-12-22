from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session, selectinload

from app.config import get_settings
from app.database import get_db
from app.models.assignment import Assignment
from app.models.curriculum import Topic, TopicProgress
from app.models.mentor import MentorConversation, MentorMessage
from app.models.user import User
from app.routers.deps import get_current_user
from app.schemas import MentorChatRequest, MentorConversationOut, MentorMessageOut
from app.services.mentor_service import generate_mentor_reply

router = APIRouter(prefix="/mentor", tags=["mentor"])


@router.get("/status")
def mentor_status(_user: User = Depends(get_current_user)):
    settings = get_settings()
    return {
        "openai_configured": settings.openai_configured,
        "model": settings.openai_model if settings.openai_configured else "socratic-local-fallback",
    }


@router.get("/conversations", response_model=list[MentorConversationOut])
def list_conversations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convos = list(
        db.scalars(
            select(MentorConversation)
            .options(selectinload(MentorConversation.messages))
            .where(MentorConversation.user_id == user.id)
            .order_by(desc(MentorConversation.updated_at))
            .limit(20)
        ).all()
    )
    return [MentorConversationOut.model_validate(c) for c in convos]


@router.post("/chat")
async def chat_with_mentor(
    payload: MentorChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    convo = None
    if payload.conversation_id is not None:
        convo = db.scalars(
            select(MentorConversation)
            .options(selectinload(MentorConversation.messages))
            .where(
                MentorConversation.id == payload.conversation_id,
                MentorConversation.user_id == user.id,
            )
        ).first()
        if convo is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    if convo is None:
        convo = MentorConversation(
            user_id=user.id,
            topic_slug=payload.topic_slug,
            assignment_slug=payload.assignment_slug,
            mode=payload.mode,
            title=payload.message[:64],
        )
        db.add(convo)
        db.flush()
        history: list[dict[str, str]] = []
    else:
        convo.mode = payload.mode
        convo.updated_at = datetime.now(UTC)
        history = [{"role": m.role, "content": m.content} for m in convo.messages]

    # Build rich educational context
    topic_context = None
    active_topic_slug = payload.topic_slug or convo.topic_slug
    if active_topic_slug:
        topic = db.scalars(select(Topic).where(Topic.slug == active_topic_slug)).first()
        if topic:
            tp = db.scalars(
                select(TopicProgress).where(
                    TopicProgress.user_id == user.id, TopicProgress.topic_id == topic.id
                )
            ).first()
            topic_context = {
                "title": topic.title,
                "difficulty": topic.difficulty,
                "summary": topic.summary,
                "mastery_pct": tp.mastery_pct if tp else 0.0,
            }

    assignment_context = None
    active_assignment_slug = payload.assignment_slug or convo.assignment_slug
    if active_assignment_slug:
        assign = db.scalars(select(Assignment).where(Assignment.slug == active_assignment_slug)).first()
        if assign:
            assignment_context = {
                "title": assign.title,
                "requirements": assign.requirements or [],
            }

    progress_summary = f"Rank: {user.rank} | XP: {user.xp} | Streak: {user.streak_days} day(s)"

    user_msg = MentorMessage(
        conversation_id=convo.id,
        role="user",
        mode=payload.mode,
        content=payload.message,
        selected_code=payload.selected_code,
        error_context=payload.error_context,
        provider="user",
    )
    db.add(user_msg)
    db.flush()

    reply_text, provider = await generate_mentor_reply(
        mode=payload.mode,
        history=history,
        user_message=payload.message,
        topic_context=topic_context,
        assignment_context=assignment_context,
        progress_summary=progress_summary,
        selected_code=payload.selected_code,
        error_context=payload.error_context,
    )

    assistant_msg = MentorMessage(
        conversation_id=convo.id,
        role="assistant",
        mode=payload.mode,
        content=reply_text,
        provider=provider,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return {
        "conversation_id": convo.id,
        "provider": provider,
        "user_message": MentorMessageOut.model_validate(user_msg).model_dump(mode="json"),
        "assistant_message": MentorMessageOut.model_validate(assistant_msg).model_dump(mode="json"),
    }
