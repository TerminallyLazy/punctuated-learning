"""Conditional stress test of the schedule's treatment of recently enrolled checks."""

import argparse
import json
from collections import Counter
from pathlib import Path

from cadence import (
    MODES,
    ROOT,
    SEEDS,
    inputs,
    measure,
    paired,
    rank,
    read,
    reversals,
    schedule,
    sha,
    signals,
    summary,
)


def prioritize(frames, rows, seed, admit):
    """Reproduce the original counts per batch. Change only the rank of a first check."""
    done = set()
    pending = set()
    last = {}
    result = []
    for f, old in zip(frames, rows, strict=True):
        available = set(f.eligible)
        for k in available:
            last.setdefault(k, f.sequence - 1)
        pending.update(f.alerts)

        def key(k):
            return (
                k not in pending,
                admit and k in pending and k in done,
                last[k],
                rank(seed, k),
            )

        checked = tuple(sorted(available, key=key)[: len(old)])
        result.append(checked)
        for k in checked:
            last[k] = f.sequence
        pending.difference_update(checked)
        done.update(checked)
    if not admit:
        assert rows == result
    return result


def potential(plan, frames, original):
    """For each possible single persistent change, would any later check have seen it?"""
    later = set()
    covered = set()
    for f, batch in reversed(list(zip(frames, plan, strict=True))):
        later.update(batch)
        covered.update((k, f.sequence) for k in f.eligible if k in later)
    initial = {(k, i) for k, i in covered if k in original}
    return initial, covered - initial


def one(frames, mode, seed, events):
    base, left = schedule(frames, mode, seed=seed)
    assert not left and sum(map(len, base)) == len(frames)
    data = {}
    for name, admit in (("age", False), ("first", True)):
        rows = prioritize(frames, base, seed, admit)
        score, found = measure(rows, 0, events)
        data[name] = {"steps": rows, "score": score, "detected": found}
    return data


def analyze():
    source = read("results/cadence.json")
    blocks = inputs(read("results/replay.json"))
    frames = signals(blocks)
    changes = reversals(blocks)
    start = set(frames[0].eligible)
    assert len(start) == 5 and len(changes) == 8
    extended = blocks + [blocks[-1]] * 4
    extra = signals(extended)
    assert all(not f.alerts for f in extra[-4:])
    out = {}
    for mode in MODES:
        paired_runs = [one(frames, mode, n, changes) for n in SEEDS]
        original = [r["age"]["score"] for r in paired_runs]
        alt = [r["first"]["score"] for r in paired_runs]
        assert summary(original) == source["primary"][mode]
        undetected = {}
        tail = {}
        for arm in ("age", "first"):
            undetected[arm] = dict(
                Counter(
                    c.stream
                    for r in paired_runs
                    for c, t in zip(changes, r[arm]["detected"], strict=True)
                    if t is None
                )
            )
        assert undetected["age"] == {
            k: 256 for k in ["host@0.11.3", "host@0.19.0", "finder"]
        }
        exposure = []
        for pair in paired_runs:
            a, b = pair["age"]["steps"], pair["first"]["steps"]
            old1, late1 = potential(a, frames, start)
            old2, late2 = potential(b, frames, start)
            displaced = sum(
                len((set(u) & start) - set(v))
                for u, v in zip(a[-3:], b[-3:], strict=True)
            )
            exposure.append(
                dict(
                    checked_old=len(old1),
                    checked_new=len(late1),
                    revised_old=len(old2),
                    revised_new=len(late2),
                    lost_old=len(old1 - old2),
                    gained_old=len(old2 - old1),
                    lost_new=len(late1 - late2),
                    gained_new=len(late2 - late1),
                    displaced_tail=displaced,
                )
            )
        assert sum(len(f.eligible) for f in frames) == 112
        ext = [one(extra, mode, n, reversals(extended)) for n in SEEDS]
        tail = {
            arm: summary([r[arm]["score"] for r in ext]) for arm in ("age", "first")
        }
        ablate = []
        for i, c in enumerate(changes):
            muted = signals(blocks, (c.stream, c.start))
            repeats = [one(muted, mode, n, changes) for n in SEEDS]
            old = summary([r["age"]["score"] for r in repeats])
            assert old == source["suppressed_alerts"][i]["policies"][mode]
            ablate.append(
                dict(
                    stream=c.stream,
                    revised=summary([r["first"]["score"] for r in repeats]),
                )
            )
        out[mode] = dict(
            first=summary(alt),
            scaled_pair=paired(alt, original),
            missed=undetected,
            extended=tail,
            exposure=summary(exposure),
            displaced_seeds=sum(bool(r["displaced_tail"]) for r in exposure),
            revised_without_alert=ablate,
            first_example=paired_runs[0]["first"],
        )
    values = {k: out[k] for k in MODES}
    return dict(
        purpose="Exploratory first-recheck priority after examining primary schedule outcomes",
        orders=len(SEEDS),
        policies=values,
        established_positions=100,
        late_positions=12,
        inputs={
            p: sha(ROOT / p)
            for p in (
                "experiments/cadence_focus.py",
                "data/cadence_followup.md",
                "results/cadence.json",
            )
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    report = analyze()
    for mode, result in report["policies"].items():
        print(mode, {k: v["mean"] for k, v in result["first"].items()})
        print(
            "Effect on control coverage",
            {k: v["mean"] for k, v in result["exposure"].items()},
        )
        print(
            "Effect of a hypothetical extension",
            {k: v["eventually"]["mean"] for k, v in result["extended"].items()},
        )
    if args.out:
        with args.out.open("x") as out:
            json.dump(report, out, indent=2, sort_keys=True)
            out.write("\n")
