"""Two disposable probes of JSON at the Python and Rust boundaries."""

import argparse
import json
import os
import sys
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
from unittest.mock import patch

if not __debug__:
    raise RuntimeError("Run without -O.")
HERE = Path(__file__).resolve().parent
REFERENCES = HERE.parent / "references/punctuated"
TRM = HERE.parents[1] / "Tree-Ring-Memory/scripts/repository_lessons"
sys.path[:0] = [str(HERE), str(TRM), str(REFERENCES)]
import capture
import contracts
from containment import Lab


def duplicate():
    normal = (
        '{"lesson":"reader","id":"' + "1" * 64 + '","context":"","used_bytes":0,"status":"expired"}'
    )
    duplicate = '{"lesson":"other",' + normal[1:]
    reader = capture.Reader("fixture", "fixture", "fixture")
    with patch.object(
        capture.subprocess, "run", return_value=CompletedProcess([], 0, stdout=duplicate, stderr="")
    ):
        observed = reader.run("recall", "--lesson", "reader", "--bytes", "0")
    assert observed == contracts.decode(normal.encode())
    try:
        contracts.decode(duplicate.encode())
    except contracts.Blocked as exc:
        assert str(exc) == "Duplicate JSON field"
    else:
        raise AssertionError("duplicate accepted by the reference decoder")
    return {
        "input_fields": ["other", "reader"],
        "pilot_value": observed["lesson"],
        "strict_reference": "rejected",
        "valid_control": "accepted",
    }


def forms(exe):
    with TemporaryDirectory(prefix="tree-ring-forms-") as folder:
        path = Path(folder).resolve()
        lab = Lab(path, exe)
        lab.start("forms")
        reader = capture.Reader(exe, lab.tree, lab.store)
        report = {
            "case": "continuity",
            "ok": True,
            "revision": lab.rev,
            "observed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "observed": "fixture",
            "probe": "1" * 64,
        }
        with patch.dict(os.environ, lab.env, clear=True):
            draft = capture.write_trial(
                reader, report, path / "run", "test", None, files=["read.rs"]
            )
        disk = (path / "run/trial.json").read_bytes()
        assert draft == json.loads(disk) and draft["basis"] == "unknown" and draft["why"] is None
        absent = draft.copy()
        del absent["why"]
        raw = (json.dumps(absent, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
        assert sha256(raw).digest() != sha256(disk).digest()
        command = ["record", "--proof", path / "run/proof.json"]
        first = lab.run(*command, trial=draft)
        second = lab.run(*command, trial=absent)
        assert first == second and first["recorded"]
        row = lab.run("recall", "--lesson", "continuity")
        assert row["id"] == first["id"] and row["status"] == "pending_review" and not row["context"]
        return {
            "capture_draft": "null member",
            "basis": draft["basis"],
            "same_filing_bytes": False,
            "same_ledger_id": True,
            "status": row["status"],
        }


def run(exe):
    assert Path(capture.__file__).resolve() == TRM / "capture.py"
    assert Path(contracts.__file__).resolve() == REFERENCES / "contracts.py"
    out = {"duplicate": duplicate()}
    if exe:
        out["unknown"] = forms(exe)
    return out


if __name__ == "__main__":
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("executable", nargs="?", type=Path)
    args = p.parse_args()
    print(
        json.dumps(
            run(args.executable.resolve(strict=True) if args.executable else None),
            indent=2,
            sort_keys=True,
        )
    )
