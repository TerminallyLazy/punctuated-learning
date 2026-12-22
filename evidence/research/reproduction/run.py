"""Run the offline calculations without modifying the supplied evidence."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def similar(left, right):
    if isinstance(left, float) and isinstance(right, float):
        return isclose(left, right, rel_tol=1e-10, abs_tol=1e-12)
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(similar(v, right[k]) for k, v in left.items())
    if isinstance(left, list):
        return len(left) == len(right) and all(similar(x, y) for x, y in zip(left, right))
    return left == right


def run():
    if sys.version_info < (3, 10):  # noqa: UP036 - explain the minimum to older interpreters
        raise SystemExit("Use Python 3.10 or later. Reproduction target is 3.12.14.")
    with TemporaryDirectory() as name:
        root = Path(name)
        temp = root / "reproduction"
        shutil.copytree(
            HERE,
            temp,
            ignore=shutil.ignore_patterns("__pycache__", ".ruff_cache", ".venv", "*.pyc"),
        )
        stages = [
            "check_notes",
            "alarms",
            "planning",
            "peer_overlap",
            "replay",
            "economics",
            "lesson_lab",
            "shadow_trial",
            "build_explorer",
            "test_research",
        ]
        for stage in stages:
            out = subprocess.run(
                [sys.executable, "-B", str(temp / (stage + ".py"))],
                cwd=temp,
                env={
                    k: v for k, v in os.environ.items() if k not in ("PYTHONOPTIMIZE", "PYTHONPATH")
                },
                capture_output=True,
                text=True,
                check=False,
                timeout=120,
            )
            if out.returncode:
                raise SystemExit(out.stdout + out.stderr)
            print("PASS", stage)
        for filename in [
            "alarms",
            "planning",
            "peers",
            "replay",
            "economics",
            "lesson_lab",
            "shadow_trial",
            "example",
        ]:
            file = "results/" + filename + ".json"
            expected = json.loads((HERE / file).read_text())
            computed = json.loads((temp / file).read_text())
            if filename == "example" and (
                computed["python"] != expected["python"] or sys.implementation.name != "cpython"
            ):
                print(
                    "NOTE  Local set order matched",
                    computed["seeds_passing"],
                    "of 100 hash seeds on",
                    sys.version.split()[0],
                )
                for k in ("python", "seeds_passing"):
                    computed.pop(k)
                    expected.pop(k)
            if not similar(expected, computed):
                raise SystemExit("Mismatch for " + file)
        if (temp / "results/peer_pairs.csv").read_text() != (
            HERE / "results/peer_pairs.csv"
        ).read_text():
            raise SystemExit("CSV changed")
        if (root / "peer_explorer.html").read_bytes() != (
            HERE.parent / "peer_explorer.html"
        ).read_bytes():
            # Floating-point rounding can differ across platforms. Compare data semantically.
            a = (root / "peer_explorer.html").read_text()
            b = (HERE.parent / "peer_explorer.html").read_text()
            marker = '<script id="data" type="application/json">'
            head1, rest1 = a.split(marker)
            head2, rest2 = b.split(marker)
            data1, tail1 = rest1.split("</script>", 1)
            data2, tail2 = rest2.split("</script>", 1)
            if (
                head1 != head2
                or tail1 != tail2
                or not similar(json.loads(data1), json.loads(data2))
            ):
                raise SystemExit("Explorer content changed")
        print("Recomputed eight result sets and checked the CSV and interactive page.")
        print("Uses saved checker and harness evidence. See README.md to regenerate it.")


if __name__ == "__main__":
    run()
