"""Prepare an isolated Tree Ring acceptance subject. No writes to the source clone."""

import argparse
import hashlib
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATCH = HERE.parent / "checks/subject.patch"
BASE = "3ad0746213952b8d98fb5f0e093b47f9cb843025"
BASE_TREE = "e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527"
HOST = "aa2de23cd864334f21992e3c3800eb288ee7d34a"
MODEL = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
SCRIPTS = Path("scripts/repository_lessons")
RUNNER = SCRIPTS / "capture.py"
FILES = {
    str(RUNNER),
    str(SCRIPTS / "AGENTS.md"),
    "README.md",
    "docs/protocol/repository-lessons.md",
}
SUBJECT = "21d0a92f32748e263646e64510c9d703c63ad8b1"
TREE = "bc60aa44ba511a918d47870761f929922ae5a820"
if not __debug__:
    raise RuntimeError("Use Python with assertions enabled.")


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(path, *args, env=None):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", path, "-c", "core.hooksPath=/dev/null", *args],
        env=env,
        text=True,
    ).strip()


def exact(path, revision):
    if not re.fullmatch("[a-f0-9]{40}", revision):
        raise ValueError("a full commit is required")
    if (
        Path(git(path, "rev-parse", "--show-toplevel")).resolve() != path
        or git(path, "rev-parse", "HEAD") != revision
        or git(path, "status", "--porcelain", "--untracked-files=all")
    ):
        raise ValueError("wrong or dirty checkout")
    return git(path, "rev-parse", revision + "^{tree}")


def clone(source, dest, revision):
    if dest.exists() or dest.is_symlink() or dest.is_relative_to(source):
        raise ValueError("choose a new destination outside the repository")
    subprocess.run(
        [
            "git",
            "-c",
            "core.hooksPath=/dev/null",
            "clone",
            "--quiet",
            "--no-local",
            "--no-checkout",
            "--no-tags",
            source,
            dest,
        ],
        check=True,
    )
    git(dest, "switch", "-q", "--detach", revision)
    return exact(dest, revision)


def child(repo, parent, files, title, minute):
    """Make the fixed test history reproducible without using operator identity."""
    assert git(repo, "rev-parse", "HEAD") == parent
    assert set(git(repo, "diff", "--name-only").splitlines()) == files
    git(repo, "diff", "--check")
    git(repo, "add", "--", *sorted(files))
    settings = dict(os.environ)
    for actor in ("AUTHOR", "COMMITTER"):
        settings.update(
            {
                "GIT_" + actor + "_NAME": "Tree Ring fixture",
                "GIT_" + actor + "_EMAIL": "fixture@example.invalid",
                "GIT_" + actor + "_DATE": f"2026-12-22T08:{minute:02}:00+00:00",
            }
        )
    git(repo, "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", title, env=settings)
    oid = git(repo, "rev-parse", "HEAD")
    assert git(repo, "rev-list", "--parents", "-n", "1", oid) == oid + " " + parent
    assert set(git(repo, "diff", "--name-only", parent, oid).splitlines()) == files
    return oid, exact(repo, oid)


def intended(repo, revision):
    if revision == BASE:
        raise ValueError("historical build cannot accept an amendment")
    tree = exact(repo, revision)
    if revision == SUBJECT:
        assert tree == TREE
    return tree


def prepare(source, dest):
    assert exact(source, BASE) == BASE_TREE
    assert sha(PATCH) == "30c11773bbf2f542a94c9ff174b7c82376cbfb7021c612e35b54a90bd7c4ce43"
    assert clone(source, dest, BASE) == BASE_TREE
    git(dest, "apply", "--check", "--whitespace=error-all", PATCH)
    git(dest, "apply", "--whitespace=error-all", PATCH)
    revision, tree = child(dest, BASE, FILES, "Check the exact predecessor around each capture", 20)
    assert exact(source, BASE) == BASE_TREE
    print(revision, tree, flush=True)
    assert revision == SUBJECT and tree == TREE


if __name__ == "__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", required=True, type=Path)
    cli.add_argument("--dest", required=True, type=Path)
    a = cli.parse_args()
    prepare(a.repo.resolve(strict=True), a.dest.absolute())
