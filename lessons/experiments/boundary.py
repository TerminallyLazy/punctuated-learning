"""Recheck the conditions the one-test reader missed. Prepare drafts only.

Run on a trusted, quiescent checkout. This companion uses known local functions,
never ledger text or model-supplied paths to select a command. For comparison with
an existing key use the same probe digest, host and case definition. No approval,
suspension or other ledger writes are performed.
"""

import argparse
import os
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import checks
from capture import REGISTRY, Reader, build, clean, digest, dump, sha256, write_trial
from catalog import ACT, CLI
from checks import HOSTS, check
from finder_paths import status
from selection_oracle import target

WRITER = "writer_boundaries"
FINDER = "finder_boundaries"
HOST_KEYS = {"plugin_0101": "0.10.1", "plugin_0190": "0.19.0"}
SPECS = {
    WRITER: {
        "title": "Explicit and inferred project isolation",
        "pr": 74,
        "watch": list(
            dict.fromkeys(
                REGISTRY["inferred_project"]["watch"]
                + [CLI + "actions/remember.rs", ACT + "bridge.rs"]
            )
        ),
        "tried": "Used three fresh projects named Willow-A. Wrote with the project omitted, with the correct label and with an unrelated label. Opened a second workflow in each.",
        "lesson": "Exercise explicit and omitted names separately and confirm isolation with a note addressed to another project.",
        "conditions": {
            "explicit": (
                "The note with an explicit label returned.",
                "The note with an explicit label was missing.",
            ),
            "implicit": (
                "The note with an inferred label returned.",
                "The note written without a label was missing.",
            ),
            "decoy": (
                "The other project's note stayed hidden.",
                "The other project's note appeared.",
            ),
        },
    },
    FINDER: {
        "title": "Status and startup beside Finder metadata",
        "pr": 78,
        "watch": REGISTRY["finder"]["watch"] + [ACT + "bridge.rs"],
        "tried": "On fresh stores with a0lite proof, checked status and startup separately with a regular .DS_Store. Also checked startup with a symlink.",
        "lesson": "Require independent evidence of active status, regular startup and symlink refusal on this fixture.",
        "conditions": {
            "status": ("Status remained active.", "Status lost its active state."),
            "startup": (
                "Startup accepted the regular file.",
                "Startup failed beside the regular file.",
            ),
            "link": ("Startup refused the link.", "The link was accepted."),
        },
    },
    **{
        key: {
            "title": "Global activation on a0lite " + v,
            "pr": 77,
            "watch": REGISTRY["host"]["watch"],
            "tried": "Performed an ordinary scripted turn with the repository plugin on a0lite "
            + v
            + " and checked the global layer and receipt.",
            "lesson": "Confirm both a reply and global recall proof on this exact host.",
            "conditions": {
                "reply": ("One reply arrived.", "The provider was never reached."),
                "proof": (
                    "The Global layer and receipt were present.",
                    "The Global layer and receipt were missing.",
                ),
            },
        }
        for key, v in HOST_KEYS.items()
    },
}


def fingerprint(key):
    scripts = ["checks.py", "capture.py", "catalog.py", "boundary.py"]
    if key == FINDER:
        scripts.append("finder_paths.py")
    elif key == WRITER:
        scripts.append("selection_oracle.py")
    else:
        assert key in HOST_KEYS
        scripts.append("intervention_host.py")
    return digest({f: sha256(Path(__file__).with_name(f)) for f in scripts})


def verify_host(key, host):
    if key in HOST_KEYS:
        if host is None or clean(host) != HOSTS[HOST_KEYS[key]]:
            raise ValueError("host version or checkout differs")
        return HOSTS[HOST_KEYS[key]]
    return None


def once(key, repo, cli, host):
    if key == WRITER:
        detail = {which: target(cli, which) for which in SPECS[key]["conditions"]}
        tests = {k: r["visible"] != (k == "decoy") for k, r in detail.items()}
    elif key == FINDER:
        signals = status(cli)
        start = check("finder", cli)
        detail = {"status": signals, "startup": start}
        tests = {
            "status": signals["regular"] == "active",
            "startup": start["ok"],
            "link": "symlink_refused" in start["controls"],
        }
    else:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = Path(tmp)
            shutil.copyfile(
                Path(__file__).with_name("intervention_host.py"),
                scratch / "host_turn.py",
            )
            with patch.object(checks, "HERE", scratch):
                detail = check("host", cli, repo, host, HOST_KEYS[key])
        tests = {
            "reply": detail["model_calls"] == 1,
            "proof": detail["receipt"] and detail["global_active"],
        }
    assert set(tests) == set(SPECS[key]["conditions"]) and all(
        type(v) is bool for v in tests.values()
    )
    return {"passed": tests, "measurements": detail}


def observe(key, repo, cli, host=None):
    revision = clean(repo)
    host_id = verify_host(key, host)
    binary = sha256(cli)
    implementation = fingerprint(key)
    values = []
    ok = None
    observed = "unverified"
    try:
        for _ in range(2):
            values.append(once(key, repo, cli, host))
        if values[0] == values[1]:
            failed = sorted(k for k, v in values[0]["passed"].items() if not v)
            ok = not failed
            observed = "missed_" + "_".join(failed) if failed else "all_passed"
        else:
            observed = "unstable"
    except (
        AssertionError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        RuntimeError,
        OSError,
        subprocess.SubprocessError,
    ):
        # An unrecognized state provides no evidence for an explanation.
        observed = "probe_unavailable"
    if (
        clean(repo) != revision
        or verify_host(key, host) != host_id
        or sha256(cli) != binary
        or fingerprint(key) != implementation
    ):
        raise RuntimeError("inputs changed during check")
    return {
        "revision": revision,
        "case": key,
        "host_revision": host_id,
        "observed": observed,
        "ok": ok,
        "tests": values,
        "binary": binary,
        "probe": implementation,
        "observed_at": datetime.now(timezone.utc).isoformat(),
    }


def draft(reader, report, folder, operator, previous):
    key = report["case"]
    if report["probe"] != fingerprint(key) or report["revision"] != clean(reader.repo):
        raise RuntimeError("wrong observation")
    spec = SPECS[key]
    summary = "Unverified"
    if report["ok"] is not None:
        assert len(report["tests"]) == 2 and report["tests"][0] == report["tests"][1]
        passed = report["tests"][0]["passed"]
        summary = "Both runs agreed. " + " ".join(
            alternatives[0 if passed[k] else 1]
            for k, alternatives in spec["conditions"].items()
        )
    REGISTRY[key] = {**spec, "before": summary, "after": summary, "why": None}
    try:
        trial = write_trial(reader, report, folder, operator, previous)
    finally:
        REGISTRY.pop(key)
    assert trial["basis"] == "unknown" and trial["why"] is None
    return trial


def select(case, old, new):
    if case in ("plugin", "all") and (old is None or new is None):
        raise ValueError("supply both --old and --new for plugin checks")
    targets = {}
    if case in ("writer", "all"):
        targets[WRITER] = None
    if case in ("finder", "all"):
        targets[FINDER] = None
    if case in ("plugin", "all"):
        targets.update(plugin_0101=old, plugin_0190=new)
    assert targets
    return targets


def run(repo, targets, out, by, store):
    checkout = clean(repo)
    if out.exists() or any(
        out.is_relative_to(p) for p in [repo, store, *targets.values()] if p is not None
    ):
        raise ValueError("specify a fresh folder outside the code and ledger")
    for key, host in targets.items():
        verify_host(key, host)
    cli, ledger = build(repo)
    if clean(repo) != checkout:
        raise RuntimeError("checkout changed during build")
    out.mkdir(mode=0o700)
    rows = []
    for key, host in targets.items():
        r = Reader(ledger, repo, store, host)
        prior = r.read(key).get("id") if store else None
        report = observe(key, repo, cli, host)
        if report["revision"] != checkout:
            raise RuntimeError("stale build")
        trial = draft(r, report, out / key, by, prior)
        rows.append(
            {
                "case": key,
                "outcome": trial["outcome"],
                "measurement": report["observed"],
                "receipt": trial["receipt"],
                "candidate": True,
            }
        )
        print(key, trial["outcome"], report["observed"], flush=True)
    if clean(repo) != checkout:
        raise RuntimeError("checkout changed")
    dump(
        out / "index.json",
        {"checkout": checkout, "recorded": False, "reviewed": False, "reports": rows},
    )
    return all(x["outcome"] == "worked" for x in rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--case", choices=("all", "writer", "finder", "plugin"), required=True
    )
    p.add_argument("--by", required=True)
    for key in ("repo", "old", "new", "out", "store"):
        p.add_argument("--" + key, type=Path, required=key in ("repo", "out"))
    a = p.parse_args()

    def real(x):
        return x.resolve() if x else None

    targets = select(a.case, real(a.old), real(a.new))
    if not run(
        a.repo.resolve(),
        targets,
        a.out.resolve(),
        a.by,
        a.store.absolute() if a.store else None,
    ):
        raise SystemExit(1)
