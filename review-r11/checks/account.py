"""Cost arithmetic over verified charges. Guards, source identity and seals are upstream checks."""

import json

from common import ROOT, ordering
from guard import require

v1 = ordering.v1
FIELDS = v1.FIELDS
ARMS = v1.ARMS
EXAMPLE = ROOT / "review-r07/checks/example/run"
PREDICTIONS = {"team-p1", "team-p2", "solo-p1", "solo-p2"}
GROUPS = {"preparation": ("team", "solo", "shared"), "use": (*ARMS, "shared")}


def reference(name):
    return json.loads((EXAMPLE / (name + ".json")).read_bytes())


def limits():
    plan = reference("plan")
    return {
        "preparation": plan["prepare"],
        "prediction_pool": plan["prediction_pool"],
        "use": {"tokens": 1224, "tests": 4, "elapsed_ms": 900000, "operator_ms": 60000},
    }


def preparation(early=False):
    # Cost inputs only. No teaching claim or transcript is reused.
    predictions = [
        json.loads(x)["cost"] for x in (EXAMPLE / "predictions.jsonl").read_bytes().splitlines()
    ]
    if early:
        p = predictions[0]
        p["input_tokens"] += 1
        return [("preparation", "team", p)]
    controls = reference("controls")
    lessons = reference("lessons")
    leaves = [("preparation", x["id"].split("-")[0], x) for x in predictions]
    leaves.extend(("preparation", "shared", c) for c in controls["setup"])
    leaves.extend(("preparation", "shared", t["cost"]) for t in controls["trials"])
    leaves.extend(("preparation", a, lessons[a]["filing_cost"]) for a in ARMS[:2])
    leaves.extend(("preparation", "shared", c) for c in lessons["shared"])
    leaves.extend(("use", "shared", c) for c in reference("case")["setup"])
    return leaves


def amounts(rows):
    """Accumulate physical work. A verified upper limit is never reported as an actual."""
    out = {}
    for k in FIELDS:
        known = sum(c[k] for c, _ in rows if c[k] is not None)
        missing = [maxima.get(k) for c, maxima in rows if c[k] is None]
        high = None if None in missing else known + sum(missing)
        require(known <= 10**12 and (high is None or high <= 10**12), "aggregate_overflow")
        out[k] = {"known": known, "actual": None if missing else known, "upper": high}
    return out


def units(group, axis):
    if axis == "tokens":
        both = [group[k]["upper"] for k in ("input_tokens", "output_tokens")]
        return None if None in both else sum(both)
    return group[axis]["upper"]


def account(leaves, caps, verified=None):
    """The optional bounds were authenticated before the attempt by the trusted controller."""
    verified = verified or {}
    groups = {phase: {a: [] for a in arms} for phase, arms in GROUPS.items()}
    seen = set()
    violations = []
    last = ""
    for phase in ("preparation", "use"):
        v1.shape(caps[phase], v1.SCHEMA["limits"])
    pool = caps["prediction_pool"]
    v1.shape(pool, v1.SCHEMA["prediction_pool"])
    require(all(pool[k] <= caps["preparation"][k] for k in pool), "pool_too_large")
    for phase, arm, c in leaves:
        v1.shape(c, v1.SCHEMA["charge"])
        key = c["id"]
        require(key not in seen and arm in GROUPS[phase], "repeated_or_misassigned_charge")
        seen.add(key)
        require(last < c["start"] <= c["finish"], "chronology")
        last = c["finish"]
        if c["elapsed_ms"] is not None:
            require(c["elapsed_ms"] == v1.millis(c["start"], c["finish"]), "time")
            require(c["operator_ms"] is None or c["operator_ms"] <= c["elapsed_ms"], "operator")
        bound = verified.get(key, {})
        if bound:
            require(c["permit"] is not None and set(bound) <= set(FIELDS), "no_permit")
            for k, value in bound.items():
                v1.shape(value, v1.SCHEMA["count"])
                require(c[k] is None or c[k] <= value, "broken_bound")
            if any(c[k] is None and k in bound for k in ("input_tokens", "output_tokens")):
                require(c["calls"] is not None or "calls" in bound, "no_call_bound")
        row = (c, bound)
        groups[phase][arm].append(row)
        if key in PREDICTIONS:
            require(phase == "preparation" and key.startswith(arm + "-"), "prediction_owner")
            actual = amounts([row])
            for axis, n in pool.items():
                q = units(actual, axis)
                if q is not None and 2 * q > n:
                    violations.append([key, axis, 2 * q, n])
    require(set(verified) <= seen, "unassigned_permit")
    costs = {p: {arm: amounts(rows) for arm, rows in g.items()} for p, g in groups.items()}
    for phase, g in costs.items():
        count = len(g) - 1
        for arm in GROUPS[phase][:-1]:
            for axis, cap in caps[phase].items():
                personal, shared = units(g[arm], axis), units(g["shared"], axis)
                if None not in (personal, shared) and count * personal + shared > count * cap:
                    violations.append(
                        [phase + "-" + arm, axis, count * personal + shared, count * cap]
                    )
    physical = amounts([x for group in groups.values() for rows in group.values() for x in rows])
    budget = "exact"
    if any(t["actual"] is None for t in physical.values()):
        budget = "bounded"
    if violations:
        budget = "over"
    if any(t["upper"] is None for t in physical.values()):
        budget = "unbounded"
    return {
        "budget": budget,
        "costs": costs,
        "physical": physical,
        "operations": len(seen),
        "excess": violations,
    }
