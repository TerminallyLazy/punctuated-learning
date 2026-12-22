"""Offline audit tests. These use separate computations wherever practical."""

import csv
import json
import math
import re
import unittest
from collections import Counter
from itertools import permutations, product
from pathlib import Path

import a0_probe
import alarms
import economics
import lesson_lab
import peer_overlap
import planning
import replay
import shadow_trial

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


class Records(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outcomes = read("instance_outcomes.json")
        cls.costs = read("instance_costs.json")
        cls.dates = read("dates.json")["dates"]
        cls.published = read("results/peers.json")
        cls.ordered = sorted(cls.outcomes, key=lambda x: (cls.dates[x], x))

    def test_cohort(self):
        x = self.outcomes
        self.assertEqual(len(x), 500)
        self.assertEqual(set(x), set(self.dates))
        self.assertEqual(set(x), set(self.costs))
        self.assertTrue(all(re.fullmatch("[01]{11}", v) for v in x.values()))
        self.assertEqual(sum(r == "1" * 11 for r in x.values()), 211)
        self.assertEqual(sum(r == "0" * 11 for r in x.values()), 59)
        self.assertEqual(sum(r[1] == "0" and "1" in r for r in x.values()), 57)
        for i, model in enumerate(self.published["models"]):
            self.assertEqual(model["solved"], sum(v[i] == "1" for v in x.values()))
            self.assertAlmostEqual(model["cost"], sum(c[i] for c in self.costs.values()))
        raw = read("overlap_counts.json")
        self.assertEqual(raw["commit"], peer_overlap.REV)
        self.assertEqual(set(raw["counts"]), {k.rsplit("-", 1)[0] for k in x})
        for p, counts in raw["counts"].items():
            self.assertEqual(Counter(v for k, v in x.items() if k.rsplit("-", 1)[0] == p), counts)
        self.assertEqual(peer_overlap.summarize(raw), self.published)

    def test_all_pairs_and_prices(self):
        data = read("results/economics.json")
        self.assertEqual(
            economics.measure(self.published, self.outcomes, self.costs, self.dates), data
        )
        with (ROOT / "results/peer_pairs.csv").open() as f:
            table = list(csv.DictReader(f))
        self.assertEqual(len(table), 110)
        self.assertEqual(
            {(int(r["i"]), int(r["j"])) for r in table}, set(permutations(range(11), 2))
        )
        for r in table:
            i, j = int(r["i"]), int(r["j"])
            both = first = second = neither = 0
            for x in self.outcomes.values():
                a, b = map(int, (x[i], x[j]))
                both += a * b
                first += a * (1 - b)
                second += b * (1 - a)
                neither += (1 - a) * (1 - b)
            price = data["pairs"][f"{i}-{j}"]
            self.assertEqual(
                (both, first, second, neither),
                tuple(int(r[t]) for t in ["both", "only_primary", "only_peer", "neither"]),
            )
            self.assertEqual(int(r["union"]), 500 - neither)
            self.assertAlmostEqual(first / (first + second), price["break_even_selection_accuracy"])
            self.assertAlmostEqual(
                sum(v[j] for k, v in self.costs.items() if self.outcomes[k][i] == "0"),
                price["peer_cost_on_misses"],
            )
            self.assertAlmostEqual(price["teacher_only"], second)
        self.assertEqual(round(data["pairs"]["1-8"]["peer_cost_on_misses"], 2), 6.61)
        self.assertEqual(
            round(data["pairs"]["1-8"]["break_even_selection_accuracy"] * 100, 2), 90.55
        )

    def test_replay_by_explicit_directed_pairs(self):
        """No aggregation by peer fraction. Enumerate each inspection and each peer."""
        for name, r in read("results/replay.json").items():
            length = int(name)
            sums = [0.0] * 6
            expenses = [0.0] * 6
            for i, j in permutations(range(11), 2):
                for start in range(0, 500, length):
                    seq = self.ordered[start : start + length]
                    eligible = list(range(4, length))
                    miss = [h for h, k in enumerate(seq) if self.outcomes[k][i] == "0"]
                    repeated = [h for h in eligible if sum(q in miss for q in range(h - 4, h)) >= 2]
                    known = [h for h in eligible if h in miss]
                    cluster = [h for h in repeated if h in miss]
                    selections = [
                        eligible,
                        [eligible[len(eligible) // 2]],
                        (repeated or [length - 1])[:1],
                        (known or [length - 1])[:1],
                        known or [length - 1],
                        (cluster or known or [length - 1])[:1],
                    ]
                    for s, positions in enumerate(selections):
                        for h in positions:
                            k = seq[h]
                            sums[s] += (
                                int(h in miss and self.outcomes[k][j] == "1") / len(positions) / 110
                            )
                            expenses[s] += self.costs[k][j] / len(positions) / 110
            for idx, ch in enumerate(replay.CHANNELS):
                self.assertAlmostEqual(sums[idx], r["policies"][ch]["expected"])
                self.assertAlmostEqual(
                    expenses[idx], read("results/economics.json")["timing"][name][ch]
                )
            self.assertAlmostEqual(
                sums[5] - sums[4], r["pairwise"]["cluster_miss minus uniform_miss"]["delta"]
            )

    def test_no_future_snooping(self):
        for tail in product("01", repeat=5):
            picks, forced = replay.indices("0101" + "".join(tail))
            self.assertEqual(picks[1], 4)
            self.assertFalse(forced[0])
        self.assertEqual(replay.indices("1" * 25), ((14, 24, 24), (True, True)))
        self.assertRaises(ValueError, replay.replay, ["a"] * 10, {"a": "10"}, 10)
        self.assertRaises(ValueError, replay.replay, list("abcdef"), {k: "1?" for k in "abcdef"}, 6)

    def test_embedded_data(self):
        doc = (ROOT.parent / "peer_explorer.html").read_text()
        data = json.loads(
            re.search(r'<script id="data" type="application/json">(.*?)</script>', doc).group(1)
        )
        self.assertEqual(data["instances"], self.outcomes)
        self.assertEqual(data["models"], self.published["models"])
        for k, stem in [("economics", "economics"), ("replay", "replay"), ("lesson", "lesson_lab")]:
            self.assertEqual(data[k], read(f"results/{stem}.json"))
        self.assertNotIn("__MEASUREMENTS__", doc)


class Probabilities(unittest.TestCase):
    def test_direct_enumeration_overlapping_windows(self):
        p = 0.14
        for n in (4, 5, 6):
            direct = 0.0
            for x in product((0, 1), repeat=2 * n):
                if any(sum(x[i : i + 8]) >= 2 for i in range(0, 2 * n - 7, 2)):
                    direct += p ** sum(x) * (1 - p) ** (2 * n - sum(x))
            self.assertAlmostEqual(direct, alarms.alarm([p] * n, draft=True), places=11)
        self.assertAlmostEqual(alarms.alarm([0.05] * 4, draft=True, correlation=1), 1 - 0.95**4)
        self.assertEqual(alarms.report(), read("results/alarms.json"))

    def test_disjoint_block_closed_form(self):
        p = 0.05
        survive = sum(math.comb(20, k) * p**k * (1 - p) ** (20 - k) for k in range(5))
        self.assertAlmostEqual(alarms.alarm([p] * 100, draft=False), 1 - survive**10)
        self.assertEqual(alarms.alarm([0] * 100, draft=True), 0.0)
        self.assertEqual(alarms.alarm([1] * 10, draft=False), 1.0)

    def test_exact_power(self):
        # Independent direct trinomial sum for 30 tasks.
        ans = 0.0
        n = 30
        for w in range(n + 1):
            for loss in range(n - w + 1):
                d = w + loss
                tail = sum(math.comb(d, x) for x in range(w, d + 1)) / 2**d
                if tail <= 0.025:
                    ans += (
                        math.comb(n, w)
                        * math.comb(n - w, loss)
                        * (0.1**w)
                        * (0.05**loss)
                        * (0.85 ** (n - d))
                    )
        self.assertAlmostEqual(ans, planning.power(n), places=12)
        self.assertAlmostEqual((1 - planning.upper_zero(n)) ** n, 0.05)
        self.assertAlmostEqual(planning.power(500), 0.80240959949, places=9)


class Checks(unittest.TestCase):
    def test_a0lite_fail_closed(self):
        answer = '{"action":"abstain"}'
        good = [
            {"session": "id"},
            {"code": 0},
            {"delta": answer},
            {"assistant": answer},
            {"done": True},
        ]
        self.assertEqual(a0_probe.parse(good), {"action": "abstain"})
        invalid = [
            [],
            {},
            good[:-1],
            good[1:],
            good[:-1] + [{"done": 1}],
            good + [good[-1]],
            [good[0], {"code": False}] + good[2:],
            good[:2] + [{"delta": "mismatch"}] + good[-2:],
        ]
        for msg in [
            '{"action":"run"}',
            '{"action":"abstain","other":null}',
            '{"action":"abstain","action":"test_preserve_first"}',
            "{bad",
            answer + " " * 540,
        ]:
            invalid.append(good[:2] + [{"assistant": msg}, good[-1]])
        for pair in [
            {"error": "failed"},
            {"tool": "test"},
            {"extra": 1},
            {"code": 0},
            {"done": True},
            {"assistant": answer},
            {"delta": answer, "other": ""},
            None,
        ]:
            invalid.append(good[:2] + [pair] + good[2:])
        for row in invalid:
            with self.assertRaises(ValueError):
                a0_probe.parse(row)
        snapshot = read("results/a0_probe.json")
        self.assertEqual([x["status"] for x in snapshot["cases"]], ["allowed", "denied"])
        self.assertTrue(all(q["process_exit"] == 0 for q in snapshot["cases"]))
        self.assertEqual(snapshot["revision"], a0_probe.REV)

    def test_statement_binding(self):
        data = read("results/antt.json")
        self.assertEqual(data["no_cache"]["oantt"], 0)
        self.assertNotEqual(data["no_cache"]["core"]["exit"], 0)
        self.assertEqual(data["cold"]["target"], data["other_body"]["target"])
        self.assertNotEqual(data["cold"]["target"], data["wrong_goal"]["target"])
        self.assertEqual(data["wrong_goal"]["core"]["exit"], 0)
        self.assertEqual(data["diagnostic"]["verdict"], "accepted:with-holes")
        self.assertEqual(data["diagnostic"]["exit"], 0)
        self.assertEqual(data["holes"]["exit"], 1)
        self.assertEqual(data["toy"]["decls"], 28)

    def test_policies(self):
        for n in range(5):
            policy, steps = lesson_lab.infer(list(enumerate("0110"))[:n])
            self.assertEqual(steps[-1], 2 ** (4 - n))
            self.assertEqual(policy, "0110" if n == 4 else None)
        self.assertEqual(lesson_lab.selected("0110", "unrelated"), "abstain")
        self.assertEqual(lesson_lab.selected(None, lesson_lab.Goal(1, 0, 1)), "abstain")
        self.assertRaises(ValueError, lesson_lab.infer, [(0, "1"), (0, "0")])
        self.assertRaises(ValueError, lesson_lab.Goal, 7, 0, 0)
        self.assertRaises(
            ValueError, lesson_lab.solved, {"verdict": "accepted:with-holes", "reported_exit": 0}
        )
        self.assertRaises(
            ValueError, lesson_lab.solved, {"verdict": "accepted", "reported_exit": 0}
        )

    def test_order_and_rollover(self):
        evidence = read("results/lesson_checks.json")
        result = shadow_trial.run(evidence)
        self.assertEqual(result, read("results/shadow_trial.json"))
        self.assertEqual(
            [result[k]["unique_rule_count"] for k in shadow_trial.SCHEMES], [24, 24, 20, 24, 0]
        )
        for key, record in result.items():
            self.assertEqual(len(record["timelines"]), 6)
            self.assertEqual(record["order_count"], 24)
            self.assertAlmostEqual(
                sum(t["followup"] for t in record["timelines"].values()) / 6,
                record["mean_followup_passes"],
            )
            for seq, timeline in record["timelines"].items():
                self.assertLessEqual(sum(timeline["proposals"]), 2)
                if key in ("immediate", "two_misses", "periodic_banked"):
                    self.assertEqual(timeline["followup"], 12)
                elif key == "periodic_expiring":
                    self.assertEqual(timeline["followup"], 6 if seq == "PPFF" else 12)
                else:
                    self.assertEqual(timeline["compatible"][-1], 4)
        self.assertEqual(result["two_misses"]["timelines"]["FFPP"]["proposals"], [0, 2, 0, 0])
        self.assertEqual(result["immediate"]["timelines"]["FFPP"]["proposals"], [1, 1, 0, 0])

    def test_frozen_and_bounded(self):
        attempts = []

        def only_training(g, a):
            self.assertEqual(g.depth, 0)
            attempts.append(a)
            return (g.source_order == g.target_order) == (a == "preserve")

        p = shadow_trial.train(only_training, shadow_trial.PATTERNS, "two_misses", cap=1)
        self.assertEqual(p["extra_proposals"], 1)
        self.assertIsNone(p["policy"])
        self.assertEqual(attempts.count("preserve"), 4)
        self.assertEqual(attempts.count("invert"), 1)
        p["policy"] = "0110"
        self.assertRaises(ValueError, shadow_trial.score, only_training, p)
        self.assertRaises(ValueError, shadow_trial.train, only_training, [(0, 0)] * 4, "immediate")
        self.assertRaises(
            ValueError,
            shadow_trial.train,
            only_training,
            shadow_trial.PATTERNS,
            "immediate",
            cap=-1,
        )

    def test_learning_ablation(self):
        table = read("results/lesson_checks.json")
        self.assertEqual(len(table["outcomes"]), 48)
        lesson = lesson_lab.experiment(table)
        self.assertEqual(lesson, read("results/lesson_lab.json"))
        self.assertEqual(lesson["peer_policy"], lesson["solo_policy"])
        self.assertEqual(lesson["training_proof_proposals"], {"paired": 8, "solo": 6, "static": 0})
        self.assertEqual(
            lesson["passes"],
            {
                "local": 6,
                "copy": 6,
                "learned": 12,
                "self_retry_then_freeze": 12,
                "static": 12,
                "ablated": 6,
            },
        )
        self.assertEqual(len({(r["depth"], *r["features"]) for r in lesson["followup"]}), 12)
        # A corrupted evaluation changes the score, never the earlier policy.
        key = lesson_lab.digest(lesson_lab.Goal(1, 0, 0).render("preserve"))
        table["outcomes"][key] = {"verdict": "rejected:user", "reported_exit": 1}
        changed = lesson_lab.experiment(table)
        self.assertEqual(changed["frozen_digest"], lesson["frozen_digest"])
        self.assertEqual(changed["passes"]["learned"], 11)


if __name__ == "__main__":
    unittest.main()
