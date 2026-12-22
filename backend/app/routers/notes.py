"""Sticky Notes CRUD, search, pinning, drag-and-drop coordinates & Markdown export."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.academy import NotebookAnnotation, StickyNote
from app.models.curriculum import PersonalNote, Topic
from app.models.user import User
from app.routers.deps import get_current_user

router = APIRouter(prefix="/notes", tags=["notes"])


class StickyNoteIn(BaseModel):
    topic_slug: str | None = Field(default=None, max_length=120)
    title: str = Field(default="Quick Note", max_length=160)
    content: str = Field(default="", max_length=10000)
    color: Literal["neon", "amber", "cyan", "rose", "slate"] = "amber"
    pinned: bool = False
    pos_x: float = 20.0
    pos_y: float = 20.0


class StickyNoteUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=160)
    content: str | None = Field(default=None, max_length=10000)
    color: Literal["neon", "amber", "cyan", "rose", "slate"] | None = None
    pinned: bool | None = None
    pos_x: float | None = None
    pos_y: float | None = None


class StickyNoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_slug: str | None
    title: str
    content: str
    color: str
    pinned: bool
    pos_x: float
    pos_y: float


@router.get("/sticky", response_model=list[StickyNoteOut])
def list_sticky_notes(
    topic_slug: str | None = None,
    q: str | None = None,
    pinned_only: bool = False,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(StickyNote).where(StickyNote.user_id == user.id)
    if topic_slug:
        stmt = stmt.where(StickyNote.topic_slug == topic_slug)
    if pinned_only:
        stmt = stmt.where(StickyNote.pinned.is_(True))
    if q and q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.where(or_(StickyNote.title.ilike(like), StickyNote.content.ilike(like)))
    stmt = stmt.order_by(desc(StickyNote.pinned), desc(StickyNote.updated_at))
    return [StickyNoteOut.model_validate(n) for n in db.scalars(stmt).all()]


@router.post("/sticky", response_model=StickyNoteOut, status_code=status.HTTP_201_CREATED)
def create_sticky_note(
    payload: StickyNoteIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = StickyNote(user_id=user.id, **payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return StickyNoteOut.model_validate(note)


@router.put("/sticky/{note_id}", response_model=StickyNoteOut)
def update_sticky_note(
    note_id: int,
    payload: StickyNoteUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = db.scalars(
        select(StickyNote).where(StickyNote.id == note_id, StickyNote.user_id == user.id)
    ).first()
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sticky note not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(note, k, v)
    db.commit()
    db.refresh(note)
    return StickyNoteOut.model_validate(note)


@router.delete("/sticky/{note_id}")
def delete_sticky_note(
    note_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = db.scalars(
        select(StickyNote).where(StickyNote.id == note_id, StickyNote.user_id == user.id)
    ).first()
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sticky note not found")
    db.delete(note)
    db.commit()
    return {"deleted": note_id}


@router.get("/export/{topic_slug}")
def export_topic_markdown(
    topic_slug: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.scalars(select(Topic).where(Topic.slug == topic_slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    pnote = db.scalars(
        select(PersonalNote).where(PersonalNote.user_id == user.id, PersonalNote.topic_id == topic.id)
    ).first()
    stickies = list(
        db.scalars(
            select(StickyNote)
            .where(StickyNote.user_id == user.id, StickyNote.topic_slug == topic_slug)
            .order_by(desc(StickyNote.pinned), desc(StickyNote.updated_at))
        ).all()
    )
    anns = list(
        db.scalars(
            select(NotebookAnnotation).where(
                NotebookAnnotation.user_id == user.id, NotebookAnnotation.topic_id == topic.id
            )
        ).all()
    )

    lines = [
        f"# {topic.title} — DevPath Notes",
        f"Phase {topic.phase_number}: {topic.phase_title}",
        "",
        "## Personal Chapter Notes",
        pnote.content if (pnote and pnote.content.strip()) else "_No chapter notes yet._",
        "",
    ]
    if stickies:
        lines.append("## Sticky Notes")
        for s in stickies:
            pin = " [PINNED]" if s.pinned else ""
            lines.append(f"### {s.title}{pin}")
            lines.append(s.content or "_Empty_")
            lines.append("")
    if anns:
        lines.append("## Notebook Annotations")
        for a in anns:
            if a.content.strip():
                lines.append(f"### `{a.subtopic_key}`")
                lines.append(a.content)
                lines.append("")

    md = "\n".join(lines)
    return Response(
        content=md,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{topic_slug}-notes.md"'},
    )
