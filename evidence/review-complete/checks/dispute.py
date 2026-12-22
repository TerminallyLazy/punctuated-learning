"""Can a once-disputed source be attached again? Use only disposable local records."""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Run without -O.")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chronology import make
from containment import KEY, READ, Lab


def compare(lab, label):
    lab.start(label)
    ids = {}
    trials = {}

    def file(name, predecessor=None, contrast=None):
        folder = lab.root / (label + "-" + name)
        trial = make(
            lab, folder, "failed" if name in ("A", "F") else "worked", ids.get(predecessor)
        )
        trials[name] = trial
        lab.proof = folder / "proof.json"
        ids[name] = lab.run("record", "--proof", lab.proof, trial=trial)["id"]
        lab.read(ids[name], "pending_review")
        if contrast:
            lab.run(
                "approve",
                "--lesson",
                KEY,
                "--expected",
                ids[name],
                "--proof",
                lab.proof,
                "--by",
                "operator",
                "--contrast",
                ids[contrast],
            )
        else:
            lab.approve(ids[name])
        ready = lab.run(*READ)
        packet = json.loads(ready["context"])
        assert ready["status"] == "ready" and packet["current"]["id"] == ids[name]
        older = packet.get("historical_contrast_only")
        assert (older["id"] if older else None) == ids.get(contrast)
        if older:
            assert older["outcome"] == "failed"
        return {"current": name, "contrast": contrast, "status": ready["status"]}

    file("F")
    file("A", "F")
    before = file("B", "A", "A")
    # "Disputed" describes an operator assessment of A, not an existing flag in the CLI.
    lab.stop(ids["B"])
    stopped = lab.run(*READ)
    assert (
        stopped["id"] == ids["B"] and stopped["status"] == "suspended" and not stopped["used_bytes"]
    )
    cutoff = datetime.fromisoformat(stopped["suspended_at"])
    recovery = file("C", "B")
    selection = "A" if label == "disputed" else "F"
    final = file("D", "C", selection)
    assert len(set(ids.values())) == 5
    assert all(datetime.fromisoformat(trials[c]["observed_at"]) < cutoff for c in "FAB")
    assert all(datetime.fromisoformat(trials[c]["observed_at"]) > cutoff for c in "CD")
    assert trials["F"]["receipt"] != trials["A"]["receipt"]
    return {
        "before": before,
        "suspended": "B",
        "stop_bytes": 0,
        "after": recovery,
        "later": final,
        "operator_disputed": "A",
        "historical_source_predates_stop": True,
        "disputed_source_reappeared": selection == "A",
    }


def run(exe):
    with TemporaryDirectory(prefix="contrast-") as root:
        lab = Lab(Path(root).resolve(), exe)
        cases = {k: compare(lab, k) for k in ("disputed", "other_source")}
        return {"cli_calls": lab.calls, "cases": cases}


if __name__ == "__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("executable", type=Path)
    print(
        json.dumps(run(ap.parse_args().executable.resolve(strict=True)), indent=2, sort_keys=True)
    )
