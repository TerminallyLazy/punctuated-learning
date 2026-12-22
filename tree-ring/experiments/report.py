"""Aggregate published, numeric per-case results. No corpus or model needed."""

import csv
import json
import sys
from pathlib import Path
from statistics import mean, median

import numpy as np

BUDGETS = (512, 2048, 8192)
ARMS = ("recent", "bm25", "dense", "hybrid", "short", "short_hybrid", "diverse")
PAIRS = (("hybrid", "bm25"), ("short_hybrid", "hybrid"), ("diverse", "hybrid"))


def compare(x, y):
    assert len(x) == len(y)
    z = np.array(x, dtype=np.int8) - np.array(y, dtype=np.int8)
    generator = np.random.default_rng(20261221)
    boot = np.concatenate(
        [generator.choice(z, (500, len(z)), replace=True).mean(axis=1) for _ in range(20)]
    )
    ci = np.quantile(boot, [0.025, 0.975])
    return dict(
        gains=int((z > 0).sum()),
        losses=int((z < 0).sum()),
        ties=int((z == 0).sum()),
        difference_pp=round(float(z.mean() * 100), 3),
        interval_pp=[round(float(v * 100), 3) for v in ci],
    )


def summary(group):
    assert group
    return dict(
        n=len(group),
        all_turns=sum(x["turns_hit"] == x["turns"] for x in group),
        all_sessions=sum(x["sessions_hit"] == x["sessions"] for x in group),
        mean_turn_recall=round(mean(x["turns_hit"] / x["turns"] for x in group), 6),
        one_or_more=sum(x["turns_hit"] > 0 for x in group),
        mean_used=round(mean(x["used"] for x in group), 2),
        median_turns=median(x["picked"] for x in group),
        fit_ceiling=sum(x["marked_cost"] <= x["budget"] for x in group),
    )


def retrieval(root):
    with (root / "retrieval.csv").open(newline="") as f:
        data = [
            {k: (int(v) if v.isdigit() else v) for k, v in r.items()} for r in csv.DictReader(f)
        ]
    assert len(data) == len(ARMS) * len(BUDGETS) * 500
    for r in data:
        assert 0 <= r["used"] <= r["budget"] and r["budget"] in BUDGETS and r["arm"] in ARMS
        if not r["unanswerable"]:
            assert 0 <= r["turns_hit"] <= r["turns"] and r["turns"] > 0
            assert 0 <= r["sessions_hit"] <= r["sessions"] and r["sessions"] > 0
            if r["turns"] == r["turns_hit"]:
                assert r["used"] >= r["marked_cost"]
        else:
            assert r["turns_hit"] == r["turns"] == ""
    groups = {}
    for b in BUDGETS:
        views = {}
        for arm in ARMS:
            s = sorted(
                [r for r in data if r["budget"] == b and r["arm"] == arm], key=lambda q: q["row"]
            )
            assert [q["row"] for q in s] == list(range(500))
            ans = [r for r in s if not r["unanswerable"]]
            assert len(ans) == 470 and sum(r["aligned"] for r in ans) == 438
            views[arm] = ans
            groups.setdefault(str(b), {})[arm] = dict(
                **summary(ans),
                unanswerable_with_text=sum(q["unanswerable"] and q["picked"] > 0 for q in s),
                aligned=summary([r for r in ans if r["aligned"]]),
                by_type={
                    k: summary([r for r in ans if r["kind"] == k])
                    for k in sorted({r["kind"] for r in ans})
                },
            )
        if b == 2048:
            paired = {}
            for a, c in PAIRS:
                assert [t["row"] for t in views[a]] == [t["row"] for t in views[c]]

                def hits(v):
                    return [x["turns"] == x["turns_hit"] for x in v]

                paired[a + " minus " + c] = compare(hits(views[a]), hits(views[c]))
    return dict(budgets=groups, primary_paired=paired)


def reader(root, warm=False):
    with (root / ("reader_warm.jsonl" if warm else "reader.jsonl")).open() as f:
        r = [json.loads(line) for line in f]
    n = 180 if warm else 240
    assert len(r) == n
    assert len({(e["case"], e["arm"]) for e in r}) == n
    assert len({e["model"] for e in r}) == len({e["host"] for e in r}) == 1
    arms = {}
    same = {}
    if not warm:
        for row in r:
            same.setdefault(row["prompt_sha256"], set()).add(row["response"])
    kinds = ["history", "latest", "resolved", "enforced"]
    if not warm:
        kinds.append("compact")
    for arm in kinds:
        source = arm if arm != "enforced" else "resolved"
        rows = sorted((dict(e) for e in r if e["arm"] == source), key=lambda x: x["case"])
        assert len(rows) == 60
        if arm == "enforced":
            for e in rows:
                if e["status"] != "ready":
                    e.update(
                        response="UNKNOWN",
                        prompt=0,
                        generated=0,
                        correct=e["expected"] == "UNKNOWN",
                    )
        for e in rows:
            assert e["correct"] == (
                e["response"].strip().removesuffix(".").casefold() == e["expected"].casefold()
            )
        arms[arm] = rows

    def totals(group):
        good = [x for x in group if x["expected"] != "UNKNOWN"]
        refuse = [x for x in group if x["expected"] == "UNKNOWN"]
        return dict(
            n=len(group),
            correct=sum(x["correct"] for x in group),
            answered_correct=sum(x["correct"] for x in good),
            positive=len(good),
            abstained_correct=sum(x["correct"] for x in refuse),
            negative=len(refuse),
            calls=sum(x["prompt"] > 0 for x in group),
            input=sum(x["prompt"] for x in group),
            output=sum(x["generated"] for x in group),
        )

    trial = {
        k: {
            **totals(v),
            "by_case": {
                kind: totals([x for x in v if x["kind"] == kind])
                for kind in sorted(set(x["kind"] for x in v))
            },
        }
        for k, v in arms.items()
    }
    changes = {}
    pairs = [("resolved", "history"), ("resolved", "latest"), ("enforced", "resolved")]
    if not warm:
        pairs.append(("compact", "resolved"))
    for a, c in pairs:
        assert [(x["case"], x["expected"]) for x in arms[a]] == [
            (x["case"], x["expected"]) for x in arms[c]
        ]
        d = [int(t["correct"]) - int(u["correct"]) for t, u in zip(arms[a], arms[c])]
        changes[a + " minus " + c] = dict(gains=d.count(1), losses=d.count(-1), ties=d.count(0))
    report = dict(arms=trial, paired=changes)
    report["matched_current_disagreements"] = sum(
        t["response"] != u["response"] and t["kind"] == "current"
        for t, u in zip(arms["latest"], arms["resolved"])
    )
    if not warm:
        report["identical_prompt_conflicts"] = sum(len(v) > 1 for v in same.values())
        report["unique_prompts"] = len(same)
    return report


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    for key, fn in [
        ("reader", reader),
        ("reader_warm", lambda root: reader(root, True)),
        ("retrieval", retrieval),
    ]:
        if key not in sys.argv[2:] and len(sys.argv) > 2:
            continue
        result = fn(folder)
        (folder / (key + ".json")).write_text(json.dumps(result, indent=2) + "\n")
        print(key, result.get("paired", result.get("primary_paired")))
