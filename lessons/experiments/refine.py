"""Revise three explanations in the isolated, trusted public pilot. No policy changes.

Specific to this demonstration and the 61-attempt snapshot. Stage and review-demo
are separate commands. Replaying the controlled comparisons never writes the ledger.
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from capture import Reader, build, clean, dump, observe, probes, sha256, write_trial
from check_causes import verify
from close_round import equal
from cutoff_probe import REPAIRED
from seed import ROOT

R = ROOT / "results"

# Only the claim about the mechanism changes. Each claim identifies the backgrounds
# tested. Do not attribute those interventions to the unchanged checkout.
CHANGES = {
    "finder": {
        "source": "results/finder_paths.json and results/interventions.json, #77 and #78 routines",
        "why": "On the #78 fixture, swapping #77 and #78 routines separated two effects. Status followed the preflight scanner. Startup beside a regular .DS_Store followed per-adapter receipt invalidation in manifest.rs. The all-receipt routine made no difference here.",
        "guidance": "Test status and SessionStart separately. A status of active can coexist with failed startup. Check the single-adapter cleanup path and retain the symlink refusal control.",
    },
    "inferred_project": {
        "source": "results/interventions.json, #73 and #74 writer variants",
        "why": "On #73 adding the #74 write-time inference step with its helper restored all three omitted labels. On #74 bypassing that assignment lost all three. An explicit label worked in both directions. The other project stayed hidden.",
        "guidance": "Inspect the saved label before changing recall. Test both explicit and omitted --project with a hyphen, a space and Unicode. Include a note from a different project as a control.",
    },
    "host": {
        "source": "results/interventions.json, #76 and #77 plugin variants on three a0lite hosts",
        "why": "On #76 and #77 variants with a0lite 0.11.3 or 0.19.0, direct readonly access failed. A broad exception handler let the turn finish without global memory. The compatibility check restored the global receipt. All variants worked on 0.10.1 in this test.",
        "guidance": "Check the provider call, global layer and receipt separately. A reply alone can hide lost memory. Repeat on the actual host before changing the plugin.",
    },
}


def hashes(case):
    files = ["interventions.json"]
    if case == "finder":
        files.append("finder_paths.json")
    return {f: sha256(R / f) for f in files}


def get(path):
    return json.loads(path.read_text())


def prior():
    old = get(R / "current.json")
    assert old["revision"] == REPAIRED
    assert sum(x["records"] for x in old["lessons"].values()) == 61
    return old


def stage(reader, base):
    cli, _ = build(reader.repo)
    current = prior()["lessons"]
    batch = {}
    for case, changes in CHANGES.items():
        ref = current[case]
        item = reader.read(case)
        assert item["id"] == ref["id"] and item["status"] == "ready"
        assert json.loads(item["context"]) == ref["source"]
        a, b = [observe(case, reader.repo, cli, reader.host) for _ in range(2)]
        assert a["ok"] and equal(a, b) and a["revision"] == REPAIRED
        assert a["observed"] == ref["source"]["current"]["measurement"] and a[
            "probe"
        ] == probes(case)
        folder = base / (case + "-controls")
        a.update(evidence_hashes=hashes(case), confirmation=b)
        trial = write_trial(reader, a, folder, "codex-local", item["id"], reviewed=True)
        trial.update(**changes, basis="controlled_test")
        (folder / "trial.json").write_text(
            json.dumps(trial, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        )
        batch[case] = {
            "folder": folder.name,
            "contrast": ref["source"]["historical_contrast_only"]["id"],
        }
        print(case, a["observed"], "twice", flush=True)
    for case, row in batch.items():
        row["id"] = reader.record(base / row["folder"])
        item = reader.read(case)
        assert item["status"] == "pending_review" and not item["context"]
        assert row["id"] == item["id"] and item["comparison"] == "repeated"
        print(case, item["status"], item["id"])
    dump(base / "controls-round.json", batch)


def check_trial(folder, case, previous):
    t = get(folder / "trial.json")
    report = get(folder / "report.json")
    proof = get(folder / "proof.json")
    assert (
        all(t[k] == v for k, v in CHANGES[case].items())
        and t["basis"] == "controlled_test"
    )
    assert t["receipt"] == sha256(folder / "proof.json")
    assert sha256(folder / "report.json") == proof["report"]
    assert t["previous"] == previous["id"] and t["outcome"] == "worked"
    assert t["watch"] == previous["watch"] and t["revision"] == REPAIRED
    assert report.pop("evidence_hashes") == hashes(case)
    second = report.pop("confirmation")
    assert report["ok"] and equal(report, second) and report["probe"] == probes(case)
    assert report["observed"] == previous["source"]["current"]["measurement"]
    assert report["observed_at"] == t["observed_at"] == proof["observed_at"]
    return t


def review(reader, base, by, out):
    assert by == "codex-local-review" and not out.exists()
    batch = get(base / "controls-round.json")
    latest = prior()
    refs = latest["lessons"]
    assert set(batch) == set(CHANGES)
    for k, data in batch.items():
        t = check_trial(base / data["folder"], k, refs[k])
        stored = reader.run("history", "--lesson", k)["attempts"][0]["entry"][
            "evidence"
        ]["trial"]
        assert equal(t, stored)
        assert datetime.fromisoformat(t["observed_at"]) == datetime.fromisoformat(
            stored["observed_at"]
        )
        assert data["contrast"] == refs[k]["source"]["historical_contrast_only"]["id"]
        ready = reader.read(k)
        assert ready["status"] == "pending_review" and ready["id"] == data["id"]
    for k, data in batch.items():
        reader.approve(base / data["folder"], k, data["id"], by, data["contrast"])
        row = reader.read(k)
        packet = json.loads(row["context"])
        assert (
            row["status"] == "ready" and packet["current"]["basis"] == "controlled_test"
        )
        assert (
            packet["historical_contrast_only"]
            == refs[k]["source"]["historical_contrast_only"]
        )
        assert packet["current"]["why"] == CHANGES[k]["why"]
        refs[k].update(
            records=refs[k]["records"] + 1,
            id=row["id"],
            bytes=row["used_bytes"],
            source=packet,
            expires=row["expires"],
            review_due=row["review_due"],
            comparison=row["comparison"],
        )
        print(k, row["status"], row["comparison"], row["used_bytes"])
    assert sum(v["records"] for v in refs.values()) == 64
    dump(out, latest)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["stage", "review-demo"])
    for key in ["repo", "store", "ledger", "host", "evidence"]:
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--reviewer")
    parser.add_argument("--out", type=Path)
    a = parser.parse_args()
    reader = Reader(
        a.ledger.resolve(), a.repo.resolve(), a.store.absolute(), a.host.resolve()
    )
    assert clean(reader.repo) == REPAIRED
    print(verify())
    if a.action == "stage":
        stage(reader, a.evidence)
    elif a.reviewer and a.out:
        review(reader, a.evidence, a.reviewer, a.out)
    else:
        parser.error("set --reviewer and --out for the demonstration")
