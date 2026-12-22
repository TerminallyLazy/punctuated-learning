"""Exercise a specified, reviewed local commit in one disposable acceptance suite."""

import argparse
import hashlib
import json
import os
import secrets
import shutil
import subprocess
import sys
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from subject import (
    BASE,
    HOST,
    MODEL,
    ROOT,
    RUNNER,
    SCRIPTS,
    child,
    clone,
    exact,
    git,
    intended,
    sha,
)

ORIGINAL = (
    "The provider received a request before the change. Discard the response and start fresh."
)
NEUTRAL = "The final check found different evidence. Discard the answer and recheck before reuse."
LAB = ROOT / "lessons"
SUITES = ("capture", "delivery", "timing", "handoff")


def now():
    return datetime.now(UTC).isoformat(timespec="microseconds")


def fingerprint(body):
    return hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def rejected(operation, message):
    try:
        operation()
    except (ValueError, RuntimeError) as err:
        if message not in str(err):
            raise
        return
    raise AssertionError("A negative control passed unexpectedly")


def runtime(repo, home):
    """Use reviewed copies of the reader sources. Never edit the research packet."""
    directory = home / "reader"
    directory.mkdir(mode=0o700)
    for line in (LAB / "MANIFEST.sha256").read_text().splitlines():
        digest, key = line.split("  ", 1)
        if key == "live.py" or key.startswith(("experiments/", "data/")):
            path = LAB / key
            assert (
                sha(path) == digest and not path.is_symlink() and path.resolve().is_relative_to(LAB)
            )
            dest = directory / key
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(path, dest)
    x = directory / "experiments"
    for source in (repo / SCRIPTS).glob("*.py"):
        assert not source.is_symlink()
        shutil.copyfile(source, x / source.name)
    action = x / "recipient.py"
    text = action.read_text()
    assert text.count(ORIGINAL) == 1
    action.write_text(text.replace(ORIGINAL, NEUTRAL))
    return directory


class Work:
    def __init__(self, args, home):
        self.home, self.host, self.model = home, args.host, args.model
        self.original = self.revision = args.expected
        self.suite = args.suite
        self.repo = home / "subject"
        self.store = home / "ledger"
        self.target = home / "target"
        tree = intended(args.repo, args.expected)
        assert not self.target.exists() and not self.store.exists()
        self.tree = clone(args.repo, self.repo, args.expected)
        assert self.tree == tree
        self.host_tree = exact(self.host, HOST)
        if sha(self.repo / RUNNER) == sha(LAB / "experiments/capture.py"):
            raise ValueError("the unamended runner is not an acceptance subject")
        self.directory = runtime(self.repo, home)
        # Import directly from the checkout. The copied reader is behind it on the path.
        sys.path[:0] = [str(self.repo / SCRIPTS), str(self.directory / "experiments")]
        import capture

        self.runner = capture
        assert Path(capture.__file__).resolve() == self.repo / RUNNER
        assert sha(self.directory / "experiments/capture.py") == sha(self.repo / RUNNER)
        self.runner_hash = sha(self.repo / RUNNER)
        self.reader_hash = self.reader_identity()
        self.labels = []
        self.changes = []
        self.events = []
        os.environ.update(
            CARGO_TARGET_DIR=str(self.target),
            CARGO_BUILD_JOBS="2",
            CARGO_INCREMENTAL="0",
            CARGO_PROFILE_DEV_DEBUG="0",
        )
        self.build()
        assert self.reader.run("init")["format"] == 2

    def reader_identity(self):
        return fingerprint(
            {
                str(f.relative_to(self.directory)): sha(f)
                for f in sorted(self.directory.rglob("*"))
                if f.is_file()
            }
        )

    def source(self):
        if exact(self.repo, self.revision) != self.tree or exact(self.host, HOST) != self.host_tree:
            raise ValueError("different source tree")
        if (
            self.runner_hash != sha(self.repo / RUNNER)
            or self.reader_identity() != self.reader_hash
        ):
            raise ValueError("different runner or reader")

    def build(self):
        self.source()
        # Remove only this checkout's crate outputs in its private target. Rebuild on each transition.
        if self.target.exists():
            for pkg in ("tree-ring-memory-cli", "tree-ring-memory-sqlite", "tree-ring-memory-core"):
                subprocess.run(
                    ["cargo", "clean", "--quiet", "--locked", "-p", pkg], cwd=self.repo, check=True
                )
        self.cli, self.ledger = self.runner.build(self.repo)
        assert self.cli == self.target / "debug/tree-ring"
        assert self.ledger == self.target / "debug/tree-ring-lessons"
        self.binaries = [sha(self.cli), sha(self.ledger)]
        self.reader = self.runner.Reader(self.ledger, self.repo, self.store, self.host)
        self.source()
        self.labels.append(
            {
                "revision": self.revision,
                "tree": self.tree,
                "cli": self.binaries[0],
                "ledger": self.binaries[1],
                "runner": self.runner_hash,
                "reader": self.reader_hash,
                "checks": {k: self.runner.probes(k) for k in self.runner.REGISTRY},
                "host": HOST,
                "host_tree": self.host_tree,
                "built": now(),
            }
        )

    def verify(self):
        self.source()
        if self.binaries != [sha(self.cli), sha(self.ledger)]:
            raise ValueError("mismatched executable")

    @contextmanager
    def case(self, name):
        self.verify()
        subject = len(self.labels) - 1
        start = now()
        yield
        self.verify()
        assert subject == len(self.labels) - 1
        self.events.append({"case": name, "subject": subject, "start": start, "end": now()})

    def edit(self, file, initial, updated, title):
        """One planned path and literal replacement, with an exact parent and checked tree."""
        self.verify()
        original = self.repo / file
        text = original.read_text()
        assert text.count(initial) == 1
        content = text.replace(initial, updated)
        original.write_text(content)
        parent = self.revision
        self.revision, self.tree = child(
            self.repo, parent, {str(file)}, title, 25 + len(self.changes)
        )
        assert original.read_text() == content
        assert git(self.repo, "rev-parse", self.revision + ":" + str(file)) == git(
            self.repo, "hash-object", str(file)
        )
        self.changes.append(
            {
                "parent": parent,
                "child": self.revision,
                "tree": self.tree,
                "path": str(file),
                "sha256": sha(original),
            }
        )
        self.build()

    def restore(self):
        self.verify()
        git(self.repo, "switch", "--quiet", "--detach", self.original)
        self.revision = self.original
        self.tree = intended(self.repo, self.revision)
        self.build()

    def proof(self, folder, key, previous, fingerprint):
        report = load(folder / "report.json")
        if report["revision"] != self.revision:
            raise ValueError("wrong evidence revision")
        proof, trial = (load(folder / (x + ".json")) for x in ("proof", "trial"))
        for record in (proof, trial):
            if record["revision"] != self.revision:
                raise ValueError("wrong evidence revision")
        assert report["case"] == proof["lesson"] == trial["lesson"] == key
        assert (
            report["binary"] == self.binaries[0]
            and proof["probe"] == report["probe"] == fingerprint
        )
        assert trial["previous"] == previous
        assert report["observed_at"] == proof["observed_at"] == trial["observed_at"]
        instant = datetime.fromisoformat(report["observed_at"])
        assert datetime.fromisoformat(self.labels[-1]["built"]) <= instant <= datetime.now(UTC)
        assert report["host_revision"] == proof["host_revision"] == trial["host_revision"]
        assert report["host_revision"] == (HOST if key == "host" else None)
        assert proof["report"] == sha(folder / "report.json")
        assert trial["receipt"] == sha(folder / "proof.json")
        assert proof["measurement"] == report["observed"]
        assert (
            proof["outcome"]
            == trial["outcome"]
            == {True: "worked", False: "failed", None: "inconclusive"}[report["ok"]]
        )
        assert self.reader.manifest(self.revision, trial["watch"]) == proof["inputs"]
        return {
            "report": proof["report"],
            "proof": trial["receipt"],
            "trial": sha(folder / "trial.json"),
            "at": report["observed_at"],
            "revision": self.revision,
            "probe": fingerprint,
        }

    def negative(self):
        # These checks must run before entering the substantive cases.
        rejected(lambda: intended(self.repo, BASE), "historical build")
        rejected(lambda: intended(self.repo, self.original[:7]), "full commit")
        rejected(lambda: intended(self.repo, "0" * 40), "wrong or dirty")
        with (self.repo / "fixture-untracked").open("x") as stream:
            stream.write("different tree")
        rejected(self.verify, "wrong or dirty")
        (self.repo / "fixture-untracked").unlink()
        self.binaries.reverse()
        rejected(self.verify, "mismatched executable")
        self.binaries.reverse()
        git(self.repo, "switch", "--quiet", "--detach", BASE)
        rejected(self.verify, "wrong or dirty")
        rejected(lambda: intended(self.repo, BASE), "historical build")
        git(self.repo, "switch", "--quiet", "--detach", self.original)
        old = load(LAB / "results/coverage.json")["stages"][0]["report"]
        assert old["ok"] is True and old["revision"] == BASE
        prior = self.home / "archived"
        prior.mkdir()
        self.runner.dump(prior / "report.json", old)
        rejected(
            lambda: self.proof(prior, old["case"], None, old["probe"]), "wrong evidence revision"
        )
        self.verify()
        return [
            "historical_id",
            "abbreviation",
            "wrong_id",
            "dirty_checkout",
            "swapped_digests",
            "restored_history",
            "archived_report",
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=SUITES)
    for arg in ("repo", "host", "out"):
        parser.add_argument("--" + arg, required=True, type=Path)
    parser.add_argument("--expected", required=True, help="full intended amended commit")
    parser.add_argument("--model", type=Path, help="required for delivery, timing and handoff")
    args = parser.parse_args()
    args.repo = args.repo.resolve(strict=True)
    args.host = args.host.resolve(strict=True)
    out = args.out.absolute()
    if (
        out.exists()
        or out.is_symlink()
        or any(
            out.resolve().is_relative_to(d) for d in (args.repo, args.host, ROOT / "lessons", HERE)
        )
    ):
        raise ValueError("choose a new private result file outside source trees")
    expected_tree = intended(args.repo, args.expected)
    exact(args.host, HOST)
    if args.suite != "capture":
        if not args.model or sha(args.model) != MODEL:
            raise ValueError("supply the pinned local GGUF")
        args.model = args.model.resolve(strict=True)
    if args.suite == "capture" and args.model is not None:
        raise ValueError("ordinary capture uses the scripted host only")
    start = now()
    instruments = {
        p.name: sha(p)
        for p in HERE.glob("*.py")
        if p.name
        in (
            "test_amended.py",
            "subject.py",
            "observe_runner.py" if args.suite == "capture" else "reader_cases.py",
            "capture_cases.py"
            if args.suite == "capture"
            else "handoff_cases.py"
            if args.suite == "handoff"
            else "reader_cases.py",
        )
    }
    with TemporaryDirectory(prefix="amended-") as tmp:
        w = Work(args, Path(tmp).resolve())
        checks = w.negative()
        if args.suite == "capture":
            from capture_cases import run
        elif args.suite == "handoff":
            from handoff_cases import run
        else:
            from reader_cases import run
        result = run(w)
        w.verify()
        assert w.revision == args.expected
        assert (
            exact(args.repo, args.expected) == expected_tree
            and exact(args.host, HOST) == w.host_tree
        )
        assert instruments == {k: sha(HERE / k) for k in instruments}
        data = {
            "version": 1,
            "suite": args.suite,
            "run": secrets.token_hex(16),
            "subject": args.expected,
            "tree": expected_tree,
            "host": HOST,
            "model": MODEL if args.model else None,
            "controls": checks,
            "started": start,
            "finished": now(),
            "tools": instruments,
            "builds": w.labels,
            "changes": w.changes,
            "events": w.events,
            "result": result,
        }
    with out.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(args.suite, args.expected, len(data["builds"]), "builds,", len(data["events"]), "checks")


if __name__ == "__main__":
    os.umask(0o077)
    main()
