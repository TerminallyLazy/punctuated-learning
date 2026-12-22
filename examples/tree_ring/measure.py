"""Measure reviewed writer edits in a disposable copy. No model actions or Git writes."""
import argparse
from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "evidence"
sys.path.insert(0, str(ROOT / "lessons/experiments"))
from selection_oracle import target  # noqa: E402

TREE = "e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527"
MAIN = "crates/tree-ring-memory-cli/src/main.rs"
ACTIONS = ["implicit", "explicit", "decoy"]
LOCAL = "activation::local_project_label(&cli.root)?"
START = '            let project = if project.is_none() && scope != "global" {'
OLD = START + "\n                " + LOCAL + "\n            } else {\n                project\n            };"

# Fixed source templates, with short task descriptions in a separate file. The
# checker obtains its labels only from the second workflow's actual observations.
def inferred(expr):
    return OLD.replace(LOCAL, LOCAL + ".map(|v| " + expr + ")")


def supplied(expr):
    return OLD.replace("\n                project\n", "\n                project.map(|v| " + expr + ")\n")


def overwrite(expr):
    return OLD.replace("\n                project\n", "\n                " + expr + "\n")


EDITS = {
    "w01": inferred('v.replace("-", "_")'),
    "w02": supplied('v.replace("-", "_")'),
    "w03": supplied("v.to_ascii_lowercase()"),
    "w04": supplied('format!("ns-{v}")'),
    "w05": inferred("v.to_ascii_uppercase()"),
    "w06": supplied("v.split('-').next().unwrap_or_default().to_owned()"),
    "w07": supplied('format!("{v}-backup")'),
    "w08": inferred('format!("ws-{v}")'),
    "w09": overwrite(LOCAL),
    "w10": overwrite(LOCAL + ".or(project)"),
    "w11": OLD.replace('project.is_none() && scope', 'scope'),
    "w12": inferred("v.chars().take(4).collect::<String>()"),
    "w13": overwrite("[" + LOCAL + ", project].into_iter().flatten().next()"),
    "w14": overwrite("{ let local = " + LOCAL + "; if project != local { local } else { project } }"),
    "w15": supplied("v.chars().filter(|c| c.is_alphanumeric()).collect::<String>()"),
    "w16": inferred('format!("{v}-local")'),
}


def digest(path):
    with path.open("rb") as f:
        return sha256(f.read()).hexdigest()


def stage(src, cache, label, code):
    main = src / MAIN
    main.write_text(code)
    identity = digest(main)
    print("Measuring", label, identity[:12], file=sys.stderr, flush=True)
    started = datetime.now(UTC).isoformat()
    tick = time.monotonic()
    env = dict(os.environ, CARGO_TARGET_DIR=str(cache), CARGO_INCREMENTAL="0",
               CARGO_PROFILE_DEV_DEBUG="0", CARGO_BUILD_JOBS="3")
    subprocess.run(["cargo", "build", "--locked", "--offline", "-q", "-p",
                    "tree-ring-memory-cli", "--bin", "tree-ring"], check=True, cwd=src,
                   env=env, timeout=1200)
    binary = cache / "debug/tree-ring"
    signature = digest(binary)
    tests = []
    for _ in range(2):
        signals = {k: target(binary, k) for k in ACTIONS}
        assert signature == digest(binary) and digest(main) == identity
        tests.append(signals)
    if tests[0] != tests[1]:
        raise RuntimeError("Repeats disagree, refusing evidence")
    return dict(id=label, input_sha256=identity, binary_sha256=signature, repeats=tests,
                started=started, ended=datetime.now(UTC).isoformat(),
                elapsed_ms=round(1000 * (time.monotonic() - tick)))


def outcomes(row):
    values = row["repeats"]
    if len(values) != 2 or values[0] != values[1] or set(values[0]) != set(ACTIONS):
        raise ValueError("Incomplete measurements")
    if any(type(v["visible"]) is not bool for v in values[0].values()):
        raise ValueError("Non-Boolean observation")
    # For this task the best first test is one that exposes the edit on both trials.
    return {k: v["visible"] == (k == "decoy") for k, v in values[0].items()}


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="Private disposable Cargo target")
    parser.add_argument("--out", type=Path, required=True, help="New output JSON file")
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit("Use a new output file.")
    cache = args.cache.resolve()
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Archive a tree object from the project root. Running inside evidence/ would
    # make Git filter the exported snapshot by that directory prefix.
    git = ["git", "-C", str(ROOT.parent)]
    tree = subprocess.check_output(git + ["rev-parse", "HEAD:evidence/Tree-Ring-Memory"], text=True).strip()
    if tree != TREE:
        raise SystemExit("Use the pinned Tree Ring source snapshot.")
    tasks = json.loads((HERE / "tasks.json").read_text())
    assert [x["id"] for x in tasks] == list(EDITS) and len(set(EDITS.values())) == len(EDITS)
    os.umask(0o077)
    with TemporaryDirectory() as td:
        src = Path(td)
        with subprocess.Popen(git + ["archive", TREE], stdout=subprocess.PIPE) as proc:
            subprocess.run(["tar", "-x", "-C", src], stdin=proc.stdout, check=True)
            if proc.wait():
                raise SystemExit("Snapshot export failed.")
        before = (src / MAIN).read_text()
        assert before.count(OLD) == 1 and before == (ROOT / "Tree-Ring-Memory" / MAIN).read_text()
        baseline = stage(src, cache, "base", before)
        assert not any(outcomes(baseline).values())
        trials = []
        for ident, fragment in EDITS.items():
            row = stage(src, cache, ident, before.replace(OLD, fragment))
            trials.append(row)
            print("Detected by", [k for k, ok in outcomes(row).items() if ok], file=sys.stderr)
        restored = stage(src, cache, "restoration", before)
        assert not any(outcomes(restored).values())
        report = dict(tree=tree, source=MAIN, runner=digest(Path(__file__)),
                      probe=digest(ROOT / "lessons/experiments/selection_oracle.py"),
                      tasks=digest(HERE / "tasks.json"), base=baseline, cases=trials,
                      restoration=restored)
    with args.out.open("x") as out:
        out.write(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
