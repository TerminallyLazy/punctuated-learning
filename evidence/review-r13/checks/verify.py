"""Check public R13 records and failure controls offline, including a fresh run if supplied."""

import argparse
import copy
import importlib.util
import json
from datetime import timedelta
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions.")
HERE = Path(__file__).resolve().parent
R12 = HERE.parents[1] / "review-r12/checks"
spec = importlib.util.spec_from_file_location("r12_integrity", R12 / "verify.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
LEGACY = "997174eae2e1c316df3e00796e805f0177ade1e0"
LEGACY_TREE = "57fd3801fb41ae118160718021701a416ee90c85"
WRITER = "writer_boundaries"
KNOWN = r.read(R12 / "observed/handoff.json")
CAUTION = KNOWN["result"]["correction"]["corrected"]["body"]["guidance"]
CASES = ["inconclusive", "plugin_0101", "plugin_0190", "send", "before", "caution", "correction"]
SCRIPT = ["exercise.py", "commands.py", "meter.py"]


def sources(data):
    assert data["scripts"] == {s: r.sha((HERE / s).read_bytes()) for s in SCRIPT}
    assert data["subject"] == r.SUBJECT and data["model"] == r.MODEL and data["host"] == r.HOST
    assert (data["legacy"], data["legacy_tree"]) == (LEGACY, LEGACY_TREE)
    assert data["changes"] == KNOWN["changes"][:2]
    assert len(data["labels"]) == 3
    for i, b in enumerate(data["labels"]):
        original = KNOWN["builds"][i]
        for k in ("revision", "tree", "runner", "reader", "checks", "host", "host_tree"):
            assert b[k] == original[k]
        assert r.valid_id(b["cli"]) != r.valid_id(b["ledger"])
    r.events(data)
    stamps = [r.date(b["built"]) for b in data["labels"]] + [r.date(data["finished"])]
    assert stamps == sorted(set(stamps)) and r.date(data["started"]) <= stamps[0]
    assert [e["case"] for e in data["events"]] == CASES[:5] + [
        "new-revision",
        "changed-inputs",
    ] + CASES[5:]
    assert [e["subject"] for e in data["events"]] == [0] * 5 + [1, 2, 2, 2]
    for e in data["events"]:
        i = e["subject"]
        assert stamps[i] <= r.date(e["start"]) <= r.date(e["end"]) <= stamps[i + 1]
    assert [c["case"] for c in data["cases"]] == CASES
    return {e["case"]: e for e in data["events"]}


def probe(info, key, b, event, expected, status, prior):
    report, proof, draft, refs = [info[k] for k in ("report", "proof", "draft", "digests")]
    assert info["before"] == status and draft["previous"] == prior
    assert info["digests"]["report"] == proof["report"] == r.digest(report)
    assert refs["proof"] == draft["receipt"] == r.digest(proof)
    assert refs["trial"] == r.digest(draft)
    assert report["case"] == draft["lesson"] == proof["lesson"] == key
    assert report["binary"] == b["cli"] and proof["probe"] == report["probe"] == refs["probe"]
    assert report["revision"] == draft["revision"] == proof["revision"] == b["revision"]
    assert report["observed_at"] == draft["observed_at"] == proof["observed_at"] == refs["at"]
    assert draft["basis"] == "unknown" and draft["why"] is None
    assert draft["by"] == "fixture" and draft["review_days"] == 30 and draft["retain_days"] == 90
    assert draft["outcome"] == proof["outcome"] == expected and bool(draft["guidance"]) == (
        expected == "worked"
    )
    assert set(draft["watch"]) == set(proof["inputs"])
    assert report["observed"] == proof["measurement"]
    assert draft["check"] == proof["check"] == "trm." + key
    if key == WRITER:
        assert info.get("filing") is None
        if expected == "inconclusive":
            assert (
                report["tests"] == []
                and report["ok"] is None
                and report["observed"] == "probe_unavailable"
            )
            assert (
                report["host_revision"] is draft["host_revision"] is proof["host_revision"] is None
            )
            r.evidence(refs, event, b["revision"], r.WRITER)
        else:
            r.writer_record(info, b, event, expected, status, prior)
        return
    assert expected == "worked" and report["ok"] is True
    if key == "finder":
        host = None
        r.evidence(refs, event)
        assert report["observed"] == "regular_ignored"
        assert report["controls"] == ["clean_start", "metadata_preserved", "symlink_refused"]
    else:
        host, version = {"plugin_0101": (LEGACY, "0.10.1"), "plugin_0190": (r.HOST, "0.19.0")}[key]
        r.evidence(
            refs,
            event,
            r.SUBJECT,
            "ebd398aa917eb99024015ccc93d670483ccfc2c108008dfe12dd01d3fb36b1a7",
        )
        assert report["observed"] == "all_passed"
        assert (
            report["tests"]
            == [
                {
                    "passed": {"proof": True, "reply": True},
                    "measurements": {
                        "host": version,
                        "global_active": True,
                        "receipt": True,
                        "model_calls": 1,
                        "observed": "turn_and_global_receipt",
                        "ok": True,
                    },
                }
            ]
            * 2
        )
    assert report["host_revision"] == draft["host_revision"] == proof["host_revision"] == host


# Each step explicitly names its probe. No inferred approval from a pending state.
PLAN = {
    "inconclusive": [
        ("before-stop", "worked", "file approve stop"),
        ("no-controls", "inconclusive", "file reject invalid"),
        ("remeasured", "worked", "file approve"),
    ],
    "caution": [("regression", "failed", "file wrong receipt approve")],
    "correction": [("no-caution", "failed", "file reject correct stale approve")],
    "plugin_0101": [("capture-plugin_0101", "worked", "file approve")],
    "plugin_0190": [("capture-plugin_0190", "worked", "file approve")],
    "send": [("finder-test", "worked", "file approve")],
    "before": [("finder-stop", "worked", "file approve")],
}
REFUSALS = {
    "reject": "invalid lesson review",
    "invalid": "inconclusive trial cannot prescribe guidance",
    "wrong": "check the current attempt",
    "stale": "check the current attempt",
    "receipt": "receipt does not match",
}
FINDER_WHY = (
    "Receipt enumeration treated Finder metadata as a worker entry. "
    "The revised scan distinguishes a regular file from a link."
)


def history(case, build, event):
    name = case["case"]
    key = case["key"]
    assert key == {
        "plugin_0101": "plugin_0101",
        "plugin_0190": "plugin_0190",
        "send": "finder",
        "before": "finder",
    }.get(name, WRITER)
    assert set(case["probes"]) == {step[0] for step in PLAN[name]}
    chain = iter(case["events"])
    records = {}
    prior = None
    after = r.date(event["start"])
    status = "missing"
    for label, outcome, actions in PLAN[name]:
        info = case["probes"][label]
        probe(info, key, build, event, outcome, status, prior)
        t = r.date(info["draft"]["observed_at"])
        assert t > after
        after = t
        for action in actions.split():
            e = next(chain)
            assert e["probe"] == label
            op = (
                "record"
                if action in ("file", "correct", "invalid")
                else "suspend"
                if action == "stop"
                else "approve"
            )
            assert e["command"] == op
            if op == "record":
                expected = dict(info["draft"], source=label + "/report.json", previous=prior)
                if key == "finder":
                    expected.update(basis="source_report", why=FINDER_WHY)
                if name == "caution" or action in ("correct", "invalid"):
                    expected.update(guidance=CAUTION)
                assert expected == e["body"] and r.digest(expected) == e["file"]
                if action != "invalid":
                    assert e["result"] == "filed"
                    prior = r.trial_id(expected, info["proof"])
                    assert prior not in records
                    records[prior] = e
            assert prior == e["id"]
            current = records[prior]["body"]
            if action == "approve":
                assert e["result"] == "approved" and e["status"] == "ready"
                assert e["investigate"] == "no_comparable_reversal"
                assert (
                    0 < r.as_int(e["used_bytes"]) <= 6000 and e["guidance"] == current["guidance"]
                )
                assert e["guidance"] and current["outcome"] != "inconclusive"
                assert t <= r.date(e["approved"]) <= r.date(event["end"])
                assert r.date(e["due"]) == t + timedelta(days=30)
                assert r.date(e["expires"]) == t + timedelta(days=90)
                assert r.date(e["approved"]) < r.date(e["due"])
                after = r.date(e["approved"])
            else:
                assert r.as_int(e["used_bytes"]) == 0 and "guidance" not in e
                assert e["status"] == ("suspended" if action == "stop" else "pending_review")
            status = e["status"]
            if action == "stop":
                assert e["result"] == "stopped" and after <= r.date(e["cutoff"]) <= r.date(
                    e["confirmed"]
                )
                after = r.date(e["confirmed"])
            if action in REFUSALS:
                assert (
                    e["result"] == "refused" and e["exit"] == 2 and e["reason"] == REFUSALS[action]
                )
                if action == "wrong":
                    assert e["submitted"] == "0" * 64 != prior
                if action == "stale":
                    assert e["submitted"] == current["previous"] != prior
                if action == "receipt":
                    raw = (
                        json.dumps(info["proof"], sort_keys=True, indent=2, ensure_ascii=False)
                        + "\n\n"
                    ).encode()
                    assert e["submitted"] == r.sha(raw) != current["receipt"]
    assert next(chain, None) is None
    return records


VIEWS = {
    "inconclusive": {
        "held": "show pending_review",
        "not-sent": "ask pending_review",
        "new-result": "show ready",
        "docs-changed": "show recheck_revision",
        "writer-changed": "ask changed_inputs",
    },
    "plugin_0101": {
        "matching": "show ready",
        "unverified": "ask reader_error",
        "wrong-host": "ask changed_host",
    },
    "plugin_0190": {"matching": "show ready", "modern": "ask selection"},
    "send": {
        "display": "show ready",
        "plain": "ask selection",
        "ordinary": "ask selection",
        "lost-check": "ask reader_error",
        "late-stop": "ask changed_after_delivery",
        "held": "show suspended",
    },
    "before": {"early-stop": "ask changed_before_delivery"},
    "caution": {"failed-observation": "show ready"},
    "correction": {
        "held": "show pending_review",
        "not-sent": "ask pending_review",
        "corrected": "show ready",
    },
}


def check_view(v, name, title, records, build, case):
    action, expected = VIEWS[name][title].split()
    assert v["action"] == action and v["subject"] == build["revision"]
    old_host = name == "plugin_0101" and title != "wrong-host"
    assert v["host"] == (LEGACY if old_host else r.HOST)
    assert v["host_tree"] == (LEGACY_TREE if old_host else r.HOST_TREE)
    mode = {"late-stop": "after", "early-stop": "before", "lost-check": "error"}.get(
        title, "ordinary"
    )
    assert v["mode"] == mode and v["instrumented"] is (title != "plain")
    record = list(records.values())[-2 if expected == "pending_review" else -1]
    ident = record["id"]
    assert v["id"] == ident
    body = record["body"]
    out = v["result"]
    assert out["lesson"] == body["lesson"]
    status = out["status"]
    assert status in ({"ready", "no_selection"} if expected == "selection" else {expected})
    assert v["exit"] == (0 if status == "ready" else 2)
    returned = title in {"lost-check", "late-stop", "ordinary", "modern"}
    trace = v["trace"]
    route = ["reader"] if action == "ask" else []
    route += ["read"]
    if title == "plain":
        route = []
    if mode == "before":
        route += ["suspend", "read"]
    if returned:
        route += ["read", "request", "receipt", "entry", "returned"]
        route += {"after": ["suspend", "read"], "error": ["unavailable"], "ordinary": ["read"]}[
            mode
        ]
    assert [ev["event"] for ev in trace] == route
    held = False
    initial = "ready" if returned or title in {"unverified", "early-stop"} else status
    n = (
        next(
            e["used_bytes"]
            for e in case["events"]
            if e["id"] == ident and e["result"] == "approved"
        )
        if initial == "ready"
        else 0
    )
    for ev in trace:
        kind = ev["event"]
        if kind == "suspend":
            held = True
            assert ev["id"] == ident
        if kind == "read":
            assert ev["id"] == ident and ev["status"] == ("suspended" if held else initial)
            assert r.as_int(ev["bytes"]) == (0 if held else n)
        if kind == "returned":
            usage = ev["usage"]
            assert (
                r.as_int(usage["completion_tokens"]) <= 1
                and 0 < r.as_int(usage["prompt_tokens"]) <= 2047
            )
            assert usage["total_tokens"] == usage["prompt_tokens"] + usage["completion_tokens"]
            assert ev["selection"] in ("tried", "observed", "why", "other", "abstain")
            if status != "reader_error":
                assert (usage["prompt_tokens"], usage["completion_tokens"]) == (
                    out["prompt_tokens"],
                    out["output_tokens"],
                )
    if action == "show":
        assert out.get("model_calls", 0) == 0 and "reader" not in route
    elif status == "reader_error":
        assert out["model_calls"] is None and out["context_bytes"] is None
        assert set(out) == {"lesson", "status", "action", "model_calls", "context_bytes"}
    else:
        assert out["tested"] == body["revision"] and out["checkout"] == build["revision"]
        assert out["trial"] == ident and out["time"] == "current"
        assert r.as_int(out["model_calls"]) == int(returned or title == "plain")
        if out["model_calls"]:
            assert out["model"] == r.MODEL and out["reader_host"] == r.HOST
            assert 0 < r.as_int(out["context_bytes"]) <= 6000
        else:
            assert out["reader_host"] is None and r.as_int(out["context_bytes"]) == 0
    if status == "ready":
        assert out["time"] == "current" and out["checkout"] == build["revision"]
        (quote,) = out["quotes"]
        field = quote["field"]
        assert field in ("observed", "tried", "why") and body[field]
        if action == "show":
            assert field == out["field"] == "observed"
        elif returned:
            assert field == next(x["selection"] for x in trace if x["event"] == "returned")
        expected_quote = {k: body[k] for k in ("revision", "host_revision", "source")}
        expected_quote.update(
            field=field,
            id=ident,
            time="current",
            observed_at=r.utc(body["observed_at"]),
            quote=body[field],
        )
        if field != "observed":
            expected_quote["observed"] = body["observed"]
        if field == "why":
            expected_quote["basis"] = body["basis"]
        assert quote == expected_quote
    else:
        assert not set(out).intersection(
            {"quotes", "answer", "guidance", "context", "response", "evidence"}
        )
        assert all(
            not body[k] or body[k] not in str(out) for k in ("observed", "tried", "guidance", "why")
        )
        assert out["action"]
        if status == "changed_after_delivery":
            assert (
                out["action"]
                == "The final check found different evidence. Discard the answer and recheck before reuse."
            )


def verify(data, recorded=False):
    events = sources(data)
    found = set()
    views = []
    for case in data["cases"]:
        name = case["case"]
        event = events[name]
        records = history(case, data["labels"][event["subject"]], event)
        assert found.isdisjoint(records)
        found.update(records)
        assert set(case["views"]) == set(VIEWS[name])
        for title, v in case["views"].items():
            index = {"docs-changed": 1, "writer-changed": 2}.get(title, event["subject"])
            check_view(v, name, title, records, data["labels"][index], case)
            views.append(v)
    control = data["cases"][3]["views"]
    assert control["plain"]["result"] == control["ordinary"]["result"]
    if recorded:
        for title in ("ordinary", "lost-check", "late-stop"):
            assert (
                next(x["selection"] for x in control[title]["trace"] if x["event"] == "returned")
                == "observed"
            )
        assert control["ordinary"]["result"]["status"] == "ready"
        assert data["cases"][2]["views"]["modern"]["result"]["status"] == "ready"
    shows = [v for v in views if v["action"] == "show"]
    asks = [v for v in views if v["action"] == "ask" and v["instrumented"]]
    entries = sum(e["event"] == "entry" for v in asks for e in v["trace"])
    assert len(found) == 10 and len(shows) == 10 and len(asks) == 10 and entries == 4
    return found


def tamper(data):
    # Every edited copy must fail a semantic assertion independently of the packet manifest.
    changes = [
        ("labels.0.runner", "0" * 64),
        ("changes.1.tree", "0" * 40),
        ("scripts.meter.py", "0" * 64),
        ("cases.0.events.2.confirmed", data["finished"]),
        ("cases.0.events.3.used_bytes", 1),
        ("cases.0.events.4.result", "approved"),
        ("cases.0.events.5.body.guidance", None),
        ("cases.0.events.6.body.previous", None),
        ("cases.0.probes.remeasured.proof.observed_at", data["started"]),
        ("cases.0.views.docs-changed.result.status", "ready"),
        ("cases.0.views.writer-changed.result.model_calls", 1),
        ("cases.1.views.matching.host", r.HOST),
        ("cases.1.views.unverified.result.model_calls", 0),
        ("cases.1.views.wrong-host.result.status", "ready"),
        ("cases.2.probes.capture-plugin_0190.report.tests.1.measurements.receipt", False),
        ("cases.3.views.display.trace.0.event", "entry"),
        ("cases.3.views.ordinary.trace.1.bytes", 0),
        ("cases.3.views.ordinary.trace.5.event", "returned"),
        ("cases.3.views.late-stop.trace.7.event", "read"),
        (
            "cases.3.views.late-stop.result.quotes",
            data["cases"][3]["views"]["ordinary"]["result"]["quotes"],
        ),
        ("cases.3.views.lost-check.result.context_bytes", 0),
        ("cases.3.views.lost-check.trace.7.event", "read"),
        ("cases.4.views.early-stop.result.model_calls", 1),
        ("cases.5.events.2.submitted", "0" * 64),
        ("cases.5.events.3.guidance", "Use yesterday's advice"),
        ("cases.6.events.2.body.review_days", 60),
        ("cases.6.events.3.submitted", "0" * 64),
        ("cases.6.events.4.expires", data["finished"]),
        ("cases.6.views.corrected.result.quotes.0.quote", "A paraphrase"),
    ]
    for path, value in changes:
        root = d = copy.deepcopy(data)
        keys = path.split(".") if not path.startswith("scripts.") else ["scripts", "meter.py"]
        for k in keys[:-1]:
            d = d[int(k) if isinstance(d, list) else k]
        assert d.get(keys[-1], object()) != value
        d[keys[-1]] = value
        try:
            verify(root)
        except (AssertionError, ValueError, KeyError, StopIteration, TypeError):
            continue
        raise AssertionError(f"undetected change to {path}")
    return len(changes)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fresh", type=Path)
    args = p.parse_args()
    saved = r.read(HERE / "observed/operator.json")
    ids = verify(saved, recorded=True)
    print("7 disposable stores, 10 filings, 8 approvals and 6 refusals verified.")
    print("10 local displays, 10 traced questions and one ordinary comparison verified.")
    print("4 traced model entries. Both late interventions withheld the quote.")
    if args.fresh:
        fresh = r.read(args.fresh)
        assert ids.isdisjoint(verify(fresh))
        print("Fresh run verified with distinct attempt IDs.")
    print(tamper(saved), "independently altered records rejected.")


if __name__ == "__main__":
    main()
