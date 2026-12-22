"""Recompute the included trial summaries offline. Optionally recheck the prompts against Rust."""

import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

import build_lab
import build_report
import copy_probe
import exception_report
import fixture
import lesson_report
import neighbors
import report
import storage
from reader import MODEL, REV

BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "results"
INITIAL = "8febefdf9b3edeff0a4c9bfa03243370093cf725886fb1523ee05212c3e7721a"


def schedule(binary):
    cases = list(fixture.cases(binary))
    raw = json.dumps(cases, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(raw).hexdigest() == INITIAL
    keyed = {c["case"]: c for c in cases}
    for c in keyed.values():
        prefix, values = c["prompts"]["resolved"].split("\nRecords\n")
        rows = json.loads(values)
        if rows:
            v = rows[0]
            values = (
                f"[{v['id']} | {v['source_ref']} | recorded {v['recorded_at'][:10]}] "
                f"valid_from {v['valid_from'][:10]} valid_until {v['valid_until'][:10]}\n{v['summary']}"
            )
        c["prompts"]["compact"] = prefix + "\nRecords\n" + values
    for fn in ("reader", "reader_warm"):
        for line in (INPUT / f"{fn}.jsonl").read_text().splitlines():
            val = json.loads(line)
            c = keyed[val["case"]]
            assert val["host"] == REV and val["model"] == MODEL
            assert all(val[k] == v for k, v in c.items() if k != "prompts")
            prompt = fixture.SYSTEM + "\n" + c["prompts"][val["arm"]]
            if fn == "reader":
                assert val["prompt_sha256"] == hashlib.sha256(prompt.encode()).hexdigest()
            else:
                assert "prompt_sha256" not in val
    print(
        "PASS original 180-prompt fixture digest, schedule labels and 240 hashed schedule inputs."
    )


def check(binary=None):
    if not __debug__:
        raise RuntimeError("Use standard Python without -O")
    with tempfile.TemporaryDirectory() as temp:
        out = Path(temp)
        for ext in ("csv", "jsonl"):
            for src in INPUT.glob("*." + ext):
                shutil.copyfile(src, out / src.name)
        checks = {
            "retrieval": report.retrieval(out),
            "storage": storage.describe(out),
            "neighbors": neighbors.report(out),
            "reader": report.reader(out),
            "reader_warm": report.reader(out, True),
            "exceptions": exception_report.all_trials(out, binary),
            "lessons": lesson_report.summarize(out, binary),
            "copy": copy_probe.report(out, binary),
        }
        for k, value in checks.items():
            assert value == json.loads((INPUT / f"{k}.json").read_bytes()), k
        assert sum(len(f.read_text().splitlines()) for f in out.glob("*.jsonl")) == 928
        print(
            "PASS eight recomputed summaries covering the search, cache, neighbor and 928 model trials."
        )
    if binary:
        schedule(binary)
        print(
            "PASS 240 exception, 240 lesson and 28 copy prompts regenerated with the patched CLI."
        )
    assert build_lab.page(build_lab.collect()) == (BASE / "memory_lab.html").read_text()
    assert build_report.make() == (BASE / "measurements.md").read_text()
    print("PASS offline lab and Markdown measurements rebuilt in memory.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--binary", type=Path)
    args = p.parse_args()
    check(args.binary.resolve() if args.binary else None)
