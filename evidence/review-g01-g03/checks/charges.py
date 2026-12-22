"""Embed the measured filing intervals in the fictional v1 round. Exercise incomplete closure separately."""

import json
import subprocess
import sys
from argparse import ArgumentParser
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import billing
import register

R07 = ROOT / "review-r07/checks"
sys.path.insert(0, str(R07))
import build_example as fx


def full(rows, node):
    assert Path(fx.__file__).resolve() == R07 / "build_example.py"
    assert Path(billing.v1.__file__).resolve() == R07 / "read.py"
    example = billing.account.reference("lessons")
    read = datetime.fromisoformat
    old = fx.STAMP
    base = read(example["team"]["filing_cost"]["start"])
    end = read(example["shared"][0]["finish"])
    start = read(rows[0]["start"])
    finish = read(rows[-1]["finish"])
    delta = finish - start - (end - base)
    span = base - old
    utc = fx.utc

    # Keep all measured UTC boundaries. Translate the synthetic round around them.
    def moved(t):
        if start + (end - base) < t < start + timedelta(days=1):
            t += delta
        return utc(t)

    def count(arm):
        return (20 + rows[arm]["elapsed_ms"]) * 2 + 250 + rows[-1]["elapsed_ms"]

    floor = [(count(n) + 1) // 2 for n in (0, 1)]

    def trial(cap, collision):
        def vary(file, obj):
            if file == "plan.json":
                obj["prepare"]["elapsed_ms"] = cap
                for rule in obj["retention"].values():
                    rule["delete_at"] = utc(read(rule["delete_at"]) + (start - span - old))
            if file == "lessons.json":
                visits = [obj[k]["filing_cost"] for k in ("team", "solo")] + obj["shared"]
                for dest, row in zip(visits, rows, strict=True):
                    dest.update(row, id=dest["id"])
                if collision:
                    visits[1]["start"] = visits[0]["finish"]
                    visits[1]["elapsed_ms"] = billing.v1.millis(
                        visits[1]["start"], visits[1]["finish"]
                    )
            if file == "score.json":
                for n, k in enumerate(("team", "solo", "shared")):
                    cost = obj["costs"]["preparation"][k]
                    for metric in ("elapsed_ms", "operator_ms"):
                        for key in ("known", "actual", "upper"):
                            cost[metric][key] += rows[n][metric] - (
                                10 if metric == "elapsed_ms" else 1
                            )

        with TemporaryDirectory() as temp:
            root = Path(temp)
            try:
                fx.STAMP = start - span
                fx.utc = moved
                fx.build(root, vary)
            finally:
                fx.STAMP = old
                fx.utc = utc
            verdict = billing.v1.inspect(root)
            if node:
                js = json.loads(
                    subprocess.check_output(["node", "read.mjs", str(root)], cwd=R07, timeout=30)
                )
                assert verdict == js
            if collision:
                assert verdict["result"] == "reject"
            elif cap < max(floor):
                assert verdict == {"result": "exclude", "budget": "over", "catches": None}
            else:
                assert verdict["result"] == "accept", verdict
                for n, k in enumerate(("team", "solo", "shared")):
                    totals = verdict["costs"]["preparation"][k]
                    assert totals["elapsed_ms"]["actual"] == rows[n]["elapsed_ms"] + (
                        250 if n == 2 else 20
                    )
            return verdict["result"]

    return {
        "elapsed_floor_ms": dict(zip(["team", "solo"], floor, strict=True)),
        "common_limit_ms": max(floor),
        "at_limit": trial(max(floor), False),
        "one_ms_lower": trial(max(floor) - 1, False),
        "touching_intervals": trial(max(floor) + 2000, True),
    }


def interruptions(data):
    results = []
    with TemporaryDirectory() as temp:
        db = Path(temp) / "register.sqlite"
        register.initialize(db)
        for c in data["cases"]:
            if c["case"] == "valid":
                continue
            assert c["pair_check"] == "held" and c["proposal"] is None and c["selector_calls"] == 0
            costs = billing.operands(data["teaching"], c["charges"])
            bill = billing.account.account(costs, billing.limits())
            run = "fixture-" + c["case"]
            plan = fx.h(fx.encode({"run": run, "limits": billing.limits()}))
            register.enroll(db, run, plan)
            reason = "operator_stop" if c["reason"] == "operator_stop" else "invalid_record"
            exp = dict.fromkeys(
                (
                    "known_bytes",
                    "unknown_byte_counts",
                    "unpaired_receipts",
                    "stale_deliveries",
                    "uncertain_orders",
                ),
                0,
            )
            row = {
                "kind": "interruption",
                "v": 1,
                "run": run,
                "last": "teach",
                "plan": plan,
                "seal": fx.h("synthetic-02-teach/" + plan),
                "reason": reason,
                "proposal": None,
                "evidence": fx.h(fx.encode({"costs": costs, "trace": c})),
                "budget": bill["budget"],
                "charges": bill["operations"],
                "costs": bill["costs"],
                "slots": [],
                "exposure": exp,
            }
            wire = register.closed(row)
            assert register.read_terminal(wire) == row
            assert register.finish(db, wire, wire) == "closed"
            assert register.finish(db, wire, wire) == "replay"
            with register.connect(db) as cx:
                assert cx.execute(
                    "SELECT payload FROM terminal WHERE run=?", (run,)
                ).fetchall() == [(wire,)]
            results.append(
                {
                    "case": c["case"],
                    "reason": reason,
                    "paid": [r["id"] for r in c["charges"]],
                    "last": "teach",
                    "slots": 0,
                    "proposal": None,
                    "terminal_rows_after_retry": 1,
                }
            )
    return results


def run(data, node):
    assert data["cases"][0]["case"] == "valid"
    return {
        "fixture": "Synthetic seals and forecasts. Measured visits. No live enrollment.",
        "round": full(data["cases"][0]["charges"], node),
        "interruptions": interruptions(data),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    p = ArgumentParser(description=__doc__)
    p.add_argument("--node", action="store_true")
    params = p.parse_args()
    print(
        json.dumps(
            run(json.loads((HERE / "paired.json").read_bytes()), params.node),
            indent=2,
            sort_keys=True,
        )
    )
