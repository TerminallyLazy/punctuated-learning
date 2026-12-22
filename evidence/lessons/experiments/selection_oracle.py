"""Run every candidate check against disposable variants AFTER first-test choices are frozen.

Trusted public code only. The response log is read solely for digest/shape checks.
No model selection can change these edits, commands, probes or release decisions.
"""

import argparse
import json
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import checks
from build_history import COMMITS
from capture import clean, dump, sha256
from checks import HOSTS, Fixture, check
from finder_paths import status
from interventions import MAIN, MANIFEST, PLUGIN, PRE, archive, cut, one, repeat
from selection import ITEMS, OPTIONS, PLAN, REPAIRED
from selection import check as verify_choices
from stress import build


def change(key, src, legacy):
    if key in ("scanner", "cleanup"):
        if key == "scanner":
            target = PRE
            block = ("pub fn read_receipt_candidates(", "fn append_receipt_candidate(")
        else:
            target = MANIFEST
            block = (
                "pub(crate) fn invalidate_receipts_for_adapter_locked(",
                "/// Removes every receipt for a harness",
            )
        data = (src / target).read_text()
        replacement = one(
            data, cut(data, *block), cut((legacy / target).read_text(), *block)
        )
    elif key in ("worker", "chat"):
        target = PLUGIN
        data = (src / target).read_text()
        field = "config.readonly" if key == "worker" else "config.local"
        replacement = one(
            data,
            "return None if restricted() else GLOBAL",
            "return None if " + field + " or restricted() else GLOBAL",
        )
    elif key in ("omitted", "override"):
        target = MAIN
        data = (src / target).read_text()
        if key == "omitted":
            fragment = cut(
                data,
                '            let project = if project.is_none() && scope != "global" {',
                '            let scope = if scope == "auto" {',
            )
            replacement = one(data, fragment, "")
        else:
            replacement = one(
                data,
                'let project = if project.is_none() && scope != "global" {',
                'let project = if scope != "global" {',
            )
    else:
        raise ValueError(key)
    file = src / target
    before = sha256(file)
    file.write_text(replacement)
    assert before != sha256(file)
    return {"file": target, "before": before, "after": sha256(file)}


def target(binary, which):
    with tempfile.TemporaryDirectory() as path:
        f = Fixture(path, binary)
        f.cwd = f.cwd.rename(f.tmp / "Willow-A")
        f.root = f.cwd / ".tree-ring"
        f.init()
        name = {"explicit": f.cwd.name, "implicit": None, "decoy": "Other-B"}[which]
        args = ["--project", name] if name else []
        saved = f.ok(
            "remember",
            "Saffron wheels have six spokes.",
            "--event-type",
            "lesson",
            "--scope",
            "project",
            *args,
            "--agent-profile",
            "worker-a",
            "--workflow-id",
            "first",
            "--session-id",
            "first-session",
            "--operation-id",
            "wheel",
            "--source-ref",
            "fixture://wheel",
        )
        report = f.ok(
            "integrations",
            "preflight",
            "--harness",
            "codex",
            "--agent-profile",
            "worker-a",
            "--workflow-id",
            "second",
            "--session-id",
            "second-session",
        )
        assert report["state"] == "active"
        return {
            "label": saved.get("project"),
            "visible": "Saffron wheels have six spokes." in report["context"],
        }


def probe(key, src, binary, hosts, instrument):
    if key == "finder":
        signals = status(binary)
        start = check("finder", binary)
        tests = {
            "status": signals["regular"] == "active",
            "startup": start["ok"],
            "link": "symlink_refused" in start["controls"],
        }
        detail = {"status": signals, "startup": start}
    elif key == "host":
        with patch.object(checks, "HERE", instrument):
            detail = {
                k: check("host", binary, src, folder, v)
                for k, (v, folder) in hosts.items()
            }
        tests = {
            "reply": all(x["model_calls"] == 1 for x in detail.values()),
            **{k: x["receipt"] and x["global_active"] for k, x in detail.items()},
        }
    else:
        assert key == "inferred_project"
        detail = {k: target(binary, k) for k in OPTIONS[key]}
        tests = {k: obs["visible"] != (k == "decoy") for k, obs in detail.items()}
    assert set(tests) == set(OPTIONS[key])
    return {"passed": tests, "measurements": detail}


def inputs():
    return {
        f: sha256(Path(__file__).with_name(f))
        for f in (
            "selection_oracle.py",
            "selection.py",
            "checks.py",
            "intervention_host.py",
            "finder_paths.py",
            "interventions.py",
            "stress.py",
        )
    }


def run(repo, cache, log, old, new, work):
    hash_value = sha256(log)
    choices = [json.loads(x) for x in log.read_text().splitlines()]
    verify_choices(choices)
    stamp = datetime.now(timezone.utc)
    assert stamp > max(datetime.fromisoformat(x["measured"]) for x in choices)
    assert clean(repo) == REPAIRED
    hosts = {"old": ("0.10.1", old), "new": ("0.19.0", new)}
    assert all(clean(h) == HOSTS[v] for v, h in hosts.values())
    instrument = work / "probe"
    instrument.mkdir()
    shutil.copyfile(
        Path(__file__).with_name("intervention_host.py"), instrument / "host_turn.py"
    )
    base = work / "base"
    legacy = work / "earlier"
    archive(repo, REPAIRED, base)
    archive(repo, COMMITS[18], legacy)
    fixed = build(base, cache)
    # Keep an immutable copy while Cargo rebuilds the target path.
    binary = work / "unchanged"
    shutil.copy2(fixed, binary)
    baseline = {}
    for k in OPTIONS:
        pair = repeat(lambda: probe(k, base, binary, hosts, instrument))
        assert all(pair[0]["passed"].values())
        baseline[k] = pair
        print(k, "baseline checked", flush=True)
    results = {}
    for slug, (key, _) in ITEMS.items():
        src = work / slug
        shutil.copytree(base, src)
        edit = change(slug, src, legacy)
        test_binary = binary if key == "host" else build(src, cache)
        pair = repeat(lambda: probe(key, src, test_binary, hosts, instrument))
        results[slug] = {
            "case": key,
            "edit": edit,
            "executable": sha256(test_binary),
            "observations": pair,
        }
        print(slug, pair[0]["passed"], flush=True)
    assert clean(repo) == REPAIRED and sha256(log) == hash_value
    assert all(clean(h) == HOSTS[v] for v, h in hosts.values())
    return {
        "base": REPAIRED,
        "earlier": COMMITS[18],
        "log": hash_value,
        "plan": sha256(PLAN),
        "scripts": inputs(),
        "binary": sha256(binary),
        "hosts": {k: HOSTS[v] for k, (v, _) in hosts.items()},
        "controls": baseline,
        "edits": results,
        "started": stamp.isoformat(),
        "completed": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["repo", "cache", "choices", "old", "new", "out"]:
        parser.add_argument("--" + arg, type=Path, required=True)
    a = parser.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    with tempfile.TemporaryDirectory() as folder:
        dump(
            a.out,
            run(
                a.repo.resolve(),
                a.cache.resolve(),
                a.choices,
                a.old.resolve(),
                a.new.resolve(),
                Path(folder),
            ),
        )
