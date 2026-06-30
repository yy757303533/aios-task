from __future__ import annotations

import json
import re
from pathlib import Path

from backend.app.models.task import AiosTask


class RunsStorage:
    def __init__(self, runs_root: Path):
        self.runs_root = runs_root

    def create_task(self, task_type: str, raw_input: str, source_id: str | None = None) -> AiosTask:
        task_id = self._unique_task_id(source_id or _derive_task_id(task_type, raw_input))
        task = AiosTask(
            task_id=task_id,
            task_type=task_type,
            status="created",
            raw_input=raw_input,
            source_id=source_id,
        )
        task_dir = self.task_dir(task_id)
        task_dir.mkdir(parents=True, exist_ok=True)
        self._write_json(task_dir / "task.json", task.to_dict())
        self.write_text(task_id, "input.md", raw_input.rstrip() + "\n")
        return task

    def task_dir(self, task_id: str) -> Path:
        return self.runs_root / _safe_task_id(task_id)

    def get_task(self, task_id: str) -> AiosTask:
        path = self.task_dir(task_id) / "task.json"
        return AiosTask.from_dict(json.loads(path.read_text(encoding="utf-8")))

    def save_task(self, task: AiosTask) -> AiosTask:
        task_dir = self.task_dir(task.task_id)
        task_dir.mkdir(parents=True, exist_ok=True)
        self._write_json(task_dir / "task.json", task.to_dict())
        return task

    def update_status(self, task_id: str, status: str) -> AiosTask:
        task = self.get_task(task_id).with_status(status)
        return self.save_task(task)

    def write_text(self, task_id: str, filename: str, content: str) -> Path:
        path = self.task_dir(task_id) / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def read_text(self, task_id: str, filename: str) -> str:
        return (self.task_dir(task_id) / filename).read_text(encoding="utf-8")

    def _write_json(self, path: Path, payload: dict[str, object]) -> None:
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def _unique_task_id(self, value: str) -> str:
        base = _safe_task_id(value)
        candidate = base
        index = 2
        while self.task_dir(candidate).exists():
            candidate = f"{base}-{index}"
            index += 1
        return candidate


def _derive_task_id(task_type: str, raw_input: str) -> str:
    match = re.search(r"\bZSTAC-\d+\b", raw_input, flags=re.IGNORECASE)
    if match:
        return match.group(0).upper()
    return task_type


def _safe_task_id(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip())
    cleaned = cleaned.strip(".-")
    return cleaned or "task"
