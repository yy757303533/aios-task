from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class EvidenceItem:
    kind: str
    value: str
    source: str
    confidence: str = "medium"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
