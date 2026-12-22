"""Look for teachable disagreements in archived attempts. No solver is run or updated.

Within each window, sample a primary and a distinct peer uniformly in expectation by
averaging all directed pairs. One inspection per window. Compare BEFORE vs AFTER feedback.
"""

import json
import random
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
CHANNELS = (
    "uniform",
    "middle",
    "after_two_misses",
    "review_a_miss",
    "uniform_miss",
    "cluster_miss",
)


def indices(outcomes):
    """Return index and whether the rule actually fired (last is the forced fallback).
    First four cases form a history. Between windows, the history resets.
    """
    eligible = range(4, len(outcomes))
    after = next((i for i in eligible if outcomes[i - 4 : i].count("0") >= 2), None)
    review = next((i for i in eligible if outcomes[i] == "0"), None)
    return (
        eligible[len(eligible) // 2],
        after if after is not None else eligible[-1],
        review if review is not None else eligible[-1],
    ), (after is None, review is None)


def replay(ids, labels, length, draws=10000):
    if not ids or length < 6 or len(ids) % length:
        raise ValueError("blocks must have at least 6 items and be complete")
    m = len(labels[ids[0]])
    if (
        m < 2
        or len(set(ids)) != len(ids)
        or any(len(labels[id_]) != m or set(labels[id_]) - set("01") for id_ in ids)
    ):
        raise ValueError("Labels have to be complete, unique, and binary")
    by_block = []
    forced = [0, 0]
    for start in range(0, len(ids), length):
        rows = [labels[k] for k in ids[start : start + length]]
        points = []
        for i in range(m):
            local = "".join(row[i] for row in rows)
            picks, dead = indices(local)
            forced = [a + b for a, b in zip(forced, dead)]
            # Given this primary and task, average over the m-1 OTHER peers.
            # Only the primary's own labels were available when choosing a task.
            contrast = [(row[i] == "0") * row.count("1") / (m - 1) for row in rows]
            misses = [j for j in range(4, length) if local[j] == "0"]
            clustered = next((j for j in misses if local[j - 4 : j].count("0") >= 2), picks[-1])
            # Same-information controls at block close. If there is no miss, use the last case.
            random_miss = mean([contrast[j] for j in misses] or [contrast[-1]])
            points.append(
                [mean(contrast[4:])]
                + [contrast[j] for j in picks]
                + [random_miss, contrast[clustered]]
            )
        by_block.append([mean(col) for col in zip(*points)])
    b = len(by_block)
    rng = random.Random(1234567)
    columns = list(zip(*by_block))
    stats = {}
    for k, name in enumerate(CHANNELS):
        effects = [x - baseline for x, baseline in zip(columns[k], columns[0])]
        boot = sorted(sum(rng.choices(effects, k=b)) for _ in range(draws))
        stats[name] = {
            "expected": sum(columns[k]),
            "delta": sum(effects),
            "block_interval": [boot[int(0.025 * draws)], boot[int(0.975 * draws) - 1]],
        }
    pairwise = {}
    for first, second in [(5, 4), (3, 4), (3, 2), (2, 1)]:
        effects = [x - y for x, y in zip(columns[first], columns[second])]
        boot = sorted(sum(rng.choices(effects, k=b)) for _ in range(draws))
        pairwise[CHANNELS[first] + " minus " + CHANNELS[second]] = {
            "delta": sum(effects),
            "block_interval": [boot[int(0.025 * draws)], boot[int(0.975 * draws) - 1]],
        }
    return {
        "block_size": length,
        "blocks": b,
        "models": m,
        "pairwise": pairwise,
        "forced_last_share": [x / (b * m) for x in forced],
        "policies": stats,
        "by_block": by_block,
    }


if __name__ == "__main__":
    outcomes = json.loads((HERE / "instance_outcomes.json").read_text())
    dates = json.loads((HERE / "dates.json").read_text())["dates"]
    assert dates.keys() == outcomes.keys()
    order = sorted(dates, key=lambda i: (dates[i], i))
    data = {length: replay(order, outcomes, length) for length in (25, 10, 50)}
    for length, exp in data.items():
        print(length, exp["policies"], exp["forced_last_share"])
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/replay.json").write_text(json.dumps(data, indent=2) + "\n")
