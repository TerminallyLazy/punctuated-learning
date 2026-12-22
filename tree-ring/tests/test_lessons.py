"""A teaching example must have verified provenance and a matched comparison."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from lesson_report import verify_log
from lessons import COLORS, cards

ROOT = Path(__file__).resolve().parents[1]


class LessonTests(unittest.TestCase):
    def test_swapping_color_values_is_the_only_card_change(self):
        text, cost = cards(ROOT / "results")
        self.assertEqual(COLORS.sub("COLOR", text["own"]), COLORS.sub("COLOR", text["peer"]))
        self.assertNotEqual(text["own"], text["peer"])
        self.assertTrue(text["diagnosis"].endswith(text["peer"]))
        self.assertEqual(cost["peer"]["prior_calls"], 4)
        self.assertEqual(cost["own"]["input"], cost["peer"]["input"])

    def test_disallow_wrong_example(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for filename in ("exception_0.5B.jsonl", "exception_1.5B.jsonl"):
                rows = [
                    json.loads(s) for s in (ROOT / "results" / filename).read_text().splitlines()
                ]
                for row in rows:
                    if (
                        filename == "exception_1.5B.jsonl"
                        and row["arm"] == "compact"
                        and row["case"] == "pair-2-0-default"
                    ):
                        row.update(response="UNKNOWN", correct=False)
                (folder / filename).write_text("".join(json.dumps(r) + "\n" for r in rows))
            with self.assertRaises(AssertionError):
                cards(folder)

    def test_pipe_mismatch_cannot_change_answer(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            fn = "lesson_1.5B.jsonl"
            lines = (ROOT / "results" / fn).read_text().splitlines()
            row = json.loads(lines[0])
            row["pipe_response"] = "different"
            lines[0] = json.dumps(row)
            (folder / fn).write_text("\n".join(lines) + "\n")
            with self.assertRaises(AssertionError):
                verify_log(folder, "1.5B")


if __name__ == "__main__":
    unittest.main()
