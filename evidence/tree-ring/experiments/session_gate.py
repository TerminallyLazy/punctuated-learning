"""Small host-side model for one serialized controller. No data is stored here.

An authenticated controller is the only writer and the only way to resume a
chat in this model. The controller must supply every dependency, time and
permission. A different process, a concurrent writer or a stale authorization
snapshot invalidates these assumptions. This is a test reference, not an ACL.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class View:
    principal: str
    purpose: str
    partition: str
    revision: int
    until: datetime

    def active(self, now):
        return (
            self.until.tzinfo is not None
            and now.tzinfo is not None
            and self.until > now
            and self.revision >= 0
            and all(s.strip() for s in (self.principal, self.purpose, self.partition))
        )


class ResumeGate:
    def __init__(self):
        self._sessions = {}
        self._retired = set()

    def register_new(self, chat, views, now):
        """Register a new chat. Expiry, scope and revision can never be renewed here."""
        evidence = frozenset(views)
        if not chat or chat in self._sessions or chat in self._retired:
            raise ValueError("Expected a new session ID")
        if not evidence or not all(v.active(now) for v in evidence):
            raise ValueError("Missing or expired authority")
        self._sessions[chat] = evidence

    def permit(self, chat, current, now):
        """Only an exact live view may resume. Unknown IDs after restart fail closed."""
        original = self._sessions.get(chat)
        if (
            original
            and current
            and original == frozenset(current)
            and all(v.active(now) for v in original)
        ):
            return True
        self._retire(chat)
        return False

    def _retire(self, chat):
        if chat in self._sessions:
            del self._sessions[chat]
            self._retired.add(chat)

    def invalidate(self, partition):
        """Serially block related resumes before a withdrawal takes effect."""
        affected = [
            key
            for key, views in self._sessions.items()
            if any(v.partition == partition for v in views)
        ]
        for key in affected:
            self._retire(key)
        return len(affected)
