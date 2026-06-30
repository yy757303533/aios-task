from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from backend.app.config import Settings


@dataclass(frozen=True)
class RepoStatus:
    name: str
    path: Path
    exists: bool
    is_git: bool
    git_root: Path | None = None
    branch: str | None = None
    commit: str | None = None
    remote_url: str | None = None
    dirty: bool = False
    detail: str = ""


@dataclass(frozen=True)
class WorkspaceStatus:
    root: Path
    exists: bool
    repos: tuple[RepoStatus, ...]


def get_workspace_status(settings: Settings) -> WorkspaceStatus:
    repos = tuple(_repo_status(settings.workspace_root, name) for name in settings.repos)
    return WorkspaceStatus(
        root=settings.workspace_root,
        exists=settings.workspace_root.exists(),
        repos=repos,
    )


def _repo_status(workspace_root: Path, name: str) -> RepoStatus:
    path = workspace_root / name
    if not path.exists():
        return RepoStatus(name=name, path=path, exists=False, is_git=False, detail="missing")
    is_git = (path / ".git").exists() or _git_ok(path)
    if not is_git:
        return RepoStatus(name=name, path=path, exists=True, is_git=False, detail="not a git repo")
    git_root_raw = _git(path, "rev-parse", "--show-toplevel")
    git_root = Path(git_root_raw).resolve() if git_root_raw else path.resolve()
    return RepoStatus(
        name=name,
        path=path,
        exists=True,
        is_git=True,
        git_root=git_root,
        branch=_git(path, "branch", "--show-current"),
        commit=_git(path, "rev-parse", "--short=12", "HEAD"),
        remote_url=_git(path, "remote", "get-url", "origin"),
        dirty=bool(_git(path, "status", "--porcelain")),
        detail="ok",
    )


def _git_ok(path: Path) -> bool:
    return _git(path, "rev-parse", "--is-inside-work-tree") == "true"


def _git(path: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=path,
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    text = result.stdout.strip()
    return text or None
