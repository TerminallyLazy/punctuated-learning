"""Record a new, reviewed round of the public pilot. Run stage and review-demo separately."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path

from capture import Reader, REGISTRY, clean, dump, sha256, probes, write_trial
from assemble import RESULTS, load
from seed import ROOT
from guide_version import KEY as GUIDE, DEFINITION, measure
from cutoff_probe import KEY as STOP, FIRST, REPAIRED, SPEC


def equal(a, b):
    return {k: v for k, v in a.items() if k != "observed_at"} == {
        k: v for k, v in b.items() if k != "observed_at"
    }


def stage(reader, args):
    assert clean(reader.repo) == REPAIRED
    last = load(ROOT / "results/final.json")["lessons"]
    reports = []
    for case, code in RESULTS.items():
        report = load(args.current / case / "report.json")
        assert (
            report["observed"] == code
            and report["probe"] == probes(case)
            and report["ok"]
        )
        assert report["revision"] == REPAIRED and equal(
            report, load(args.repeat / case / "report.json")
        )
        assert load(args.current / case / "trial.json")["previous"] == last[case]["id"]
        reports.append(report)
    audit = measure(reader.repo, args.build)
    assert audit["ok"] and equal(audit, measure(reader.repo, args.build))
    reports.append(audit)
    first, second = load(ROOT / "results/cutoff.json")
    assert [first["report"]["revision"], second["report"]["revision"]] == [
        FIRST,
        REPAIRED,
    ]
    assert not first["report"]["ok"] and second["report"]["ok"]
    for check in [first, second]:
        assert check["report"]["probe"] == sha256(
            Path(__file__).with_name("cutoff_probe.py")
        )
        reports.append(check["report"])

    # The local checks cite the guide or the probe instead of a pull request.
    REGISTRY[GUIDE] = DEFINITION
    REGISTRY[STOP] = SPEC
    candidates = {}
    for report in reports:
        case = report["case"]
        rev = report["revision"]
        folder = args.evidence / f"{case}-{rev[:7]}"
        prior = reader.read(case)
        if case != STOP:
            assert (
                prior["id"] == last[case]["id"]
                and prior["status"] == "suspended"
                and not prior["context"]
            )
            contrast = last[case]["source"]["historical_contrast_only"]["id"]
        else:
            assert prior["status"] == ("missing" if rev == FIRST else "changed_inputs")
            contrast = prior.get("id")
        draft = write_trial(
            reader, report, folder, "codex-local", prior.get("id"), reviewed=True
        )
        if case in RESULTS:
            assert draft["receipt"] == sha256(args.current / case / "proof.json")
        else:
            draft["source"] = (
                (
                    "docs/protocol/repository-lessons.md"
                    if case == GUIDE
                    else "cutoff_probe.py with the CLI at"
                )
                + " "
                + rev[:12]
            )
            if case == STOP:
                draft["basis"] = "controlled_test"
            (folder / "trial.json").write_text(json.dumps(draft, indent=2) + "\n")
        current = reader.record(folder)
        row = reader.read(case)
        assert row["context"] == "" and row["status"] == (
            "changed_inputs" if rev == FIRST else "pending_review"
        )
        print(case, rev[:7], row["status"], row["comparison"])
        if rev == REPAIRED:
            assert row["comparison"] == ("reversed" if case == STOP else "repeated")
            candidates[case] = dict(path=folder.name, id=current, contrast=contrast)
    assert len(candidates) == 10
    investigation = reader.run("investigate", "--lesson", STOP)
    assert investigation["review"] == "watched_inputs"
    dump(
        args.evidence / "cutoff-round.json",
        dict(candidates=candidates, investigation=investigation),
    )


def reviewed(reader, args):
    assert clean(reader.repo) == REPAIRED and args.reviewer
    REGISTRY[GUIDE] = DEFINITION
    REGISTRY[STOP] = SPEC
    batch = load(args.evidence / "cutoff-round.json")
    latest = batch["candidates"]
    assert set(latest) == set(REGISTRY)
    for case, data in latest.items():
        folder = args.evidence / data["path"]
        row = reader.read(case)
        assert row["status"] == "pending_review" and row["id"] == data["id"]
        trial = load(folder / "trial.json")
        assert trial["revision"] == REPAIRED and trial["outcome"] == "worked"
        assert (
            trial["guidance"] == REGISTRY[case]["lesson"]
            and trial["why"] == REGISTRY[case]["why"]
        )
        assert trial["receipt"] == sha256(folder / "proof.json")
        assert load(folder / "proof.json")["report"] == sha256(folder / "report.json")
        stored = reader.run("history", "--lesson", case)["attempts"][0]["entry"][
            "evidence"
        ]["trial"]
        assert datetime.fromisoformat(stored["observed_at"]) == datetime.fromisoformat(
            trial["observed_at"]
        )
        assert equal(trial, stored)
    inventory = {}
    for case, data in latest.items():
        folder = args.evidence / data["path"]
        reader.approve(folder, case, data["id"], args.reviewer, data["contrast"])
        info = reader.read(case)
        history = reader.run("history", "--lesson", case)["attempts"]
        assert (
            info["status"] == "ready" and info["checkout"] == info["tested"] == REPAIRED
        )
        packet = json.loads(info["context"])
        assert packet["current"]["id"] == data["id"]
        old = packet["historical_contrast_only"]
        assert (
            old["id"] == data["contrast"]
            and old["outcome"] == "failed"
            and "guidance" not in old
        )
        assert info["used_bytes"] == len(info["context"].encode()) <= 6000
        inventory[case] = dict(
            records=len(history),
            id=info["id"],
            bytes=info["used_bytes"],
            source=packet,
            expires=info["expires"],
            review_due=info["review_due"],
            comparison=info["comparison"],
            watch=history[0]["entry"]["evidence"]["trial"]["watch"],
        )
    total = sum(v["records"] for v in inventory.values())
    assert total == 61
    dump(
        args.out,
        dict(
            revision=REPAIRED, lessons=inventory, investigation=batch["investigation"]
        ),
    )
    print("Ready", len(inventory), "Records", total)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["stage", "review-demo"])
    for key in ["repo", "store", "ledger", "host", "evidence", "build"]:
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--reviewer")
    for key in ["current", "repeat", "out"]:
        p.add_argument("--" + key, type=Path)
    a = p.parse_args()
    r = Reader(
        a.ledger.resolve(), a.repo.resolve(), a.store.absolute(), a.host.resolve()
    )
    if a.action == "stage" and a.current and a.repeat:
        stage(r, a)
    elif a.action == "review-demo" and a.reviewer and a.out:
        reviewed(r, a)
    else:
        p.error(
            "provide the two measurement directories for staging, or specify reviewer and output for the reviewed demonstration"
        )
