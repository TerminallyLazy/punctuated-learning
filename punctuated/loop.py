"""Run a measured decision and convene a team only when it can test a lesson."""
from __future__ import annotations

from collections.abc import Callable

from .contracts import Blocked, fingerprint, require
from .pilot import Pilot


class TeachingError(Blocked):
    """The observation committed. Only the teaching step needs attention."""


class LearningLoop:
    """One trusted local controller. Only an operator can promote a proposal.

    The measure callback receives the committed live decision. The teach callback
    receives blinded cards when a viable opportunity arises, never feedback or a
    candidate's shadow decisions. Both adapters must be trusted by the operator.
    """

    def __init__(self, pilot: Pilot, teach: Callable[[dict], dict]):
        require(callable(teach), "Supply a team teaching callback")
        self.pilot = pilot
        self.teach = teach

    def advance(self) -> dict | None:
        """Try teaching after a batch or a failed teaching turn. Never approve here."""
        deck = self.pilot.classroom(when_ready=True)
        if deck is None:
            return None
        expected = fingerprint(deck)
        session = self.teach(deck)
        require(type(session) is dict and session.get("cards") == expected,
                "Expected a teaching session for these exact cards")
        # Freeze re-reads the current cards and version under the writer lock.
        # Keep potentially slow inference outside the transaction.
        return self.pilot.freeze(session)

    def step(self, request: dict, measure: Callable[[dict], dict]) -> dict:
        """Commit, measure, file, then consider a burst. No background work or retries."""
        require(callable(measure), "Supply a trusted measurement callback")
        decision = self.pilot.predict(request)
        evidence = measure(decision.copy())
        require(type(evidence) is dict and {"subject", "verifier", "outcomes"} <= evidence.keys()
                <= {"subject", "verifier", "outcomes", "evidence", "why"},
                "Measurement incomplete. The prediction remains open")
        feedback = self.pilot.feedback(decision["id"], **evidence)
        try:
            proposal = self.advance() if feedback["opportunities"] else None
        except Exception as exc:
            raise TeachingError("Feedback already saved. Check status, then retry advance() only") from exc
        return {"decision": decision, "feedback": feedback, "proposal": proposal}
