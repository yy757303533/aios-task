from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


DEFAULT_REPOS = ("aios", "zstack", "zstack-ui-next", "zstack-woodpecker")


@dataclass(frozen=True)
class Settings:
    project_root: Path
    workspace_root: Path
    skill_root: Path
    repos: tuple[str, ...]
    runs_root: Path

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        values = os.environ if env is None else env
        project_root = Path(__file__).resolve().parents[2]
        workspace_root = Path(values.get("AIOS_WORKSPACE_ROOT") or project_root.parent).expanduser()
        skill_root = Path(
            values.get("AIOS_SKILL_ROOT")
            or workspace_root / ".agents" / "skills" / "backend"
        ).expanduser()
        runs_root = Path(values.get("AIOS_RUNS_ROOT") or project_root / "runs").expanduser()
        repos = _parse_repos(values.get("AIOS_REPOS"))
        return cls(
            project_root=project_root,
            workspace_root=workspace_root,
            skill_root=skill_root,
            repos=repos,
            runs_root=runs_root,
        )


def _parse_repos(raw: str | None) -> tuple[str, ...]:
    if raw is None:
        return DEFAULT_REPOS
    return tuple(part.strip() for part in raw.split(",") if part.strip())
