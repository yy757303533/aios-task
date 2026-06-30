from __future__ import annotations

from collections import OrderedDict
from uuid import uuid4

from backend.app.models.action import PendingAction


class ActionGate:
    def __init__(self):
        self._pending: OrderedDict[str, PendingAction] = OrderedDict()

    def propose(self, action_type: str, description: str) -> PendingAction:
        action = PendingAction(
            action_id=uuid4().hex,
            action_type=action_type,
            description=description,
            requires_confirmation=True,
        )
        self._pending[action.action_id] = action
        return action

    def confirm(self, action_id: str) -> PendingAction:
        return self._pending.pop(action_id)

    def pending_ids(self) -> tuple[str, ...]:
        return tuple(self._pending.keys())
