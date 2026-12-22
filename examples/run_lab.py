"""Generate a public classroom run from recorded experiments using fresh local a0lite agents."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from punctuated.contracts import file_hash, fingerprint, read_json, require, sha
from punctuated.demo import exercise, summary
from a0lite_team import Team
from tree_ring import measure as writer
from antt import measure as proof


def measurements(name):
    folder = HERE / name
    cfg = read_json(folder / "pilot.json")
    tasks = read_json(folder / "tasks.json")
    report = read_json(folder / "measurements.json")
    require(len(report["cases"]) == len(tasks), "Task count changed")
    cases = []
    if name == "tree_ring":
        require(report["runner"] == file_hash(folder / "measure.py") and
                report["tasks"] == file_hash(folder / "tasks.json") and
                report["probe"] == file_hash(HERE.parent / "evidence/lessons/experiments/selection_oracle.py"),
                "Writer instrument changed")
        src = (HERE.parent / "evidence/Tree-Ring-Memory" / writer.MAIN).read_text()
        require(report["tree"] == writer.TREE and
                all(not any(writer.outcomes(report[x]).values()) and
                    report[x]["input_sha256"] == sha(src.encode()) for x in ("base", "restoration")),
                "Base or restoration failed")
    for i, (card, row) in enumerate(zip(tasks, report["cases"], strict=True), 1):
        require(card["id"] == row["id"], "Wrong measurement")
        if name == "tree_ring":
            edited = src.replace(writer.OLD, writer.EDITS[card["id"]])
            subject = sha(edited.encode())
            require(subject == row["input_sha256"], "Source differs")
            results = writer.outcomes(row)
            verifier = "tree-ring-writer"
            why = "Both repeats agreed. First-choice credit requires exposing this edit."
        else:
            actual, head, bodies = proof.fixture(i, *proof.GOALS[i - 1])
            require(actual == card and row["goal"] == sha(head.encode()), "The goal changed")
            subject = row["goal"]
            results = {}
            for k, v in row["trials"].items():
                program = (folder / "Path.antt").read_text() + "\n" + head + bodies[k] + "\n"
                require(v["source"] == sha(program.encode()), "Changed proof term or question")
                ok = v["verdict"] == "accepted" and v["kernel"] is not None
                require(ok or (v["verdict"] == "rejected:user" and v["errors"] == ["TypeMismatch"]),
                        "Inconclusive proof")
                results[k] = ok
            verifier = "antt"
            why = "The accepted term inhabits the fixed goal. The other term failed type checking."
        require(sum(results.values()) == 1, "Expected one independently verified action")
        cases.append(dict(task=card, outcomes=results, subject=subject, verifier=verifier,
                          why=why, evidence=dict(row_sha256=fingerprint(row),
                                                 report=file_hash(folder / "measurements.json"))))
    spans = [(0, 4, 7), (7, 11, 16)] if name == "tree_ring" else [(0, 4, 8)]
    return dict(name=name, config=cfg,
                rounds=[dict(train=cases[a:b], validation=cases[b:c]) for a, b, c in spans])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", type=Path, required=True)
    parser.add_argument("--gguf", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", choices=("tree_ring", "antt"))
    args = parser.parse_args()
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    with Team(args.host, args.gguf) as teacher:
        for name in ([args.only] if args.only else ["tree_ring", "antt"]):
            source = measurements(name)
            results = exercise(source, teacher=teacher, folder=HERE / name)
            (args.out / f"{name}.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
            print(summary(results, cold=True).replace("isolated replay", "fresh local teaching"), flush=True)


if __name__ == "__main__":
    main()
