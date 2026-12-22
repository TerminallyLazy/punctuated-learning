"""Budgeted rechecks from the measured Tree Ring history. No live scheduling."""

import argparse
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
MODES = ("immediate", "periodic", "triggered")
SEEDS = range(256)


@dataclass(frozen=True)
class Arrival:
    sequence: int
    eligible: tuple[str, ...]
    alerts: frozenset[str]


@dataclass(frozen=True)
class Reversal:
    stream: str
    start: int
    until: int  # exclusive


def read(filename):
    return json.loads((ROOT / filename).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(doc):
    order = [s["revision"] for s in doc["snapshots"]]
    assert len(order) == len(set(order))
    blocks = [dict() for _ in order]
    for r in doc["checks"]:
        k = r["case"] + ("@" + r["host"] if r.get("host") else "")
        b = blocks[order.index(r["revision"])]
        assert k not in b
        b[k] = r
    return blocks


def signals(blocks, muted=None):
    """Only identities and changed paths. The outcome and the watch list never reach the planner."""
    frames = []
    for i, (old, new) in enumerate(zip(blocks, blocks[1:]), 1):
        assert old.keys() <= new.keys()
        alerts = frozenset(
            k for k in old if (k, i) != muted and old[k]["watch"] != new[k]["watch"]
        )
        frames.append(Arrival(i, tuple(sorted(old)), alerts))
    return frames


def reversals(blocks):
    result = []
    for k in sorted(blocks[-1]):
        starts = [
            i
            for i in range(1, len(blocks))
            if k in blocks[i - 1]
            and blocks[i - 1][k]["observed"] != blocks[i][k]["observed"]
        ]
        for t, end in zip(starts, starts[1:] + [len(blocks)]):
            result.append(Reversal(k, t, end))
    return sorted(result, key=lambda r: (r.start, r.stream))


@lru_cache(maxsize=4096)
def rank(seed, stream):
    return hashlib.sha256(f"{seed}/{stream}".encode()).digest()


class Planner:
    """One state object per run. Its only recommendation is which check to repeat next."""

    def __init__(self, mode, seed=0, rate=1, priority=True, phase=0, threshold=2):
        if mode not in MODES or type(rate) is not int or rate < 0:
            raise ValueError("unexpected policy or rate")
        if not 0 <= phase < 4 or threshold < 1:
            raise ValueError("invalid phase or threshold")
        self.mode, self.seed, self.rate = mode, seed, rate
        self.priority, self.phase, self.threshold = priority, phase, threshold
        self.bank = self.batch = self.now = 0
        self.last = {}
        self.pending = set()

    def step(self, arrival, *, settle=False):
        i = arrival.sequence
        if i != self.now + 1:
            raise ValueError("arrivals must be consecutive")
        self.now = i
        self.bank += self.rate
        for k in arrival.eligible:
            self.last.setdefault(k, i - 1)
        self.pending.update(arrival.alerts)
        due = (
            self.mode == "immediate"
            or (self.mode == "periodic" and i % 4 == self.phase)
            or (
                self.mode == "triggered"
                and (len(arrival.alerts) >= self.threshold or i - self.batch >= 4)
            )
        )
        if not (due or settle) or not self.bank:
            return ()

        def key(k):
            return (
                self.priority and k not in self.pending,
                self.last[k],
                rank(self.seed, k),
            )

        picked = tuple(sorted(arrival.eligible, key=key)[: self.bank])
        self.bank -= len(picked)
        if picked:
            self.batch = i
        for k in picked:
            self.last[k] = i
        self.pending.difference_update(picked)
        return picked


def schedule(frames, mode, **config):
    plan = Planner(mode, **config)
    rows = []
    for i, f in enumerate(frames, 1):
        batch = plan.step(f, settle=i == len(frames))
        assert set(batch) <= set(f.eligible) and len(set(batch)) == len(batch)
        rows.append(batch)
    used = sum(map(len, rows))
    assert used + plan.bank == len(rows) * plan.rate
    return rows, plan.bank


def measure(rows, unspent, changes):
    detail = []
    group = defaultdict(list)
    for c in changes:
        first = next(
            (t for t in range(c.start, c.until) if c.stream in rows[t - 1]), None
        )
        cost = (first if first is not None else c.until) - c.start
        detail.append((first, cost))
        group[(c.stream.split("@")[0], c.start)].append(first == c.start)
    return dict(
        used=sum(map(len, rows)),
        unused=unspent,
        batches=sum(bool(x) for x in rows),
        same_revision=sum(d == 0 for _, d in detail),
        groups_on_time=sum(all(values) for values in group.values()),
        eventually=sum(t is not None for t, _ in detail),
        waiting=sum(d for _, d in detail),
    ), [t for t, _ in detail]


def summary(rows):
    def describe(nums):
        return dict(mean=round(mean(nums), 4), low=min(nums), high=max(nums))

    return {k: describe([r[k] for r in rows]) for k in rows[0]}


def paired(a, b):
    # A positive difference in same_revision is better. In waiting a negative difference is better.
    out = {}
    for k in ("same_revision", "waiting"):
        diffs = [x[k] - y[k] for x, y in zip(a, b, strict=True)]
        out[k] = dict(
            less=sum(d < 0 for d in diffs),
            equal=diffs.count(0),
            more=sum(d > 0 for d in diffs),
        )
    return out


def simulate(frames, changes, mode, **config):
    return [
        measure(*schedule(frames, mode, seed=n, **config), changes)[0] for n in SEEDS
    ]


def oracle_checks(blocks, frames, changes):
    scrubbed = [
        {k: dict(watch=row["watch"], observed=None) for k, row in b.items()}
        for b in blocks
    ]
    assert signals(scrubbed) == frames and not reversals(scrubbed)
    assert all(len(frame.eligible) <= 9 for frame in frames)
    for mode in MODES:
        no_budget, _ = measure(*schedule(frames, mode, rate=0), changes)
        assert (
            no_budget["eventually"]
            == no_budget["same_revision"]
            == no_budget["used"]
            == 0
        )
        assert no_budget["waiting"] == sum(c.until - c.start for c in changes)
    full, _ = measure(*schedule(frames, "immediate", rate=9), changes)
    assert (
        full["used"] == 112
        and full["same_revision"] == full["eventually"] == 8
        and full["waiting"] == 0
    )
    # A rapid return to the initial state must not count as discovering the intermediate change.
    toy = [Reversal("A", 1, 2), Reversal("A", 2, 4)]
    score, _ = measure([(), ("A",), ("A",)], 0, toy)
    assert score["eventually"] == score["waiting"] == score["same_revision"] == 1
    return dict(no_budget=no_budget, full=full)


def analyze():
    doc = read("results/replay.json")
    repeat = read("results/repeat.json")
    assert (
        hashlib.sha256(json.dumps(doc["checks"], sort_keys=True).encode()).hexdigest()
        == repeat["checks_sha256"]
    )
    blocks = inputs(doc)
    frames = signals(blocks)
    changes = reversals(blocks)
    assert len(blocks) == 21 and sum(len(f.eligible) for f in frames) == 112
    assert sum(len(f.alerts) for f in frames) == 45 and len(changes) == 8
    references = oracle_checks(blocks, frames, changes)
    raw = {k: simulate(frames, changes, k) for k in MODES}
    assert all(
        r["used"] == 20 and r["unused"] == 0 for rows in raw.values() for r in rows
    )
    seeds = {}
    for mode in MODES:
        rows, bank = schedule(frames, mode)
        metrics, detected = measure(rows, bank, changes)
        seeds[mode] = dict(steps=rows, detected=detected, score=metrics)
    v = {}
    for mode in MODES:
        v[mode + "_age"] = summary(simulate(frames, changes, mode, priority=False))
        v[mode + "_double"] = summary(simulate(frames, changes, mode, rate=2))
    for i in (1, 2, 3):
        v[f"periodic_phase{i}"] = summary(
            simulate(frames, changes, "periodic", phase=i)
        )
    for i in (1, 3):
        v[f"triggered_threshold{i}"] = summary(
            simulate(frames, changes, "triggered", threshold=i)
        )
    failures = []
    for c in changes:
        assert c.stream in frames[c.start - 1].alerts
        less = signals(blocks, (c.stream, c.start))
        assert sum(len(f.alerts) for f in less) == 44
        failures.append(
            dict(
                stream=c.stream,
                sequence=c.start,
                policies={k: summary(simulate(less, changes, k)) for k in MODES},
            )
        )
    return dict(
        scope="112 within-stream revision comparisons, nine calibration results outside the common budget",
        hashes={
            p: sha(ROOT / p)
            for p in (
                "data/cadence_plan.md",
                "experiments/cadence.py",
                "results/replay.json",
                "results/repeat.json",
            )
        },
        orders=len(SEEDS),
        horizon=len(frames),
        references=references,
        arrival_ids=[s["revision"] for s in doc["snapshots"]][1:],
        signals=[sorted(f.alerts) for f in frames],
        changes=[vars(c) for c in changes],
        primary={k: summary(r) for k, r in raw.items()},
        paired={
            "triggered_minus_" + k: paired(raw["triggered"], raw[k]) for k in MODES[:2]
        },
        seed_zero=seeds,
        sensitivity=v,
        suppressed_alerts=failures,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    data = analyze()
    for key, values in data["primary"].items():
        print(key, {k: x["mean"] for k, x in values.items()})
    if args.out:
        with args.out.open("x") as out:
            json.dump(data, out, indent=2, sort_keys=True)
            out.write("\n")
