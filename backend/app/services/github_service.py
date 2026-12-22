"""GitHub OAuth & REST API integration service.

Never generates artificial or empty commits. Commits only real changed workspace/assignment files.
"""
from __future__ import annotations

import base64
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlencode

import httpx

from app.config import get_settings

GITHUB_API = "https://api.github.com"


def build_oauth_authorize_url(state: str) -> str | None:
    settings = get_settings()
    if not settings.github_configured:
        return None
    params = {
        "client_id": settings.github_client_id,
        "redirect_uri": settings.github_redirect_uri,
        "scope": "repo read:user",
        "state": state,
    }
    return f"https://github.com/login/oauth/authorize?{urlencode(params)}"


async def exchange_code_for_token(code: str) -> str:
    settings = get_settings()
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": settings.github_client_id,
                "client_secret": settings.github_client_secret,
                "code": code,
                "redirect_uri": settings.github_redirect_uri,
            },
        )
        resp.raise_for_status()
        payload = resp.json()
        if "access_token" not in payload:
            raise ValueError(payload.get("error_description") or "GitHub OAuth token exchange failed")
        return payload["access_token"]


def _headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


async def fetch_github_user(token: str) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(f"{GITHUB_API}/user", headers=_headers(token))
        resp.raise_for_status()
        return resp.json()


async def list_user_repos(token: str) -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{GITHUB_API}/user/repos",
            headers=_headers(token),
            params={"sort": "updated", "per_page": 30, "affiliation": "owner,collaborator"},
        )
        resp.raise_for_status()
        return [
            {
                "full_name": r["full_name"],
                "default_branch": r.get("default_branch", "main"),
                "private": r.get("private", False),
                "html_url": r.get("html_url", ""),
            }
            for r in resp.json()
        ]


async def list_repo_commits(token: str, repo_full_name: str, branch: str = "main", limit: int = 20) -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{GITHUB_API}/repos/{repo_full_name}/commits",
            headers=_headers(token),
            params={"sha": branch, "per_page": limit},
        )
        if resp.status_code == 409:  # empty repository
            return []
        resp.raise_for_status()
        return [
            {
                "sha": c["sha"][:7],
                "full_sha": c["sha"],
                "message": c["commit"]["message"].splitlines()[0],
                "author": c["commit"]["author"]["name"],
                "date": c["commit"]["author"]["date"],
                "url": c.get("html_url", ""),
            }
            for c in resp.json()
        ]


def generate_commit_message(paths: list[str], assignment_slug: str | None = None) -> str:
    if assignment_slug:
        return f"feat({assignment_slug}): save verified implementation ({len(paths)} file(s))"
    if len(paths) == 1:
        return f"feat: update {paths[0]}"
    return f"feat: update {len(paths)} DevPath workspace files"


async def commit_files_to_repo(
    token: str,
    repo_full_name: str,
    branch: str,
    files: dict[str, str],
    message: str,
) -> dict[str, Any]:
    """Commit one or more real non-empty file changes via GitHub Contents API."""
    if not files:
        raise ValueError("Refusing to create an empty commit: no files provided.")

    headers = _headers(token)
    committed_paths: list[str] = []
    last_sha: str | None = None
    last_url: str | None = None

    async with httpx.AsyncClient(timeout=20.0) as client:
        for rel_path, content in files.items():
            clean_path = rel_path.lstrip("/").replace("\\", "/")
            if ".." in clean_path.split("/"):
                raise ValueError(f"Invalid repository path: {rel_path}")
            url = f"{GITHUB_API}/repos/{repo_full_name}/contents/{clean_path}"

            # Check existing file SHA & skip unchanged content (never generate artificial commits)
            existing_sha = None
            get_resp = await client.get(url, headers=headers, params={"ref": branch})
            if get_resp.status_code == 200:
                data = get_resp.json()
                existing_sha = data.get("sha")
                remote_b64 = data.get("content", "").replace("\n", "")
                if remote_b64 and base64.b64decode(remote_b64).decode("utf-8", errors="replace") == content:
                    continue

            body: dict[str, Any] = {
                "message": message,
                "content": base64.b64encode(content.encode("utf-8")).decode("ascii"),
                "branch": branch,
            }
            if existing_sha:
                body["sha"] = existing_sha

            put_resp = await client.put(url, headers=headers, json=body)
            put_resp.raise_for_status()
            commit_info = put_resp.json().get("commit", {})
            last_sha = commit_info.get("sha")
            last_url = commit_info.get("html_url")
            committed_paths.append(clean_path)

    if not committed_paths:
        raise ValueError("All selected files already match the remote repository — no empty commit created.")

    return {
        "sha": last_sha,
        "commit_url": last_url,
        "committed_paths": committed_paths,
        "message": message,
        "synced_at": datetime.now(UTC).isoformat(),
    }
