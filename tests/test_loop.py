"""The automatic path must stop at a proposal and preserve human release authority."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from punctuated.contracts import Blocked, fingerprint
from punctuated.loop import LearningLoop, TeachingError
from punctuated.pilot import Pilot


def card(name, signal):
    return {"id": name, "summary": f"Handle one {signal} record.", "signals": [signal]}


class LoopTest(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "state"
        self.pilot = Pilot.init(self.path, dict(
            name="test-selection", description="Choose a regression check", default="normal",
            actions={"normal": "Read a whole record", "chunk": "Read fragments"},
            require_peer=True, require_antt=False))
        self.initial = self.pilot.status()["active"]
        self.visits = []
        self.loop = LearningLoop(self.pilot, self.team)

    def team(self, deck):
        self.visits.append(deck)
        self.assertEqual(set(deck), {"version", "description", "tasks", "actions"})
        for item in deck["tasks"]:
            self.assertEqual(set(item), {"id", "summary", "signals"})
        return {"cards": fingerprint(deck), "source": "test-teachers", "answers": {
            item["id"]: {
                role: dict(choice="chunk" if role == "challenger" else "normal",
                           input=0, output=0, elapsed_ms=0)
                for role in ("builder", "challenger", "solo", "retry")
            } for item in deck["tasks"]
        }}

    def run_case(self, name, normal=False, loop=None):
        def measure(decision):
            self.assertEqual(Pilot(self.path).status()["open_tasks"], [name])
            self.assertEqual(decision["action"], "normal")
            self.assertNotIn("shadow", decision)
            self.assertEqual(decision["id"], name)
            return dict(subject=name, verifier="fixture", outcomes={"normal": normal, "chunk": not normal},
                        why="Private label the teaching callback cannot read.")
        return (loop or self.loop).step(card(name, "whole" if normal else "split"), measure)

    def training(self):
        self.run_case("boundary", True)
        self.run_case("one")
        self.run_case("two")
        self.assertFalse(self.visits)
        return self.run_case("three")

    def test_trigger_shadow_and_separate_release(self):
        result = self.training()
        proposal = result["proposal"]
        self.assertEqual(proposal["selected"]["taught_by"], ["challenger"])
        self.assertEqual(proposal["selected"]["rule"], {"all": ["split"], "action": "chunk"})
        self.assertEqual(len(self.visits), 1)
        self.assertIsNone(self.loop.advance())
        self.assertEqual(Pilot(self.path).status()["phase"], "shadow")
        for name in ("later1", "later2", "unchanged"):
            row = self.run_case(name, name == "unchanged")
            self.assertIsNone(row["proposal"])
        self.assertEqual(len(self.visits), 1)
        review = self.pilot.review(proposal["candidate"])
        self.assertTrue(review["eligible"])
        self.assertEqual(self.pilot.status()["active"], self.initial)
        self.assertEqual(self.pilot.recommend(card("next", "split"))["action"], "normal")
        self.pilot.approve(proposal["candidate"], review["review_id"], by="fixture")
        self.assertEqual(Pilot(self.path).recommend(card("next", "split"))["action"], "chunk")

    def test_wait_for_success_and_open_work(self):
        for name in ("one", "two", "three"):
            self.assertIsNone(self.run_case(name)["proposal"])
        self.assertFalse(self.visits)
        self.pilot.predict(card("boundary", "whole"))
        self.assertIsNone(self.loop.advance())
        self.pilot.feedback("boundary", {"normal": True, "chunk": False},
                            subject="boundary", verifier="fixture")
        self.pilot.predict(card("extra", "whole"))
        self.assertIsNone(self.loop.advance())
        self.assertFalse(self.visits)
        self.pilot.feedback("extra", {"normal": True, "chunk": False}, subject="extra", verifier="fixture")
        self.assertIsNotNone(self.loop.advance())

    def test_failed_teacher_preserves_feedback_and_retries_without_recounting(self):
        self.run_case("boundary", True)
        self.run_case("one")
        self.run_case("two")
        broken = LearningLoop(self.pilot, lambda deck: None)
        with self.assertRaisesRegex(TeachingError, "already saved"):
            self.run_case("three", loop=broken)
        self.assertEqual(self.pilot.status()["training"], 4)
        self.assertEqual(self.pilot.status()["phase"], "burst")
        self.assertIsNotNone(LearningLoop(Pilot(self.path), self.team).advance())
        self.assertEqual(self.pilot.status()["training"], 4)

    def test_changed_deck_blocks_stale_answers(self):
        def late(deck):
            self.pilot.predict(card("racing", "whole"))
            self.pilot.feedback("racing", {"normal": True, "chunk": False},
                                subject="new-case", verifier="fixture")
            return self.team(deck)
        self.run_case("boundary", True)
        self.run_case("one")
        self.run_case("two")
        with self.assertRaises(TeachingError) as failure:
            self.run_case("three", loop=LearningLoop(self.pilot, late))
        self.assertIsInstance(failure.exception.__cause__, Blocked)
        self.assertEqual(self.pilot.status()["phase"], "burst")
        self.assertEqual(self.pilot.status()["active"], self.initial)

    def test_missing_measurement_stays_open(self):
        def broken(_):
            raise LookupError("offline")
        with self.assertRaises(LookupError):
            self.loop.step(card("pending", "split"), broken)
        self.assertEqual(self.pilot.status()["open_tasks"], ["pending"])
        self.assertEqual(self.pilot.status()["training"], 0)
        self.assertIsNone(self.loop.advance())
        self.assertFalse(self.visits)
