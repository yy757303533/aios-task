from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass
class AiosTask:
    task_id: str
    task_type: str
    status: str
    raw_input: str
    source_id: str | None = None
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def with_status(self, status: str) -> "AiosTask":
        return AiosTask(
            task_id=self.task_id,
            task_type=self.task_type,
            status=status,
            raw_input=self.raw_input,
            source_id=self.source_id,
            created_at=self.created_at,
            updated_at=datetime.now(UTC).isoformat(),
        )

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "AiosTask":
        return cls(**payload)
