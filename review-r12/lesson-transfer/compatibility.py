"""Check the locked compatibility suite on a new disposable subject."""

import argparse
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from subject import HERE, ROOT, RUNNER, clone, exact, intended, sha

FEATURE = ["--features", "repository-lessons"]
COMMANDS = {
    "format": ["cargo", "fmt", "--all", "--", "--check"],
    "whitespace": ["git", "diff", "--check", "HEAD^", "HEAD"],
    "working_tree": ["git", "diff", "--check"],
    "plugin": ["python3", "-B", "scripts/validate-plugin-packages.py"],
    "build": [
        "cargo",
        "build",
        "--locked",
        "-p",
        "tree-ring-memory-cli",
        *FEATURE,
        "--bin",
        "tree-ring",
        "--bin",
        "tree-ring-lessons",
    ],
    "default": ["cargo", "test", "--workspace", "--locked"],
    "feature": ["cargo", "test", "--workspace", "--locked", *FEATURE],
    "clippy": ["cargo", "clippy", "--workspace", "--locked", "--all-targets", *FEATURE],
}
WARNINGS = ["this `if` statement can be collapsed"] + [
    "unnecessary use of `clone` to create a slice from a reference"
] * 5
LOCATIONS = [
    "crates/tree-ring-memory-sqlite/src/" + v
    for v in [
        "search.rs:120:5",
        "lib.rs:3062:40",
        "lib.rs:3067:28",
        "lib.rs:3068:28",
        "lib.rs:3091:56",
        "lib.rs:3100:34",
    ]
]


def now():
    return datetime.now(UTC).isoformat(timespec="microseconds")


def test_names(log, key):
    names = sorted(re.findall(r"^test (.*) \.\.\. ok$", log, re.MULTILINE))
    archived = json.loads((ROOT / "lessons/results/builds.json").read_bytes())["tests"][key]
    assert names == archived, (
        "the example must reproduce the original name list, including multiplicities"
    )
    summaries = re.findall(
        r"^test result: ok\. (\d+) passed; 0 failed; 0 ignored; 0 measured; 0 filtered out;",
        log,
        re.MULTILINE,
    )
    assert sum(map(int, summaries)) == len(names)
    return {
        "count": len(names),
        "names": hashlib.sha256(("\n".join(names) + "\n").encode()).hexdigest(),
    }


def check(source, revision, tmp):
    tree = intended(source, revision)
    repo = tmp / "subject"
    target = tmp / "target"
    assert clone(source, repo, revision) == tree and not target.exists()
    digest = sha(repo / RUNNER)
    assert digest != sha(ROOT / "lessons/experiments/capture.py")
    env = dict(
        os.environ,
        CARGO_TARGET_DIR=str(target),
        CARGO_INCREMENTAL="0",
        CARGO_BUILD_JOBS="2",
        CARGO_PROFILE_TEST_DEBUG="0",
        CARGO_PROFILE_DEV_DEBUG="0",
        RUST_TEST_THREADS="2",
        CARGO_TERM_COLOR="never",
    )
    data = {
        "suite": "compatibility",
        "started": now(),
        "subject": revision,
        "tree": tree,
        "runner": digest,
        "run": secrets.token_hex(16),
        "tools": {p: sha(HERE / p) for p in ("subject.py", "compatibility.py")},
        "versions": {
            p: subprocess.check_output([p, "--version"], text=True, cwd=repo).strip()
            for p in ("cargo", "rustc", "git", "python3")
        },
        "events": [],
    }
    binaries = {}

    def verify():
        assert exact(repo, revision) == tree and sha(repo / RUNNER) == digest
        for p, d in binaries.items():
            assert sha(target / "debug" / p) == d

    for label, cmd in COMMANDS.items():
        verify()
        start = now()
        print("Checking", label, flush=True)
        proc = subprocess.run(
            cmd,
            cwd=repo,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        log = proc.stdout
        if proc.returncode:
            print(log[-3000:], file=sys.stderr)
            raise RuntimeError(label + " failed")
        if label == "plugin":
            assert "plugins and Codex skills-only ZIP validated" in log
        elif label == "build":
            binaries.update(
                {p: sha(target / "debug" / p) for p in ("tree-ring", "tree-ring-lessons")}
            )
            data["binaries"] = binaries
            # A default-feature integration test can relink debug/tree-ring.
            # Keep the two acceptance executables in their original private target.
            env["CARGO_TARGET_DIR"] = str(tmp / "workspace-tests")
        elif label in ("default", "feature"):
            data[label] = test_names(log, label)
        elif label == "clippy":
            messages = [
                m
                for m in re.findall(r"^warning: (.+)$", log, re.MULTILINE)
                if " generated " not in m
            ]
            locations = re.findall(r"^\s*--> (.+)$", log, re.MULTILINE)
            checks = sorted(zip(messages, locations, strict=True))
            assert checks == sorted(zip(WARNINGS, LOCATIONS, strict=True)), checks
            data["warnings"] = checks
        else:
            assert not log.strip()
        verify()
        data["events"].append(
            {"case": label, "command": cmd, "start": start, "end": now(), "exit": proc.returncode}
        )
    assert exact(source, revision) == tree
    data["finished"] = now()
    return data


if __name__ == "__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, required=True)
    cli.add_argument("--expected", required=True)
    cli.add_argument("--out", type=Path, required=True)
    a = cli.parse_args()
    src = a.repo.resolve(strict=True)
    if (
        a.out.exists()
        or a.out.is_symlink()
        or any(a.out.resolve().is_relative_to(d) for d in (src, ROOT / "lessons", HERE))
    ):
        raise ValueError("choose a fresh external result path")
    with tempfile.TemporaryDirectory(prefix="compatibility-") as folder:
        result = check(src, a.expected, Path(folder).resolve())
    with a.out.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print("Compatibility verified on", a.expected)
