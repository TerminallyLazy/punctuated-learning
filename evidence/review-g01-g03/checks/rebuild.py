"""Optional offline rebuild of both diagnostics. Trusted inputs only. Never opens an existing store."""

import json
import os
import re
import subprocess
import sys
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Do not disable checks")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import charges

BASE = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
HOST = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
RUST = ["--offline", "--locked", "--features", "repository-lessons"]
CLI = ["-p", "tree-ring-memory-cli"]


def run(*args, cwd=ROOT):
    cmd = [str(x) for x in args]
    child = subprocess.run(cmd, check=False, capture_output=True, cwd=cwd)
    if child.returncode:
        sys.stderr.buffer.write(child.stdout[-2500:] + child.stderr[-2500:])
        child.check_returncode()
    return child.stdout


def require_head(path, rev):
    assert run("git", "rev-parse", "HEAD", cwd=path).decode().strip() == rev
    assert not run("git", "status", "--porcelain", cwd=path)


def tests(source, *args):
    result = run("cargo", "test", *RUST, *args, cwd=source).decode()
    cases = re.findall(r"^test (.*?) \.\.\. ok$", result, re.MULTILINE)
    totals = [int(x) for x in re.findall(r"test result: ok\. (\d+) passed; 0 failed", result)]
    assert sum(totals) == len(cases) > 0
    return {"count": sum(totals), "suites": totals, "names": sorted(cases)}


def check_pair(path, repo, host, target):
    print("Running the original CLI on the known writer edit", file=sys.stderr, flush=True)
    observed = json.loads(
        run(
            sys.executable,
            "-I",
            "-B",
            HERE / "paired.py",
            "--repo",
            repo,
            "--host",
            host,
            "--binary",
            path,
            "--cache",
            target,
        )
    )
    saved = json.loads((HERE / "paired.json").read_bytes())
    for k in (
        "base",
        "edit",
        "reviewed_delta_sha256",
        "binary_sha256",
        "host_tree_commit",
        "menu",
        "ordinary_controls",
    ):
        assert saved[k] == observed[k], k
    for k in ("tests", "outcomes"):
        assert observed["teaching"][k] == saved["teaching"][k]
    for before, after in zip(saved["cases"], observed["cases"], strict=True):
        for k in (
            "case",
            "pair_check",
            "reason",
            "private_states",
            "selector_calls",
            "proposal",
            "end_checkout",
        ):
            assert before[k] == after[k], k
        assert [(e["arm"], e["event"]) for e in before["events"]] == [
            (e["arm"], e["event"]) for e in after["events"]
        ]
    # The durations and ledger IDs must be recomputed, not compared as constants.
    round_result = charges.run(observed, True)
    assert len(round_result["interruptions"]) == 10


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--host", required=True, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    os.environ.update(
        CARGO_NET_OFFLINE="true",
        CARGO_INCREMENTAL="0",
        CARGO_BUILD_JOBS="2",
        CARGO_PROFILE_DEV_DEBUG="0",
        CARGO_PROFILE_TEST_DEBUG="0",
        RUST_TEST_THREADS="2",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_NO_REPLACE_OBJECTS="1",
    )
    repo, host = (p.resolve(strict=True) for p in (args.repo, args.host))
    require_head(repo, BASE)
    require_head(host, HOST)
    with TemporaryDirectory(prefix="tree-ring-proposal-") as parent:
        folder = Path(parent).resolve()
        assert not any(folder.is_relative_to(x) for x in (repo, host))
        source = folder / "pilot"
        target = folder / "target"
        os.environ["CARGO_TARGET_DIR"] = str(target)
        run("git", "clone", "--no-local", "--no-checkout", "-q", repo, source)
        run("git", "switch", "--detach", "-q", BASE, cwd=source)
        require_head(source, BASE)
        build = ["cargo", "build", *RUST, *CLI, "--bin", "tree-ring-lessons"]
        binary = target / "debug/tree-ring-lessons"
        print("Building the clean pilot offline", file=sys.stderr, flush=True)
        run(*build, cwd=source)
        check_pair(binary, repo, host, target)
        require_head(source, BASE)
        patch = HERE / "marker-prototype.diff"
        print("Testing the marker prototype in the disposable clone", file=sys.stderr, flush=True)
        run("git", "apply", "--check", patch, cwd=source)
        run("git", "apply", patch, cwd=source)
        run("git", "diff", "--check", cwd=source)
        changes = run("git", "diff", "--name-only", cwd=source).decode().splitlines()
        assert changes == [
            "crates/tree-ring-memory-cli/src/lessons/main.rs",
            "crates/tree-ring-memory-sqlite/src/lessons.rs",
        ]
        run(*build, cwd=source)
        suite = tests(
            source, "--lib", "-p", "tree-ring-memory-core", "-p", "tree-ring-memory-sqlite"
        )
        cli = tests(source, *CLI, "--test", "repository_lessons")
        assert suite["suites"] == [145, 104] and cli["suites"] == [10]
        marker_names = [n for n in suite["names"] if "lessons::tests::marker_" in n]
        assert len(marker_names) == 4
        for _ in range(40):
            result = tests(
                source,
                "--lib",
                "-p",
                "tree-ring-memory-sqlite",
                "lessons::tests::marker_concurrent_transactions_never_overwrite_the_winner",
                "--",
                "--exact",
            )
            assert result["count"] == 1
        response = run(sys.executable, "-I", "-B", HERE / "markers.py", binary)
        assert json.loads(response) == json.loads((HERE / "markers.json").read_bytes())
        report = {
            "source": BASE,
            "source_files": changes,
            "prototype_diff_sha256": sha256(patch.read_bytes()).hexdigest(),
            "toolchain": run("rustc", "--version").decode().strip(),
            "library": suite,
            "cli": cli,
            "marker_tests": marker_names,
            "repeated_race_runs": 40,
            "total_distinct": suite["count"] + cli["count"],
        }
    require_head(repo, BASE)
    require_head(host, HOST)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
