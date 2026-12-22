from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class MentorConversation(Base):
    __tablename__ = "mentor_conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_slug: Mapped[str | None] = mapped_column(String(100), nullable=True)
    assignment_slug: Mapped[str | None] = mapped_column(String(100), nullable=True)
    mode: Mapped[str] = mapped_column(String(40), default="explain", nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="Mentor Session", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    messages: Mapped[list["MentorMessage"]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan", order_by="MentorMessage.id"
    )


class MentorMessage(Base):
    __tablename__ = "mentor_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("mentor_conversations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant
    mode: Mapped[str] = mapped_column(String(40), default="explain", nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    selected_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_context: Mapped[str | None] = mapped_column(Text, nullable=True)
    provider: Mapped[str] = mapped_column(String(32), default="openai", nullable=False)  # openai | socratic-local
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    conversation: Mapped[MentorConversation] = relationship(back_populates="messages")
