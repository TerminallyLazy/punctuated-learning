"""Check investigation and contrast approval separately on B <- E <- restoration.

All state is synthetic and local. No model, live store or user checkout participates.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Run without -O.")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chronology import make
from containment import KEY, READ, Lab


def study(exe):
    with TemporaryDirectory(prefix="tree-ring-ancestry-") as tmp:
        root = Path(tmp).resolve()
        lab = Lab(root, exe)

        def git(*args):
            return subprocess.check_output(
                [
                    "git",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "-c",
                    "commit.gpgsign=false",
                    "-c",
                    "core.hooksPath=/dev/null",
                    *args,
                ],
                cwd=lab.tree,
                env=lab.env,
                stderr=subprocess.PIPE,
                text=True,
            ).strip()

        def select(rev):
            git("switch", "--quiet", "--detach", rev)
            assert not git("status", "--porcelain") and git("rev-parse", "HEAD") == rev
            lab.rev = rev

        base = lab.rev
        target = lab.tree / "read.rs"
        initial = target.read_bytes()
        target.write_bytes(initial + b"teaching edit\n")
        git("commit", "-qam", "E")
        edit = git("rev-parse", "HEAD")
        target.write_bytes(initial)
        git("commit", "-qam", "restoration")
        child = git("rev-parse", "HEAD")
        assert git("rev-list", "--parents", "-n", "1", edit) == edit + " " + base
        assert git("rev-list", "--parents", "-n", "1", child) == child + " " + edit
        assert (
            git("rev-parse", base + "^{tree}")
            == git("rev-parse", child + "^{tree}")
            != git("rev-parse", edit + "^{tree}")
        )
        assert git("diff", "--name-only", base, edit) == "read.rs"
        tests = {}
        for name, rev in (("team", base), ("solo", base), ("descendant_control", child)):
            select(edit)
            lab.start(name)
            if name == "team":
                earlier = make(lab, root / "E", "failed", None)
                earlier["guidance"] = None
            old = lab.run("record", "--proof", root / "E/proof.json", trial=earlier)["id"]
            lab.read(old, "pending_review")
            select(rev)
            on_base = rev == base
            if on_base:
                assert git("merge-base", edit, base) == base != edit
            else:
                assert git("merge-base", edit, child) == edit
            # Both study ledgers consume one common base measurement.
            if name == "team":
                current = make(lab, root / "B", "worked", old)
            if name == "descendant_control":
                current = make(lab, root / "C", "worked", old)
            proof = root / ("B" if on_base else "C") / "proof.json"
            head = lab.run("record", "--proof", proof, trial={**current, "previous": old})["id"]
            row = lab.run(*READ)
            assert row["status"] == "pending_review" and row["id"] == head and row["lesson"] == KEY
            assert row["used_bytes"] == 0 and not row["context"] and row["comparison"] == "reversed"
            args = ["investigate", "--lesson", KEY]
            if on_base:
                check = lab.run(
                    *args, error="both observed revisions must be in this checkout history"
                )
                # The documented stop-on-error flow ends here. Observe the unchanged hold.
                lab.read(head, "pending_review")
            else:
                report = lab.run(*args)
                assert (
                    report["comparison"] == "reversed"
                    and report["previous"] == old
                    and report["id"] == head
                )
                check = "reversed"
            # Separate fixture control only. Never an instruction to continue a stopped study.
            lab.run(
                "approve",
                "--lesson",
                KEY,
                "--expected",
                head,
                "--contrast",
                old,
                "--proof",
                proof,
                "--by",
                "tester",
            )
            ready = lab.run(*READ)
            assert ready["id"] == head and ready["status"] == "ready"
            packet = json.loads(ready["context"])
            prior = packet["historical_contrast_only"]
            assert (prior["id"], prior["revision"], prior["outcome"]) == (old, edit, "failed")
            seen = packet["current"]
            assert (seen["id"], seen["revision"], seen["outcome"]) == (head, rev, "worked")
            assert not git("status", "--porcelain")
            tests[name] = {
                "checkout": "B" if on_base else "C",
                "tree_matches_B": True,
                "E_in_history": not on_base,
                "comparison": row["comparison"],
                "investigate": check,
                "procedure_stops": on_base,
                "independent_approval_control": "ready",
                "matched_both_ids": True,
            }
        assert tests["team"] == tests["solo"]
        return {"history": ["B", "E", "C"], "stores": tests, "cli_calls": lab.calls}


if __name__ == "__main__":
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("executable", type=Path)
    print(
        json.dumps(study(p.parse_args().executable.resolve(strict=True)), indent=2, sort_keys=True)
    )
