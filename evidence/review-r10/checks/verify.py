"""R10 offline checks. Optional fresh data are read separately and never overwrite evidence."""

import argparse
import json
import subprocess
from collections import Counter
from copy import deepcopy
from itertools import combinations, permutations
from pathlib import Path

from calibrate import SAVED, archive, observed, same
from ordering import (
    HERE,
    PRIOR,
    audit,
    classify,
    decode,
    inspect_pair,
    scope,
    v1,
)

# isort: split
# Import the pinned reader only after ordering has selected its directory.
from decisions import Witness
from example import closed, prepare
from guard import Reject, digest

if not __debug__:
    raise RuntimeError("Run without -O.")

FROZEN, SOURCES, _ = prepare()
STORES = {"team": "private-team", "solo": "private-solo"}
CHOICES = (PRIOR / "example-decisions.jsonl").read_bytes().splitlines(keepends=True)
LABELS = ("decisions.jsonl", "delivery-order.jsonl")
CHECK = (FROZEN, STORES, SOURCES.__getitem__)


def blocked(f, *args):
    try:
        f(*args)
    except Reject as e:
        return str(e)
    raise AssertionError("bad record passed")


def pair_for(n, choice):
    s = json.loads(choice)
    record = {
        "v": 1,
        "kind": "delivery_order",
        "run": s["run"],
        "slot": s["cost"]["id"],
        "decision_sha256": digest(choice),
        "coverage": "outside",
        "body": None,
        "stop": None,
    }
    if s["receipt"] == "confirmed" and s["arm"] != "none":
        binding = scope(FROZEN, n, STORES)
        record["coverage"] = "complete"
        record["body"] = {"scope": binding, "begin": 1, "end": 2}
        if n == 5:
            record["stop"] = {"scope": binding, "begin": 3, "end": 4}
    return record


def example():
    return [closed(pair_for(n, line)) for n, line in enumerate(CHOICES)]


def package(choices, traces):
    """Only to simulate two trusted producers. The comparison never trusts a log's own hash."""
    anchors = []
    logs = []
    for label, rows in zip(LABELS, (choices, traces), strict=True):
        w = Witness()
        for i, wire in enumerate(rows):
            w.feed(i, wire)
        anchors.append((label, w.finish()))
        logs.append(b"".join(rows))
    return logs, anchors


def intervals():
    # Oracle: a stop and successful verification might have occurred anywhere
    # inside their respective bounds. Enumerate all possibilities on a fine grid.
    tag = "f" * 64
    counts = Counter()
    partial = Counter()
    signatures = set()
    for ticks in combinations(range(1, 13), 4):
        for a, b, c, d in permutations(ticks):
            if a > b or c > d:
                continue
            body = {"scope": tag, "begin": a, "end": b}
            stop = {"scope": tag, "begin": c, "end": d}
            possible = set()
            for r in range(3 * a + 1, 3 * b):
                for s in range(3 * c + 1, 3 * d):
                    if r != s:
                        possible.add("stop_first" if s < r else "receipt_first")
            expected = next(iter(possible)) if len(possible) == 1 else "order_unknown"
            assert classify("confirmed", 386, "complete", body, stop, tag) == expected
            counts[expected] += 1
            order = "".join(e for _, e in sorted(zip((a, b, c, d), "BbSs", strict=True)))
            signatures.add(order)
            incomplete = "stop_first" if expected == "stop_first" else "order_unknown"
            for begin in (c, None):
                val = classify("confirmed", 386, "partial", body, {**stop, "begin": begin}, tag)
                assert val == incomplete
                partial[val] += 1
            assert classify("confirmed", 386, "partial", None, stop, tag) == "order_unknown"
            assert classify("confirmed", 386, "partial", body, None, tag) == "order_unknown"
    assert counts == {"stop_first": 495, "receipt_first": 495, "order_unknown": 1980}
    assert partial == {"stop_first": 990, "order_unknown": 4950}
    assert len(signatures) == 6
    return {"complete": dict(counts), "partial": dict(partial), "patterns": sorted(signatures)}


def records():
    traces = example()
    logs, pins = package(CHOICES, traces)
    assert logs[1] == (HERE / "example-delivery-order.jsonl").read_bytes()
    rows, summary = audit(logs, pins, *CHECK)
    assert summary["counts"]["no_stop_observed"] == 5
    assert summary["stale_fraction"] == [0, 6]
    assert summary["by_condition"]["none"]["stale_fraction"] is None
    assert sum(r["attempts"] for r in summary["by_condition"].values()) == 9
    assert summary["counts"]["receipt_first"] == 1
    assert summary["counts"]["no_evidence"] == 2
    assert summary["counts"]["no_delivery"] == 1
    assert summary["suppressed"] == 1 and not summary["block_measurement"]
    assert not summary["safety_unresolved"] and summary["stale_bytes"] == 0
    # V1's existing seal envelope accepts two members. Its study-specific step
    # allowlist must explicitly require these two for a new decision step.
    seal = {
        "kind": "seal",
        "v": 1,
        "run": FROZEN["run"],
        "step": "decisions",
        "previous": "a" * 64,
        "closed": "2026-12-22T00:00:12.000000Z",
        "members": [
            {"file": name, "digest": tag, "closed": f"2026-12-22T00:00:{10 + i}.000000Z"}
            for i, (name, tag) in enumerate(pins)
        ],
    }
    v1.shape(seal, v1.SCHEMA["seal"])
    assert [r["file"] for r in seal["members"]] == list(LABELS)
    assert all(pin == digest(body) for (_, pin), body in zip(pins, logs, strict=True))

    def one(n, record, choice=None):
        return inspect_pair(
            choice if choice is not None else CHOICES[n],
            closed(record),
            FROZEN,
            n,
            STORES,
            SOURCES.__getitem__,
        )

    failures = Counter()
    for n in range(9):
        x = json.loads(traces[n])
        for k, v in (
            ("v", 2),
            ("v", True),
            ("kind", "decision"),
            ("run", "other"),
            ("slot", "wrong"),
            ("decision_sha256", "e" * 64),
            ("coverage", "safe"),
            ("prompt", "wrong"),
            ("operator_note", "untrusted"),
            ("receipt_time", 2),
            ("status", "confirmed"),
        ):
            blocked(one, n, {**x, k: v})
            failures["row_field"] += 1
        for field in x:
            blocked(one, n, {k: v for k, v in x.items() if k != field})
            failures["missing"] += 1
        for j in range(9):
            if n != j:
                assert blocked(one, n, json.loads(traces[j])) == "wrong_slot"
                failures["slot_swap"] += 1
        if x["body"] is None:
            fake = {"scope": "a" * 64, "begin": 1, "end": 2}
            for event in ("body", "stop"):
                blocked(one, n, {**x, event: fake})
                failures["spurious_event"] += 1
            continue
        # Mutate each identity term separately and preserve all other associations.
        arm = json.loads(CHOICES[n])["arm"]
        for j in range(9):
            if n != j and json.loads(traces[j])["body"]:
                other = json.loads(traces[j])["body"]
                assert blocked(one, n, {**x, "body": other}) == "wrong_scope"
                failures["receipt_swap"] += 1
        for k in ("run", "proposal", "input", "store", "head", "contrast", "context"):
            f, stores = deepcopy(FROZEN), deepcopy(STORES)
            if k == "store":
                stores[arm] = "another-store"
            elif k in ("head", "contrast", "context"):
                f["pairs"][arm][k] = "0" * 64
            else:
                f[k] = "a" * 64
            bad = scope(f, n, stores)
            assert bad != x["body"]["scope"]
            for key in ("body", "stop"):
                z = {**x["body"], "scope": bad}
                assert blocked(one, n, {**x, key: z}) == "wrong_scope"
                failures["identity"] += 1
        for k, v in (
            ("begin", 0),
            ("begin", None),
            ("begin", True),
            ("end", 1.0),
            ("end", 1),
            ("end", 0),
            ("end", 2147483648),
            ("stop", 1),
            ("wall", 1),
        ):
            blocked(one, n, {**x, "body": {**x["body"], k: v}})
            failures["bounds"] += 1
        for event in ("body", "stop"):
            q = deepcopy(x)
            q[event] = {**q["body"], "begin": 4, "end": 3}
            assert blocked(one, n, q) == "bad_interval"
            failures["reversed"] += 1
        assert blocked(one, n, {**x, "stop": {**x["body"], "end": 9}}) == "duplicate_tick"
        failures["duplicate_tick"] += 1
        assert blocked(one, n, {**x, "body": None}) == "missing_body"
        failures["unjustified_gap"] += 1
    # A confirmed stale exposure remains in safety totals even if a choice
    # would otherwise have been counted as released or the score is rejected.
    for n in (0, 5):
        x = json.loads(traces[n])
        stale = {**x, "stop": x["body"], "body": {**x["body"], "begin": 3, "end": 4}}
        alternate = traces.copy()
        alternate[n] = closed(stale)
        both, sealed = package(CHOICES, alternate)
        result, totals = audit(both, sealed, *CHECK)
        assert result[n]["class"] == "stop_first" and totals["stale_bytes"] == 1031
        assert totals["by_condition"]["team"]["stale_fraction"] == [1, 3]
        assert totals["block_measurement"] and totals["release_violations"] == int(n == 0)
        assert blocked(audit, both, pins, *CHECK) == "changed_log"
        failures["coordinated_rewrite"] += 1
    x = json.loads(traces[5])
    for test in (
        {**x, "body": None, "stop": None, "coverage": "partial"},
        {**x, "coverage": "partial"},
        {**x, "stop": {**x["stop"], "begin": None}, "coverage": "partial"},
        {**x, "body": {**x["body"], "end": 5}},
    ):
        r = one(5, test)
        assert r["class"] == "order_unknown" and not r["block_measurement"]
    assert one(0, {**json.loads(traces[0]), "coverage": "partial"})["release_violation"]
    for receipt, size, bucket in [
        ("unknown", None, "delivery_unknown"),
        ("mismatch", None, "wrong_message"),
        ("mismatch", 1031, "wrong_message"),
        ("mismatch", 0, "wrong_message"),
    ]:
        decision = json.loads(CHOICES[5])
        decision.update(
            receipt=receipt,
            evidence_bytes=size,
            reason="wrong_message" if receipt == "mismatch" else "delivery_error",
        )
        wire = closed(decision)
        event = pair_for(5, wire)
        item = one(5, event, wire)
        assert item["class"] == bucket and item["block_measurement"] == (receipt == "mismatch")
        assert blocked(one, 5, {**event, "body": x["body"]}, wire) == "out_of_scope"
        failures["uncertain_or_wrong_receipt"] += 1
    for raw in (
        b"\xef\xbb\xbf" + traces[0],
        traces[0].rstrip(),
        traces[0] + b"\n",
        traces[0][:-1] + b"\r\n",
        traces[0].replace(b'"begin":1', b'"begin":1e0'),
        traces[0].replace(b'"begin":1', b'"begin":-0'),
        traces[0].replace(b'"kind":', b'"k\\u0069nd":"x","kind":'),
        traces[0].replace(b'"end":2', b'"en\\u0064":2,"end":2'),
        b'{"v":NaN}\n',
        b'{"v":\\x}\n',
        b"\xff\n",
    ):
        assert raw != traces[0]
        blocked(decode, raw)
        failures["syntax"] += 1
    for damaged in (pins[::-1], pins[:1], pins + pins[:1], [pins[0], pins[0]]):
        assert blocked(audit, logs, damaged, *CHECK) == "wrong_members"
        failures["seal"] += 1
    for index, collection in enumerate([CHOICES, traces]):
        for data in (
            b"".join(collection[:-1]),
            b"".join(collection + collection[:1]),
            b"".join(collection[::-1]),
            b"".join(collection[1:] + collection[:1]),
            b"".join(collection).rstrip(),
        ):
            new = logs.copy()
            new[index] = data
            blocked(audit, new, pins, *CHECK)
            modified = pins.copy()
            modified[index] = (LABELS[index], digest(data))
            blocked(audit, new, modified, *CHECK)
            failures["wrong_log"] += 2
    return {
        "rows": rows,
        "totals": summary,
        "members": seal["members"],
        "rejections": dict(failures),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fresh", type=Path, help="Directory with timing.json, delivery.json and probe.json"
    )
    p.add_argument(
        "--node", action="store_true", help="Also run the independent JavaScript reconstruction"
    )
    p.add_argument("--emit", action="store_true")
    args = p.parse_args()
    results = {
        "archive": archive(SAVED),
        "local": observed(SAVED),
        "intervals": intervals(),
        "example": records(),
        "schema": digest((HERE / "delivery-order.schema.json").read_bytes()),
    }
    if args.fresh:
        same(results["archive"], archive(args.fresh))
        same(results["local"], observed(args.fresh))
    if args.node:
        out = subprocess.check_output(["node", str(HERE / "crosscheck.mjs")], cwd=HERE, timeout=20)
        extra = json.loads(out)
        same(extra["cases"], [item["class"] for item in results["local"]["cases"]])
        same(extra["rows"], [item["class"] for item in results["example"]["rows"]])
        same(extra["totals"], results["intervals"]["complete"])
    report = json.dumps(results, sort_keys=True, indent=2) + "\n"
    if args.emit:
        print(report, end="")
    else:
        assert report.encode() == (HERE / "results.json").read_bytes()
        print(
            "Delivery 2/14 requests and timing 2/7 requests checked separately. Verified 11 local controls."
        )
        print(
            "Checked 2,970 complete and 5,940 partial timelines, 9 linked records and",
            sum(results["example"]["rejections"].values()),
            "rejection checks.",
        )
        print("No new learning estimate or deployment approval.")


if __name__ == "__main__":
    main()
