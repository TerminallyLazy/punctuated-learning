"""Check AnTT cache behavior, holes, and binding to the intended statement.
Uses only the included small examples and the pinned public primer. No text from a model.
Run with the pinned antt and antt-core on PATH, passing the path to rattle/antt.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = "3237c1496bb7566637d2bacf51c67d8c984d4e56"


def call(cwd, cache, *args):
    cmd = [shutil.which(args[0]), *args[1:]]
    if not cmd[0]:
        raise SystemExit("Missing " + args[0])
    return subprocess.run(
        cmd,
        check=False,
        env={"PATH": os.defpath, "LANG": "C.UTF-8", "ANTT_CACHE_DIR": str(cache)},
        text=True,
        capture_output=True,
        timeout=120,
        cwd=cwd,
    )


def new_project(folder, library, source):
    src = folder / "src"
    src.mkdir(parents=True)
    (folder / "antt-project.json").write_text(
        json.dumps({"name": "trial", "mounts": {"std": str(library)}})
    )
    (src / "Lib.antt").write_text(source, encoding="utf-8")
    cache = folder / "cache"
    cache.mkdir()
    return cache


def summary(p):
    return {
        "exit": p.returncode,
        "last_lines": re.sub(
            r"in [0-9.]+ s$", "in [elapsed] s", p.stdout + p.stderr, flags=re.MULTILINE
        ).splitlines()[-3:],
    }


def manifest(folder, cache):
    """Compare the displayed statement AND referenced declarations, in a pinned project."""
    p = call(folder, cache, "antt-core", "--hashes", "--show", "trial.reverse", str(cache))
    lines = (p.stdout + p.stderr).splitlines()
    records = [line for line in lines if line.startswith("-- content hash of ")]
    if (
        p.returncode
        or not lines
        or lines[-1] != "passed"
        or not any(
            line.startswith('-- content hash of the statement of "trial.reverse": ')
            for line in records
        )
    ):
        raise ValueError("failed to bind intended statement")
    return records


def probe(root):
    if (
        subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        != REV
    ):
        raise SystemExit("Unexpected rattle revision")
    lib = root / "lib"
    good = (HERE / "Witness.antt").read_text()
    out = {"revision": REV, "input_sha256": hashlib.sha256(good.encode()).hexdigest()}
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        tmp = Path(td)
        for mode, flags in [("no_cache", ["--no-cache"]), ("cold", [])]:
            d = tmp / mode
            cache = new_project(d, lib, good)
            checked = call(d, cache, "antt", "check", *flags, "src")
            items = len(list(cache.rglob("*.oantt")))
            slow = call(d, cache, "antt-core", "--show", "trial.reverse", str(cache))
            out[mode] = {"check": summary(checked), "oantt": items, "core": summary(slow)}
        assert out["no_cache"]["check"]["exit"] == 0 and out["no_cache"]["oantt"] == 0
        assert out["no_cache"]["core"]["exit"] != 0
        assert out["cold"]["check"]["exit"] == 0 and out["cold"]["oantt"] > 0
        assert out["cold"]["core"]["exit"] == 0
        expected = manifest(tmp / "cold", tmp / "cold/cache")
        out["cold"]["target"] = expected
        # A different body proving the exact same goal should remain admissible.
        alternative = good.replace("reverse x y p = sym p", "reverse x y p = cc").replace(
            ", sym, ", ", "
        )
        other = tmp / "alternative"
        othercache = new_project(other, lib, alternative)
        converted = call(other, othercache, "antt", "check", "src")
        actual = manifest(other, othercache)
        assert converted.returncode == 0 and expected == actual
        out["other_body"] = {
            "check": summary(converted),
            "matches_manifest": actual == expected,
            "target": actual,
        }
        # Same name, easy true statement. A controller that checks only exits would accept it.
        changed = (
            good.replace("→ x ≡ y → y ≡ x", "→ x ≡ y → x ≡ y")
            .replace("reverse x y p = sym p", "reverse x y p = p")
            .replace(", sym, ", ", ")
        )
        assert changed != good
        folder = tmp / "changed"
        cache = new_project(folder, lib, changed)
        checked = call(folder, cache, "antt", "check", "src")
        slow = call(folder, cache, "antt-core", "--show", "trial.reverse", str(cache))
        assert checked.returncode == 0 and slow.returncode == 0, (checked.stdout, checked.stderr)

        def signature(obj):
            return next(line for line in obj["last_lines"] if line.startswith('"trial.reverse" :'))

        match = signature(summary(slow)) == signature(out["cold"]["core"])
        assert not match
        candidate = manifest(folder, cache)
        assert expected != candidate
        out["wrong_goal"] = {
            "check": summary(checked),
            "core": summary(slow),
            "matches_intended_type": match,
            "matches_manifest": expected == candidate,
            "target": candidate,
        }
        for title, example, options in (
            ("toy", "Toy", []),
            ("holes", "Holes", []),
            ("diagnostic", "Holes", ["--allow-holes"]),
        ):
            cache = tmp / title
            cache.mkdir()
            p = call(
                root / "docs/primer",
                cache,
                "antt",
                "report",
                "--no-cache",
                *options,
                f"src/{example}.antt",
            )
            report = json.loads(p.stdout)
            out[title] = {
                "exit": p.returncode,
                "keys": sorted(report),
                "verdict": report["verdict"],
                "decls": len(report["declarations"]),
                "top_steps": {k: v for k, v in report["counters"].items() if "steps" in k},
            }
        assert [(out[k]["exit"], out[k]["verdict"]) for k in ("toy", "holes", "diagnostic")] == [
            (0, "accepted"),
            (1, "rejected:user"),
            (0, "accepted:with-holes"),
        ]
        assert set(out["toy"]["top_steps"]) == {"elab_steps", "kernel_steps", "generated_steps"}
        return out


if __name__ == "__main__":
    info = probe(Path(sys.argv[1]).resolve())
    print(json.dumps(info, indent=2))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/antt.json").write_text(json.dumps(info, indent=2) + "\n")
