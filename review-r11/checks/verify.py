"""Repeat the public interruption exercise offline. Run from any working directory."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from itertools import combinations_with_replacement
from pathlib import Path
from tempfile import TemporaryDirectory

from account import ARMS, FIELDS, account, limits, preparation, reference
from common import HERE, HOLD
from example import closed
from exercise import RUNS, SAVED, captures, early_control, preparation_gate, sequence
from gate import check_attempts, evaluate, same, through_gate
from guard import digest
from register import connect, enroll, finish, initialize, read_terminal, summarize


def rejected(fn, *args):
    try:
        fn(*args)
    except (ValueError, OverflowError, RecursionError):
        return
    raise AssertionError("invalid input accepted")


def summarize_controls(expected, folder):
    path = folder / "register.db"
    initialize(path)
    log = {}
    for run, x in expected.items():
        record = read_terminal(x["wire"])
        enroll(path, run, record["plan"])
        rejected(enroll, path, run, record["plan"])
        log[run] = record
    rejected(summarize, path, expected)
    first = expected[RUNS[0]]["wire"]
    # Simulate a committed close whose acknowledgement the caller never received.
    program = (
        "import os,sys;from register import finish,parse; data=sys.stdin.buffer.read();"
        "assert finish(sys.argv[1],data,data)=='closed';os._exit(45)"
    )
    result = subprocess.run(
        [sys.executable, "-B", "-c", program, str(path)],
        input=first,
        cwd=HERE,
        check=False,
        timeout=10,
    )
    assert result.returncode == 45 and finish(path, first, first) == "replay"
    second = expected[RUNS[1]]["wire"]
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(lambda _: finish(path, second, second), range(8)))
    assert Counter(statuses) == {"replay": 7, "closed": 1}
    for run in RUNS[2:]:
        data = expected[run]["wire"]
        assert finish(path, data, data) == "closed"
        assert finish(path, data, data) == "replay"
    totals = summarize(path, expected)
    assert (totals["registered"], totals["interrupted"], totals["scored"], totals["paired"]) == (
        5,
        4,
        1,
        1,
    )
    assert totals["catches"] == dict.fromkeys(ARMS, 0)
    assert totals["interruptions"] == [
        {"last": "plan", "reason": "budget_over", "runs": 1},
        {"last": "case", "reason": "missing_decision", "runs": 2},
        {"last": "case", "reason": "missing_timing", "runs": 1},
    ]
    assert (
        totals["score_statuses"] == {"detectable": 1} and totals["scores_without_comparison"] == 0
    )
    assert totals["unpaired_receipts"] == 2
    assert totals["uncertain_orders"] == totals["stale_deliveries"] == 0
    assert all(v == {"gain": 0, "loss": 0, "tie": 1} for v in totals["comparisons"].values())
    assert totals["physical"]["tests"]["actual"] == 108  # 4 x 24 fictional teaching + 12 live.
    assert totals["physical"]["calls"]["actual"] == 48  # 16 simulated teaching, 1 overrun, 31 live.
    # A conflicting, well-formed new event cannot replace an existing closure.
    y = closed({**log[RUNS[0]], "reason": "operator_stop"})
    rejected(finish, path, y, y)
    other = closed({**log[RUNS[-1]], "run": RUNS[0], "plan": log[RUNS[0]]["plan"]})
    rejected(finish, path, other, other)
    back = closed({**log[RUNS[0]], "run": RUNS[-1], "plan": log[RUNS[-1]]["plan"]})
    rejected(finish, path, back, back)
    fake = closed({**log[RUNS[0]], "run": "not-enrolled"})
    rejected(finish, path, fake, fake)
    disputed = deepcopy(expected)
    disputed[RUNS[-1]]["score"]["catches"]["team"] = True
    rejected(summarize, path, disputed)
    shortened = dict(expected)
    del shortened[RUNS[0]]
    rejected(summarize, path, shortened)
    # Simulate a replacement with its own valid digest, then a missing closure.
    with connect(path) as db:
        db.execute("UPDATE terminal SET payload=?,digest=? WHERE run=?", (y, digest(y), RUNS[0]))
    rejected(summarize, path, expected)
    with connect(path) as db:
        db.execute("DELETE FROM terminal WHERE run=?", (RUNS[0],))
    rejected(summarize, path, expected)
    # An interrupted-only report has no estimate. A zero denominator is never a miss.
    subset = folder / "stops.db"
    initialize(subset)
    for run in RUNS[:-1]:
        wire = expected[run]["wire"]
        enroll(subset, run, log[run]["plan"])
        finish(subset, wire, wire)
    stops = summarize(subset, {k: expected[k] for k in RUNS[:-1]})
    assert stops["paired"] == 0 and stops["catches"] is None
    assert all(x is None for x in stops["comparisons"].values())
    assert stops["interruptions"] == totals["interruptions"] and stops["score_statuses"] == {}
    # Separate reporting-only test. Supply a completed score excluded at audit.
    # No additional model, proposal, build or enrollment enters the five-control study.
    audit = folder / "excluded-score.db"
    initialize(audit)
    done = RUNS[-1]
    outcome = {**expected[done]["score"], "budget": "over", "catches": None}
    entry = {**log[done], "score": digest(closed(outcome))}
    wire = closed(entry)
    enroll(audit, done, entry["plan"])
    assert finish(audit, wire, wire) == "closed"
    report = summarize(audit, {done: {"wire": wire, "score": outcome}})
    assert report["registered"] == report["scored"] == report["scores_without_comparison"] == 1
    assert report["paired"] == report["interrupted"] == 0 and report["interruptions"] == []
    assert report["catches"] is None and all(v is None for v in report["comparisons"].values())
    assert (
        report["known_evidence_bytes"] + stops["known_evidence_bytes"]
        == totals["known_evidence_bytes"]
    )
    for k in FIELDS:
        assert (
            report["physical"][k]["actual"] + stops["physical"][k]["actual"]
            == totals["physical"][k]["actual"]
        )
    return totals, stops, dict(Counter(statuses))


def check_cuts(full):
    counts = Counter()
    entrants = []
    for timelines, choices, meters in combinations_with_replacement(range(10), 3):
        case = deepcopy(full)
        for label, n in (("chosen", choices), ("timed", timelines)):
            case[label] = case[label][:n]
            case[label + "_digests"] = case[label + "_digests"][:n]
        case["meters"] = case["meters"][:meters]
        out = through_gate(
            case, lambda r: entrants.append((len(r["timed"]), len(r["chosen"]), len(r["meters"])))
        )
        expected = (
            "missing_decision" if choices < 9 else "missing_timing" if timelines < 9 else "complete"
        )
        assert out.get("reason", "complete") == expected
        counts[expected] += 1
    assert entrants == [(9, 9, 9)] and sum(counts.values()) == 220
    return dict(counts)


def check_budgets(full):
    all_equal = limits()
    reason, rows, usage = evaluate(full)
    assert reason is None and len(rows) == 9 and rows[HOLD]["class"] == "no_delivery"
    leaves, _ = check_attempts(full)
    assert usage["costs"]["preparation"] == reference("score")["costs"]["preparation"]

    def blocked(_):
        raise AssertionError("unexpected measurement")

    caps = [all_equal["use"]] * 3
    assert through_gate(full, lambda _: "allowed", allocations=caps)["measurement"] == "allowed"
    unequal = caps[:2] + [{**caps[2], "tokens": 1300}]
    assert through_gate(full, blocked, allocations=unequal)["reason"] == "unequal_allocation"
    one_less = limits()
    one_less["use"]["tokens"] -= 1
    assert through_gate(full, blocked, cap=one_less)["reason"] == "budget_over"
    assert evaluate(full, one_less)[2]["excess"] == [["use-solo", "tokens", 3672, 3669]]
    # Even nine apparently valid rows cannot authorize another measurement after termination.
    assert through_gate({**full, "exit": 85}, blocked)["reason"] == "worker_stopped"
    rejected(account, leaves + [leaves[-1]], limits())
    unknown = deepcopy(leaves)
    c = unknown[-1][2]
    c.update(input_tokens=None, output_tokens=None, permit="9" * 64)
    proof = {c["id"]: {"input_tokens": 407, "output_tokens": 1}}
    assert account(unknown, limits())["budget"] == "unbounded"
    covered = account(unknown, limits(), proof)
    assert covered["budget"] == "bounded"
    solo = covered["costs"]["use"]["solo"]
    assert solo["input_tokens"] == {"known": 814, "actual": None, "upper": 1221}
    assert account(unknown, one_less, proof)["budget"] == "over"
    # Incomplete reserve with no measured receipt or counter keeps all six unknown.
    open_attempt = deepcopy(leaves)
    open_attempt[-1][2].update(dict.fromkeys(FIELDS), state="incomplete")
    loss = account(open_attempt, limits())
    assert loss["budget"] == "unbounded"
    assert all(x["actual"] is None and x["upper"] is None for x in loss["physical"].values())
    # The six counters remain physical. An indivisible shared cost can break compliance.
    odd = deepcopy(leaves)
    case = next(c for p, a, c in odd if (p, a) == ("use", "shared"))
    case["input_tokens"] = 1
    assert account(odd, limits())["excess"] == [["use-solo", "tokens", 3673, 3672]]
    return {
        "common_cap": 1224,
        "one_less": 1223,
        "without_guard": "unbounded",
        "with_guard": covered["budget"],
        "unknown_input": solo["input_tokens"],
        "unequal_allocation": "excluded",
        "extra_shared_token": "over",
    }


def mutations(expected, full):
    tests = Counter()
    for run in RUNS[:-1]:
        row = read_terminal(expected[run]["wire"])
        for name in row:
            rejected(read_terminal, closed({k: v for k, v in row.items() if k != name}))
            tests["missing_field"] += 1
        for k, x in (
            ("kind", "score"),
            ("v", True),
            ("reason", "success"),
            ("notes", "text"),
            ("plan", "not_a_hash"),
            ("severity", "safe"),
            ("last", "score"),
            ("proposal", None if row["proposal"] else "invented"),
            ("charges", False),
            ("catches", {}),
            ("comparisons", None),
            ("candidate", "unexpected"),
        ):
            rejected(read_terminal, closed({**row, k: x}))
            tests["forbidden_field_or_value"] += 1
        for phase, costs in row["costs"].items():
            for group in costs:
                for axis in FIELDS:
                    altered = deepcopy(row)
                    altered["costs"][phase][group][axis]["actual"] += 1
                    rejected(read_terminal, closed(altered))
                    tests["contradictory_costs"] += 1
        if row["slots"]:
            for i in range(len(row["slots"])):
                bad = deepcopy(row)
                bad["slots"][i]["id"] = "solo-r2"
                rejected(read_terminal, closed(bad))
                tests["repeated_or_wrong_slot"] += 1
        wire = expected[run]["wire"]
        for fault in (
            wire[:-1],
            wire + b"\n",
            b"\xef\xbb\xbf" + wire,
            wire[:-1] + b"\r\n",
            wire.replace(b'"kind":', b'"k\\u0069nd":"x","kind":', 1),
            wire.replace(b'"v":1', b'"v":1e0', 1),
            wire.replace(b'"v":1', b'"v":-0', 1),
        ):
            assert fault != wire
            rejected(read_terminal, fault)
            tests["syntax"] += 1
    for i in range(9):
        for name in ("chosen", "timed"):
            case = deepcopy(full)
            case[name][i] = case[name][(i + 1) % 9]
            rejected(check_attempts, case)
            tests["original_pin"] += 1
            case[name + "_digests"][i] = digest(closed(case[name][i]))
            rejected(check_attempts, case)
            tests["rewritten_pin"] += 1
        for name in ("id", "input_tokens", "calls"):
            case = deepcopy(full)
            case["meters"][i]["cost"][name] = "unexpected" if name == "id" else 99
            rejected(check_attempts, case)
            tests["meter_mismatch"] += 1
    return dict(tests)


def compute(folder):
    # Trigger the first control before even opening a file from the later runs.
    interrupted, early = early_control()
    assert (
        early["physical"]["input_tokens"]["known"] + early["physical"]["output_tokens"]["known"]
        == 51
    )
    assert read_terminal(interrupted["wire"])["proposal"] is None
    assert preparation_gate(preparation()[:1], lambda bill: bill["budget"]) == "exact"
    expected, cases = sequence(folder)
    same(cases[0], early)
    full = captures(folder)[0][-1]
    assert [r["decisions"] for r in cases] == [0, 8, 8, 9, 9]
    assert [r["paired_rows"] for r in cases] == [0, 8, 8, 8, 9]
    assert [r["decision_calls"] for r in cases] == [0, 7, 8, 8, 8]
    assert [r["decision_tokens"] for r in cases] == [0, 2112, 2520, 2520, 2520]
    assert [r["bytes"] for r in cases] == [0, 3718, 4546, 4546, 4546]
    assert [r["builds"] for r in cases] == [0, 0, 0, 0, 2] and [r["checks"] for r in cases] == [
        0,
        0,
        0,
        0,
        12,
    ]
    assert [r["holds"] for r in cases] == [0, 1, 1, 1, 1]
    assert all(r["catches"] is None for r in cases[:-1])
    assert cases[-1]["catches"] == dict.fromkeys(ARMS, False)
    with TemporaryDirectory(prefix="study-register-") as tmp:
        totals, stops, race = summarize_controls(expected, Path(tmp))
    results = {
        "cases": cases,
        "study": totals,
        "only_interrupted": stops,
        "concurrent": race,
        "ordered_cuts": check_cuts(full),
        "cost_checks": check_budgets(full),
        "rejections": mutations(expected, full),
        "schema": digest((HERE / "interruption.schema.json").read_bytes()),
    }
    return results, b"".join(x["wire"] for x in expected.values() if x["score"] is None)


def comparable(result):
    # Work durations and digests of fresh files are allowed to differ.
    clean = deepcopy(result)
    for group in [*clean["cases"], clean["study"], clean["only_interrupted"]]:
        del group["physical"]["elapsed_ms"]
    return clean


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--node", action="store_true")
    args.add_argument("--fresh", type=Path, help="Directory with live.json and measured.json")
    opt = args.parse_args()
    results, wire = compute(SAVED)
    assert wire == (HERE / "example-interruptions.jsonl").read_bytes()
    assert (json.dumps(results, sort_keys=True, indent=2) + "\n").encode() == (
        HERE / "results.json"
    ).read_bytes()
    if opt.fresh:
        other, _ = compute(opt.fresh.resolve(strict=True))
        same(comparable(results), comparable(other))
    if opt.node:
        independent = json.loads(
            subprocess.check_output(["node", str(HERE / "crosscheck.mjs")], cwd=HERE, timeout=20)
        )
        same(independent["cuts"], results["ordered_cuts"])
        same(independent["interruptions"], results["study"]["interruptions"])
        same(independent["unpaired"], results["study"]["unpaired_receipts"])
        same(independent["physical"], results["study"]["physical"])
        same(
            independent["decisions"],
            [
                [
                    c[k]
                    for k in (
                        "paired_rows",
                        "decision_calls",
                        "decision_tokens",
                        "bytes",
                        "builds",
                        "checks",
                    )
                ]
                for c in results["cases"][1:]
            ],
        )
        same(independent["catches"], results["cases"][-1]["catches"])
    print(
        "Five controls. Four interruptions. Only the complete control qualified for a paired result."
    )
    print(
        "Verified 31 real model calls, 2 builds, 12 Writer checks, 220 log combinations and",
        sum(results["rejections"].values()),
        "record rejections.",
    )
    print("One familiar public edit. No estimate of transfer to unfamiliar work.")


if __name__ == "__main__":
    main()
