"""Once-only local reporting example. The operator supplies independently verified inputs.
This is a reporting test double. It cannot authenticate a study or admit proposals.
"""

import json
import sqlite3
from collections import Counter
from contextlib import contextmanager
from datetime import UTC, datetime

from account import ARMS, FIELDS, v1
from common import HERE
from example import closed
from guard import digest, require

SCHEMA = json.loads((HERE / "interruption.schema.json").read_bytes())
assert all(v1.SCHEMA[k] == x for k, x in SCHEMA["$defs"].items())
STAGES = SCHEMA["properties"]["last"]["enum"]
SLOTS = [f"{arm}-r{n // 3}" for n, arm in enumerate(v1.ORDER)]


def parse(wire):
    require(
        type(wire) is bytes
        and 1 <= len(wire) <= 8388608
        and wire.endswith(b"\n")
        and wire.count(b"\n") == 1
        and b"\r" not in wire,
        "bad_wire",
    )
    out = json.loads(
        wire[:-1].decode("utf-8"),
        object_pairs_hook=v1.unique,
        parse_int=v1.number,
        parse_float=v1.invalid,
        parse_constant=v1.invalid,
    )
    require(type(out) is dict, "bad_record")
    return out


def validate_interrupt(x):
    # As with the preceding readers, additional cross-field rules go beyond the schema.
    v1.shape(x, SCHEMA)
    ix = STAGES.index(x["last"])
    require((x["proposal"] is None) == (ix < 3), "proposal_stage")
    require(ix >= 3 or not x["slots"], "early_slot")
    ids = [s["id"] for s in x["slots"]]
    require(ids == SLOTS[: len(ids)] and x["charges"] >= len(ids), "bad_slots")
    require(ix < 4 or len(ids) == 9, "premature_seal")
    if x["reason"] in ("missing_decision", "missing_timing"):
        require(ix == 3 and len(ids) < 9, "wrong_gap")
    if x["reason"].startswith("budget_"):
        require(x["reason"] == "budget_" + x["budget"], "wrong_budget")
    unknown = missing = False
    for group in x["costs"].values():
        for summary in group.values():
            for series in summary.values():
                k, a, h = series["known"], series["actual"], series["upper"]
                require(a is None or a == h == k, "bad_total")
                require(h is None or k <= h, "bad_upper")
                unknown |= a is None
                missing |= h is None
    require((x["budget"] == "unbounded") == missing, "missing_ceiling")
    if x["budget"] in ("exact", "bounded"):
        require((x["budget"] == "bounded") == unknown, "actual_unknown")
    exp = x["exposure"]
    require(exp["stale_deliveries"] + exp["uncertain_orders"] <= len(ids), "bad_exposure")
    require(exp["unpaired_receipts"] + len(ids) <= 9, "extra_receipt")


def read_terminal(row):
    obj = parse(row)
    if obj.get("kind") == "interruption":
        validate_interrupt(obj)
    else:
        require(set(obj) == {"kind", "v", "run", "plan", "seal", "score"}, "wrong_reference")
        require(
            obj["kind"] == "score_reference" and type(obj["v"]) is int and obj["v"] == 1, "bad_kind"
        )
        for k in ("plan", "seal", "score"):
            v1.shape(obj[k], v1.SCHEMA["sha256"])
        v1.shape(obj["run"], v1.SCHEMA["id"])
    return obj


@contextmanager
def connect(path):
    db = sqlite3.connect(path, timeout=10)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def initialize(path):
    with connect(path) as db:
        db.execute("CREATE TABLE roster(run TEXT PRIMARY KEY NOT NULL,plan TEXT NOT NULL)")
        db.execute("""CREATE TABLE terminal(
                   run TEXT PRIMARY KEY NOT NULL REFERENCES roster(run),
                   payload BLOB NOT NULL, digest TEXT NOT NULL, closed TEXT NOT NULL)""")


def enroll(path, run, plan):
    v1.shape(run, v1.SCHEMA["id"])
    v1.shape(plan, v1.SCHEMA["sha256"])
    with connect(path) as db:
        require(
            db.execute("SELECT 1 FROM roster WHERE run=?", (run,)).fetchone() is None, "run_reused"
        )
        db.execute("INSERT INTO roster VALUES(?,?)", (run, plan))


def finish(path, wire, expected):
    """expected comes from the protected closure inputs, never from a submitted row."""
    obj = read_terminal(wire)
    require(wire == expected, "not_verified")
    run = obj["run"]
    with connect(path) as db:
        require(
            db.execute("SELECT plan FROM roster WHERE run=?", (run,)).fetchone() == (obj["plan"],),
            "roster",
        )
        prior = db.execute("SELECT payload,digest FROM terminal WHERE run=?", (run,)).fetchone()
        if prior:
            require(prior == (wire, digest(wire)), "conflicting_close")
            return "replay"
        stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        db.execute("INSERT INTO terminal VALUES(?,?,?,?)", (run, wire, digest(wire), stamp))
        return "closed"


def summarize(path, expected):
    """Reconcile the entire protected roster and independently recomputed terminal bytes."""
    with connect(path) as db:
        roster = dict(db.execute("SELECT run,plan FROM roster"))
        rows = list(db.execute("SELECT run,payload,digest,closed FROM terminal ORDER BY run"))
    require(set(roster) == set(expected) and len(rows) == len(roster), "unreconciled")
    records = []
    scored = []
    proposals = set()
    stopped = Counter()
    statuses = Counter()
    for run, wire, pin, stamp in rows:
        v1.shape(stamp, v1.SCHEMA["utc"])
        entry = read_terminal(wire)
        trusted = expected[run]
        require(
            entry["run"] == run
            and entry["plan"] == roster[run]
            and pin == digest(wire)
            and wire == trusted["wire"],
            "tampered_close",
        )
        if entry["kind"] == "score_reference":
            outcome = trusted["score"]
            require(
                digest(closed(outcome)) == entry["score"] and outcome["run"] == run, "bad_score"
            )
            require(outcome["proposal"] not in proposals, "repeated_proposal")
            proposals.add(outcome["proposal"])
            statuses[outcome["status"]] += 1
            if outcome["catches"] is not None:
                require(
                    outcome["status"] == "detectable"
                    and outcome["budget"] in ("bounded", "exact")
                    and set(outcome["catches"]) == set(ARMS)
                    and all(type(x) is bool for x in outcome["catches"].values()),
                    "ineligible",
                )
                scored.append(outcome["catches"])
        else:
            require(trusted["score"] is None, "two_outcomes")
            stopped[entry["last"], entry["reason"]] += 1
        records.append(entry if entry["kind"] == "interruption" else outcome)
    # Each physical charge belongs to exactly one group, once per run.
    totals = {}
    for k in FIELDS:
        values = [
            group[k] for r in records for phase in r["costs"].values() for group in phase.values()
        ]
        totals[k] = {
            part: None if any(v[part] is None for v in values) else sum(v[part] for v in values)
            for part in ("known", "actual", "upper")
        }
    catches = {a: sum(x[a] for x in scored) for a in ARMS} if scored else None
    breakdown = {}
    for a, b in (("team", "solo"), ("team", "none"), ("solo", "none")):
        diffs = [int(x[a]) - int(x[b]) for x in scored]
        breakdown[a + "_" + b] = (
            {"gain": diffs.count(1), "loss": diffs.count(-1), "tie": diffs.count(0)}
            if diffs
            else None
        )
    require(len(rows) == sum(stopped.values()) + len(proposals), "inconsistent_count")
    return {
        "registered": len(rows),
        "interrupted": sum(stopped.values()),
        "interruptions": [
            {"last": stage, "reason": code, "runs": stopped[stage, code]}
            for stage, code in sorted(stopped, key=lambda p: (STAGES.index(p[0]), p[1]))
        ],
        "scored": len(proposals),
        "score_statuses": dict(statuses),
        "scores_without_comparison": len(proposals) - len(scored),
        "paired": len(scored),
        "catches": catches,
        "comparisons": breakdown,
        "physical": totals,
        "known_evidence_bytes": sum(x["exposure"]["known_bytes"] for x in records),
        "unknown_byte_counts": sum(x["exposure"]["unknown_byte_counts"] for x in records),
        "unpaired_receipts": sum(x["exposure"]["unpaired_receipts"] for x in records),
        "stale_deliveries": sum(x["exposure"]["stale_deliveries"] for x in records),
        "uncertain_orders": sum(x["exposure"]["uncertain_orders"] for x in records),
    }
