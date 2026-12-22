"""A controlled proof fixture, not a model benchmark. No agent-generated code is run.
A donor's reverse-equality example motivates testing an edit, including abstention.
The mappings and the grammar are intentionally hand-authored.
"""

import hashlib
import json
import sys
import tempfile
from pathlib import Path

from antt_probe import HERE, REV, call, new_project


def goal(maps, orientation, binders):
    a, b, w = binders
    left, right = a, b
    base = w
    for fn in maps:
        left = f"({fn} {left})"
        right = f"({fn} {right})"
        base = f"(ap {fn} {base})"
    first, last = (right, left) if orientation == "reverse" else (left, right)
    params = "".join(f"({fn} : A → A) " for fn in maps)
    ty = f"{{A : Type 0}} {params}({a} {b} : A) → {a} ≡ {b} → {first} ≡ {last}"
    args = " ".join([*maps, a, b, w])
    # This predicate uses the displayed endpoints, never the checker labels.
    invert = first == right and last == left
    return (
        ty,
        args,
        {
            "local": base,
            "copy": f"sym {base}",
            "scoped": f"sym {base}" if invert else base,
            "builtin": "cc",
            "retry": "first_of (assumption, cc)",
        },
    )


def fixture(ty, args, body):
    imports = ["◌≡◌"]
    if "ap " in body:
        imports.insert(0, "ap")
    if "sym " in body:
        imports.insert(0, "sym")
    return f"from std.Path use {', '.join(imports)}\n\npub result : {ty}\nresult {args} = {body}\n"


def check(root, folder, source):
    cache = new_project(folder, root / "lib", source)
    proc = call(folder, cache, "antt", "report", "--no-cache", "src/Lib.antt")
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr[:800])
    d = json.loads(proc.stdout)
    counters = d["counters"]
    assert not d["caught"] and len(d["declarations"]) == 1, str(d)[:600]
    result = {
        "reported_exit": proc.returncode,
        "verdict": d["verdict"],
        "steps": {k: v for k, v in counters.items() if k.endswith("_steps")},
    }
    if proc.returncode:
        assert d["verdict"] == "rejected:user", d["verdict"]
        result["diagnostic"] = [e.get("kind") for e in d["declarations"][0]["errors"]]
        return result
    assert (
        d["verdict"] == "accepted"
        and d["holes"] == {"declarations": 0, "goals": 0}
        and d["stopped"] is None
    )
    assert d["trust"] == {
        "assumed": [],
        "clean": True,
        "native_extensions": [],
        "on_trust": [],
        "on_trust_elsewhere": 0,
    }
    # Separate clean directory check writes the files for the proved kernel.
    p = call(folder, cache, "antt", "check", "src")
    slow = call(folder, cache, "antt-core", "--show", "trial.result", str(cache))
    if p.returncode or slow.returncode:
        raise RuntimeError(
            [p.stdout[-500:], p.stderr[-500:], slow.stdout[-500:], slow.stderr[-500:]]
        )
    result.update(core_exit=slow.returncode)
    return result


def exercise(root):
    import subprocess

    if (
        subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        != REV
    ):
        raise ValueError("unexpected rattle revision")
    checks = {}
    rows = []
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        for depth in range(4):
            for direction in ("forward", "reverse"):
                ty, args, bodies = goal("fgk"[:depth], direction, "xyp" if depth == 0 else "uvh")
                for policy, body in bodies.items():
                    source = fixture(ty, args, body)
                    key = hashlib.sha256(source.encode()).hexdigest()
                    if key not in checks:
                        checks[key] = check(root, Path(td) / str(len(checks)), source)
                    rows.append(
                        dict(
                            depth=depth,
                            direction=direction,
                            policy=policy,
                            goal=ty,
                            proof=body,
                            source_sha256=key,
                            **checks[key],
                        )
                    )
    stats = {}
    for policy in bodies:
        subset = [row for row in rows if row["policy"] == policy and row["depth"] > 0]
        passed = [r for r in subset if r.get("core_exit") == 0]
        stats[policy] = {
            "total": len(subset),
            "passed": len(passed),
            "forward": sum(r["direction"] == "forward" for r in passed),
            "reverse": sum(r["direction"] == "reverse" for r in passed),
            "elab": sum(r["steps"]["elab_steps"] for r in passed),
            "kernel": sum(r["steps"]["kernel_steps"] for r in passed),
        }
    return {"revision": REV, "distinct_sources": len(checks), "stats": stats, "rows": rows}


if __name__ == "__main__":
    result = exercise(Path(sys.argv[1]).resolve())
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/proof_exercise.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    )
    print(result["stats"])
