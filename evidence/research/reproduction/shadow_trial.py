"""Executable scheduling exercise on the finite AnTT teaching fixture.

Training always uses the original solo policy. Estimates are logical counts, with
no claim that a real model has equal costs or that this stream represents a job.
The output is a local review record. There is no deployment function.
"""

import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from statistics import mean

from lesson_lab import REV, Goal, digest, infer, selected, solved

HERE = Path(__file__).resolve().parent
SCHEMES = ("immediate", "two_misses", "periodic_expiring", "periodic_banked", "misses_only")
PATTERNS = tuple(product((0, 1), repeat=2))


def train(verdict, order, scheme, cap=2):
    if scheme not in SCHEMES or len(order) != 4 or set(order) != set(PATTERNS):
        raise ValueError("one observation of each pattern required")
    if type(cap) is not int or cap < 0 or cap > 2:
        raise ValueError("per-stream proof allowance must be zero, one or two")
    evidence = []
    pending = []
    events = []
    checked = 0
    for t, (src, dst) in enumerate(order, 1):
        goal = Goal(0, src, dst)
        # No newly selected table may influence these serving attempts.
        passed = verdict(goal, "preserve")
        if not passed:
            pending.append(goal)
        elif scheme != "misses_only":
            evidence.append((goal.features, "0"))
        if scheme == "immediate":
            slots = 1
        elif scheme in ("two_misses", "misses_only"):
            slots = 2 if len(pending) >= 2 else 0
        elif scheme == "periodic_banked":
            slots = t // 2 - checked if t % 2 == 0 else 0
        else:
            slots = 1 if t % 2 == 0 else 0
        requested = []
        for _ in range(min(len(pending), slots, cap - checked)):
            target = pending.pop(0)
            checked += 1
            requested.append(target.features)
            if verdict(target, "invert"):
                evidence.append((target.features, "1"))
        policy, counts = infer(evidence)
        events.append(
            {
                "step": t,
                "task": [src, dst],
                "original_passed": passed,
                "rechecked_patterns": requested,
                "remaining_rules": counts[-1],
            }
        )
    # Lock only training information before exam access.
    packet = {
        "scope": "AnTT unary maps over one equality, known orders only",
        "checker": REV,
        "parent": "preserve",
        "scheme": scheme,
        "allowance": cap,
        "extra_proposals": checked,
        "events": events,
        "policy": policy,
        "state": "frozen for comparison" if policy else "insufficient evidence",
    }
    packet["digest"] = digest(json.dumps(packet, sort_keys=True))
    return packet


def score(verdict, packet):
    frozen = {k: v for k, v in packet.items() if k != "digest"}
    if (
        packet.get("digest") != digest(json.dumps(frozen, sort_keys=True))
        or packet["checker"] != REV
    ):
        raise ValueError("candidate changed after freeze")
    # When there is no unique rule, retain the live parent during follow-up.
    stats = Counter()
    for depth, s, t in product((1, 2, 3), (0, 1), (0, 1)):
        g = Goal(depth, s, t)
        choice = selected(packet["policy"], g)
        if choice == "abstain":
            choice = "preserve"
        a = verdict(g, choice)
        b = verdict(g, "preserve")
        static = verdict(g, "cc")
        stats.update(
            {
                "total": 1,
                "served_passes": int(a),
                "static_passes": int(static),
                "wins_vs_parent": int(a and not b),
                "losses_vs_parent": int(b and not a),
                "wins_vs_static": int(a and not static),
                "losses_vs_static": int(static and not a),
            }
        )
    if not packet["policy"]:
        disposition = "defer: ambiguous table, keep parent"
    elif stats["losses_vs_parent"]:
        disposition = "reject: failed a preserved case"
    elif not stats["wins_vs_static"] and stats["static_passes"] >= stats["served_passes"]:
        disposition = "reject: no additional successes over static tactic"
    else:
        disposition = "defer: needs independent confirmation"
    return {**stats, "review": disposition}


def run(records):
    if records["revision"] != REV:
        raise ValueError("wrong AnTT version")

    def verdict(g, action):
        return solved(records["outcomes"][digest(g.render(action))])

    result = {}
    # A fixed illustrative order lets reviewers see when a scheduled slot lapses.
    chosen = ((0, 0), (1, 1), (0, 1), (1, 0))
    for scheme in SCHEMES:
        trials = []
        timelines = {}
        for order in permutations(PATTERNS):
            packet = train(verdict, order, scheme)
            decision = score(verdict, packet)
            trials.append((packet, decision))
            key = "".join("P" if e["original_passed"] else "F" for e in packet["events"])
            view = {
                "proposals": [len(e["rechecked_patterns"]) for e in packet["events"]],
                "compatible": [e["remaining_rules"] for e in packet["events"]],
                "followup": decision["served_passes"],
            }
            if key in timelines and timelines[key] != view:
                raise ValueError("order symmetry broken")
            timelines[key] = view
            if order == chosen:
                example = {"candidate": packet, "comparison": decision}
        result[scheme] = {
            "order_count": len(trials),
            "unique_rule_count": sum(p["policy"] is not None for p, _ in trials),
            "mean_extra_proposals": mean(p["extra_proposals"] for p, _ in trials),
            "mean_followup_passes": mean(s["served_passes"] for _, s in trials),
            "decisions": dict(Counter(s["review"] for _, s in trials)),
            "timelines": timelines,
            "example": example,
        }
    return result


if __name__ == "__main__":
    dest = HERE / "results"
    info = run(json.loads((dest / "lesson_checks.json").read_text()))
    (dest / "shadow_trial.json").write_text(json.dumps(info, indent=2) + "\n")
    for scheme, summary in info.items():
        print(
            scheme,
            {k: v for k, v in summary.items() if k not in ("example", "decisions", "timelines")},
        )
