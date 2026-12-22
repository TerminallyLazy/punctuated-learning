"""Verify fixture receipts, count saved controls, and check the archived measurements."""

import argparse
import json
from datetime import datetime
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O.")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "Tree-Ring-Memory/scripts/repository_lessons"
REV = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
HOST = "aa2de23cd864334f21992e3c3800eb288ee7d34a"


def digest(value):
    return sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def read(name):
    return json.loads(name.read_bytes())


def check(folder):
    probe = digest(
        {s: sha256((SOURCE / s).read_bytes()).hexdigest() for s in ("checks.py", "host_turn.py")}
    )
    signals = {}
    for case in ("continuity", "host"):
        runs = []
        for n in ("1", "2"):
            path = folder / n / case
            report = read(path / "report.json")
            proof = read(path / "proof.json")
            trial = read(path / "trial.json")
            assert proof["report"] == sha256((path / "report.json").read_bytes()).hexdigest()
            assert trial["receipt"] == sha256((path / "proof.json").read_bytes()).hexdigest()
            assert report["probe"] == proof["probe"] == probe
            assert report["revision"] == proof["revision"] == trial["revision"] == REV
            assert (
                report["host_revision"]
                == proof["host_revision"]
                == trial["host_revision"]
                == (HOST if case == "host" else None)
            )
            assert report["observed_at"] == proof["observed_at"] == trial["observed_at"]
            assert (
                report["observed"]
                == proof["measurement"]
                == ("turn_delivered" if case == "host" else "note_recalled")
            )
            assert report["ok"] is True and trial["outcome"] == proof["outcome"] == "worked"
            assert trial["lesson"] == proof["lesson"] == report["case"] == case
            assert trial["check"] == proof["check"] == "trm." + case
            assert set(proof["inputs"]) == set(trial["watch"])
            assert (
                trial["previous"] is None and trial["basis"] == "unknown" and trial["why"] is None
            )
            if case == "host":
                assert report["host"] == "0.19.0" and report["model_calls"] == 1
                keys = ["host", "model_calls"]
            else:
                assert report["controls"] == ["other_project_hidden"]
                keys = ["controls"]
            assert set(report) == {
                "observed",
                "revision",
                "case",
                "host_revision",
                "ok",
                "binary",
                "probe",
                "observed_at",
                *keys,
            }
            runs.append(report)
        assert datetime.fromisoformat(runs[0]["observed_at"]) < datetime.fromisoformat(
            runs[1]["observed_at"]
        )
        assert {k: v for k, v in runs[0].items() if k != "observed_at"} == {
            k: v for k, v in runs[1].items() if k != "observed_at"
        }
        signals[case] = {
            "stored": {k: runs[0][k] for k in keys},
            "result": runs[0]["observed"],
            "pairs_verified": 2,
        }
    checks = read(ROOT / "lessons/results/replay.json")["checks"]
    assert len(checks) == 121
    for r in checks:
        assert r["digest"] == digest({k: v for k, v in r.items() if k != "digest"})
    continuity = [r for r in checks if r["case"] == "continuity"]
    host = [r for r in checks if r["case"] == "host"]
    assert len(continuity) == 21 and len(host) == 12
    assert all(r["controls"] == ["other_project_hidden"] for r in continuity)
    assert all(r["ok"] is (r["observed"] == "note_recalled") for r in continuity)
    assert [r["observed"] for r in continuity if not r["ok"]] == ["note_missing"]
    assert all(not ({"global_active", "receipt"} & r.keys()) for r in host)
    assert sum(r["ok"] is True for r in host) == 10
    return {
        "fresh": signals,
        "archive": {
            "digests": len(checks),
            "same_continuity_control": {"recalled": 20, "missing": 1},
            "host_checks": len(host),
            "host_results_with_both_separate_activation_fields": 0,
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observations", type=Path, default=HERE / "observations")
    print(json.dumps(check(p.parse_args().observations), indent=2, sort_keys=True))
