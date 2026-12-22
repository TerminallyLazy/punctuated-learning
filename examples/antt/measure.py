"""A non-Git workload. Two bounded proof strategies, a fixed evaluator and real AnTT verdicts."""
from __future__ import annotations

from pathlib import Path
import json
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from punctuated.contracts import decode, file_hash, require, sha
from punctuated.verification import tools, run_tool, clean_report

GOALS = [
    ("x", "y", "", False), ("x", "y", "", True), ("u", "v", "f", True),
    ("x", "z", "fg", True), ("s", "t", "h", False), ("a", "b", "ghk", True),
    ("p0", "p1", "fhkg", True), ("u", "v", "fgk", False),
]


def fixture(i, x, y, functions, swapped):
    left, right, expr = x, y, "p"
    params = ""
    for name in functions:
        params += f"({name} : A → A) "
        left, right = f"({name} {left})", f"({name} {right})"
        expr = f"(lift {name} {expr})"
    a, b = (right, left) if swapped else (left, right)
    goal = f"{{A : Type 0}} {params}({x} {y} : A) → Eq {x} {y} → Eq {a} {b}"
    head = f"pub solve : {goal}\nsolve {' '.join([*functions, x, y, 'p'])} = "
    # Structural features of the visible goal. No checker result is passed to the agent.
    card = dict(id=f"p{i:02}", summary=f"Given {x} = {y}, prove {a} = {b}.",
                signals=["equality", "permuted" if a == right else "aligned", f"depth-{len(functions)}"])
    return card, head, {"lift": expr, "invert": "flip " + expr}


def attempt(bins, source):
    with tempfile.TemporaryDirectory(prefix="proof-trial-") as td:
        root = Path(td)
        cache = root / "cache"
        cache.mkdir()
        (root / "src").mkdir()
        (root / "antt-project.json").write_text('{"name":"goal","mounts":{}}\n')
        (root / "src/Lib.antt").write_text(source)
        report = run_tool(bins["antt"], ["report", "--no-cache", "src/Lib.antt"], root, root / "fast")
        doc = decode(report.stdout)
        result = dict(source=sha(source.encode()), verdict=doc["verdict"],
                      steps={k: val for k, val in doc["counters"].items() if k.endswith("_steps")})
        if report.returncode == 1:
            errors = [e["kind"] for d in doc["declarations"] for e in d.get("errors", [])]
            require(doc["verdict"] == "rejected:user" and errors and not doc["caught"]
                    and not doc["stopped"] and not any(doc["holes"].values()),
                    f"Unresolved AnTT diagnostic {doc['stopped']}")
            result.update(errors=errors, kernel=None)
            return result
        require(report.returncode == 0, "AnTT invocation or resource failure")
        clean_report(report.stdout)
        check = run_tool(bins["antt"], ["check", "src"], root, cache)
        require(check.returncode == 0, "Cold AnTT check failed")
        core = run_tool(bins["antt-core"], ["--hashes", "--show", "goal.solve", str(cache)], root, cache)
        details = (core.stdout + core.stderr).decode()
        statement = re.findall(r'content hash of the statement of "goal.solve": ([0-9a-f]{64});', details)
        require(core.returncode == 0 and "passed" in details.splitlines() and len(statement) == 1
                and "axioms: none" in details and "native extensions enabled: none" in details
                and "items that took an answer from native code: 0" in details, "Kernel refused goal")
        result.update(kernel=statement[0], errors=[])
        return result


def measure():
    bins = tools()
    path = (HERE / "Path.antt").read_text()
    cards, cases = [], []
    for i, spec in enumerate(GOALS, start=1):
        card, head, bodies = fixture(i, *spec)
        cards.append(card)
        values = {act: attempt(bins, path + "\n" + head + expr + "\n") for act, expr in bodies.items()}
        require(sum(x["verdict"] == "accepted" for x in values.values()) == 1, "Bad control")
        cases.append(dict(id=card["id"], goal=sha(head.encode()), trials=values))
    return cards, dict(prover={k: file_hash(v) for k, v in bins.items()}, cases=cases)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, payload in zip(("tasks", "measurements"), measure(), strict=True):
        (out / f"{name}.json").write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n")
