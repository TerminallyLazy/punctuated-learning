"""Focused invariants for ranking, cache building and context reuse."""

import sys
import unittest
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from neighbors import expand, neighbor
from retrieve import Message, bm25, diversify, pack, ranks, rrf, unlabel
from session_gate import ResumeGate, View
from storage import priorities, rotate

D = "2025/01/01"
F = "2025/02/14"
DOCS = [
    Message(0, D, "user", "Which digest?"),
    Message(0, D, "assistant", "Monday."),
    Message(1, F, "user", "Which day?"),
    Message(1, F, "assistant", "Thursday."),
]


class Ranks(unittest.TestCase):
    def test_unlabel(self):
        raw = dict(
            question="Which day?",
            question_type="secret hint",
            answer="Monday",
            haystack_dates=[D],
            haystack_sessions=[[dict(content="This one", role="user", has_answer=True)]],
        )
        query, visible = unlabel(raw)
        self.assertEqual((query, visible), ("Which day?", [Message(0, D, "user", "This one")]))

    def test_budget(self):
        self.assertEqual(pack([0, 1, 2], [12, 5, 2], 7), ([1, 2], 7))
        self.assertEqual(pack([0, 1, 2], [12, 5, 2], 6), ([1], 5))
        self.assertEqual(pack([0], [5], 0), ([], 0))

    def test_rank_ties_and_filter(self):
        dates = [d.date for d in DOCS]
        self.assertEqual(ranks([1] * 4, dates), [3, 2, 1, 0])
        self.assertEqual(ranks(bm25("which Which digest?", DOCS), dates, True), [0, 2])
        self.assertEqual(ranks(bm25("rain", DOCS), dates, True), [])
        self.assertEqual(rrf([0], [2, 1, 0, 3], dates)[0], 0)

    def test_diversification_and_neighbors(self):
        self.assertEqual(diversify([3, 2, 1, 0], DOCS), [3, 1, 2, 0])
        self.assertEqual(expand([3, 1, 2, 0], "exchange", DOCS), [3, 2, 1, 0])
        self.assertIsNone(neighbor(2, "back", DOCS))
        self.assertIsNone(neighbor(1, "forward", DOCS))
        self.assertIsNone(neighbor(0, "back", DOCS))
        self.assertIsNone(neighbor(3, "forward", DOCS))
        self.assertIsNone(neighbor(1, "exchange", [DOCS[1], DOCS[1]]))

    def test_cache_rotation_and_bands(self):
        self.assertEqual(rotate([[], [1, 2, 3], [4, 5]]), [1, 4, 2, 5, 3])
        result = priorities(DOCS, date(2025, 2, 14))
        self.assertEqual(result["newest"], [3, 2, 1, 0])
        self.assertEqual(result["bands"], [3, 1, 2, 0])
        self.assertEqual(result["speaker"], [2, 0, 3, 1])
        dates = ["2025/02/14", "2025/02/08", "2025/02/07", "2025/01/11", "2025/01/10"]
        v = [replace(DOCS[0], date=d) for d in dates]
        self.assertEqual(priorities(v, date(2025, 2, 14))["bands"], [0, 2, 4, 1, 3])
        with self.assertRaises(ValueError):
            priorities(v, date(2025, 2, 13))


class Withdrawal(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.a = View("actor", "lookup", "one", 1, self.now + timedelta(hours=1))
        self.b = replace(self.a, partition="two")
        self.gate = ResumeGate()
        self.gate.register_new("abc", [self.a, self.b], self.now)

    def test_deadline_and_no_refresh(self):
        self.assertTrue(self.gate.permit("abc", [self.b, self.a], self.now))
        self.assertFalse(self.gate.permit("abc", [self.a, self.b], self.b.until))
        self.assertFalse(self.gate.permit("abc", [self.a, self.b], self.now))
        with self.assertRaises(ValueError):
            self.gate.register_new("abc", [self.a], self.now)
        with self.assertRaises(ValueError):
            self.gate.register_new("def", [], self.now)

    def test_retire_multi_source_and_preserve_others(self):
        self.gate.register_new("def", [self.b], self.now)
        self.assertEqual(self.gate.invalidate("one"), 1)
        self.assertFalse(self.gate.permit("abc", [self.a, self.b], self.now))
        self.assertTrue(self.gate.permit("def", [self.b], self.now))
        self.assertFalse(ResumeGate().permit("def", [self.b], self.now))

    def test_authority_drift(self):
        for index, change in enumerate(
            [
                dict(principal="other"),
                dict(purpose="teach"),
                dict(revision=2),
                dict(until=self.a.until + timedelta(seconds=1)),
            ]
        ):
            key = str(index)
            self.gate.register_new(key, [self.a], self.now)
            self.assertFalse(self.gate.permit(key, [replace(self.a, **change)], self.now))
            self.assertFalse(self.gate.permit(key, [self.a], self.now))


if __name__ == "__main__":
    unittest.main()
