"""Rebuild the recorded teaching and routing decision using only the published pytest verdicts."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from examples.coding.demo import CHANGES, HERE, TESTS
from punctuated.contracts import file_hash, fingerprint, read_json, sha
from punctuated.pilot import Pilot


class CodingExercise(unittest.TestCase):
    def test_measurements_teacher_and_unequal_outcomes(self):
        saved = json.loads((HERE / "results.json").read_text())
        self.assertEqual(saved["instrument"], file_hash(HERE / "demo.py"))
        self.assertEqual(saved["teaching"]["cards"], fingerprint(saved["cards"]))
        self.assertEqual(saved["test_executions"], 8 * 3 * 2 * 3)
        self.assertEqual(saved["after_change"], "withheld")
        self.assertEqual(saved["historical_evidence"], "retained")
        self.assertEqual(saved["certificate"]["engine"], "antt")
        self.assertEqual(saved["certificate"]["program"], sha(saved["program"].encode()))
        settings = read_json(HERE / "pilot.json")
        settings.update(watch=[], require_antt=False, require_peer=True)
        with TemporaryDirectory() as folder:
            p = Pilot.init(Path(folder) / "ephemeral", settings)
            for n, (key, summary, signal, expr) in enumerate(CHANGES):
                if n == 4:
                    deck = p.classroom()
                    self.assertEqual(dict(deck, version=saved["cards"]["version"]), saved["cards"])
                    teaching = dict(saved["teaching"], cards=fingerprint(deck))
                    frozen = p.freeze(teaching)
                    self.assertEqual(frozen["selected"]["taught_by"], saved["teachers"])
                    self.assertEqual(frozen["selected"]["rule"], saved["rule"])
                p.predict(dict(id=key, summary=summary, signals=["reader", signal]))
                row = saved["reports"][key]
                self.assertEqual(row["subject"], sha(expr.encode()))
                self.assertEqual(row["test_contract"], sha(TESTS.encode()))
                runs = row["runs"]
                self.assertEqual(set(runs), {"base", "changed", "restored"})
                for stage, checks in runs.items():
                    self.assertEqual(len(checks), 2)
                    self.assertEqual(checks[0], checks[1])
                    self.assertEqual(set(checks[0]), set(settings["actions"]))
                    self.assertEqual(sum(checks[0].values()), int(stage == "changed"))
                passed = runs["changed"][0]
                self.assertTrue(passed[saved["measured"][key]])
                p.feedback(key, passed, subject=row["subject"], verifier="saved")
            review = p.review(frozen["candidate"])
            self.assertEqual(review["comparison"], saved["comparison"])
            self.assertEqual(review["program"], saved["program"])
            self.assertEqual(review["comparison"]["candidate"]["missed"], ["c08"])
            self.assertEqual(saved["measured"]["c08"], "encoding")
            self.assertTrue(review["eligible"])
            p.approve(frozen["candidate"], review["review_id"], by="sandbox")
            for key, summary, signal, _ in CHANGES[4:]:
                card = dict(id=key, summary=summary, signals=["reader", signal])
                self.assertEqual(p.recommend(card)["action"], saved["restarted"][key])
