from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from backend.app.config import Settings


DEFAULT_AIOS_SKILLS = (
    "aios-bug",
    "aios-inference-diagnose",
    "aios-business-overview",
    "aios-guestos-woodpecker",
    "aios-write-testplan",
    "aios-switch-branch",
)


@dataclass(frozen=True)
class SkillInfo:
    name: str
    path: Path
    exists: bool
    description: str = ""
    tags: tuple[str, ...] = ()


def load_aios_skills(
    settings: Settings,
    names: tuple[str, ...] = DEFAULT_AIOS_SKILLS,
) -> tuple[SkillInfo, ...]:
    return tuple(_load_skill(settings.skill_root, name) for name in names)


def _load_skill(skill_root: Path, name: str) -> SkillInfo:
    path = skill_root / name / "SKILL.md"
    if not path.exists():
        return SkillInfo(name=name, path=path, exists=False)
    text = path.read_text(encoding="utf-8")
    frontmatter = _frontmatter(text)
    parsed_name = _field(frontmatter, "name") or name
    description = _description(frontmatter)
    return SkillInfo(
        name=parsed_name,
        path=path,
        exists=True,
        description=description,
        tags=_tags(_field(frontmatter, "tags") or ""),
    )


def _frontmatter(text: str) -> str:
    if not text.startswith("---"):
        return ""
    end = text.find("\n---", 3)
    if end == -1:
        return ""
    return text[3:end]


def _field(frontmatter: str, key: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)}:\s*(.*)$", re.MULTILINE)
    match = pattern.search(frontmatter)
    return match.group(1).strip() if match else ""


def _description(frontmatter: str) -> str:
    raw = _field(frontmatter, "description")
    if raw == ">":
        lines: list[str] = []
        capture = False
        for line in frontmatter.splitlines():
            if line.startswith("description:"):
                capture = True
                continue
            if capture and re.match(r"^[A-Za-z0-9_-]+:", line):
                break
            if capture:
                lines.append(line.strip())
        return " ".join(line for line in lines if line).strip()
    return raw.strip().strip('"')


def _tags(raw: str) -> tuple[str, ...]:
    text = raw.strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    return tuple(part.strip().strip("'\"") for part in text.split(",") if part.strip())
