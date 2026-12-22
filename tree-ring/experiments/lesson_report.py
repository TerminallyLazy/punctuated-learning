"""Check both source logs and compute the paired demonstration comparison."""

import json
import sys
from collections import defaultdict
from pathlib import Path

from exceptions import MODELS, REV, correct, fingerprint
from lessons import ARMS, COLORS, cards, prepare


def verify_log(root, size, binary=None):
    records = [json.loads(row) for row in (root / f"lesson_{size}.jsonl").read_text().splitlines()]
    arms = ARMS if size == "0.5B" else ("bare",)
    assert len(records) == len({(r["case"], r["arm"]) for r in records}) == 40 * len(arms)
    assert len({r["prompt_sha256"] for r in records}) == len(records)
    for r in records:
        assert r["arm"] in arms and r["model"] == MODELS[size] and r["host"] == REV
        assert r["correct"] == correct(r["response"], r["expected"])
        assert r.get("pipe_response", r["response"]).strip() == r["response"].strip()
        assert r["prompt"] > 0 and 0 <= r["generated"] <= 8
    if binary is not None:
        trials = prepare(root, binary, size)
        for r, (t, k) in zip(records, trials, strict=True):
            assert r["arm"] == k and r["prompt_sha256"] == fingerprint(t["prompts"][k])
            assert all(r[attr] == val for attr, val in t.items() if attr != "prompts")
    return records


def summarize(root, binary=None):
    prefixes, costs = cards(root)
    groups = {}
    successes = {}
    correct_items = {}
    answers = {}
    metrics = {}
    for size in MODELS:
        records = verify_log(root, size, binary)
        for k in ARMS if size == "0.5B" else ("bare",):
            name = k if size == "0.5B" else "larger"
            group = sorted((r for r in records if r["arm"] == k), key=lambda r: r["case"])
            assert len(group) == len({r["case"] for r in group}) == 40
            groups[name] = group
            paired = defaultdict(dict)
            for r in group:
                if r["kind"] != "gap":
                    paired[r["pair"]][r["kind"]] = r
            assert len(paired) == 16 and sum(r["kind"] == "gap" for r in group) == 8
            assert all(set(pair) == {"default", "exception"} for pair in paired.values())
            assert all(
                p["default"]["expected"] != p["exception"]["expected"] for p in paired.values()
            )
            successes[name] = {
                n for n, p in paired.items() if all(r["correct"] for r in p.values())
            }
            correct_items[name] = {r["case"] for r in group if r["correct"]}
            answers[name] = [r["response"] for r in group]
            stats = dict(
                model=size,
                trimmed=sum("pipe_response" in r for r in group),
                pairs=len(successes[name]),
                correct=len(correct_items[name]),
                default=sum(p["default"]["correct"] for p in paired.values()),
                exception=sum(p["exception"]["correct"] for p in paired.values()),
                same_value=sum(
                    p["default"]["response"].strip().casefold()
                    == p["exception"]["response"].strip().casefold()
                    for p in paired.values()
                ),
                gap=sum(r["correct"] for r in group if r["kind"] == "gap"),
                color_intrusions=sum(bool(COLORS.search(r["response"])) for r in group),
                input=sum(r["prompt"] for r in group),
                output=sum(r["generated"] for r in group),
                correct_pairs=sorted(successes[name]),
            )
            assert stats["correct"] == stats["default"] + stats["exception"] + stats["gap"]
            for attr in ("domain", "order"):
                sub = sorted({r[attr] for r in group})
                stats["by_" + attr] = {
                    v: sum(
                        n in successes[name] and p["default"][attr] == v for n, p in paired.items()
                    )
                    for v in sub
                }
                assert sum(stats["by_" + attr].values()) == len(successes[name])
            metrics[name] = stats
    for name, group in groups.items():
        for r, b in zip(group, groups["bare"], strict=True):
            assert all(
                r[k] == b[k] for k in ("case", "expected", "kind", "order", "domain", "pair")
            )
            if name == "larger":
                assert r["prompt_sha256"] == b["prompt_sha256"]

    def diff(a, b):
        x, y = successes[a], successes[b]
        u, v = correct_items[a], correct_items[b]
        return dict(
            gains=len(x - y),
            losses=len(y - x),
            ties=16 - len(x ^ y),
            question_gains=len(u - v),
            question_losses=len(v - u),
            different_outputs=sum(
                x.strip() != y.strip() for x, y in zip(answers[a], answers[b], strict=True)
            ),
        )

    pairs = [("peer", "own"), ("diagnosis", "peer")] + [(k, "bare") for k in groups if k != "bare"]
    report = {f"{a} minus {b}": diff(a, b) for a, b in pairs}
    decisions = {
        k: all(metrics[k]["pairs"] > metrics[t]["pairs"] for t in ("bare", "own", "rule"))
        and diff(k, "bare")["losses"] == 0
        and diff(k, "bare")["question_losses"] == 0
        and metrics[k]["gap"] == 8
        for k in ("peer", "diagnosis")
    }
    return dict(
        prefixes=prefixes,
        historical_costs=costs,
        arms=metrics,
        paired=report,
        eligible_for_independent_retest=decisions,
        token_matched=all(
            x["prompt"] == y["prompt"] for x, y in zip(groups["own"], groups["peer"], strict=True)
        ),
    )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    result = summarize(path, Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None)
    (path / "lessons.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
