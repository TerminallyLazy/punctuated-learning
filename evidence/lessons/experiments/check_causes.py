"""Confirm the condition matrices and actual controls for the three follow-up explanations."""

from collections import Counter
from itertools import product
from pathlib import Path
import json

from build_history import ROOT, COMMITS
from capture import sha256, probes
from checks import HOSTS
from identity import NAMES


def verify(folder=ROOT / "results"):
    d = json.loads((folder / "interventions.json").read_text())
    scripts = ROOT / "experiments"
    for name, key in [
        ("interventions.py", "script"),
        ("checks.py", "fixture"),
        ("intervention_host.py", "host_probe"),
    ]:
        assert sha256(scripts / name) == d[key]
    assert d["plan"] == sha256(ROOT / "data/intervention_plan.md")
    assert d["finder_probe"] == probes("finder") and d["writer_probe"] == probes(
        "inferred_project"
    )
    for case in ("host", "finder", "writer"):
        assert all(x["results"][0] == x["results"][1] for x in d[case])
    flags = [False, True]
    assert len(d["writer"]) == 4 and len(d["host"]) == 24 and len(d["finder"]) == 4
    assert {(x["revision"], x["inference"]) for x in d["writer"]} == set(
        product(COMMITS[14:16], flags)
    )
    for x in d["writer"]:
        tests = x["results"][0]
        assert [u["name"] for u in tests] == list(NAMES) * 2
        assert [u["explicit"] for u in tests] == [False] * 3 + [True] * 3
        assert all(
            u["decoy_hidden"] and u["found"] == (u["explicit"] or x["inference"])
            for u in tests
        )
        assert [u["saved_as"] for u in tests[:3]] == (
            ["literal", "alias", "alias"] if x["inference"] else ["missing"] * 3
        )
    assert {
        (x["revision"], x["compatibility"], x["broad_handler"], x["host"])
        for x in d["host"]
    } == set(product(COMMITS[17:19], flags, flags, HOSTS))
    for x in d["host"]:
        test = x["results"][0]
        assert test["host"] == x["host"] and x["host_revision"] == HOSTS[x["host"]]
        activated = x["compatibility"] or x["host"] == "0.10.1"
        assert test["receipt"] == test["global_active"] == test["ok"] == activated
        assert test["model_calls"] == int(activated or x["broad_handler"])
        assert test["observed"] == (
            "turn_and_global_receipt"
            if activated
            else (
                "turn_without_global_receipt"
                if x["broad_handler"]
                else "readonly_missing"
            )
        )
    assert {(x["startup"], x["manifest"]) for x in d["finder"]} == set(
        product(flags, flags)
    )
    for x in d["finder"]:
        out = x["results"][0]
        assert out["ok"] == x["manifest"] and "symlink_refused" in out["controls"]
    f = json.loads((folder / "finder_paths.json").read_text())
    assert (
        f["script"] == sha256(scripts / "finder_paths.py")
        and f["intervention"] == d["script"]
        and f["fixture"] == d["fixture"]
    )
    assert f["previous"] == COMMITS[18] and f["base"] == COMMITS[19]
    assert len(f["cells"]) == 8 and {
        (x["scanner"], x["adapter"], x["all_receipts"]) for x in f["cells"]
    } == set(product(flags, repeat=3))
    for x in f["cells"]:
        a, b = x["tests"]
        assert a == b
        assert (
            a["status"]["no_metadata"] == "active"
            and a["status"]["symlink"] == "configured-awaiting-proof"
        )
        assert a["status"]["regular"] == (
            "active" if x["scanner"] else "configured-awaiting-proof"
        )
        assert (
            a["startup"]["ok"] == x["adapter"]
            and "symlink_refused" in a["startup"]["controls"]
        )
    return dict(
        cells={
            "plugin": len(d["host"]),
            "project": len(d["writer"]),
            "finder": len(d["finder"]),
            "finder_paths": len(f["cells"]),
        },
        host_outcomes=dict(Counter(x["results"][0]["observed"] for x in d["host"])),
        repeats=2,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    print(verify())
