"""Bind action IDs to local, read-only callables chosen by the integrator."""
from __future__ import annotations

import sqlite3

from .contracts import Blocked, require, task


class Worker:
    """Run one already-approved action. Never compile model text or execute a shell."""

    def __init__(self, pilot, actions):
        self.pilot = pilot
        self.actions = dict(actions)
        require(all(callable(fn) for fn in self.actions.values()), "Expected callable actions")

    def run(self, request, payload):
        """For pure or read-only actions. Suppression cannot undo external effects."""
        card = task(request)
        try:
            first = self.pilot.recommend(card)
            name = first["action"]
            require(name in self.actions, "No registered implementation")
            require(first == self.pilot.recommend(card), "The approved release changed")
        except (Blocked, OSError, ValueError, sqlite3.Error):
            return dict(status="withheld", dispatched=False, calls=0, output=None)
        try:
            value = self.actions[name](payload)
        except Exception:
            return dict(status="suppressed", dispatched=True, calls=1, output=None, reason="action_error")
        try:
            require(first == self.pilot.recommend(card), "The approved release changed")
        except (Blocked, OSError, ValueError, sqlite3.Error):
            return dict(status="suppressed", dispatched=True, calls=1, output=None, reason="review_changed")
        return dict(status="released", dispatched=True, calls=1, output=value,
                    action=name, version=first["version"])
