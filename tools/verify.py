#!/usr/bin/env python3
"""Offline checks for the research archive. Use a clean Git clone with Python 3.12."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "Tree-Ring-Memory"
TREE = "e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def verify_files(base, name):
    # Review packets live below the root their entries are relative to.
    directory = (ROOT / base).resolve(strict=True)
    manifest = (directory / name).resolve(strict=True)
    require(directory.is_relative_to(ROOT) and manifest.is_relative_to(directory), name)
    seen = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, record = line.split("  ", 1)
        file = (directory / record).resolve(strict=True)
        require(file.is_relative_to(directory) and file not in seen, record)
        seen.add(file)
        require(sha256(file.read_bytes()).hexdigest() == expected, f"Digest mismatch in {file}")
    require(bool(seen), f"Empty manifest in {base}")
    print(f"Verified {len(seen)} entries in {base}/{name}", flush=True)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def run(path, *args):
    script = ROOT / path
    print(f"Running {path}", flush=True)
    subprocess.run([sys.executable, "-B", str(script), *args], cwd=script.parent, check=True)


def main():
    require(__debug__ and not sys.flags.optimize, "Use Python with assertions enabled.")
    require((ROOT / ".git").exists(), "Use a Git clone to verify the original source tree.")
    require(git("rev-parse", f"HEAD:{SOURCE}") == TREE, "Unexpected Tree Ring Git tree.")
    require(not git("status", "--porcelain", "--untracked-files=all", "--", SOURCE),
            "Source checkout differs from the measured Tree Ring snapshot.")
    print(f"Verified the Tree Ring source tree {TREE}", flush=True)
    for lab in ("research", "tree-ring", "lessons"):
        verify_files(lab, "MANIFEST.sha256")
    verify_files("archives", "SHA256SUMS")
    verify_files("archives", "tree-ring-team-lessons.sha256")
    run("research/reproduction/run.py")
    for test in ("test_recipient", "audit", "proof_archive"):
        run(f"lessons/experiments/{test}.py")
    with TemporaryDirectory() as tmp:
        for script in ("cadence", "cadence_focus"):
            output = Path(tmp) / f"{script}.json"
            run(f"lessons/experiments/{script}.py", "--out", str(output))
            require(output.read_bytes() == (ROOT / "lessons/results" / output.name).read_bytes(),
                    f"Schedule replay differed in {script}.")
    node = shutil.which("node")
    if node and int(subprocess.check_output([node, "-p", "process.versions.node.split('.')[0]"])) >= 20:
        run("review-r14/verify_packet.py")
        run("review-g01-g03/verify_packet.py", "--node")
    else:
        verify_files(".", "review-r14/packet.sha256")
        run("review-r06/verify_packet.py")
        run("review-r08/checks/verify.py")
        run("review-r09/checks/verify.py")
        run("review-r10/checks/verify.py")
        run("review-r11/checks/verify.py")
        run("review-r12/checks/verify.py")
        run("review-r13/checks/verify.py")
        run("review-r14/checks/verify.py")
        run("review-g01-g03/verify_packet.py")
        print("G01–G03 digests and Python checks passed. The R07, R09, R10 and R11 cross-checks require Node 20 or newer.")
    print("Offline checks passed. These checks reuse saved observations and run no model.")


if __name__ == "__main__":
    main()
