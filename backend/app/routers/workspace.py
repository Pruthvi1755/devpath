from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.workspace import WorkspaceFile
from app.routers.deps import get_current_user
from app.schemas import WorkspaceFileIn, WorkspaceFileOut

router = APIRouter(prefix="/workspace", tags=["workspace"])

DEFAULT_STARTER_FILES = [
    (
        "welcome.py",
        "python",
        """# Welcome to DevPath IDE!
# Edit, save (auto-saved to backend DB), run in the isolated Docker sandbox,
# or load any of the 10 progressive assignments from the Explorer.

def greet(engineer: str) -> str:
    return f"Boot sequence complete. Ready to ship, {engineer}."

if __name__ == "__main__":
    print(greet("Backend Engineer"))
""",
    ),
    (
        "queries.sql",
        "sql",
        """-- Runs safely in an ephemeral in-memory SQLite DB pre-seeded with:
-- users(id, username, role, country, created_at)
-- expenses(id, user_id, category, description, amount_cents, spent_at)
-- api_logs(id, method, path, status, latency_ms, created_at)

SELECT
    category,
    COUNT(*) AS items,
    ROUND(SUM(amount_cents) / 100.0, 2) AS total_usd
FROM expenses
GROUP BY category
ORDER BY total_usd DESC;
""",
    ),
    (
        "preview.html",
        "html",
        """<!DOCTYPE html>
<html lang="en">
<head>
  <style>
    body { background: #0d1117; color: #39ff14; font-family: monospace; padding: 24px; }
    .box { border: 1px solid #39ff14; padding: 16px; max-width: 480px; }
  </style>
</head>
<body>
  <div class="box">
    <h3>DEVPATH // SANDBOXED PREVIEW</h3>
    <p>HTML/CSS/JS renders safely inside an isolated iframe.</p>
  </div>
</body>
</html>
""",
    ),
]


def _normalize_path(path: str) -> str:
    clean = path.strip().replace("\\", "/").lstrip("/")
    if not clean or ".." in clean.split("/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid workspace file path")
    return clean


@router.get("/files", response_model=list[WorkspaceFileOut])
def list_files(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    files = list(
        db.scalars(
            select(WorkspaceFile).where(WorkspaceFile.user_id == user.id).order_by(WorkspaceFile.path)
        ).all()
    )
    if not files:
        for path, lang, content in DEFAULT_STARTER_FILES:
            wf = WorkspaceFile(user_id=user.id, path=path, language=lang, content=content)
            db.add(wf)
        db.commit()
        files = list(
            db.scalars(
                select(WorkspaceFile).where(WorkspaceFile.user_id == user.id).order_by(WorkspaceFile.path)
            ).all()
        )
    return [WorkspaceFileOut.model_validate(f) for f in files]


@router.put("/files", response_model=WorkspaceFileOut)
def upsert_file(
    payload: WorkspaceFileIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    clean_path = _normalize_path(payload.path)
    wf = db.scalars(
        select(WorkspaceFile).where(WorkspaceFile.user_id == user.id, WorkspaceFile.path == clean_path)
    ).first()
    if wf is None:
        wf = WorkspaceFile(
            user_id=user.id,
            path=clean_path,
            language=payload.language,
            content=payload.content,
            assignment_slug=payload.assignment_slug,
            is_dirty_for_github=True,
        )
        db.add(wf)
    else:
        changed = wf.content != payload.content
        wf.language = payload.language
        wf.content = payload.content
        if payload.assignment_slug is not None:
            wf.assignment_slug = payload.assignment_slug
        if changed:
            wf.is_dirty_for_github = True
    db.commit()
    db.refresh(wf)
    return WorkspaceFileOut.model_validate(wf)


@router.delete("/files")
def delete_file(path: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    clean_path = _normalize_path(path)
    wf = db.scalars(
        select(WorkspaceFile).where(WorkspaceFile.user_id == user.id, WorkspaceFile.path == clean_path)
    ).first()
    if wf is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    db.delete(wf)
    db.commit()
    return {"deleted": clean_path}
