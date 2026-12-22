"""Measure opportunities for peer learning in published runs, without running an agent.
To refresh: python peer_overlap.py /path/to/SWE-bench/experiments
To recompute from published aggregates: python peer_overlap.py
"""

import argparse
import csv
import hashlib
import json
import math
import random
import re
import subprocess
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from statistics import median
from urllib.request import urlopen

REV = "40f164d5b8f1d249bf95a6df8b74b577fd8e519d"
PREFIX = "20260217_mini-v2.0.0_"
IDS = [
    "claude-4-5-haiku-high",
    "claude-4-5-opus-high",
    "claude-4-5-sonnet-high",
    "claude-4-6-opus",
    "deepseek-3-2-high",
    "gemini-3-flash-high",
    "glm-5-high",
    "gpt-5-2-high",
    "gpt-5-mini",
    "kimi-k2-5-high",
    "minimax-2-5-high",
]
BASE = Path(__file__).resolve().parent
OUT = BASE / "results"
OUT.mkdir(exist_ok=True)
DATA = BASE / "overlap_counts.json"


def extract(repo):
    """Read only metadata and outcomes, never model messages or patches."""
    if repo != "download":

        def contents(path):
            return subprocess.check_output(["git", "-C", repo, "show", f"{REV}:{path}"])
    else:

        def contents(path):
            with urlopen(
                f"https://raw.githubusercontent.com/SWE-bench/experiments/{REV}/{path}", timeout=45
            ) as f:
                return f.read()

    sources = []
    outcomes = []
    for i in IDS:
        stem = f"evaluation/verified/{PREFIX}{i}/"
        blob = contents(stem + "per_instance_details.json")
        meta = contents(stem + "metadata.yaml").decode()
        name = re.search(r"^  name: (.*)$", meta, re.MULTILINE).group(1)
        score = float(re.search(r"^  resolved: (.*)$", meta, re.MULTILINE).group(1))
        rows = json.loads(blob)
        if len(rows) != 500 or (outcomes and rows.keys() != outcomes[0].keys()):
            raise ValueError(f"instance set mismatch for {i}")
        for k, v in rows.items():
            if (
                type(v["resolved"]) is not bool
                or v["api_calls"] < 0
                or not (0 <= v["cost"] < math.inf)
            ):
                raise ValueError(f"missing or invalid data {i} {k}")
        if abs(100 * sum(v["resolved"] for v in rows.values()) / len(rows) - score) > 0.01:
            raise ValueError(f"score mismatch {i}")
        sources.append(
            {
                "name": name,
                "path": stem,
                "sha256": hashlib.sha256(blob).hexdigest(),
                "cost": round(sum(v["cost"] for v in rows.values()), 9),
                "zero_cost": sum(v["cost"] == 0 for v in rows.values()),
            }
        )
        outcomes.append(rows)
    counts = defaultdict(Counter)
    task_bits = {}
    for k in sorted(outcomes[0]):
        # One bit per outcome in IDS order. No test inputs or patches included.
        bits = "".join("1" if d[k]["resolved"] else "0" for d in outcomes)
        task_bits[k] = bits
        counts[k.rsplit("-", 1)[0]][bits] += 1
    f = BASE / "instance_outcomes.json"
    if f.exists() and json.loads(f.read_text()) != task_bits:
        raise ValueError("Published instance outcomes differ")
    f.write_text(json.dumps(task_bits, indent=1) + "\n")
    return {"commit": REV, "models": sources, "counts": counts}


def summarize(raw):
    nmodel = len(raw["models"])
    hist = Counter()
    for rows in raw["counts"].values():
        hist.update(rows)
    n = sum(hist.values())
    marginal = [sum(v for bits, v in hist.items() if bits[i] == "1") for i in range(nmodel)]
    primary = max(range(nmodel), key=marginal.__getitem__)
    cheap = min(range(nmodel), key=lambda i: raw["models"][i]["cost"])
    byrepo = []
    for repo, rows in raw["counts"].items():
        local = Counter()
        for bits, v in rows.items():
            local["n"] += v
            local["miss"] += v * (bits[primary] == "0")
            local["help"] += v * (bits[primary] == "0" and bits[cheap] == "1")
            local["loss"] += v * (bits[primary] == "1" and bits[cheap] == "0")
            local["unsolved"] += v * ("1" not in bits)
        byrepo.append(dict(repo=repo, **local))
    matrix = []
    for i, j in permutations(range(nmodel), 2):
        cells = Counter()
        for bits, c in hist.items():
            cells[bits[i] + bits[j]] += c
        assert sum(cells.values()) == n and cells["10"] + cells["11"] == marginal[i]
        matrix.append(
            {
                "i": i,
                "j": j,
                "primary": raw["models"][i]["name"],
                "peer": raw["models"][j]["name"],
                "both": cells["11"],
                "only_primary": cells["10"],
                "only_peer": cells["01"],
                "neither": cells["00"],
                "union": n - cells["00"],
                "peer_only_if_independent": round((n - marginal[i]) * marginal[j] / n, 3),
            }
        )
    # Resample entire repositories, preserving paired labels. The two models stay fixed.
    rng = random.Random(24601)
    draws = []
    for _ in range(10000):
        sample = rng.choices(byrepo, k=len(byrepo))
        draws.append(100 * sum(r["help"] for r in sample) / sum(r["n"] for r in sample))
    draws.sort()
    chosen = next(row for row in matrix if row["i"] == primary and row["j"] == cheap)
    return {
        "n": n,
        "models": [{**m, "solved": s} for m, s in zip(raw["models"], marginal)],
        "n_unanimous_fail": hist["0" * nmodel],
        "n_unanimous_pass": hist["1" * nmodel],
        "selected": chosen,
        "selected_increment_pp": [round(draws[i], 3) for i in (249, 9749)],
        "median_peer_only": median(r["only_peer"] for r in matrix if r["i"] == primary),
        "by_repo": byrepo,
        "matrix": matrix,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "repo", nargs="?", help="Path to git checkout or 'download' for pinned public data"
    )
    args = parser.parse_args()
    if args.repo:
        info = extract(args.repo)
        if DATA.exists() and json.loads(DATA.read_text()) != info:
            raise SystemExit("Data differ from shipped counts, investigate before using")
        DATA.write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
    result = summarize(json.loads(DATA.read_text()))
    (OUT / "peers.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    with (OUT / "peer_pairs.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(result["matrix"][0]))
        writer.writeheader()
        writer.writerows(result["matrix"])
    print(json.dumps({k: v for k, v in result.items() if k not in ("models", "matrix")}, indent=2))
