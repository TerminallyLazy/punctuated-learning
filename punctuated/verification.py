"""Compile a bounded routing change into a closed AnTT proposition.

Only fixed templates and enumerated indices reach the prover. User text and model
output never become proof code. A kernel result concerns the recorded finite rows.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .contracts import Blocked, decode, file_hash, fingerprint, require, sha

RATTLE_REV = "3237c1496bb7566637d2bacf51c67d8c984d4e56"
CLEAN = dict(assumed=[], clean=True, native_extensions=[], on_trust=[], on_trust_elsewhere=0)

LANGUAGE = """pub data Flag : Type 0 where
  off on : Flag

pub data Action : Type 0 where
  vacant conflict %s : Action

abbrev pub both : Flag → Flag → Flag
both on b = b
both off b = off

abbrev pub invert : Flag → Flag
invert on = off
invert off = on

abbrev pub preserves : Flag → Flag → Flag
preserves on new = new
preserves off new = on

abbrev pub merge : Action → Action → Action
merge vacant b = b
merge a vacant = a
%s
merge _ _ = conflict

abbrev pub extend : Flag → Action → Action → Action
extend off a b = a
extend on a b = merge a b

abbrev pub valid : Action → Flag
valid conflict = off
valid _ = on

abbrev pub Eq : {A : Type 0} → A → A → Type 0
Eq {A = A} a b = (i : 𝕀) → A [ i = 0 ↦ a | i = 1 ↦ b ]

abbrev pub same : {A : Type 0} {x : A} → Eq x x
same {x = x} = λ _. x

pub unchanged : (a b : Action) → Eq (extend off a b) a
unchanged a b = same
"""


def conjunction(parts):
    """A balanced term keeps checker depth bounded."""
    if not parts:
        return "on"
    if len(parts) == 1:
        return parts[0]
    n = len(parts) // 2
    return f"(both {conjunction(parts[:n])} {conjunction(parts[n:])})"


def render(cfg, parent, change, rows, wins, preserved):
    require(1 <= len(rows) <= 100 and len(parent) <= 32, "Proof exceeds the pilot bounds")
    ids = [r["id"] for r in rows]
    require(len(ids) == len(set(ids)), "Duplicate validation case")
    required = cfg["min_gains"]
    require(len(set(wins)) >= required and preserved and set(wins + preserved) <= set(ids),
            "Missing gain or preservation witness")
    names = {key: "act" + str(n) for n, key in enumerate(sorted(cfg["actions"]))}
    program = [LANGUAGE % (" ".join(names.values()),
                           "\n".join(f"merge {a} {a} = {a}" for a in names.values()))]
    promises = []

    def flag(value):
        return "on" if value else "off"

    for i, row in enumerate(rows):
        signals, outcomes = row["task"]["signals"], row["outcomes"]
        require(outcomes.keys() == names.keys() and all(type(v) is bool for v in outcomes.values()),
                "The witness needs a complete independent verdict for every action")
        # Each case defines the extensional success predicate. Vacant means use the default.
        program.append(f"abbrev pub ok{i} : Action → Flag")
        for key, name in names.items():
            program.append(f"ok{i} {name} = {flag(outcomes[key])}")
        program.extend([f"ok{i} vacant = {flag(outcomes[cfg['default']])}", f"ok{i} conflict = off", ""])

        def add(rule, previous, signals=signals):
            hit = conjunction([flag(term in signals) for term in rule["all"]])
            return f"(extend {hit} {previous} {names[rule['action']]})"

        old = "vacant"
        for rule in parent:
            old = add(rule, old)
        new = add(change, f"old{i}")
        program.extend([f"abbrev pub old{i} : Action", f"old{i} = {old}",
                        f"abbrev pub new{i} : Action", f"new{i} = {new}", ""])
        a, b = f"(ok{i} old{i})", f"(ok{i} new{i})"
        promises.extend([f"(valid new{i})", f"(preserves {a} {b})"])
        if row["id"] in wins[:required]:
            promises.extend([f"(invert {a})", b])
        if row["id"] == preserved[0]:
            promises.extend([a, b])
    require(len(set(wins[:required])) == required, "Duplicate gain witness")
    program.extend([f"pub approve : Eq {conjunction(promises)} on", "approve = same", ""])
    return "\n".join(program)


def tools():
    paths = {name: shutil.which(name) for name in ("antt", "antt-core")}
    require(all(paths.values()), "Install the pinned antt and antt-core, or run the offline demo")
    return {k: Path(v).resolve(strict=True) for k, v in paths.items()}


def checked_tools():
    return {key: file_hash(path) for key, path in tools().items()}


def run_tool(exe, args, cwd, cache):
    try:
        return subprocess.run([str(exe), *args], cwd=cwd, capture_output=True, timeout=90,
                              env={"PATH": os.defpath, "ANTT_CACHE_DIR": str(cache), "LANG": "C.UTF-8"})
    except subprocess.TimeoutExpired as exc:
        raise Blocked("AnTT time budget exhausted") from exc


def clean_report(raw):
    doc = decode(raw)
    require(doc["verdict"] == "accepted" and not doc["caught"] and doc["stopped"] is None
            and doc["holes"] == {"declarations": 0, "goals": 0} and doc["trust"] == CLEAN
            and bool(doc["declarations"]) and not any(d["errors"] for d in doc["declarations"]),
            "Unclean AnTT verification")
    return {k: v for k, v in doc["counters"].items() if k.endswith("_steps")}


def prove(program):
    binaries = tools()
    expected = checked_tools()
    with TemporaryDirectory(prefix="punctuated-antt-") as tmp:
        root = Path(tmp)
        (root / "src").mkdir()
        (root / "antt-project.json").write_text('{"name":"release","mounts":{}}\n')
        source = root / "src/Lib.antt"
        source.write_text(program, encoding="utf-8")
        cold, scratch = root / "objects", root / "diagnostics"
        cold.mkdir()
        scratch.mkdir()
        report = run_tool(binaries["antt"], ["report", "--no-cache", "src/Lib.antt"], root, scratch)
        require(report.returncode == 0, f"AnTT refused the release proposition (exit {report.returncode})")
        steps = clean_report(report.stdout)
        # The slow kernel needs the objects from a normal directory check in a NEW cache.
        require(not list(cold.iterdir()), "Expected an empty kernel cache")
        check = run_tool(binaries["antt"], ["check", "src"], root, cold)
        require(check.returncode == 0 and source.read_bytes() == program.encode(), "Cold check failed")
        statements = {}
        for theorem in ("unchanged", "approve"):
            target = "release." + theorem
            slow = run_tool(binaries["antt-core"], ["--hashes", "--show", target, str(cold)], root, cold)
            lines = (slow.stdout + slow.stderr).decode().splitlines()
            text = "\n".join(lines)
            bound = re.findall(r'-- content hash of the statement of "' + re.escape(target) +
                               r'": ([0-9a-f]{64});', text)
            require(slow.returncode == 0 and len(bound) == 1 and "passed" in lines and
                    "axioms: none" in text and "native extensions enabled: none" in text and
                    "items that took an answer from native code: 0" in text, "Kernel check failed")
            records = [s for s in lines if s.startswith("-- content hash of ")]
            statements[target] = dict(statement=bound[0], dependencies=fingerprint(records))
        require(checked_tools() == expected and file_hash(source) == sha(program.encode()),
                "Prover or proposition changed during verification")
    return dict(engine="antt", tools=expected, program=sha(program.encode()), steps=steps,
                theorems=statements, holes=0, axioms=0)
