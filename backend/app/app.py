from __future__ import annotations

from typing import Any

from backend.app.config import Settings
from backend.app.models.task import AiosTask
from backend.app.services.skill_registry import load_aios_skills
from backend.app.services.task_classifier import classify_task
from backend.app.services.task_engine import TaskEngine
from backend.app.services.workspace import get_workspace_status


class AiosTaskApp:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings.from_env()
        self.engine = TaskEngine(self.settings)

    def health(self) -> dict[str, Any]:
        return {
            "status": "ok",
            "workspace_root": str(self.settings.workspace_root),
            "runs_root": str(self.settings.runs_root),
        }

    def workspace_status(self) -> dict[str, Any]:
        status = get_workspace_status(self.settings)
        skills = load_aios_skills(self.settings)
        return {
            "root": str(status.root),
            "exists": status.exists,
            "repos": [
                {
                    "name": repo.name,
                    "path": str(repo.path),
                    "exists": repo.exists,
                    "is_git": repo.is_git,
                    "git_root": str(repo.git_root) if repo.git_root else None,
                    "branch": repo.branch,
                    "commit": repo.commit,
                    "remote_url": repo.remote_url,
                    "dirty": repo.dirty,
                    "detail": repo.detail,
                }
                for repo in status.repos
            ],
            "skills": [
                {
                    "name": skill.name,
                    "path": str(skill.path),
                    "exists": skill.exists,
                    "description": skill.description,
                    "tags": list(skill.tags),
                }
                for skill in skills
            ],
        }

    def create_task(self, task_type: str, raw_input: str, source_id: str | None = None) -> AiosTask:
        return self.engine.create_task(task_type=task_type, raw_input=raw_input, source_id=source_id)

    def create_task_from_input(self, raw_input: str, source_id: str | None = None) -> AiosTask:
        classification = classify_task(raw_input)
        return self.create_task(
            task_type=classification.task_type,
            raw_input=raw_input,
            source_id=source_id,
        )

    def collect_task(self, task_id: str) -> AiosTask:
        return self.engine.collect(task_id)

    def analyze_task(self, task_id: str) -> AiosTask:
        return self.engine.analyze(task_id)

    def get_task(self, task_id: str) -> dict[str, Any]:
        task = self.engine.storage.get_task(task_id)
        task_dir = self.engine.storage.task_dir(task_id)
        artifacts = sorted(path.name for path in task_dir.iterdir() if path.is_file())
        return {
            "task": task.to_dict(),
            "task_dir": str(task_dir),
            "artifacts": artifacts,
        }
