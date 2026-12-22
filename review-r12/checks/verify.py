"""Offline check of the disposable example. No checkout, builds, server or model needed."""

import argparse
import hashlib
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "lesson-transfer"
RESULTS = HERE.parents[1] / "lessons/results"
SUBJECT = "21d0a92f32748e263646e64510c9d703c63ad8b1"
TREE = "bc60aa44ba511a918d47870761f929922ae5a820"
HOST = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
HOST_TREE = "ab0a166d219f9a5c5966278f82510b18f111fbb1"
RUNNER = "0ceff4caa3ebef8464da4bccc0d55f894953a8b94fed6466059a309ad91b40f0"
READER = "78cce5a20e6b74e5bb0a24566bd03a8f28b1210b8b746cfa0646d5b68169727a"
MODEL = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
STANDARD = "2daa9e7d56ee2f8baab4f68aa74f6f4f194ed4cf89b3d916f2eefaa06db5d5af"
INFERRED = "5d63684dab6b950c8ffc686d2fc47b1d0b5b675ff8e0949bb204a3ab664d3bbe"
KEYS = [
    "continuity",
    "local_root",
    "owner_edit",
    "same_name",
    "absent_root",
    "finder",
    "host",
    "inferred_project",
]
CHECKS = {key: STANDARD for key in KEYS} | {"inferred_project": INFERRED}
SUITES = ["compatibility", "capture", "delivery", "timing", "handoff"]
CONTROLS = [
    "historical_id",
    "abbreviation",
    "wrong_id",
    "dirty_checkout",
    "swapped_digests",
    "restored_history",
    "archived_report",
]
FAULTS = [
    "wrong_key",
    "absent_id",
    "bad_id",
    "short_id",
    "null_id",
    "missing_with_id",
    "invalid_status",
    "ready",
    "override",
    "text",
    "boolean",
    "nonzero",
    "bad_count",
    "duplicate",
    "error",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha((json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode())


def unique(pairs):
    assert len(pairs) == len(dict(pairs))
    return dict(pairs)


def read(p):
    return json.loads(p.read_bytes(), object_pairs_hook=unique)


def valid_id(value, n=64):
    assert isinstance(value, str) and re.fullmatch(r"[0-9a-f]{" + str(n) + "}", value)
    return value


def date(value):
    t = datetime.fromisoformat(value)
    assert t.utcoffset() == timedelta(0)
    return t


def as_int(v):
    assert type(v) is int and v >= 0
    return v


def events(row):
    start, end = date(row["started"]), date(row["finished"])
    for event in row["events"]:
        assert start <= date(event["start"]) <= date(event["end"]) <= end
        start = date(event["end"])


def compatibility(row):
    assert row["runner"] == RUNNER
    wanted = read(RESULTS / "builds.json")
    for key, count in [("default", 627), ("feature", 649)]:
        names = wanted["tests"][key]
        assert row[key] == {"count": count, "names": sha(("\n".join(names) + "\n").encode())}
        assert len(names) == count
    for name in ["tree-ring", "tree-ring-lessons"]:
        valid_id(row["binaries"][name])
    assert [e["case"] for e in row["events"]] == [
        "format",
        "whitespace",
        "working_tree",
        "plugin",
        "build",
        "default",
        "feature",
        "clippy",
    ]
    assert all(as_int(e["exit"]) == 0 for e in row["events"])
    assert [e["command"] for e in row["events"]] == [
        v.split()
        for v in [
            "cargo fmt --all -- --check",
            "git diff --check HEAD^ HEAD",
            "git diff --check",
            "python3 -B scripts/validate-plugin-packages.py",
            "cargo build --locked -p tree-ring-memory-cli --features repository-lessons --bin tree-ring --bin tree-ring-lessons",
            "cargo test --workspace --locked",
            "cargo test --workspace --locked --features repository-lessons",
            "cargo clippy --workspace --locked --all-targets --features repository-lessons",
        ]
    ]
    assert [w[0] for w in row["warnings"]] == ["this `if` statement can be collapsed"] + [
        "unnecessary use of `clone` to create a slice from a reference"
    ] * 5
    assert [w[1] for w in row["warnings"]] == [
        "crates/tree-ring-memory-sqlite/src/" + k
        for k in [
            "search.rs:120:5",
            "lib.rs:3062:40",
            "lib.rs:3067:28",
            "lib.rs:3068:28",
            "lib.rs:3091:56",
            "lib.rs:3100:34",
        ]
    ]


def identity(row, name, baseline):
    assert row["suite"] == name and row["subject"] == SUBJECT and row["tree"] == TREE
    valid_id(row["run"], 32)
    events(row)
    scripts = ["subject", "compatibility" if name == "compatibility" else "test_amended"]
    scripts += {
        "compatibility": [],
        "capture": ["capture_cases", "observe_runner"],
        "delivery": ["reader_cases"],
        "timing": ["reader_cases"],
        "handoff": ["reader_cases", "handoff_cases"],
    }[name]
    assert row["tools"] == {s + ".py": sha((TOOLS / (s + ".py")).read_bytes()) for s in scripts}
    if name == "compatibility":
        return compatibility(row)
    assert row["version"] == 1 and row["host"] == HOST and row["controls"] == CONTROLS
    assert row["model"] == (None if name == "capture" else MODEL)
    assert row["changes"] == baseline[name]
    expected = [(SUBJECT, TREE)]
    for change in row["changes"]:
        assert change["parent"] == expected[-1][0]
        valid_id(change["sha256"])
        expected.append((valid_id(change["child"], 40), valid_id(change["tree"], 40)))
    if len(expected) > 1:
        expected.append((SUBJECT, TREE))
    assert [(b["revision"], b["tree"]) for b in row["builds"]] == expected
    starts = []
    for b in row["builds"]:
        assert b["runner"] == RUNNER and b["reader"] == READER and b["checks"] == CHECKS
        assert b["host"] == HOST and b["host_tree"] == HOST_TREE
        assert valid_id(b["cli"]) != valid_id(b["ledger"])
        starts.append(date(b["built"]))
    assert date(row["started"]) <= starts[0] and starts == sorted(set(starts))
    starts.append(date(row["finished"]))
    subs = [as_int(e["subject"]) for e in row["events"]]
    assert subs == sorted(subs) and set(subs) == set(range(len(expected)))
    for e, i in zip(row["events"], subs, strict=True):
        assert starts[i] <= date(e["start"]) <= date(e["end"]) <= starts[i + 1]


def evidence(item, event, revision=SUBJECT, probe=STANDARD):
    assert item["revision"] == revision and item["probe"] == probe
    assert date(event["start"]) <= date(item["at"]) <= date(event["end"])
    assert len({valid_id(item[k]) for k in ("report", "proof", "trial")}) == 3


def capture(row):
    data = row["result"]
    assert data["limits"] == {
        "scan_at_limit": 256,
        "series": 257,
        "history_at_limit": 512,
        "attempts": 513,
        "scan_overflow": {"exit": 2, "partial_bytes": 0},
        "history_overflow": {"exit": 2, "partial_bytes": 0},
    }
    assert (
        data["successor"] == ["pending_review", "ready"] and data["lost_first_write"] == "refused"
    )
    assert data["scripted_host_checks"] == 3
    names = ["seed", "direct-single", "direct-all", "traced-single", "traced-all"]
    bad = [(f"invalid-{f}-{p}", f, p, KEYS[0]) for f in FAULTS for p in (1, 2)]
    bad += [
        ("later-1", "error", 1, KEYS[1]),
        ("later-2", "error", 2, KEYS[1]),
        ("same-id-stop", "suspend", 2, KEYS[1]),
        ("first-insertion", "insert", 2, KEYS[3]),
    ]
    labels = names + [e[0] for e in bad]
    assert [v["run"] for v in data["runs"]] == labels
    assert [v["case"] for v in row["events"]] == [
        names[0],
        "listing-thresholds",
        *labels[1:],
        "lost-first-write",
        "approve-successor",
    ]
    emitted = {(v["run"], v["key"]): v for v in data["evidence"]}
    assert len(emitted) == len(data["evidence"]) == 26
    assert len({v["report"] for v in emitted.values()}) == 26
    before = [valid_id(emitted["direct-all", k]["previous"]) for k in KEYS[:3]]
    assert len(set(before)) == 3
    prior = dict(zip(KEYS, before + [None] * 5, strict=True))
    status = dict(zip(KEYS, ["expired", "over_budget", "suspended"] + ["missing"] * 5, strict=True))
    event = {e["case"]: e for e in row["events"]}
    for idx, v in enumerate(data["runs"]):
        tag = v["run"]
        fault, pos, target = bad[idx - 5][1:] if idx >= 5 else (None, None, None)
        assert (v["fault"], v["position"], v["target"]) == (fault, pos, target)
        assert v["published"] is (not fault) and as_int(v["exit"]) == (73 if fault else 0)
        assert v["store"] is (tag != "seed") and v["direct"] is (idx in (1, 2))
        all_keys = idx in (0, 2, 4, 35, 36)
        assert v["case"] == ("all" if all_keys else target or KEYS[0])
        keys = KEYS if all_keys else [v["case"]]
        trace = [["capture", keys]]
        for key in keys:
            ident = prior[key] if v["store"] else None
            if not fault:
                item = emitted.pop((tag, key))
                assert item["previous"] == ident
                evidence(item, event[tag], probe=CHECKS[key])
            lookup = ["read", key, status[key], ident, 0]
            if v["store"]:
                trace.append(lookup)
            if key == target and pos == 1:
                break
            trace.append(["observe", key])
            if fault in ("suspend", "insert"):
                trace.append(["intervening", fault, key])
                if fault == "suspend":
                    lookup = ["read", key, "suspended", ident, 0]
                else:
                    new = valid_id(v["events"][-2][3])
                    assert ident is None and new not in before
                    lookup = ["read", key, "pending_review", new, 0]
            if v["store"]:
                trace.append(lookup)
            if key == target and pos == 2:
                break
            trace.append(["draft", key, ident])
        if fault:
            kind = "unusable predecessor"
            if fault in ("wrong_key", "text", "nonzero", "boolean", "bad_count"):
                kind = "invalid predecessor response"
            kind = {
                "insert": "predecessor changed during capture",
                "suspend": "predecessor changed during capture",
                "duplicate": "duplicate response field",
                "error": "test read failure",
            }.get(fault, kind)
            trace.append(["rejected", kind])
        assert v["events"] == ([] if v["direct"] else trace)
        for action in v["events"]:
            if action[0] == "read":
                assert as_int(action[-1]) == 0
    assert not emitted


def trial_check(turn, n, shown):
    seq = ["request", "receipt", "entry", "returned"] if n else []
    if turn["stage"] == "Stop after receipt":
        seq.insert(2, "stop")
    elif turn["stage"] == "Stop between reads":
        seq = ["stop"]
    assert turn["events"] == seq and turn["shown"] is shown
    assert all(as_int(turn[k]) == n for k in ("calls", "requests", "receipts"))
    if n:
        assert as_int(turn["tokens"]) + 1 <= as_int(turn["limit"]) <= 2048
        assert 0 < as_int(turn["bytes"]) <= 6000 and as_int(turn["generated"]) <= 1
    else:
        assert turn["tokens"] is None and turn["generated"] is None
        assert as_int(turn["bytes"]) == 0


def finder(row):
    delivery = row["suite"] == "delivery"
    data = row["result"]
    archived = read(RESULTS / ("quote_delivery.json" if delivery else "quote_inflight.json"))
    turns = data["turns"]
    assert len(turns) == (14 if delivery else 7)
    assert len(row["events"]) == (18 if delivery else 17)
    stages = [t["stage"] for t in turns]
    assert [e["case"] for e in row["events"] if e["case"] in stages] == stages
    events = {e["case"]: e for e in row["events"]}
    assert len(events) == len(row["events"])
    earlier, later = data["evidence"]
    for info, tag in zip((earlier, later), ("before", "after"), strict=True):
        evidence(info, events["measure-" + tag])
        valid_id(info["filing"])
        valid_id(info["id"])
    assert earlier["id"] != later["id"] and earlier["previous"] is None
    assert later["previous"] == earlier["id"]
    assert date(earlier["at"]) < date(later["at"])
    for i, (turn, arch) in enumerate(zip(turns, archived["turns"], strict=True)):
        assert turn["stage"] == arch["stage"] and turn["status"] == arch["status"]
        assert turn["selection"] == arch.get("selection", "current")
        assert turn["fixture"] is (delivery and 4 <= i <= 6)
        n = arch["provider_requests" if delivery else "requests"]
        trial_check(turn, n, arch.get("shown", arch["status"] == "ready"))
        index = 1 if delivery and 7 <= i <= 9 else 2 if delivery and i >= 10 else 0
        assert events[turn["stage"]]["subject"] == index
        assert turn["revision"] == row["builds"][index]["revision"]
        if n:
            assert turn["bytes"] == 386 and turn["tokens"] == 203
        if delivery and i in (0, 13):
            if not i:
                assert turn["trial"] is None
            else:
                assert valid_id(turn["trial"]) != later["id"]
        else:
            assert turn["trial"] == (earlier if i < (11 if delivery else 5) else later)["id"]
    if delivery:
        return
    assert (
        data["message"]
        == "The final check found different evidence. Discard the answer and recheck before reuse."
    )
    assert [t["limit"] for t in turns] == [1, 203, 204, 2048, 2048, 2048, 2048]
    assert [t["needed"] for t in turns] == [204, 204, None, None, None, None, None]
    control = data["boundary_evidence"]
    evidence(control, events["measure-boundary"])
    assert control["previous"] is None and valid_id(control["id"]) not in (
        earlier["id"],
        later["id"],
    )
    limits = data["limits"]
    assert [(v["boundary"], v["size"]) for v in limits] == [
        ("bytes", 6000),
        ("bytes", 6001),
        ("tokens", 2047),
        ("tokens", 2048),
    ]
    assert [v["needed"] for v in limits] == [204, None, None, 2049]
    assert [v["limit"] for v in limits] == [1, 1, 2048, 2048]
    for i, v in enumerate(limits):
        assert v["trial"] == control["id"] and v["fixture"] is True and v["revision"] == SUBJECT
        assert (
            v["status"]
            in [
                ("token_budget",),
                ("invalid_envelope",),
                ("ready", "no_selection"),
                ("token_budget",),
            ][i]
        )
        trial_check(v, int(i == 2), v["status"] == "ready")
    assert limits[2]["tokens"] == 2047


WRITER = "d3c93795209a7d6725084acfb6433c30422966b6d71353c8fb50667aadf115b1"
FIELDS = [
    "lesson",
    "previous",
    "by",
    "revision",
    "observed_at",
    "host_revision",
    "watch",
    "check",
    "receipt",
    "source",
    "outcome",
    "tried",
    "observed",
    "why",
    "basis",
    "guidance",
    "review_days",
    "retain_days",
]


def utc(value):
    # Match chrono's UTC spelling with milliseconds or microseconds as needed.
    stamp = date(value)
    unit = (
        "seconds"
        if not stamp.microsecond
        else "milliseconds"
        if stamp.microsecond % 1000 == 0
        else "microseconds"
    )
    return stamp.isoformat(timespec=unit).replace("+00:00", "Z")


def trial_id(body, proof):
    # Rust declaration order and BTreeMap ordering, independent of JSON file layout.
    assert set(body) == set(FIELDS)
    trial = {k: body[k] for k in FIELDS}
    trial["observed_at"] = utc(trial["observed_at"])
    observation = {
        "trial": trial,
        "inputs": dict(sorted(proof["inputs"].items())),
        "probe": proof["probe"],
        "measurement": proof["measurement"],
    }
    return sha(
        json.dumps(
            ["repository-lesson-v1", observation], separators=(",", ":"), ensure_ascii=False
        ).encode()
    )


def writer_record(info, build, event, expected, status, previous):
    report = info["report"]
    proof = info["proof"]
    trial = info["draft"]
    refs = info["digests"]
    assert info["before"] == status and trial["previous"] == previous
    evidence(refs, event, build["revision"], WRITER)
    assert refs["report"] == proof["report"] == digest(report)
    assert refs["proof"] == trial["receipt"] == digest(proof)
    assert refs["trial"] == digest(trial)
    assert report["observed_at"] == trial["observed_at"] == proof["observed_at"] == refs["at"]
    assert report["revision"] == proof["revision"] == trial["revision"] == build["revision"]
    assert report["binary"] == build["cli"] and report["probe"] == proof["probe"] == WRITER
    assert report["case"] == trial["lesson"] == proof["lesson"] == "writer_boundaries"
    assert report["host_revision"] is proof["host_revision"] is trial["host_revision"] is None
    assert trial["outcome"] == proof["outcome"] == expected
    assert (
        trial["basis"] == "unknown"
        and trial["why"] is None
        and bool(trial["guidance"]) == (expected == "worked")
    )
    assert set(trial["watch"]) == set(proof["inputs"])
    assert all(re.fullmatch("100644 [0-9a-f]{40}", v) for v in proof["inputs"].values())
    assert report["observed"] == proof["measurement"]
    if expected == "inconclusive":
        assert (
            report["ok"] is None
            and report["observed"] == "probe_unavailable"
            and report["tests"] == []
        )
        assert info["filing"] == "refused"
        return
    ok = expected == "worked"
    assert report["ok"] is ok and report["observed"] == ("all_passed" if ok else "missed_explicit")
    assert (
        report["tests"]
        == [
            {
                "passed": {"explicit": ok, "implicit": True, "decoy": True},
                "measurements": {
                    "explicit": {"label": "Willow-A" if ok else "Willow_A", "visible": ok},
                    "implicit": {"label": "Willow-A", "visible": True},
                    "decoy": {"label": "Other-B" if ok else "Other_B", "visible": False},
                },
            }
        ]
        * 2
    )


def filing(info, key, record, previous, contrast=None, refusal=False, explanation=False):
    body = record["body"]
    assert record["file"] == digest(body)
    assert valid_id(record["id"]) == trial_id(body, info["proof"]) != previous
    change = dict(info["draft"], previous=previous, source=key + "/report.json")
    if explanation:
        assert body["why"] and "Willow_A" in body["why"] and "Willow-A" in body["why"]
        change.update(basis="controlled_test", why=body["why"])
    if body["outcome"] == "failed" and not refusal:
        assert "explicit" in body["guidance"] and "Willow-A" in body["guidance"]
        change["guidance"] = body["guidance"]
    assert change == body and record["pending"] == "pending_review"
    if refusal:
        assert record["review"] == "refused" and "approved" not in record
        return
    assert record["contrast"] == contrast and record["review"] == "ready"
    assert date(body["observed_at"]) <= date(record["approved"]) < date(record["due"])
    assert date(record["due"]) == date(body["observed_at"]) + timedelta(days=body["review_days"])


def quote(item, record, when):
    field = item["field"]
    source = record["body"]
    assert field in ("observed", "tried", "why") and (field != "why" or when == "current")
    expected = {
        "time": when,
        "field": field,
        "quote": source[field],
        "id": record["id"],
        "revision": source["revision"],
        "host_revision": None,
        "source": source["source"],
        "observed_at": utc(source["observed_at"]),
    }
    if field != "observed":
        expected["observed"] = source["observed"]
    if field == "why":
        expected["basis"] = source["basis"]
    assert item == expected and item["quote"]


def handoff(row):
    res = row["result"]
    assert len(row["events"]) == 28
    events = {e["case"]: e for e in row["events"]}
    stages = res["stages"] + [res["final"]]
    assert [s["name"] for s in stages] == [
        "baseline",
        "documentation",
        "edited",
        "restored",
        "final",
    ]
    before = ["missing", "recheck_revision", "changed_inputs", "changed_inputs", "missing"]
    builds = row["builds"]
    assert builds[1]["tree"] == builds[3]["tree"] and builds[1]["revision"] != builds[3]["revision"]
    assert builds[2]["cli"] != builds[3]["cli"]
    records = [s["filing"] for s in stages]
    ids = [r["id"] for r in records]
    for i, info in enumerate(stages):
        prior = None if i in (0, 4) else ids[i - 1]
        event = events[info["name"]]
        assert event["subject"] == i
        writer_record(info, builds[i], event, "failed" if i == 2 else "worked", before[i], prior)
        filing(info, info["name"], records[i], prior, prior if i in (2, 3) else None)
    base = res["correction"]
    rejected, corrected = base["initial"], base["corrected"]
    writer_record(base, builds[2], events["failure-without-guidance"], "failed", "missing", None)
    filing(base, "uncorrected", rejected, None, refusal=True)
    filing(base, "uncorrected", corrected, rejected["id"])
    writer_record(
        res["inconclusive"],
        builds[2],
        events["inconclusive-with-guidance"],
        "inconclusive",
        "ready",
        corrected["id"],
    )
    new = res["explained"]
    filing(stages[3], "restored", new, ids[3], ids[2], explanation=True)
    assert new["due"] == records[3]["due"] and date(new["approved"]) > date(records[3]["approved"])
    assert len({*ids, rejected["id"], corrected["id"], new["id"]}) == 8
    assert res["abstention"] == "D yielded no fields"
    assert res["stop"]["trial"] == new["id"] and res["stop"]["status"] == "suspended"
    trial_check(res["stop"], 0, False)
    plan = [("show", "current", "why", "missing_field")]
    for when in ("current", "past", "both"):
        for f in ("observed", "tried", "why"):
            plan.append(
                ("show", when, f, "missing_field" if when != "current" and f == "why" else "ready")
            )
        plan.append(("ask", when, None, "select"))
    plan.extend(
        [
            ("ask", "current", None, "suspended"),
            ("show", "current", "observed", "ready"),
            ("show", "past", "observed", "no_reviewed_contrast"),
            ("ask", "current", None, "select"),
        ]
    )
    for i, (item, spec) in enumerate(zip(res["displays"], plan, strict=True)):
        action, period, field, want = spec
        assert (item["action"], item["time"], item["field"]) == (action, period, field)
        assert item["revision"] == builds[4 if i >= 14 else 3]["revision"]
        assert as_int(item["calls"]) == int(want == "select")
        if want == "select":
            assert item["status"] in ("ready", "no_selection")
            assert 0 < as_int(item["tokens"]) < 2048 and 0 < as_int(item["bytes"]) <= 6000
        else:
            assert item["status"] == want and item["tokens"] is None and not item["bytes"]
        answers = item["quotes"]
        if item["status"] != "ready":
            assert answers == []
            continue
        assert len(answers) == (2 if period == "both" else 1)
        assert len({a["field"] for a in answers}) == 1
        if field:
            assert answers[0]["field"] == field
        if period != "past":
            quote(answers[0], records[4] if i >= 14 else new, "current")
        if period != "current":
            quote(answers[-1], records[2], "historical_observation_only")


def verify(bundle):
    assert (
        sha((HERE / "subject.patch").read_bytes())
        == "30c11773bbf2f542a94c9ff174b7c82376cbfb7021c612e35b54a90bd7c4ce43"
    )
    assert (
        sha((HERE / "transitions.json").read_bytes())
        == "5520ee197955ddf9d59ce191a1fe9282d62e33b83dff7696ed885a188973c759"
    )
    changes = read(HERE / "transitions.json")
    assert len({bundle[name]["run"] for name in SUITES}) == 5
    for name in SUITES:
        identity(bundle[name], name, changes)
    capture(bundle["capture"])
    finder(bundle["delivery"])
    finder(bundle["timing"])
    handoff(bundle["handoff"])
    paired = bundle["delivery"]["result"]["evidence"] + bundle["timing"]["result"]["evidence"]
    assert len({v["id"] for v in paired + [bundle["timing"]["result"]["boundary_evidence"]]}) == 5


def tamper(bundle):
    changes = [
        ("capture.result.limits.scan_overflow.partial_bytes", 10),
        ("capture.result.runs.4.events.1.4", False),
        ("capture.result.runs.35.published", True),
        ("capture.result.runs.5.events.1.1", "other"),
        ("capture.result.runs.37.events.4.2", "over_budget"),
        ("capture.result.runs.38.events.4.3", None),
        ("capture.result.evidence.8.previous", None),
        ("delivery.subject", "3ad0746213952b8d98fb5f0e093b47f9cb843025"),
        ("delivery.builds.1.revision", SUBJECT),
        ("delivery.result.turns.2.receipts", 0),
        ("timing.result.turns.5.shown", True),
        ("timing.result.turns.5.events.1", "stop"),
        ("timing.result.limits.3.requests", 1),
        ("timing.result.limits.2.tokens", 2048),
        ("handoff.result.stages.2.report.tests.1.passed.explicit", True),
        ("handoff.result.stages.2.proof.report", "0" * 64),
        ("handoff.result.explained.id", "f" * 64),
        ("handoff.result.displays.5.quotes.0.quote", "Altered"),
        ("handoff.result.final.before", "ready"),
        ("handoff.result.stop.calls", 1),
        ("compatibility.feature.count", 627),
    ]
    for path, value in changes:
        parts = [int(k) if k.isdecimal() else k for k in path.split(".")]
        obj = bundle
        for k in parts[:-1]:
            obj = obj[k]
        key = parts[-1]
        old = obj[key]
        assert type(old) != type(value) or old != value, path
        obj[key] = value
        try:
            verify(bundle)
        except AssertionError:
            pass
        else:
            raise AssertionError("unexpected acceptance of " + path)
        finally:
            obj[key] = old
    return len(changes)


def load(folder):
    return {k: read(folder / (k + ".json")) for k in SUITES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fresh", type=Path, help="verify another complete example run alongside the recorded one"
    )
    args = parser.parse_args()
    stored = load(HERE / "observed")
    verify(stored)
    candidate = stored
    if args.fresh:
        candidate = load(args.fresh)
        verify(candidate)
        assert {v["run"] for v in stored.values()}.isdisjoint(v["run"] for v in candidate.values())
        for key in ("capture", "delivery", "timing"):
            assert {r["report"] for r in candidate[key]["result"]["evidence"]}.isdisjoint(
                r["report"] for r in stored[key]["result"]["evidence"]
            )
        assert {r["filing"]["id"] for r in candidate["handoff"]["result"]["stages"]}.isdisjoint(
            r["filing"]["id"] for r in stored["handoff"]["result"]["stages"]
        )
    n = tamper(candidate)
    verify(candidate)
    print(
        "Verified 627 / 649 tests and six existing warnings, 39 capture calls, 14 delivery and 7 timing cases."
    )
    print("Verified 4 boundary cases, Writer citations, filing IDs, holds and operator quotes.")
    print(n, "altered results rejected.")
    if args.fresh:
        print("Fresh run IDs, reports and Writer trials differ from the saved example.")


if __name__ == "__main__":
    main()
