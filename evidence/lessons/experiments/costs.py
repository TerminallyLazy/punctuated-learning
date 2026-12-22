"""Measure warm, local checks and reads. Never record or approve a measurement."""

from argparse import ArgumentParser
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from capture import Reader, clean, dump, sha256
from cutoff_probe import REPAIRED
from isolated import REV


def run(reader, folder):
    repo = reader.repo
    assert clean(repo) == REPAIRED and clean(reader.host) == REV
    keys = [r["lesson"] for r in reader.run("scan")["lessons"]]
    assert len(keys) == 10
    probe = repo / "scripts/repository_lessons/capture.py"
    samples = {"recall_one": [], "scan_ten": [], "check_one": [], "check_eight": []}

    def capture(case, out, count):
        task = [
            sys.executable,
            "-B",
            probe,
            "--repo",
            repo,
            "--a0lite",
            reader.host,
            "--by",
            "benchmark",
            "--case",
            case,
            "--out",
            out,
        ]
        p = subprocess.run(
            task, capture_output=True, text=True, check=True, timeout=600
        )
        assert (
            p.stdout.count(" worked ") == count
            and len(list(out.glob("*/proof.json"))) == count
        )

    capture("all", folder / "warm", 8)
    for n in range(5):
        tasks = list(samples)
        if n % 2:
            tasks.reverse()
        for key in tasks:
            dest = folder / f"{n}-{key}"
            start = perf_counter_ns()
            if key == "recall_one":
                assert reader.read("finder")["status"] == "ready"
            if key == "scan_ten":
                rows = reader.run("scan")["lessons"]
                assert len(rows) == 10 and all(t["status"] == "ready" for t in rows)
            if key == "check_one":
                capture("finder", dest, 1)
            if key == "check_eight":
                capture("all", dest, 8)
            samples[key].append(round((perf_counter_ns() - start) / 1e6, 2))
    measured = {k: {"milliseconds": v, "median": median(v)} for k, v in samples.items()}
    assert clean(repo) == REPAIRED and clean(reader.host) == REV
    return dict(
        revision=REPAIRED,
        host=REV,
        platform=platform.machine(),
        binary=sha256(reader.binary),
        results=measured,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = ArgumentParser(description=__doc__)
    for k in ["repo", "store", "ledger", "host", "out"]:
        p.add_argument("--" + k, type=Path, required=True)
    a = p.parse_args()
    with TemporaryDirectory() as folder:
        result = run(
            Reader(
                a.ledger.resolve(),
                a.repo.resolve(),
                a.store.absolute(),
                a.host.resolve(),
            ),
            Path(folder).resolve(),
        )
        dump(a.out, result)
        print(result["results"])
