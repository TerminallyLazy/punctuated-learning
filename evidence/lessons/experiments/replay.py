"""Reproduce and score adjacent observed behaviors. Run only against reviewed, trusted sources."""

import argparse
import hashlib
import json
import platform
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from build_history import COMMITS, ROOT, sha256
from catalog import CASES, link
from checks import HOSTS, check


def git(repo, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", repo, *args], text=True
    ).strip()


def inputs(repo, rev, case):
    entries = {x: None for x in CASES[case]["watch"]}
    for row in git(repo, "ls-tree", rev, "--", *entries).splitlines():
        identity, name = row.split("\t")
        entries[name] = identity
    return entries


def digest(data):
    return hashlib.sha256(
        json.dumps(
            data, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()


def evaluate(cases, policy):
    out = {
        "comparisons": 0,
        "changed": 0,
        "stale_reuse": 0,
        "paused_changes": 0,
        "paused_stable": 0,
        "reused_stable": 0,
    }
    for a, b in cases:
        changed = a["observed"] != b["observed"]
        pause = policy(a, b)
        out["comparisons"] += 1
        out["changed"] += int(changed)
        out[
            ("paused_changes" if pause else "stale_reuse")
            if changed
            else ("paused_stable" if pause else "reused_stable")
        ] += 1
    return out


def run(repo, build, hosts, out):
    started = datetime.now(UTC).isoformat()
    builds = json.loads((build / "builds.json").read_text())
    assert [item["revision"] for item in builds] == COMMITS
    for v, h in hosts.items():
        assert git(h, "rev-parse", "HEAD") == HOSTS[v] and not git(
            h, "status", "--porcelain"
        ), v
    for item in builds:
        assert sha256(build / "bin" / item["revision"][:7]) == item["sha256"]
    for a, b in zip(COMMITS, COMMITS[1:]):
        assert git(repo, "rev-parse", b + "^1") == a
    tests = [
        (i, case, host)
        for i in range(len(COMMITS))
        for case in CASES
        if case not in ("finder", "host") or i >= 17
        for host in (list(hosts) if case == "host" else [None])
    ]
    probe = digest(
        {p: sha256(ROOT / "experiments" / p) for p in ("checks.py", "host_turn.py")}
    )

    def observe(args):
        i, case, host = args
        revision = COMMITS[i]
        short = revision[:7]
        extra = (build / "snapshots" / short, hosts[host], host) if host else ()
        result = check(case, build / "bin" / short, *extra)
        row = dict(
            case=case,
            revision=revision,
            version=builds[i]["version"],
            host_revision=HOSTS.get(host),
            watch=inputs(repo, revision, case),
            binary=builds[i]["sha256"],
            probe=probe,
            source=link(case),
            **result,
        )
        row["digest"] = digest(row)
        return row

    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(observe, tests))
    comparisons = []
    for case in CASES:
        entries = [x for x in rows if x["case"] == case]
        if case == "host":
            # Orthogonal edges. Test either one host upgrade or one source upgrade at a time.
            groups = [[r for r in entries if r["host"] == h] for h in hosts]
            groups += [[r for r in entries if r["revision"] == s] for s in COMMITS[17:]]
        else:
            groups = [entries]
        for group in groups:
            comparisons.extend(zip(group, group[1:]))

    def repo(a, b):
        return a["watch"] != b["watch"]

    def both(a, b):
        return repo(a, b) or a["host_revision"] != b["host_revision"]

    modes = {
        "repeat": lambda a, b: False,
        "commit": lambda a, b: a["revision"] != b["revision"],
        "files": repo,
        "files_host": both,
        "replay_all": lambda a, b: True,
    }
    scores = {k: evaluate(comparisons, mode) for k, mode in modes.items()}
    edges = [
        {
            "previous": a["digest"],
            "next": b["digest"],
            "case": a["case"],
            "changed": a["observed"] != b["observed"],
            "files": [p for p, v in a["watch"].items() if b["watch"][p] != v],
            "host": a["host_revision"] != b["host_revision"],
        }
        for a, b in comparisons
    ]
    doc = {
        "format": "tree-ring-replay/1",
        "started": started,
        "ended": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "git": git_version(),
        "rust": rust_version(),
        "snapshots": builds,
        "hosts": HOSTS,
        "checks": rows,
        "edges": edges,
        "scores": scores,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print("Trials", len(rows), "Edges", len(edges))
    print(json.dumps(scores, indent=2))
    for a, b in comparisons:
        if a["observed"] != b["observed"]:
            print(
                a["case"],
                a["revision"][:7],
                b["revision"][:7],
                a.get("host", ""),
                b.get("host", ""),
                a["observed"],
                b["observed"],
            )


def git_version():
    return subprocess.check_output(["git", "--version"], text=True).strip()


def rust_version():
    return subprocess.check_output(["rustc", "--version"], text=True).strip()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repository", type=Path)
    p.add_argument("builds", type=Path)
    for v in HOSTS:
        p.add_argument("--host-" + v, dest=v, required=True, type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "results/replay.json")
    a = p.parse_args()
    run(
        a.repository.resolve(),
        a.builds.resolve(),
        {v: vars(a)[v].resolve() for v in HOSTS},
        a.out,
    )
