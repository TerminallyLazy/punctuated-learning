"""Verify the public 64-attempt experiment. No private ledger, identity claims or current authority.

The exported trial omits its guidance. Reconstruct this field for digest verification
from one of the two explicitly versioned experimental snapshots. Never serve these
rows as current evidence. A live read requires a separately maintained operator ledger.
"""

import argparse
import json
import subprocess
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from build_history import ROOT
from capture import dump, probes
from cutoff_probe import KEY as STOP
from cutoff_probe import REPAIRED
from guide_version import KEY as GUIDE
from refine import CHANGES, hashes

OUT = ROOT / "results/proof_archive.json"
FIELDS = "lesson previous by revision observed_at host_revision watch check receipt source outcome tried observed why basis guidance review_days retain_days".split()


def read(path):
    return json.loads(path.read_text())


def as_saved(value):
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode()


def reconstruct(row, guidance):
    trial = {**row["description"], "guidance": guidance}
    trial = {k: trial[k] for k in FIELDS}
    iso = datetime.fromisoformat(trial["observed_at"])
    trial["observed_at"] = iso.isoformat(
        timespec="milliseconds"
        if iso.microsecond and iso.microsecond % 1000 == 0
        else "auto"
    ).replace("+00:00", "Z")
    proof = row["proof"]
    item = {
        "trial": trial,
        "inputs": dict(sorted(proof["inputs"].items())),
        "probe": proof["probe"],
        "measurement": proof["measurement"],
    }
    data = json.dumps(
        ["repository-lesson-v1", item], ensure_ascii=False, separators=(",", ":")
    ).encode()
    return sha256(data).hexdigest()


def candidates(folder):
    entries = {}
    for path in folder.glob("*/proof.json"):
        original = read(path.parent / "trial.json")
        proposal = original.pop("guidance")
        record = {
            "description": original,
            "proof": read(path),
            "report": read(path.parent / "report.json"),
        }
        ident = reconstruct(record, proposal)
        assert ident not in entries
        entries[ident] = record
    return entries


def tree(repo, proof):
    proc = subprocess.run(
        [
            "git",
            "--no-replace-objects",
            "-C",
            repo,
            "ls-tree",
            "--full-tree",
            "-z",
            proof["revision"],
            "--",
            *proof["inputs"],
        ],
        capture_output=True,
        check=True,
    )
    present = {}
    for row in proc.stdout.decode().split("\0"):
        if row:
            meta, file = row.split("\t")
            mode, kind, oid = meta.split()
            assert kind == "blob"
            present[file] = mode + " " + oid
    assert proof["inputs"] == {k: present.get(k) for k in proof["inputs"]}


def verify(archive=None, repo=None):
    archive = read(OUT) if archive is None else archive
    old = read(ROOT / "results/current.json")["lessons"]
    latest = read(ROOT / "results/latest.json")["lessons"]
    series = read(ROOT / "results/latest_index.json")["series"]
    old_series = read(ROOT / "results/episode_index.json")["series"]
    assert len(archive) == 64 == sum(len(v) for v in series.values())
    assert set(archive) == {x["id"] for rows in series.values() for x in rows}
    for key, rows in series.items():
        other = old_series[key]
        assert other == rows[:-1] if key in CHANGES else other == rows
        assert latest[key]["source"]["current"]["id"] == rows[-1]["id"]
        assert (
            latest[key]["source"]["historical_contrast_only"]
            == old[key]["source"]["historical_contrast_only"]
        )
        assert latest[key]["id"] == old[key]["id"] or key in CHANGES
        for event in rows:
            ident = event["id"]
            rec = archive[ident]
            t = rec["description"]
            p = rec["proof"]
            r = rec["report"]
            assert set(t) == set(FIELDS) - {"guidance"}
            assert sha256(as_saved(p)).hexdigest() == t["receipt"]
            assert sha256(as_saved(r)).hexdigest() == p["report"]
            assert t["lesson"] == p["lesson"] == key == r["case"]
            assert t["revision"] == p["revision"] == event["revision"] == r["revision"]
            assert t["previous"] == event["previous"]
            assert (
                t["outcome"]
                == p["outcome"]
                == event["outcome"]
                == ("worked" if r["ok"] else "failed")
            )
            assert t["check"] == p["check"] == "trm." + key
            assert (
                t["host_revision"]
                == event["host"]
                == p["host_revision"]
                == r.get("host_revision")
            )
            assert t["basis"] == event["basis"] and t["by"] == event["contributor"]
            assert set(t["watch"]) == set(p["inputs"])
            assert datetime.fromisoformat(t["observed_at"]) == datetime.fromisoformat(
                event["observed_at"]
            )
            assert t["observed_at"] == r["observed_at"] == p["observed_at"]
            assert p["measurement"] == event["measurement"] == r["observed"]
            assert p["probe"] == event["probe"] == r["probe"]
            if key in (GUIDE, STOP):
                name = "cutoff_probe.py" if key == STOP else "guide_version.py"
                assert (
                    p["probe"]
                    == sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                )
            else:
                assert p["probe"] == probes(key)
            if key in CHANGES and ident == latest[key]["id"]:
                assert r["evidence_hashes"] == hashes(key)
                assert {
                    k: v
                    for k, v in r.items()
                    if k not in ("observed_at", "confirmation", "evidence_hashes")
                } == {k: v for k, v in r["confirmation"].items() if k != "observed_at"}
                assert p["revision"] == REPAIRED and t["basis"] == "controlled_test"
                assert t["why"] == CHANGES[key]["why"]
            reference = latest if ident == latest[key]["id"] else old
            guidance = reference[key]["source"]["guidance"] if r["ok"] else None
            assert reconstruct(rec, guidance) == ident
            if repo:
                tree(repo, p)
    return len(archive)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--repo",
        type=Path,
        help="also check every watched file at the recorded Git revision",
    )
    p.add_argument(
        "--export-public-pilot",
        type=Path,
        help="author-only export from the exact demonstration evidence folder",
    )
    a = p.parse_args()
    if a.export_public_pilot:
        out = candidates(a.export_public_pilot)
        print(verify(out, a.repo), "public proofs checked")
        dump(OUT, out)
    else:
        print(verify(repo=a.repo), "public proofs checked")
