"""Follow-up after the startup probe identified manifest.rs, not the status scanner.

Use eight combinations of three real routines, all on the #78 background.
The explicit prediction is that the scanner controls 'integrations status',
normal adapter cleanup controls SessionStart, and all-receipt cleanup affects
neither on this healthy fixture. The last control does not test a stale adapter.
"""

from argparse import ArgumentParser
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
import shutil
import tempfile

from build_history import COMMITS
from capture import clean, dump, sha256
from checks import check, Fixture
from interventions import PRE, MANIFEST, archive, cut, one, repeat
from stress import build


def status(binary):
    with tempfile.TemporaryDirectory() as td:
        f = Fixture(td, binary)
        f.init(".a0lite")
        f.ok("integrations", "enable-plugin", "--harness", "a0lite")
        hook = f.ok(
            "integrations",
            "hook",
            "--harness",
            "a0lite",
            "--input-json-stdin",
            body={"chat": "0" * 32, "event": {"type": "SessionStart"}},
        )
        assert hook["state"] == "active"
        entry = f.root / "activation/receipts/a0lite/.DS_Store"

        def read():
            info = f.ok("integrations", "status")["integrations"]
            (a0,) = [item for item in info if item["id"] == "a0lite"]
            return a0["state"]

        initial = read()
        entry.write_bytes(b"metadata")
        regular = read()
        assert entry.read_bytes() == b"metadata"
        entry.unlink()
        entry.symlink_to(f.tmp)
        link = read()
        assert initial == "active" and link == "configured-awaiting-proof"
        return dict(no_metadata=initial, regular=regular, symlink=link)


def run(repo, cache, temp):
    before = clean(repo)
    older, newer = temp / "previous", temp / "base"
    archive(repo, COMMITS[18], older)
    archive(repo, COMMITS[19], newer)
    old = (older / MANIFEST).read_text()
    fresh = (newer / MANIFEST).read_text()
    results = []
    blocks = [
        (
            "pub(crate) fn invalidate_receipts_for_adapter_locked(",
            "/// Removes every receipt for a harness",
        ),
        (
            "pub(crate) fn invalidate_all_receipts_for_adapter_locked(",
            "/// Reads a persisted manifest through",
        ),
    ]
    for scanner, adapter, all_receipts in product([False, True], repeat=3):
        src = temp / f"{int(scanner)}{int(adapter)}{int(all_receipts)}"
        shutil.copytree(newer, src)
        if not scanner:
            shutil.copyfile(older / PRE, src / PRE)
        manifest = fresh
        for new, (a, b) in zip([adapter, all_receipts], blocks, strict=True):
            if not new:
                manifest = one(manifest, cut(fresh, a, b), cut(old, a, b))
        (src / MANIFEST).write_text(manifest)
        binary = build(src, cache)
        tests = repeat(
            lambda: dict(status=status(binary), startup=check("finder", binary))
        )
        print(
            scanner,
            adapter,
            all_receipts,
            tests[0]["status"]["regular"],
            tests[0]["startup"]["observed"],
            flush=True,
        )
        results.append(
            dict(
                scanner=scanner,
                adapter=adapter,
                all_receipts=all_receipts,
                preflight=sha256(src / PRE),
                manifest=sha256(src / MANIFEST),
                binary=sha256(binary),
                tests=tests,
            )
        )
    assert before == clean(repo)
    return dict(
        previous=COMMITS[18],
        base=COMMITS[19],
        cells=results,
        completed=datetime.now(timezone.utc).isoformat(),
        script=sha256(Path(__file__)),
        fixture=sha256(Path(__file__).with_name("checks.py")),
        intervention=sha256(Path(__file__).with_name("interventions.py")),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = ArgumentParser(description=__doc__)
    for key in ["repo", "cache", "out"]:
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        dump(a.out, run(a.repo.resolve(), a.cache.resolve(), Path(folder)))
