"""Controlled changes to public snapshots in disposable directories. No branch or ledger writes."""

import argparse
from unittest.mock import patch
import checks
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

from build_history import COMMITS, ROOT
from capture import clean, dump, sha256, probes
from catalog import ACT, CLI
from checks import HOSTS, check
from identity import single, NAMES
from stress import build

PRE = ACT + "preflight.rs"
MOD = ACT + "mod.rs"
MAIN = CLI + "main.rs"
MANIFEST = ACT + "manifest.rs"
PLUGIN = "extensions/tree_ring.py"


def archive(repo, rev, dest):
    dest.mkdir()
    with subprocess.Popen(
        ["git", "--no-replace-objects", "-C", repo, "archive", "--format=tar", rev],
        stdout=subprocess.PIPE,
    ) as p:
        with tarfile.open(fileobj=p.stdout, mode="r|") as t:
            t.extractall(dest, filter="data")
        assert p.wait() == 0


def cut(src, left, right):
    assert src.count(left) == 1, left
    start = src.index(left)
    end = src.index(right, start)
    return src[start:end]


def one(src, a, b):
    assert src.count(a) == 1, a
    return src.replace(a, b)


def writer(src, base, on, pinned):
    newer = pinned[15]
    if on == (base == 15):
        return
    extract = cut(
        (newer / MAIN).read_text(),
        '            let project = if project.is_none() && scope != "global" {',
        '            let scope = if scope == "auto" {',
    )
    anchor = "            let report = remember_action("
    original = (src / MAIN).read_text()
    if not on:
        (src / MAIN).write_text(one(original, extract, ""))
        return
    (src / MAIN).write_text(one(original, anchor, extract + anchor))
    resolver = cut(
        (newer / MOD).read_text(), "/// Infer a label only", "pub fn project_alias("
    )
    marker = "pub mod adapters;"
    (src / MOD).write_text(one((src / MOD).read_text(), marker, resolver + marker))
    old = (src / PRE).read_text()
    fixed = one(old, "\nfn project_scope_name(", "\npub(crate) fn project_scope_name(")
    assert fixed == (newer / PRE).read_text()
    (src / PRE).write_text(fixed)


def finder(src, startup, manifest, pinned):
    if not startup:
        shutil.copyfile(pinned[18] / PRE, src / PRE)
    if not manifest:
        old = (pinned[18] / MANIFEST).read_text()
        if startup:
            helper = cut(
                (pinned[19] / MANIFEST).read_text(),
                "/// Finder writes a file",
                "fn receipt_relative_directory(",
            )
            old = one(
                old,
                "fn receipt_relative_directory(",
                helper + "fn receipt_relative_directory(",
            )
        (src / MANIFEST).write_text(old)


def host_access(src, base, compat, pinned):
    if compat == (base == 18):
        return
    newer = (pinned[18] / PLUGIN).read_text()
    helper = cut(newer, "def restricted() -> bool:", "def locate(layer:")
    text = (src / PLUGIN).read_text()
    if compat:
        assert text.count("config.readonly") == 6
        text = one(
            text.replace("config.readonly", "restricted()"),
            "def locate(layer:",
            helper + "def locate(layer:",
        )
    else:
        text = one(text, helper, "")
        assert text.count("restricted()") == 6
        text = text.replace("restricted()", "config.readonly")
    (src / PLUGIN).write_text(text)


def repeat(fn):
    rows = [fn(), fn()]
    if rows[0] != rows[1]:
        raise RuntimeError("different outcomes on controlled repeats")
    return rows


def run(repo, history, cache, hosts, folder):
    started = datetime.now(timezone.utc).isoformat()
    before = clean(repo)
    assert all(clean(hosts[v]) == h for v, h in HOSTS.items())
    meta = json.loads((history / "builds.json").read_text())
    pinned = {}
    for n in (14, 15, 17, 18, 19):
        assert meta[n]["revision"] == COMMITS[n]
        pinned[n] = folder / str(n)
        archive(repo, COMMITS[n], pinned[n])

    def binary(n):
        b = history / "bin" / COMMITS[n][:7]
        assert sha256(b) == meta[n]["sha256"]
        return b

    def report(base, src, b, files, **conditions):
        patches = {
            name: dict(before=sha256(pinned[base] / name), after=sha256(src / name))
            for name in files
            if (src / name).read_bytes() != (pinned[base] / name).read_bytes()
        }
        return dict(
            revision=COMMITS[base], binary=sha256(b), changed=patches, **conditions
        )

    out = {"host": [], "writer": [], "finder": []}
    # The original strict host test aborted on a completed turn without recall.
    # Change only the probe file used by Fixture.host, never its working directories.
    instrumentation = folder / "probe"
    instrumentation.mkdir()
    local_probe = Path(__file__).with_name("intervention_host.py")
    shutil.copyfile(local_probe, instrumentation / "host_turn.py")
    for n in (17, 18):
        for compat in (False, True):
            for broad in (False, True):
                src = folder / f"host-{n}-{compat}-{broad}"
                shutil.copytree(pinned[n], src)
                host_access(src, n, compat, pinned)
                if broad != (n == 18):
                    old = "        except (OSError, RuntimeError) as error:\n"
                    new = "        except Exception as error:\n            # Optional recall must not block a message if the host API changes.\n"
                    marker = "            active.pop(layer, None)"
                    text = (src / PLUGIN).read_text()
                    (src / PLUGIN).write_text(
                        one(
                            text,
                            (old if broad else new) + marker,
                            (new if broad else old) + marker,
                        )
                    )
                b = binary(n)
                for version, h in hosts.items():
                    with patch.object(checks, "HERE", instrumentation):
                        results = repeat(lambda: check("host", b, src, h, version))
                    print(
                        "host",
                        n,
                        compat,
                        broad,
                        version,
                        results[0]["observed"],
                        flush=True,
                    )
                    out["host"].append(
                        report(
                            n,
                            src,
                            b,
                            [PLUGIN],
                            compatibility=compat,
                            broad_handler=broad,
                            host=version,
                            host_revision=HOSTS[version],
                            results=results,
                        )
                    )
    for n in (14, 15):
        for inference in (False, True):
            src = folder / f"writer-{n}-{inference}"
            shutil.copytree(pinned[n], src)
            writer(src, n, inference, pinned)
            b = binary(n) if inference == (n == 15) else build(src, cache)
            results = repeat(
                lambda: [
                    single(b, name, explicit)
                    for explicit in (False, True)
                    for name in NAMES
                ]
            )
            print("writer", n, inference, [x["found"] for x in results[0]], flush=True)
            out["writer"].append(
                report(
                    n, src, b, [MAIN, MOD, PRE], inference=inference, results=results
                )
            )
    for startup in (False, True):
        for manifest in (False, True):
            src = folder / f"finder-{startup}-{manifest}"
            shutil.copytree(pinned[19], src)
            finder(src, startup, manifest, pinned)
            b = binary(19) if startup and manifest else build(src, cache)
            results = repeat(lambda: check("finder", b))
            print("finder", startup, manifest, results[0]["observed"], flush=True)
            out["finder"].append(
                report(
                    19,
                    src,
                    b,
                    [PRE, MANIFEST],
                    startup=startup,
                    manifest=manifest,
                    results=results,
                )
            )
    assert clean(repo) == before
    assert all(clean(hosts[v]) == h for v, h in HOSTS.items())
    return dict(
        **out,
        started=started,
        ended=datetime.now(timezone.utc).isoformat(),
        script=sha256(Path(__file__)),
        plan=sha256(ROOT / "data/intervention_plan.md"),
        finder_probe=probes("finder"),
        host_probe=sha256(local_probe),
        fixture=sha256(Path(checks.__file__)),
        writer_probe=probes("inferred_project"),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["repo", "history", "cache", "out"]:
        p.add_argument("--" + k, type=Path, required=True)
    for v in HOSTS:
        p.add_argument("--host-" + v, dest=v, type=Path, required=True)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as td:
        dump(
            a.out,
            run(
                a.repo.resolve(),
                a.history.resolve(),
                a.cache.resolve(),
                {v: vars(a)[v].resolve() for v in HOSTS},
                Path(td).resolve(),
            ),
        )
