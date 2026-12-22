"""Admit only a complete matched diagnostic to the optional public Writer measurement."""

import json
from hashlib import sha256

from account import account, limits, preparation
from common import HOLD, STOPS, STORES, assignment, ordering, timing
from decisions import Witness
from example import closed
from guard import assign, digest, expected, require
from live import instruments, reader


def same(a, b):
    require(
        json.dumps(a, sort_keys=True, allow_nan=False)
        == json.dumps(b, sort_keys=True, allow_nan=False),
        "different_records",
    )


def check_capture(data):
    same(
        set_keys(data), sorted(["host", "model", "profile", "instruments", "runs", "new_proposals"])
    )
    same(data["host"], reader.REV)
    same(data["model"], reader.MODEL)
    same(data["profile"], reader.PROFILE_ID)
    same(data["instruments"], instruments())
    same(data["new_proposals"], 0)
    same([r["run"] for r in data["runs"]], ["r11-" + k for k in STOPS])
    for name, r in zip(STOPS, data["runs"], strict=True):
        same(r["exit"], STOPS[name])


def set_keys(obj):
    return sorted(obj.keys())


def check_attempts(r):
    same(
        set_keys(r),
        sorted(["run", "exit", "chosen", "timed", "meters", "chosen_digests", "timed_digests"]),
    )
    frozen, sources, _ = assignment(r["run"])
    meters = r["meters"]
    decisions, events = r["chosen"], r["timed"]
    require(0 <= len(events) <= len(decisions) <= len(meters) <= 9, "bad_length")
    logs = []
    pins = []
    for label, name in (("chosen", "decisions.jsonl"), ("timed", "delivery-order.jsonl")):
        rows = list(map(closed, r[label]))
        same(list(map(digest, rows)), r[label + "_digests"])
        logs.append(b"".join(rows))
        if len(rows) == 9:
            guard = Witness()
            for n, line in enumerate(rows):
                guard.feed(n, line)
            pins.append((name, guard.finish()))
    checked = []
    leaves = preparation()
    for i, m in enumerate(meters):
        slot = assign(frozen, i)
        c = m["cost"]
        require(c["id"] == slot.id, "wrong_meter")
        require(c["tests"] == 0 and c["permit"] is None, "unexpected_charge")
        hold = i == HOLD
        size = 0 if hold else expected(frozen, slot, sources.__getitem__)[2]
        receipt = "none" if hold else "confirmed"
        same(m, {"cost": c, "bytes": size, "receipt": receipt, "body": [1, 2] if size else None})
        same(c["calls"], int(not hold))
        same(c["state"], "withheld" if hold else "complete")
        if hold:
            same([c["input_tokens"], c["output_tokens"]], [0, 0])
        else:
            require(
                0 < c["input_tokens"] <= 2047 and c["output_tokens"] in (0, 1), "invalid_counts"
            )
        leaves.append(("use", slot.arm, c))
        if i >= len(decisions):
            continue
        d = decisions[i]
        same(d["cost"], c)
        same(d["receipt"], receipt)
        same(d["evidence_bytes"], size)
        line = closed(d)
        if i >= len(events):
            # Do not manufacture a timing event, decode a choice or advance the prefix.
            continue
        same(events[i], timing(frozen, i, line, m["body"]))
        row = ordering.inspect_pair(line, closed(events[i]), frozen, i, STORES, sources.__getitem__)
        require(not row["block_measurement"], "unsafe_delivery")
        checked.append(row)
    if len(checked) == 9:
        audited, report = ordering.audit(logs, pins, frozen, STORES, sources.__getitem__)
        same(audited, checked)
        require(not report["block_measurement"] and not report["safety_unresolved"], "unsafe")
    return leaves, checked


def evaluate(r, cap=None, allocations=None):
    """This is an upstream guard for the fixture. Reopening an interrupted run is forbidden."""
    policy = limits() if cap is None else cap
    leaves, checked = check_attempts(r)
    bill = account(leaves, policy)
    reason = None
    if allocations is not None and allocations != [policy["use"]] * 3:
        reason = "unequal_allocation"
    elif bill["budget"] in ("over", "unbounded"):
        reason = "budget_" + bill["budget"]
    elif len(r["chosen"]) < 9:
        reason = "missing_decision"
    elif len(checked) < 9:
        reason = "missing_timing"
    elif r["exit"] != 0:
        reason = "worker_stopped"
    return reason, checked, bill


def through_gate(r, measure, **settings):
    reason, _, _ = evaluate(r, **settings)
    if reason is not None:
        return {"run": r["run"], "reason": reason}
    return {"run": r["run"], "measurement": measure(r)}


def logs_digest(r):
    # This is a repeatable diagnostic input identity, never a replacement for an operator pin.
    return sha256(closed(r)).hexdigest()
