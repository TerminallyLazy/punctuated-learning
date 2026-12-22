"""Use a real, familiar Tree Ring fixture to test the diagnostic's build boundary.

Only the fixed public edit is compiled. The helper does not accept candidate or study records.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from account import FIELDS, v1
from common import HERE, ROOT
from gate import check_capture, logs_digest, through_gate
from live import now

# isort: split
from capture import clean, git, sha256
from coverage_trial import FAULT, MAIN, OLD, REPAIRED, one
from selection_oracle import target
from stress import build, commit

MENU = ("implicit", "explicit", "decoy")


def charge(key, start, test=False):
    end = now()
    c = dict.fromkeys(FIELDS, 0)
    c.update(
        id=key,
        start=start,
        finish=end,
        state="complete",
        permit=None,
        elapsed_ms=v1.millis(start, end),
        tests=int(test),
    )
    return c


def tree(p):
    return git(p, "rev-parse", "HEAD^{tree}")


def driver(r, repo, cache, events):
    assert r["run"] == "r11-complete"
    with TemporaryDirectory(prefix="writer-measure-") as td:
        setup = now()
        folder = Path(td) / "work"
        subprocess.run(
            ["git", "clone", "-q", "--no-local", "--no-checkout", repo, folder], check=True
        )
        git(folder, "switch", "-q", "--detach", REPAIRED)
        assert clean(folder) == REPAIRED
        outputs = []
        original = (folder / MAIN).read_text()
        altered = one(original, OLD, FAULT)
        for stage in ("base", "candidate"):
            if stage == "candidate":
                setup = now()
                (folder / MAIN).write_text(altered)
                commit(folder, "Familiar public Writer control")
                assert git(folder, "rev-parse", "HEAD^") == REPAIRED
                assert git(folder, "diff", "--name-only", REPAIRED, "HEAD") == str(MAIN)
            revision = clean(folder)
            identity = tree(folder)
            events.append("build_" + stage)
            cli = build(folder, cache)
            assert clean(folder) == revision and tree(folder) == identity
            binary = sha256(cli)
            build_meter = charge(stage + "-setup", setup)
            trials = []
            for test in MENU:
                for repeat in (1, 2):
                    begin = now()
                    assert clean(folder) == revision and sha256(cli) == binary
                    events.append(f"{stage}-{test}-{repeat}")
                    signal = target(cli, test)
                    assert (
                        clean(folder) == revision
                        and tree(folder) == identity
                        and sha256(cli) == binary
                    )
                    trials.append(
                        {
                            "test": test,
                            "repeat": repeat,
                            "raw": signal,
                            "cost": charge(events[-1], begin, True),
                        }
                    )
            outputs.append(
                {
                    "stage": stage,
                    "revision": revision,
                    "tree": identity,
                    "binary": binary,
                    "setup": build_meter,
                    "trials": trials,
                }
            )
        return outputs


def tools():
    names = [
        "coverage_trial.py",
        "selection_oracle.py",
        "stress.py",
        "capture.py",
        "checks.py",
        "interventions.py",
    ]
    paths = [ROOT / "lessons/experiments" / n for n in names] + [
        HERE / n for n in ("measure.py", "gate.py", "account.py")
    ]
    return {str(p.relative_to(ROOT)): sha256(p) for p in paths}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--repo", type=Path, required=True)
    args.add_argument("--capture", type=Path, required=True)
    args.add_argument("--cache", type=Path, required=True)
    opts = args.parse_args()
    repo = opts.repo.resolve(strict=True)
    cache = opts.cache.resolve()
    assert not cache.is_relative_to(repo) and clean(repo) == REPAIRED
    from read import invalid, number, unique

    data = json.loads(
        opts.capture.read_bytes().decode(),
        object_pairs_hook=unique,
        parse_int=number,
        parse_float=invalid,
        parse_constant=invalid,
    )
    check_capture(data)
    out = []
    for r in data["runs"]:
        events = []

        def run(row, events=events):
            return driver(row, repo, cache, events)

        entry = through_gate(r, run)
        entry.update(trace=events, input_sha256=logs_digest(r))
        out.append(entry)
        print(r["run"], len(events), "build and test entries", flush=True, file=sys.stderr)
    assert clean(repo) == REPAIRED
    print(json.dumps({"tools": tools(), "runs": out}, indent=2))


if __name__ == "__main__":
    main()
