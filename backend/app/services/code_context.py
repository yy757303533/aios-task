from __future__ import annotations

from backend.app.config import Settings
from backend.app.services.skill_registry import SkillInfo
from backend.app.services.workspace import WorkspaceStatus


def render_code_context(
    settings: Settings,
    workspace: WorkspaceStatus,
    skills: tuple[SkillInfo, ...],
) -> str:
    lines = [
        "# Code Context",
        "",
        "## Workspace",
        "",
        f"- Root: `{settings.workspace_root}`",
        f"- Exists: {'yes' if workspace.exists else 'no'}",
        f"- Skill root: `{settings.skill_root}`",
        "",
        "## Repositories",
        "",
        "| Repo | Repo Root | Exists | Git | Branch | Commit | Dirty | Remote | Detail |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for repo in workspace.repos:
        lines.append(
            "| "
            f"{repo.name} | "
            f"{repo.git_root or repo.path} | "
            f"{_yn(repo.exists)} | "
            f"{_yn(repo.is_git)} | "
            f"{repo.branch or ''} | "
            f"{repo.commit or ''} | "
            f"{_yn(repo.dirty)} | "
            f"{_escape_cell(repo.remote_url or '')} | "
            f"{repo.detail} |"
        )

    lines.extend(
        [
            "",
            "## AIOS Skills",
            "",
            "| Skill | Exists | Description | Tags |",
            "|---|---|---|---|",
        ]
    )
    for skill in skills:
        lines.append(
            "| "
            f"{skill.name} | "
            f"{_yn(skill.exists)} | "
            f"{_escape_cell(skill.description)} | "
            f"{', '.join(skill.tags)} |"
        )
    lines.append("")
    return "\n".join(lines)


def _yn(value: bool) -> str:
    return "yes" if value else "no"


def _escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")
