"""Independent checks on the observed filing times and illustrative common costs."""

import json
import sys
from copy import deepcopy
from pathlib import Path

if not __debug__:
    raise RuntimeError("Keep assertions enabled")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "review-r11/checks"))
import account

v1 = account.v1


def limits():
    caps = account.limits()
    caps["preparation"]["elapsed_ms"] = 300_000
    return caps


def charge(key, start, finish, state="complete", tests=0):
    return {
        "id": key,
        "start": start,
        "finish": finish,
        "state": state,
        "permit": None,
        "input_tokens": 0,
        "output_tokens": 0,
        "calls": 0,
        "tests": tests,
        "elapsed_ms": v1.millis(start, finish),
        "operator_ms": 0,
    }


def operands(stage, visits):
    # Fictional predictions make a non-zero prior balance. One measured aggregate
    # for staging suffices to test the arithmetic. This is not a study record.
    before = [
        json.loads(x)["cost"]
        for x in (account.EXAMPLE / "predictions.jsonl").read_bytes().splitlines()
    ]
    costs = [("preparation", p["id"].split("-")[0], p) for p in before]
    costs.append(
        (
            "preparation",
            "shared",
            charge("fixture-teaching", stage["start"], stage["finish"], tests=stage["tests"]),
        )
    )
    assert [v["id"] for v in visits] == ["team", "solo", "shared"][: len(visits)]
    for v in visits:
        assert (
            v["tests"]
            == v["calls"]
            == v["operator_ms"]
            == v["input_tokens"]
            == v["output_tokens"]
            == 0
        )
        costs.append(("preparation", v["id"], v))
    return costs


def audit(stage, visits):
    costs = operands(stage, visits)
    caps = limits()
    bill = account.account(costs, caps)
    assert bill["budget"] == "exact", bill["excess"]
    ledger = bill["costs"]["preparation"]
    axes = caps["preparation"]
    view = {a: {k: account.units(group, k) for k in axes} for a, group in ledger.items()}
    twice = {a: {k: 2 * view[a][k] + view["shared"][k] for k in axes} for a in ("team", "solo")}
    for k, n in axes.items():
        assert all(row[k] <= 2 * n for row in twice.values())
        assert sum(row[k] for row in view.values()) == account.units(bill["physical"], k)
    assert view["shared"]["tests"] == 24
    assert view["shared"]["elapsed_ms"] == v1.millis(stage["start"], stage["finish"]) + sum(
        c["elapsed_ms"] for c in visits if c["id"] == "shared"
    )
    for a in twice:
        assert view[a]["elapsed_ms"] == 20 + sum(c["elapsed_ms"] for c in visits if c["id"] == a)
    boundary = {}
    for arm in twice:
        value = (twice[arm]["elapsed_ms"] + 1) // 2
        for cap in (value, value - 1):
            changed = deepcopy(caps)
            changed["preparation"]["elapsed_ms"] = cap
            result = account.account(costs, changed)
            excess = ["preparation-" + arm, "elapsed_ms", twice[arm]["elapsed_ms"], cap * 2]
            assert (excess in result["excess"]) == (cap < value)
        boundary[arm] = value
    reduced = deepcopy(caps)
    reduced["preparation"]["tests"] = 11
    assert account.account(costs, reduced)["excess"] == [
        ["preparation-" + a, "tests", 24, 22] for a in twice
    ]
    return {
        "illustrative_caps": axes,
        "subtotals": view,
        "twice_assessed": twice,
        "minimum_elapsed_cap_ms": boundary,
        "one_less_per_arm": "over",
        "eleven_tests_per_arm": "over for both",
        "verdict": bill["budget"],
    }
