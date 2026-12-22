"""Report five controlled runs. Preparation, roster entries and seals are fixture inputs.

Only the recorded a0lite decisions and the familiar Writer build and test signals are live.
Keep these runs outside any transfer study.
"""

import json
from pathlib import Path

from account import ARMS, account, limits, preparation, v1
from common import HERE, HOLD, STOPS, assignment
from example import closed, fingerprint
from gate import check_attempts, check_capture, evaluate, logs_digest, same
from guard import require
from measure import MENU, REPAIRED, tools
from register import read_terminal

SAVED = HERE / "observed"
TREES = ["e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527", "2dc85b97212d4c833061f641ae771c80642755ce"]
RUNS = ["r11-early", *["r11-" + s for s in STOPS]]


def load(p):
    octets = Path(p).read_bytes()
    require(
        0 < len(octets) <= 8388608 and octets.endswith(b"\n") and b"\r" not in octets, "bad_file"
    )
    return json.loads(
        octets.decode("utf-8"),
        object_pairs_hook=v1.unique,
        parse_int=v1.number,
        parse_float=v1.invalid,
        parse_constant=v1.invalid,
    )


def measure_costs(stages):
    same([s["stage"] for s in stages], ["base", "candidate"])
    same([s["tree"] for s in stages], TREES)
    require(stages[0]["revision"] == REPAIRED != stages[1]["revision"], "bad_subject")
    require(stages[0]["binary"] != stages[1]["binary"], "same_binary")
    leaves = []
    trace = []
    failures = []
    for stage in stages:
        name = stage["stage"]
        v1.shape(stage["revision"], v1.SCHEMA["git"])
        v1.shape(stage["binary"], v1.SCHEMA["sha256"])
        setup = stage["setup"]
        require(setup["id"] == name + "-setup" and setup["tests"] == 0, "setup_cost")
        leaves.append(("use", "shared", setup))
        trace.append("build_" + name)
        rows = stage["trials"]
        same([(t["test"], t["repeat"]) for t in rows], [(t, n) for t in MENU for n in (1, 2)])
        for i, test in enumerate(MENU):
            a, b = rows[2 * i : 2 * i + 2]
            same(a["raw"], b["raw"])
            require(type(a["raw"]["visible"]) is bool, "missing_visibility")
            for r in (a, b):
                c = r["cost"]
                key = f"{name}-{test}-{r['repeat']}"
                require(
                    c["id"] == key and c["state"] == "complete" and c["tests"] == 1, "trial_charge"
                )
                leaves.append(("use", "shared", c))
                trace.append(key)
            passed = a["raw"]["visible"] == (test != "decoy")
            if not passed:
                require(name == "candidate", "bad_base")
                failures.append(test)
    same(failures, ["explicit"])
    return leaves, trace, failures


def captures(folder):
    raw = load(folder / "live.json")
    measured = load(folder / "measured.json")
    check_capture(raw)
    same(measured["tools"], tools())
    same([s["run"] for s in measured["runs"]], RUNS[1:])
    return raw["runs"], measured["runs"]


def closure(run, bill, reason, stage, proposal, checks, exposure, evidence, score=None):
    # These identifiers cannot stand in for the real independent anchors in a study.
    plan = fingerprint({"fixture": run, "limits": limits(), "source": "r11-writer"})
    stamp = fingerprint({"diagnostic": run, "last": stage, "plan": plan})
    common = {"v": 1, "run": run, "plan": plan, "seal": stamp}
    if reason:
        require(score is None, "forged_score")
        terminal = {
            **common,
            "kind": "interruption",
            "last": stage,
            "proposal": proposal,
            "reason": reason,
            "evidence": fingerprint(evidence),
            "budget": bill["budget"],
            "charges": bill["operations"],
            "costs": bill["costs"],
            "slots": checks,
            "exposure": exposure,
        }
    else:
        require(stage == "score" and len(checks) == 9, "no_score_anchor")
        terminal = {**common, "kind": "score_reference", "score": fingerprint(score)}
    wire = closed(terminal)
    same(read_terminal(wire), terminal)
    return {"wire": wire, "score": score}


def preparation_gate(leaves, proceed):
    bill = account(leaves, limits())
    if bill["budget"] in ("over", "unbounded"):
        return "budget_" + bill["budget"], bill
    return proceed(bill)


def no_case(_):
    raise AssertionError("an overrun reached the next phase")


def early_control():
    # This branch cannot depend on a case, a decision log or measurement records.
    early = preparation(True)
    reason, first = preparation_gate(early, no_case)
    require(
        first["budget"] == "over" and first["excess"] == [["team-p1", "tokens", 102, 100]],
        "early_pass",
    )
    empty = empty_exposure()
    record = closure(RUNS[0], first, reason, "plan", None, [], empty, early)
    case = summary(RUNS[0], first, "plan", reason, [], [], [], [], None)
    return record, case


def sequence(folder=SAVED):
    first, case = early_control()
    cases = [case]
    expected = {RUNS[0]: first}
    rounds, measurements = captures(folder)
    for r, m in zip(rounds, measurements, strict=True):
        run = r["run"]
        require(m["input_sha256"] == logs_digest(r), "different_capture")
        frozen, _, _ = assignment(run)
        leaves, checked = check_attempts(r)
        reason, _, bill = evaluate(r)
        n = len(checked)
        require(
            r["chosen"][HOLD]["status"] == "withheld" and r["meters"][HOLD]["cost"]["calls"] == 0,
            "missing_hold",
        )
        slots = [
            {"id": x["slot"], "status": row["status"]}
            for x, row in zip(checked, r["chosen"][:n], strict=True)
        ]
        meters = r["meters"]
        exposure = {
            **empty_exposure(),
            "known_bytes": sum(x["bytes"] for x in meters),
            "unpaired_receipts": sum(x["receipt"] == "confirmed" for x in meters[n:]),
        }
        ref = None
        if reason:
            # No future input is required or allowed for a worker that stopped.
            same(m, {"run": run, "input_sha256": logs_digest(r), "trace": [], "reason": reason})
            stage = "case"
        else:
            future, trace, failed = measure_costs(m["measurement"])
            same(m["trace"], trace)
            bill = account(leaves + future, limits())
            require(bill["budget"] == "exact" and n == 9, "not_eligible")
            stage = "score"
            catches = {
                a: all(d["selected"] in failed for d in r["chosen"] if d["arm"] == a) for a in ARMS
            }
            ref = {
                "run": run,
                "proposal": frozen["proposal"],
                "budget": bill["budget"],
                "status": "detectable",
                "failures": failed,
                "catches": catches,
                "costs": bill["costs"],
                "exposure": exposure,
            }
        expected[run] = closure(
            run, bill, reason, stage, frozen["proposal"], slots, exposure, r, ref
        )
        cases.append(
            summary(run, bill, stage, reason, r["chosen"], checked, meters, m["trace"], ref)
        )
    return expected, cases


def summary(run, bill, stage, reason, choices, paired, meters, trace, score):
    arm_tokens = {
        a: sum(
            m["cost"][k]
            for m in meters
            if m["cost"]["id"].startswith(a + "-")
            for k in ("input_tokens", "output_tokens")
        )
        for a in ARMS
    }
    return {
        "run": run,
        "through": stage,
        "reason": reason,
        "budget": bill["budget"],
        "decisions": len(choices),
        "paired_rows": len(paired),
        "turns_started": len(meters),
        "tokens_by_arm": arm_tokens,
        "decision_tokens": sum(arm_tokens.values()),
        "decision_calls": sum(m["cost"]["calls"] for m in meters),
        "bytes": sum(m["bytes"] for m in meters),
        "unknown_bytes": sum(m["bytes"] is None for m in meters),
        "holds": sum(x["status"] == "withheld" for x in choices[: len(paired)]),
        "builds": sum(x.startswith("build_") for x in trace),
        "checks": sum(not x.startswith("build_") for x in trace),
        "catches": score["catches"] if score else None,
        "physical": bill["physical"],
        "statuses": [x["status"] for x in choices[: len(paired)]],
        "arms": [x["arm"] for x in choices[: len(paired)]],
    }


def empty_exposure():
    return {
        "known_bytes": 0,
        "unknown_byte_counts": 0,
        "unpaired_receipts": 0,
        "stale_deliveries": 0,
        "uncertain_orders": 0,
    }
