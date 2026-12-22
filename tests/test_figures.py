"""Keep the public conclusions tied to their case denominators and original roles."""
import csv
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "docs/figures"
POLICIES = ("parent", "candidate", "solo", "feedback", "copy")


def rows(name):
    with (ART / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class FigureChecks(unittest.TestCase):
    def test_markdown_scores_match_the_original_case_ids(self):
        cases = rows("choices.csv")
        self.assertEqual(len({r["case"] for r in cases}), len(cases))
        for i, ids in enumerate(("w05 w06 w07", "w12 w13 w14 w15 w16",
                                 "p05 p06 p07 p08", "c05 c06 c07 c08"), 1):
            group = [r for r in cases if r["round"] == str(i)]
            self.assertEqual([r["case"] for r in group], ids.split())
            counts = [sum(r[tag] == r["target"] for r in group) for tag in POLICIES]
            fractions = [f"{n}/{len(group)}" for n in counts]
            fractions[1] = "**" + fractions[1] + "**"
            cells = "| " + " | ".join(fractions) + " |"
            for page in (ROOT / "README.md", ROOT / "docs/results.md"):
                self.assertIn(cells, page.read_text(encoding="utf-8"))

    def test_teaching_turns_are_distinct_from_scored_cases(self):
        turns = rows("teaching.csv")
        self.assertEqual(len({(r["case"], r["role"]) for r in turns}), 64)
        self.assertTrue({r["case"] for r in turns}.isdisjoint(r["case"] for r in rows("choices.csv")))
        page = (ROOT / "docs/results.md").read_text(encoding="utf-8")
        for method, roles in (("team", {"builder", "challenger"}), ("solo", {"solo", "retry"})):
            subset = [r for r in turns if r["method"] == method]
            self.assertEqual({r["role"] for r in subset}, roles)
            tokens, outputs, ms = (sum(int(t[key]) for t in subset)
                                    for key in ("input_tokens", "output_tokens", "elapsed_ms"))
            self.assertIn(f"| {len(subset)} | {tokens:,} | {outputs:,} | {ms/1000:.3f} s |", page)

    def test_only_approval_changes_the_replayed_rule_count(self):
        stream = rows("writer.csv")
        choices = {r["case"]: r for r in rows("choices.csv") if r["workload"] == "tree_ring"}
        count = 0
        for event in stream:
            self.assertEqual(int(event["active_rules"]), count)
            if event["phase"] == "shadow":
                actual = choices.pop(event["case"])
                self.assertEqual(event["first"], actual["parent"])
                self.assertEqual(event["detected"], str(actual["parent"] == actual["target"]))
            count += int(event["decision"] == "approve")
            self.assertEqual(int(event["rules_after"]), count)
        self.assertEqual(count, 2)
        self.assertEqual(choices, {})
