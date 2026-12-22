import secrets
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models.assignment import Assignment
from app.models.user import GitHubConnection, User
from app.models.workspace import WorkspaceFile
from app.routers.deps import get_current_user
from app.schemas import GitHubCommitRequest, GitHubConnectRequest, GitHubRepoSelectRequest
from app.services.github_service import (
    build_oauth_authorize_url,
    commit_files_to_repo,
    exchange_code_for_token,
    fetch_github_user,
    generate_commit_message,
    list_repo_commits,
    list_user_repos,
)
from app.services.progression_service import build_heatmap, log_activity, recompute_user_topic_graph
from app.utils.security import decrypt_secret, encrypt_secret

router = APIRouter(prefix="/github", tags=["github"])


def _require_connection(db: Session, user: User) -> tuple[GitHubConnection, str]:
    conn = db.scalars(select(GitHubConnection).where(GitHubConnection.user_id == user.id)).first()
    if conn is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="GitHub account is not connected.")
    token = decrypt_secret(conn.encrypted_access_token)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Stored GitHub token could not be decrypted. Please reconnect.")
    return conn, token


@router.get("/status")
def github_status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    settings = get_settings()
    conn = db.scalars(select(GitHubConnection).where(GitHubConnection.user_id == user.id)).first()
    dirty_files = list(
        db.scalars(
            select(WorkspaceFile.path).where(
                WorkspaceFile.user_id == user.id, WorkspaceFile.is_dirty_for_github.is_(True)
            )
        ).all()
    )
    return {
        "oauth_configured": settings.github_configured,
        "connected": conn is not None,
        "github_login": conn.github_login if conn else None,
        "github_avatar_url": conn.github_avatar_url if conn else None,
        "repo_full_name": conn.repo_full_name if conn else None,
        "default_branch": conn.default_branch if conn else "main",
        "last_synced_at": conn.last_synced_at.isoformat() if conn and conn.last_synced_at else None,
        "dirty_files": dirty_files,
        "heatmap": build_heatmap(db, user.id, days=140),
    }


@router.get("/authorize-url")
def get_authorize_url(_user: User = Depends(get_current_user)):
    state = secrets.token_urlsafe(24)
    url = build_oauth_authorize_url(state)
    if not url:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GitHub OAuth is not configured. Set GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in .env, or connect using a fine-grained Personal Access Token.",
        )
    return {"url": url, "state": state}


@router.post("/connect")
async def connect_github(
    payload: GitHubConnectRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.code:
        try:
            token = await exchange_code_for_token(payload.code)
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    elif payload.access_token and payload.access_token.strip():
        token = payload.access_token.strip()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either an OAuth `code` or a fine-grained GitHub `access_token`.",
        )

    try:
        gh_user = await fetch_github_user(token)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"GitHub rejected token: {exc}",
        ) from exc

    conn = db.scalars(select(GitHubConnection).where(GitHubConnection.user_id == user.id)).first()
    encrypted = encrypt_secret(token)
    if conn is None:
        conn = GitHubConnection(
            user_id=user.id,
            github_login=gh_user["login"],
            github_avatar_url=gh_user.get("avatar_url", ""),
            encrypted_access_token=encrypted,
            repo_full_name=payload.repo_full_name,
            default_branch=payload.default_branch,
        )
        db.add(conn)
    else:
        conn.github_login = gh_user["login"]
        conn.github_avatar_url = gh_user.get("avatar_url", "")
        conn.encrypted_access_token = encrypted
        if payload.repo_full_name:
            conn.repo_full_name = payload.repo_full_name
        conn.default_branch = payload.default_branch

    db.commit()
    return {"connected": True, "github_login": conn.github_login, "repo_full_name": conn.repo_full_name}


@router.get("/repos")
async def get_repos(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _conn, token = _require_connection(db, user)
    try:
        repos = await list_user_repos(token)
        return {"repos": repos}
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"GitHub API error: {exc}") from exc


@router.put("/repo")
def select_repo(
    payload: GitHubRepoSelectRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conn, _token = _require_connection(db, user)
    conn.repo_full_name = payload.repo_full_name
    conn.default_branch = payload.default_branch
    db.commit()
    return {"repo_full_name": conn.repo_full_name, "default_branch": conn.default_branch}


@router.get("/commits")
async def get_commits(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conn, token = _require_connection(db, user)
    if not conn.repo_full_name:
        return {"commits": []}
    try:
        commits = await list_repo_commits(token, conn.repo_full_name, conn.default_branch)
        return {"commits": commits}
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"GitHub API error: {exc}") from exc


@router.post("/commit")
async def commit_workspace(
    payload: GitHubCommitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conn, token = _require_connection(db, user)
    if not conn.repo_full_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Select a target GitHub repository first.")

    query = select(WorkspaceFile).where(WorkspaceFile.user_id == user.id)
    if payload.paths:
        query = query.where(WorkspaceFile.path.in_(payload.paths))
    elif payload.assignment_slug:
        query = query.where(WorkspaceFile.assignment_slug == payload.assignment_slug)
    else:
        query = query.where(WorkspaceFile.is_dirty_for_github.is_(True))

    selected_files = list(db.scalars(query).all())
    if not selected_files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No changed files to commit. DevPath never generates empty or artificial commits.",
        )

    prefix = ""
    if payload.assignment_slug:
        assign = db.scalars(select(Assignment).where(Assignment.slug == payload.assignment_slug)).first()
        if assign:
            prefix = f"{assign.github_dir.rstrip('/')}/"

    files_map = {f"{prefix}{f.path}": f.content for f in selected_files}
    message = (payload.commit_message or "").strip() or generate_commit_message(
        list(files_map.keys()), payload.assignment_slug
    )

    try:
        result = await commit_files_to_repo(
            token, conn.repo_full_name, conn.default_branch, files_map, message
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"GitHub commit failed: {exc}") from exc

    for f in selected_files:
        f.is_dirty_for_github = False
    conn.last_synced_at = datetime.now(UTC)

    log_activity(db, user, "commit", 15, None, f"Committed {len(result['committed_paths'])} file(s): {message}")
    recompute_user_topic_graph(db, user)
    db.commit()
    return result


@router.delete("/disconnect")
def disconnect_github(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conn = db.scalars(select(GitHubConnection).where(GitHubConnection.user_id == user.id)).first()
    if conn:
        db.delete(conn)
        db.commit()
    return {"connected": False}
