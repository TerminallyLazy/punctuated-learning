"""Compatibility probe of operator recall and the A0 Lite host hook. Disposable synthetic records."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def invoke(binary, root, *args, event=None):
    p = subprocess.run(
        [binary, "--json", *args],
        cwd=root,
        input=None if event is None else json.dumps(event),
        env={"HOME": str(root.parent), "PATH": os.defpath, "TREE_RING_AUTO_MAINTAIN": "0"},
        text=True,
        capture_output=True,
        timeout=15,
    )
    if p.returncode:
        raise ValueError((args, p.stderr[:300]))
    return json.loads(p.stdout)


def exercise(current, reader):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "atlas"
        root.mkdir()
        invoke(current, root, "init")
        invoke(current, root, "integrations", "enable-plugin", "--harness", "a0lite")
        invoke(current, root, "timeline", "enable")
        key = ("--project", "atlas", "--agent-profile", "a0lite")
        invoke(
            current,
            root,
            "timeline",
            "record",
            "digest.day",
            "Indigo night dispatch",
            *key,
            "--valid-from",
            "2025-01-01T00:00:00Z",
            "--valid-until",
            "2025-01-31T00:00:00Z",
            "--source-ref",
            "paper-5",
            "--operation-id",
            "issue-7",
            "--review-at",
            "2034-01-01T00:00:00Z",
            "--expires-at",
            "2035-01-01T00:00:00Z",
        )
        v = invoke(
            current, root, "timeline", "read", "digest.day", *key, "--at", "2025-02-01T00:00:00Z"
        )
        assert v["status"] == "no_evidence"
        hook = ("integrations", "hook", "--harness", "a0lite", "--input-json-stdin")

        def event(kind, **attrs):
            return dict(chat="a" * 32, event=dict(type=kind, **attrs))

        results = {}
        for op, args, e in [
            ("startup", hook, event("SessionStart")),
            ("focused", hook, event("Recall", query="Indigo")),
            (
                "operator",
                (
                    "recall",
                    "Indigo",
                    "--for-session",
                    *key,
                    "--workflow-id",
                    "new",
                    "--session-id",
                    "new",
                ),
                None,
            ),
        ]:
            try:
                r = invoke(reader, root, *args, event=e)
            except ValueError as err:
                if "unsupported SQLite schema version" not in str(err):
                    raise
                results[op] = "incompatible"
                continue
            if op == "startup":
                assert r.get("receipt")
            if op == "focused":
                assert not r.get("receipt")
            results[op] = "surfaced" if "Indigo" in json.dumps(r) else "withheld"
        invoke(current, root, "export", "--output", "dated.jsonl")
        new = root.parent / "copy"
        new.mkdir()
        if reader == current:
            invoke(current, new, "timeline", "enable")
        try:
            invoke(reader, new, "import", str(root / "dated.jsonl"))
        except ValueError as err:
            if "unsupported export schema version" not in str(err):
                raise
            results["export"] = "incompatible"
        else:
            results["export"] = "accepted"
        return results


if __name__ == "__main__":
    feature, base, out = map(lambda s: Path(s).resolve(), sys.argv[1:4])
    report = {"patched": exercise(feature, feature), "unmodified_main": exercise(feature, base)}
    print(report)
    assert report["patched"] == dict(
        startup="withheld", focused="withheld", operator="withheld", export="accepted"
    )
    assert set(report["unmodified_main"].values()) == {"incompatible"}
    out.write_text(json.dumps(report, indent=2) + "\n")
