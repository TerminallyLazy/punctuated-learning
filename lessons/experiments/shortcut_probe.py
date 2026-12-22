"""Exercise the user-facing live shortcut from an empty, disposable store. No model required."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from build_history import ROOT
from capture import Reader, build, clean, dump, sha256
from checks import HOSTS
from cutoff_probe import REPAIRED

LIVE = ROOT / "live.py"
STEPS = [
    ("absent", "show", "continuity", "current", "observed", "missing"),
    ("absent", "show", "continuity", "current", "observed", "pending_review"),
    ("absent", "show", "continuity", "current", "observed", "ready"),
    ("absent", "show", "continuity", "current", "tried", "ready"),
    ("absent", "show", "continuity", "current", "why", "missing_field"),
    ("absent", "show", "continuity", "past", "observed", "no_reviewed_contrast"),
    ("absent", "ask", "continuity", "current", None, "missing_host"),
    ("matching", "show", "host", "current", "observed", "pending_review"),
    ("absent", "show", "host", "current", "observed", "missing_host"),
    ("other", "show", "host", "current", "observed", "changed_host"),
    ("matching", "show", "host", "current", "observed", "ready"),
    ("other", "show", "continuity", "current", "observed", "ready"),
    ("matching", "show", "continuity", "current", "observed", "suspended"),
    ("absent", "show", "continuity", "current", "observed", "suspended"),
    ("matching", "show", "host", "current", "observed", "ready"),
]


def verify(report):
    assert (
        report["repo"] == REPAIRED
        and report["host"] == HOSTS["0.19.0"]
        and report["other"] == HOSTS["0.10.1"]
    )
    assert report["shortcut"] == sha256(LIVE)
    for entry, step in zip(report["checks"], STEPS, strict=True):
        assert tuple(entry["request"]) == step[:-1] and entry["actual"] == step[-1]
        assert entry["quote_count"] == int(step[-1] == "ready")
        assert (
            entry["exit"] == (0 if entry["quote_count"] else 2)
            and entry["model_calls"] == 0
        )
    assert report["list_no_host"] == "ready"
    return len(STEPS)


def run(repo, host, other, folder):
    assert (
        clean(repo) == REPAIRED
        and clean(host) == HOSTS["0.19.0"]
        and clean(other) == HOSTS["0.10.1"]
    )
    _, tool = build(repo)
    store = folder / "private"
    homes = {"absent": folder / "no-host", "matching": host, "other": other}

    def invoke(which, args):
        env = {
            **os.environ,
            "TRM_REPO": str(repo),
            "TRM_STORE": str(store),
            "TRM_LEDGER": str(tool),
            "TRM_HOST": str(homes[which]),
            "TRM_READER_PYTHON": str(folder / "never-launch-python"),
            "TRM_GGUF": str(folder / "no-weights"),
        }
        return subprocess.run(
            [sys.executable, "-B", LIVE, *args],
            input="Did it work?",
            env=env,
            text=True,
            capture_output=True,
            timeout=30,
        )

    reader = Reader(tool, repo, store, host)
    assert reader.run("init")["format"] == 2
    checks = []
    ids = {}

    def test(index):
        which, action, case, when, field, expected = STEPS[index]
        call = invoke(
            which,
            [action, case, "--time", when, *(["--field", field] if field else [])],
        )
        assert call.stdout, (index, call.stderr)
        result = json.loads(call.stdout)
        assert result["status"] == expected, (index, result["status"], expected)
        assert result["lesson"] == case and result.get("model_calls", 0) == 0
        if expected == "ready":
            (item,) = result["quotes"]
            trial = json.loads((folder / case / case / "trial.json").read_text())
            assert (
                item["quote"] == trial[field]
                and item["id"] == ids[case]
                and item["observed_at"]
            )
            assert (
                item["revision"] == REPAIRED
                and item["host_revision"] == trial["host_revision"]
            )
        else:
            assert not any(
                k in result
                for k in [
                    "quotes",
                    "context",
                    "model_answer",
                    "tried",
                    "why",
                    "guidance",
                    "observed",
                ]
            )
        checks.append(
            dict(
                request=STEPS[index][:-1],
                actual=result["status"],
                exit=call.returncode,
                model_calls=result.get("model_calls", 0),
                quote_count=len(result.get("quotes", [])),
            )
        )

    def capture(key, step):
        dest = folder / key
        hostargs = ["--a0lite", host] if key == "host" else []
        subprocess.run(
            [
                sys.executable,
                "-B",
                repo / "scripts/repository_lessons/capture.py",
                "--by",
                "fixture",
                "--repo",
                repo,
                "--store",
                store,
                "--case",
                key,
                "--out",
                dest,
                *hostargs,
            ],
            check=True,
        )
        path = dest / key
        result = json.loads((path / "report.json").read_text())
        assert (
            result["ok"]
            and result["case"] == key
            and result["observed"]
            == {"continuity": "note_recalled", "host": "turn_delivered"}[key]
        )
        ids[key] = reader.record(path)
        test(step)
        reader.approve(path, key, ids[key], "fixture")

    test(0)
    capture("continuity", 1)
    listing = invoke("absent", ["list"])
    assert listing.returncode == 0 and listing.stdout.strip().split()[:2] == [
        "continuity",
        "ready",
    ]
    for i in range(2, 7):
        test(i)
    capture("host", 7)
    for i in range(8, 12):
        test(i)
    reader.run(
        "suspend",
        "--lesson",
        "continuity",
        "--expected",
        ids["continuity"],
        "--by",
        "fixture",
        "--reason",
        "safety",
    )
    for i in range(12, len(STEPS)):
        test(i)
    return dict(
        repo=clean(repo),
        host=clean(host),
        other=clean(other),
        shortcut=sha256(LIVE),
        list_no_host="ready",
        checks=checks,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("repo", "host", "other", "out"):
        p.add_argument("--" + k, type=Path, required=True)
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    with tempfile.TemporaryDirectory() as temp:
        report = run(
            args.repo.resolve(), args.host.resolve(), args.other.resolve(), Path(temp)
        )
        print("Verified", verify(report), "calls and local-only listing")
        dump(args.out, report)
