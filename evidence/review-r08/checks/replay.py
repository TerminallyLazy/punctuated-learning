"""Rehearse Finder measurements on pinned Tree Ring sources in disposable homes.
Only a trusted operator should run this optional local Cargo build. No ledger writes.
"""

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from finder import MENU, classify, collapse, normalize, startup, status

if not __debug__:
    raise RuntimeError("Use Python with assertions enabled.")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAB = ROOT / "lessons"
SCRIPTS = LAB / "experiments"
PILOT = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
PARENT = "d2e18b54a9093f6d72185576a946221413301089"
FIX = "ce54b040748427509064b8a03e4b2533999cfe6d"
FIXTURE = "3b108d97c2a2447f0db90df9c93518ab32e3ac430c018da6b60c2af83fdb09d9"
MARK = b"metadata"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


assert digest(SCRIPTS / "checks.py") == FIXTURE
sys.path.insert(0, str(SCRIPTS))
from checks import Fixture
from interventions import MANIFEST, PRE, archive, cut, one
from selection_oracle import change


def verify(repo):
    def git(*args):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", repo, *args], text=True
        ).strip()

    assert Path(git("rev-parse", "--show-toplevel")).resolve() == repo
    assert git("rev-parse", "HEAD") == PILOT
    assert git("rev-parse", FIX + "^") == PARENT
    assert not git("status", "--porcelain", "--untracked-files=all")
    return git("rev-parse", "HEAD^{tree}")


def regular_data(path):
    """Never open a link. Verify the file inspected belongs to the fixture."""
    try:
        start = path.lstat()
        if not stat.S_ISREG(start.st_mode) or start.st_nlink != 1:
            return None
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as handle:
            opened = os.fstat(handle.fileno())
            data = handle.read(len(MARK) + 1)
            end = os.fstat(handle.fileno())
        current = path.lstat()
        signature = lambda x: (
            x.st_dev,
            x.st_ino,
            x.st_mode,
            x.st_nlink,
            x.st_size,
            x.st_mtime_ns,
            x.st_ctime_ns,
        )
        if len({signature(x) for x in (start, opened, end, current)}) != 1:
            return None
        return data == MARK
    except OSError:
        return None


def hook(fixture):
    return fixture.call(
        "integrations",
        "hook",
        "--harness",
        "a0lite",
        "--input-json-stdin",
        body={"chat": "0" * 32, "event": {"type": "SessionStart"}},
    )


def prepare(f, test, inject):
    """Verify the same prerequisites for each local measurement."""
    f.init(".a0lite")
    f.ok("integrations", "enable-plugin", "--harness", "a0lite")
    first = hook(f)
    if first.returncode or first.stderr:
        raise ValueError("inactive preparation")
    store, rid = startup(first.stdout)
    initial = f.call("integrations", "status")
    if initial.returncode or initial.stderr or not status(initial.stdout, store):
        raise ValueError("inactive status before test")
    parent = f.root / "activation/receipts/a0lite"
    if parent.resolve(strict=True) != parent or not parent.is_dir():
        raise ValueError("unverified receipt directory")
    entry = parent / ".DS_Store"
    if os.path.lexists(entry):
        raise ValueError("unexpected metadata")
    dest = None
    if test == "link":
        dest = f.tmp / "empty-target"
        dest.mkdir(mode=0o700)
        if inject != "absent":
            entry.symlink_to(dest, target_is_directory=True)
        if not entry.is_symlink() or os.readlink(entry) != str(dest) or dest.resolve() != dest:
            raise ValueError("unverified link")
    else:
        if inject != "absent":
            with entry.open("xb") as out:
                out.write(MARK)
        if regular_data(entry) is not True:
            raise ValueError("unverified regular file")
    return store, rid, entry, dest


def examine(f, test, inject=None):
    """Stop here on a failed precondition. Never mask a later observation as setup."""
    try:
        store, rid, entry, dest = prepare(f, test, inject)
    except (OSError, ValueError, AssertionError, RuntimeError, subprocess.TimeoutExpired):
        return normalize(test, False, None, "", "", None, None, None)
    try:
        r = f.call("integrations", "status") if test == "status" else hook(f)
        code, out, err = r.returncode, r.stdout, r.stderr
    except (subprocess.TimeoutExpired, UnicodeError, OSError):
        code, out, err = None, "", ""
    if inject == "changed":
        # Exercise the observer, never attribute this deliberate write to the CLI.
        if test == "link" or regular_data(entry) is not True:
            raise ValueError("invalid mutation control")
        with os.fdopen(os.open(entry, os.O_WRONLY | os.O_NOFOLLOW), "wb") as stream:
            stream.write(b"metadatA")
    if test == "link":
        unchanged = None
        if not entry.is_symlink() or os.readlink(entry) != str(dest) or list(dest.iterdir()):
            raise RuntimeError("unexpected link or target change, stop rehearsal")
    else:
        unchanged = regular_data(entry)
    return normalize(test, True, code, out, err, unchanged, store, rid)


def observe(binary, test, number, inject=None):
    with TemporaryDirectory(prefix="finder-home-") as home:
        f = Fixture(home, binary)
        raw = examine(f, test, inject)
    assert not Path(home).exists()
    return {"test": test, "repeat": number, "raw": raw, "verdict": classify(test, raw)}


def build(src, cache):
    # Rebuild all local crates after switching disposable source trees.
    for file in (src / "crates").rglob("*.rs"):
        file.touch()
    env = dict(
        os.environ, CARGO_TARGET_DIR=str(cache), CARGO_INCREMENTAL="0", CARGO_PROFILE_DEV_DEBUG="0"
    )
    cmd = [
        "cargo",
        "build",
        "--offline",
        "--locked",
        "-p",
        "tree-ring-memory-cli",
        "--bin",
        "tree-ring",
    ]
    subprocess.run(cmd, cwd=src, env=env, check=True, stdout=sys.stderr)
    return cache / "debug/tree-ring"


def run(repo, cache, temp):
    tree = verify(repo)
    previous, base, current = [temp / k for k in ("parent", "fix", "pilot")]
    for commit, dest in ((PARENT, previous), (FIX, base), (PILOT, current)):
        archive(repo, commit, dest)
    a = LAB / "results/finder_paths.json"
    b = LAB / "results/selection_edits.json"
    cells = json.loads(a.read_bytes())
    prior = json.loads(b.read_bytes())
    assert (
        cells["base"] == FIX
        and cells["previous"] == prior["earlier"] == PARENT
        and prior["base"] == PILOT
    )
    results = []
    controls = {}

    def probe(label, src, rev):
        before = {k: digest(src / k) for k in (PRE, MANIFEST)}
        binary = build(src, cache)
        binary_digest = digest(binary)
        rows = [observe(binary, t, r) for t in MENU for r in (1, 2)]
        if label == "pilot":
            for condition, test in (
                ("absent", "link"),
                ("absent", "status"),
                ("changed", "status"),
                ("changed", "startup"),
            ):
                controls[condition + "-" + test] = [
                    observe(binary, test, i, condition) for i in (1, 2)
                ]
        assert binary_digest == digest(binary) and before == {
            k: digest(src / k) for k in (PRE, MANIFEST)
        }
        print(label, collapse(rows), file=sys.stderr, flush=True)
        results.append(
            {
                "label": label,
                "background": rev,
                "files": before,
                "binary": binary_digest,
                "trials": rows,
            }
        )

    probe("pilot", current, PILOT)
    for case in ["scanner", "cleanup"]:
        src = temp / case
        shutil.copytree(current, src)
        edit = change(case, src, previous)
        assert edit == prior["edits"][case]["edit"]
        probe(case, src, PILOT)
    old, fresh = (previous / MANIFEST).read_text(), (base / MANIFEST).read_text()
    parts = [
        (
            "pub(crate) fn invalidate_receipts_for_adapter_locked(",
            "/// Removes every receipt for a harness",
        ),
        (
            "pub(crate) fn invalidate_all_receipts_for_adapter_locked(",
            "/// Reads a persisted manifest through",
        ),
    ]
    for cell in cells["cells"]:
        flags = [cell[k] for k in ("scanner", "adapter", "all_receipts")]
        label = "paths-" + "".join(str(int(x)) for x in flags)
        folder = temp / label
        shutil.copytree(base, folder)
        if not flags[0]:
            shutil.copyfile(previous / PRE, folder / PRE)
        body = fresh
        for enabled, bounds in zip(flags[1:], parts, strict=True):
            if not enabled:
                body = one(body, cut(fresh, *bounds), cut(old, *bounds))
        (folder / MANIFEST).write_text(body)
        assert (
            digest(folder / PRE) == cell["preflight"] and digest(folder / MANIFEST) == cell["manifest"]
        )
        probe(label, folder, FIX)
    probe("restored", current, PILOT)
    assert verify(repo) == tree
    return {
        "pilot": PILOT,
        "tree": tree,
        "fix": FIX,
        "parent": PARENT,
        "runs": results,
        "injected": controls,
        "archives": {x.name: digest(x) for x in (a, b)},
        "probe": {
            x.name: digest(x)
            for x in (
                HERE / "finder.py",
                HERE / "replay.py",
                SCRIPTS / "checks.py",
                SCRIPTS / "interventions.py",
                SCRIPTS / "selection_oracle.py",
            )
        },
        "models": 0,
        "new_proposals": 0,
        "approvals": 0,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--cache", type=Path, required=True, help="operator-owned Cargo target directory")
    args = p.parse_args()
    repo = args.repo.resolve(strict=True)
    cache = args.cache.resolve()
    if cache.is_relative_to(repo) or cache.is_relative_to(HERE) or not hasattr(os, "O_NOFOLLOW"):
        raise SystemExit("Use a separate build cache on a system with O_NOFOLLOW.")
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="finder-sources-") as tmp:
        report = run(repo, cache, Path(tmp))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
