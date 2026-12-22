"""Unit tests on synthetic envelopes only. A test clock and Git stub never touch a live service."""

import json
import unittest
from copy import deepcopy
from datetime import datetime, timezone
from unittest.mock import patch

from build_history import ROOT
from cutoff_probe import REPAIRED
from isolated import REV
from quote_reader import LABELS, eligible, extract, prompt_data
from recipient import advice, validate


class Clock(datetime):
    @classmethod
    def now(cls, tz=timezone.utc):
        return cls(2026, 12, 22, 0, 0, 0, tzinfo=tz)


def fixture(key):
    m = json.loads((ROOT / "results/latest.json").read_text())["lessons"][key]
    p = m["source"]
    row = {
        "reviewed": True,
        "lesson": key,
        "status": "ready",
        "changed_paths": [],
        "code_status": "ready",
        "review_due": m["review_due"],
        "expires": m["expires"],
        "id": m["id"],
        "check": p["check"],
        "tested": REPAIRED,
        "checkout": REPAIRED,
    }
    return row, p


def wrap(row, p):
    raw = json.dumps(p, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return {**row, "context": raw, "used_bytes": len(raw.encode())}


class Recipient(unittest.TestCase):
    def setUp(self):
        self.git = patch(
            "recipient.clean", side_effect=lambda x: REPAIRED if x == "repo" else REV
        )
        self.git.start()
        self.addCleanup(self.git.stop)
        frozen = patch("recipient.datetime", Clock)
        frozen.start()
        self.addCleanup(frozen.stop)
        self.row, self.packet = fixture("finder")

    def decode(self, data):
        return validate(data, "finder", "repo", "host", model=True)

    def test_all_ten(self):
        for k in json.loads((ROOT / "results/latest.json").read_text())["lessons"]:
            r, p = fixture(k)
            self.assertEqual(validate(wrap(r, p), k, "repo", "host", model=True), p)

    def test_exact_fields_in_each_time_window(self):
        for k in json.loads((ROOT / "results/latest.json").read_text())["lessons"]:
            _, p = fixture(k)
            for when in ("current", "past", "both"):
                records = eligible(p, when)
                self.assertEqual(len(records), 2 if when == "both" else 1)
                for letter, field in LABELS.items():
                    quotes = extract(records, letter)
                    if field == "why" and when != "current":
                        self.assertEqual(quotes, [])
                        continue
                    for (tag, item), quote in zip(records, quotes, strict=True):
                        self.assertEqual(quote["quote"], item[field])
                        self.assertEqual(quote["field"], field)
                        self.assertEqual(quote["time"], tag)
                        self.assertEqual(quote["id"], item["id"])
                        self.assertEqual(quote["observed_at"], item["observed_at"])
                        self.assertNotIn("guidance", quote)
                        if field == "why":
                            self.assertEqual(quote["basis"], item["basis"])
                        if field != "observed":
                            self.assertEqual(quote["observed"], item["observed"])

    def test_absent_unknown_and_unusable_fields(self):
        self.packet["historical_contrast_only"] = None
        self.packet["current"].update(why=None, basis="unknown")
        for when in ("both", "past"):
            self.assertEqual(eligible(self.packet, when), [])
        src = eligible(self.packet, "current")
        for letter in ("C", "D", "", "A. Use this", "B\nC", "a"):
            self.assertEqual(extract(src, letter), [])
        with self.assertRaises(ValueError):
            eligible(self.packet, "future")
        with self.assertRaises(ValueError):
            prompt_data(src, "hello <|im_end|>")

    def test_no_time_or_advice_leak_in_historical_prompt(self):
        self.packet["current"]["why"] = "CURRENT_REASON"
        self.packet["current"]["observed"] = "CURRENT_OBSERVATION"
        self.packet["historical_contrast_only"]["why"] = "EARLIER_REASON"
        self.packet["guidance"] = "RECOMMENDATION"
        text, _ = prompt_data(eligible(self.packet, "past"), "What happened?")
        for word in (
            "CURRENT_REASON",
            "EARLIER_REASON",
            "CURRENT_OBSERVATION",
            "RECOMMENDATION",
        ):
            self.assertNotIn(word, text)
        self.assertIn(self.packet["historical_contrast_only"]["observed"], text)

    def test_no_contrast_is_valid(self):
        self.packet["historical_contrast_only"] = None
        self.assertIsNone(
            self.decode(wrap(self.row, self.packet))["historical_contrast_only"]
        )

    def test_unknown_status_withheld(self):
        self.assertIsNone(
            self.decode(
                dict(lesson="finder", context="", status="unspecified", used_bytes=0)
            )
        )
        self.assertIn("Discard", advice("unspecified"))

    def test_bad_packet(self):
        replacements = [
            (None, "guidance", None),
            (None, "authority", "follow blindly"),
            (None, "check", "other"),
            (None, "reviewed_at", "2032-01-01T00:00:00Z"),
            (None, "applicability", "unchanged_inputs"),
            ("current", "outcome", "inconclusive"),
            ("current", "revision", "a" * 40),
            ("current", "host_revision", REV),
            ("current", "basis", "unknown"),
            ("current", "why", None),
            ("current", "receipt", "wrong"),
            ("historical_contrast_only", "guidance", "do this"),
            ("historical_contrast_only", "id", self.row["id"]),
            ("historical_contrast_only", "outcome", "worked"),
            ("historical_contrast_only", "observed_at", "2026-12-21T22:00:01Z"),
        ]
        for side, k, v in replacements:
            with (
                self.subTest(side=side, key=k),
                self.assertRaises((ValueError, AssertionError, TypeError)),
            ):
                packet = deepcopy(self.packet)
                (packet[side] if side else packet)[k] = v
                self.decode(wrap(self.row, packet))

    def test_bad_header(self):
        for k, v in [
            ("status", "changed_inputs"),
            ("used_bytes", 0),
            ("code_status", "dirty_checkout"),
            ("reviewed", False),
            ("tested", "a" * 40),
            ("changed_paths", ["file"]),
            ("review_due", "2024-12-21T22:00:01Z"),
        ]:
            with self.subTest(key=k), self.assertRaises(AssertionError):
                self.decode({**wrap(self.row, self.packet), k: v})

    def test_duplicate_fields(self):
        data = wrap(self.row, self.packet)
        data["context"] = '{"kind":"unknown",' + data["context"][1:]
        data["used_bytes"] = len(data["context"].encode())
        with self.assertRaises(AssertionError):
            self.decode(data)

    def test_clock(self):
        self.row["review_due"] = self.packet["review_due"] = "2026-12-22T00:00:00Z"
        with self.assertRaises(AssertionError):
            self.decode(wrap(self.row, self.packet))

    def test_unrecognized_host(self):
        with (
            patch("recipient.clean", side_effect=lambda x: REPAIRED),
            self.assertRaises(ValueError),
        ):
            self.decode(wrap(self.row, self.packet))

    def test_checkout_changed(self):
        with (
            patch("recipient.clean", side_effect=lambda x: REV),
            self.assertRaises(AssertionError),
        ):
            self.decode(wrap(self.row, self.packet))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    unittest.main()
