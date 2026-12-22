"""Capacity, real concurrency and controlled response faults at the ordinary CLI entry point."""

import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from subject import HERE, HOST, RUNNER, sha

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
FAULTS = (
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
)


def load(path):
    return json.loads(path.read_bytes())


def lookup(r, key):
    return r.run("recall", "--lesson", key, "--bytes", "0")


def record(r, path, who=None):
    body = load(path / "trial.json")
    body["source"] = f"{path.parent.name}/{path.name}/report.json"
    if who:
        body["by"] = who
    return r.run("record", "--proof", path / "proof.json", body=body)["id"]


def list_limit(r, needle, *args):
    cmd = [r.binary, "--repo", r.repo, "--store", r.store, "--a0lite", r.host, *args]
    proc = subprocess.run(cmd, check=False, text=True, capture_output=True, timeout=90)
    assert proc.returncode and not proc.stdout.strip() and needle in proc.stderr
    return {"exit": proc.returncode, "partial_bytes": len(proc.stdout.encode())}


def fill(w):
    """Only artificial expired padding is backdated. Use the real write and prune commands."""
    r = w.reader
    metadata = r.manifest(w.revision, ["README.md"])

    def expired(key, prior=None):
        common = {
            "lesson": key,
            "check": "trm." + key,
            "revision": w.revision,
            "host_revision": None,
            "observed_at": (datetime.now(UTC) - timedelta(days=4)).isoformat(
                timespec="microseconds"
            ),
            "outcome": "worked",
        }
        report = w.home / "pad-report.json"
        proof = w.home / "pad-proof.json"
        report.write_text(json.dumps(dict(**common, fixture="expired")))
        proof.write_text(
            json.dumps(
                dict(
                    **common,
                    inputs=metadata,
                    probe=sha(Path(__file__)),
                    measurement="fixture",
                    report=sha(report),
                )
            )
        )
        trial = dict(
            **common,
            watch=["README.md"],
            previous=prior,
            receipt=sha(proof),
            by="fixture",
            tried="Read fixture.",
            source="pad-report.json",
            observed="Synthetic row.",
            why=None,
            basis="unknown",
            guidance=None,
            review_days=1,
            retain_days=2,
        )
        return r.run("record", "--proof", proof, body=trial)["id"]

    key = KEYS[0]
    for i in range(253):
        expired("pad" + str(i))
    prior = expired(key)
    assert r.run("prune", "--apply")["expired_payloads"] == 254
    series = len(r.run("scan")["lessons"])
    assert series == 256
    expired("pad253")
    scan = list_limit(r, "too many lessons", "scan")
    for _ in range(511):
        prior = expired(key, prior)
    assert r.run("prune", "--apply")["expired_payloads"] == 512
    history = len(r.run("history", "--lesson", key)["attempts"])
    assert history == 512
    prior = expired(key, prior)
    assert r.run("prune", "--apply")["expired_payloads"] == 1
    overflow = list_limit(r, "over 512", "history", "--lesson", key)
    assert lookup(r, key)["id"] == prior and lookup(r, key)["status"] == "expired"
    return {
        "series": series + 1,
        "attempts": history + 1,
        "scan_at_limit": series,
        "history_at_limit": history,
        "scan_overflow": scan,
        "history_overflow": overflow,
    }


def run(w):
    r = w.reader
    assert list(w.runner.REGISTRY) == KEYS
    evidence = []
    trials = []

    def invoke(label, case, *, direct=False, store=True, target="", number=0, fault=""):
        folder = w.home / label
        trace = w.home / (label + ".json")
        assert not folder.exists() and not trace.exists()
        keys = KEYS if case == "all" else [case]
        command = [
            w.repo / RUNNER,
            "--repo",
            w.repo,
            "--by",
            "fixture",
            "--case",
            case,
            "--a0lite",
            w.host,
            "--out",
            folder,
        ]
        if store:
            command.extend(["--store", w.store])
        if direct:
            prefix = [sys.executable, "-E", "-s", "-B"]
            assert not fault
        else:
            prefix = [
                sys.executable,
                "-I",
                "-B",
                HERE / "observe_runner.py",
                trace,
                target,
                str(number),
                fault,
            ]
        before = {k: lookup(r, k) for k in keys} if store else {}
        with w.case(label):
            proc = subprocess.run(
                prefix + command,
                check=False,
                capture_output=True,
                text=True,
                cwd=w.repo,
                timeout=420,
            )
            if proc.returncode != (73 if fault else 0):
                raise AssertionError(f"{label} exited {proc.returncode}: {proc.stderr[-600:]}")
            events = []
            if not direct:
                observation = load(trace)
                events = observation["events"]
                assert observation["used"] == int(bool(fault))
                assert events[0] == ["capture", keys]
            measured = [e[1] for e in events if e[0] == "observe"]
            drafted = [e[1] for e in events if e[0] == "draft"]
            reads = [e for e in events if e[0] == "read"]
            assert all(e[4] == 0 for e in reads)
            expected = []
            for key in keys:
                prior = before.get(key, {})
                request = ["read", key, prior.get("status"), prior.get("id"), 0]
                if store:
                    expected.append(request)
                if key == target and number == 1:
                    break
                expected.append(["observe", key])
                if store:
                    if key == target and fault in ("insert", "suspend"):
                        expected.append(["intervening", fault, key])
                        newer = lookup(r, key)
                        if fault == "insert":
                            assert (
                                "id" not in prior
                                and newer["status"] == "pending_review"
                                and newer["id"]
                            )
                        else:
                            assert prior["id"] == newer["id"] and newer["status"] == "suspended"
                        request = ["read", key, newer["status"], newer["id"], 0]
                    expected.append(request)
                if key == target and number == 2:
                    break
                expected.append(["draft", key, prior.get("id")])
            if fault:
                assert not folder.exists() and events[-1][0] == "rejected"
                assert events[1:-1] == expected
                assert target not in drafted and (number == 2 or target not in measured)
            else:
                assert folder.is_dir() and sorted(p.name for p in folder.iterdir()) == sorted(keys)
                if not direct:
                    assert events[1:] == expected
                for key in keys:
                    path = folder / key
                    assert {f.name for f in path.iterdir()} == {
                        "report.json",
                        "proof.json",
                        "trial.json",
                    }
                    proof = w.proof(path, key, before.get(key, {}).get("id"), w.runner.probes(key))
                    fields = load(path / "trial.json")
                    assert not (
                        set(fields)
                        & {"status", "context", "used_bytes", "lookup", "predecessor_status"}
                    )
                    report = load(path / "report.json")
                    assert report["ok"] is True
                    if key == "host":
                        assert report["host_revision"] == HOST and report["model_calls"] == 1
                    evidence.append(dict(run=label, key=key, previous=fields["previous"], **proof))
            assert not list(w.home.glob(".capture-*"))
            trials.append(
                {
                    "run": label,
                    "case": case,
                    "direct": direct,
                    "store": store,
                    "exit": proc.returncode,
                    "fault": fault or None,
                    "position": number or None,
                    "target": target or None,
                    "published": folder.exists(),
                    "events": events,
                }
            )
        return folder

    # These calls execute the checked-out script, including its actual argument parser and builds.
    seed = invoke("seed", "all", store=False)
    second, third = KEYS[1:3]
    for key in (second, third):
        ident = record(r, seed / key)
        r.approve(seed / key, key, ident, "fixture")
        assert r.read(key)["status"] == "ready"
    r.run(
        "suspend", "--lesson", third, "--expected", ident, "--by", "fixture", "--reason", "recheck"
    )
    assert r.read(third)["status"] == "suspended" and lookup(r, third)["id"] == ident
    with w.case("listing-thresholds"):
        limits = fill(w)
    print("Listing limits verified", file=sys.stderr, flush=True)
    direct = invoke("direct-single", KEYS[0], direct=True)
    invoke("direct-all", "all", direct=True)
    invoke("traced-single", KEYS[0])
    path = invoke("traced-all", "all")
    assert [e[2] for e in trials[-1]["events"] if e[0] == "read"][::2] == [
        "expired",
        "over_budget",
        "suspended",
        *(["missing"] * 5),
    ]
    assert (
        load(direct / KEYS[0] / "trial.json")["previous"]
        == load(path / KEYS[0] / "trial.json")["previous"]
    )
    print("Direct and traced captures verified", file=sys.stderr, flush=True)
    for fault in FAULTS:
        for pos in (1, 2):
            invoke(f"invalid-{fault}-{pos}", KEYS[0], target=KEYS[0], number=pos, fault=fault)
    for pos in (1, 2):
        invoke(f"later-{pos}", "all", target=second, number=pos, fault="error")
    invoke("same-id-stop", second, target=second, number=2, fault="suspend")
    invoke("first-insertion", KEYS[3], target=KEYS[3], number=2, fault="insert")
    with w.case("lost-first-write"):
        folder = path / KEYS[4]
        current = record(r, folder)
        try:
            record(r, folder, "different")
        except RuntimeError as err:
            assert "predecessor changed" in str(err)
        else:
            raise AssertionError("competing insert succeeded")
        assert lookup(r, KEYS[4])["id"] == current
    with w.case("approve-successor"):
        key = KEYS[0]
        ident = record(r, path / key)
        assert r.read(key)["status"] == "pending_review"
        r.approve(path / key, key, ident, "fixture")
        assert r.read(key)["status"] == "ready" and lookup(r, key)["id"] == ident
    return {
        "limits": limits,
        "runs": trials,
        "evidence": evidence,
        "successor": ["pending_review", "ready"],
        "lost_first_write": "refused",
        "scripted_host_checks": 3,
    }
