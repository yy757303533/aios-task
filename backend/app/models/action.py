from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class PendingAction:
    action_id: str
    action_type: str
    description: str
    requires_confirmation: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
