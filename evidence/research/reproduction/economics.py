"""Counterfactual bookkeeping using archived case costs, never rerunning a model.
The gate assumes a selector can only return one of two existing attempts. A verifier
used as a gate may be unavailable at run time. None of the prices are forecasts.
"""

import hashlib
import json
import math
import statistics
import subprocess
import sys
from urllib.request import urlopen

from peer_overlap import BASE, DATA, OUT, REV
from replay import CHANNELS, indices


def extract(repo, sources):
    costs = {}
    for i, meta in enumerate(sources):
        path = meta["path"] + "per_instance_details.json"
        if repo == "download":
            with urlopen(
                f"https://raw.githubusercontent.com/SWE-bench/experiments/{REV}/{path}", timeout=60
            ) as f:
                raw = f.read()
        else:
            raw = subprocess.check_output(["git", "-C", repo, "show", REV + ":" + path])
        if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
            raise ValueError("source mismatch")
        for key, row in sorted(json.loads(raw).items()):
            seq = costs.setdefault(key, [])
            if len(seq) != i or not math.isfinite(row["cost"]) or row["cost"] < 0:
                raise ValueError(key)
            seq.append(row["cost"])
    return costs


def measure(top, labels, costs, dates):
    if set(labels) != set(costs) or set(dates) != set(costs):
        raise ValueError("data mismatch")
    m = len(top["models"])
    for j, meta in enumerate(top["models"]):
        if abs(sum(c[j] for c in costs.values()) - meta["cost"]) > 1e-7:
            raise ValueError("total differs")
    data = {}
    for row in top["matrix"]:
        i, j = row["i"], row["j"]
        misses = [k for k, v in labels.items() if v[i] == "0"]
        conditional = math.fsum(costs[k][j] for k in misses)
        disagree = row["only_peer"] + row["only_primary"]
        data[f"{i}-{j}"] = {
            "misses": len(misses),
            "peer_cost_on_misses": conditional,
            "conditional_cost_inflation": (conditional / len(misses))
            / (top["models"][j]["cost"] / len(labels)),
            "break_even_selection_accuracy": row["only_primary"] / disagree if disagree else None,
            "teacher_only": row["only_peer"],
            "protected": row["only_primary"],
            "incremental_model_spend_per_rescue": conditional / row["only_peer"]
            if row["only_peer"]
            else None,
        }
    # Price each scheduled peer inspection in the main replay. The primary is already run.
    # Each primary and peer pair is equally likely. Uniform choices are evaluated in expectation.
    order = sorted(dates, key=lambda k: (dates[k], k))
    timing = {}
    for length in (25, 10, 50):
        expenses = [0.0] * len(CHANNELS)
        for pos in range(0, len(order), length):
            ids = order[pos : pos + length]
            for i in range(m):
                local = "".join(labels[k][i] for k in ids)
                prices = [(sum(costs[k]) - costs[k][i]) / (m - 1) for k in ids]
                fixed, after, first = indices(local)[0]
                misses = [q for q in range(4, length) if local[q] == "0"]
                clustered = next((q for q in misses if local[q - 4 : q].count("0") >= 2), first)
                bill = (
                    statistics.mean(prices[4:]),
                    prices[fixed],
                    prices[after],
                    prices[first],
                    statistics.mean([prices[q] for q in misses] or [prices[-1]]),
                    prices[clustered],
                )
                expenses = [x + y / m for x, y in zip(expenses, bill, strict=True)]
        timing[str(length)] = dict(zip(CHANNELS, expenses, strict=True))
    return {"pairs": data, "timing": timing}


if __name__ == "__main__":
    f = BASE / "instance_costs.json"
    if len(sys.argv) > 1:
        prices = extract(sys.argv[1], json.loads(DATA.read_text())["models"])
        if f.exists() and prices != json.loads(f.read_text()):
            raise ValueError("costs differ")
        f.write_text(json.dumps(prices, separators=(",", ":")) + "\n")
    top = json.loads((OUT / "peers.json").read_text())
    summary = measure(
        top,
        json.loads((BASE / "instance_outcomes.json").read_text()),
        json.loads(f.read_text()),
        json.loads((BASE / "dates.json").read_text())["dates"],
    )
    (OUT / "economics.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary["pairs"]["1-8"])
    print(summary["timing"]["25"])
