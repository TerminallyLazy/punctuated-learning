"""Check the approved design, annotated report and local fixtures. Python 3.12 and Git."""

import csv
import json
import os
import re
import subprocess
import sys
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Use Python without -O")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIOR = ROOT / "review-complete"
NAME = "2026-12-21-tree-ring-repository-lessons-design.md"
SOURCE = PRIOR / "design" / NAME
HASH = "ec50cdea2bb1615e08702ae487b88278b40f6280f24e659fc75d7cd1f829fc70"
OLD = "221cf3ec838dcd4470caa1f153d1e6c5356ff5d4ca21fd7e1d2db1ac8a096aa9"
CHECK = HERE / "checks"


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def files():
    assert fingerprint(PRIOR / "packet.sha256") == OLD
    manifest = HERE / "packet.sha256"
    members = set()
    for row in manifest.read_text().splitlines():
        digest, rel = row.split("  ", 1)
        path = ROOT / rel
        assert rel not in members and path.resolve() == path and path.is_relative_to(ROOT)
        assert fingerprint(path) == digest, rel
        members.add(rel)
    assert all(
        str(p.relative_to(ROOT)) in members
        for p in HERE.rglob("*")
        if p.is_file() and p != manifest and "__pycache__" not in p.parts
    )
    assert {
        s.split("  ", 1)[1] for s in (PRIOR / "packet.sha256").read_text().splitlines()
    } <= members
    assert fingerprint(SOURCE) == HASH
    print("Verified", len(members), "manifest entries and the original design.", flush=True)


def verify_decision():
    from zipfile import ZipFile

    target = ROOT / "docs/designs" / NAME
    assert target.read_bytes() == (HERE / "design" / NAME).read_bytes()
    assert fingerprint(target) == "e5bfbbf15ba51aad7a7e12122b60d754e463cfe1724989eeaf991e13aa3e1195"
    assert (ROOT / "review-evidence/after-r14" / NAME).read_bytes() == SOURCE.read_bytes()
    report_file = HERE / "goldfish_review_report.md"
    assert report_file.read_text().startswith("Status: resolved\n\n# Goldfish Annotated Review Report")
    assert "All 30 edits approved" in (HERE / "index.html").read_text()
    with ZipFile(HERE / "before-approval.zip") as z:
        assert z.testzip() is None
        path = "review-g01-g03/packet.sha256"
        data = z.read(path)
        assert sha256(data).hexdigest() == "a672ed31ebfd94f2660bea165a1edc89e366b6ff6f138a9cd4a842f2971493a6"
        members = set(z.namelist())
        assert len(members) == len(z.namelist())
        prior = {k: v for v,k in [line.split("  ",1) for line in data.decode().splitlines()]}
        assert len(prior) == 579
        assert members == {path} | {k for k,h in prior.items() if fingerprint(ROOT/k)!=h}
        for k,expected in prior.items():
            body=z.read(k) if k in members else (ROOT/k).read_bytes()
            assert sha256(body).hexdigest()==expected,k
        assert z.read("docs/designs/"+NAME)==SOURCE.read_bytes()
        request=z.read("review-g01-g03/goldfish_review_report.md").decode()
        assert "**Decision pending" in request
        pattern=r"^````markdown\n(.*?)\n````$"
        flags=re.MULTILINE | re.DOTALL
        assert re.findall(pattern,request,flags)==re.findall(pattern,report_file.read_text(),flags)
    with (PRIOR/"traceability.csv").open(newline="") as f:
        rows=list(csv.DictReader(f))
    assert len([x for x in rows if x["Status"]=="Resolved in design"])==9
    remaining={r["Action"]:r["Action severity"] for r in rows if r["Status"]=="Open"}
    assert set(remaining)=={f"G{i:02}" for i in range(4,22)}
    assert list(remaining.values()).count("Major")==15 and list(remaining.values()).count("Nit")==3
    print("All 30 accepted replacements match the original proposals. Three design actions resolved, 18 open.")


def cli_patch(folder, path, reverse=False):
    flags = ["--reverse"] if reverse else []
    for opt in (["--check"], []):
        subprocess.run(
            ["git", "apply", *flags, *opt, path],
            cwd=folder,
            check=True,
            env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"),
        )


def previews():
    source = SOURCE.read_bytes()
    first = (HERE / "after-g02" / NAME).read_bytes()
    both = (HERE / "design" / NAME).read_bytes()
    assert [len(s.splitlines()) for s in (source, first, both)] == [621, 636, 665]
    e = json.loads((HERE / "changes.json").read_bytes())
    assert [z["edit"] for z in e] == [f"E{i}" for i in range(236, 266)]
    for group, out, n in (("after-g02", first, 14), ("design", both, 30)):
        lines = source.decode().splitlines()
        pos = 0
        result = []
        for z in sorted(e[:n], key=lambda row: row["start"]):
            i, j = z["start"] - 1, z["end"]
            assert pos <= i < j and "\n".join(lines[i:j]) == z["before"] != z["after"]
            result += lines[pos:i]
            start = 1 + len(result)
            result += z["after"].splitlines()
            assert z[group] == [start, len(result)]
            pos = j
        assert ("\n".join(result + lines[pos:]) + "\n").encode() == out
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        trial = folder / "docs/designs" / NAME
        trial.parent.mkdir(parents=True)
        trial.write_bytes(source)
        for path, back, expected in (
            ("g01-g02", False, first),
            ("g03-after-g02", False, both),
            ("g03-after-g02", True, first),
            ("g01-g02", True, source),
            ("g01-g03", False, both),
            ("g01-g03", True, source),
        ):
            cli_patch(folder, HERE / (path + ".patch"), back)
            assert trial.read_bytes() == expected
            assert [p for p in folder.rglob("*") if p.is_file()] == [trial]
    print(
        "Rebuilt both design stages. All three patches applied and reversed in a disposable directory."
    )
    return e


def records(path):
    return json.loads(path.read_text().split('id="records">')[1].split("</script>")[0])


def report(edits):
    data = records(PRIOR / "index.html")
    review = (HERE / "goldfish_review_report.md").read_text()
    ids = {x: a["id"] for a in data["actions"][:3] for x in a["ids"]}
    order = sorted(ids, key=lambda i: ["Blocker", "Major"].index(data["items"][i]["level"]))
    mapping = list(csv.DictReader((HERE / "traceability.csv").read_text().splitlines()))
    assert len(mapping) == len({(r["Finding"], r["Edit"]) for r in mapping}) == 94
    assert {(r["Finding"], r["Edit"]) for r in mapping} == {
        (i, e["edit"]) for e in edits for i in e["findings"]
    }
    assert re.findall(r"^### ([A-Z]\d\d) · G0[123] ·", review, re.MULTILINE) == order
    assert review.count("***AI Suggestion:*** PROPOSE FIX") == 9
    for i in order:
        src = data["items"][i]
        title = (
            f"### {i} · {ids[i]} · {src['title']} [`{src['persona']}`] - Severity: {src['level']}"
        )
        assert title in review
        section = review.split(title, 1)[1].split("\n##", 1)[0]
        assert f"../review-complete/{src['report']}#L{src['line']}" in section
        rationale = src["body"].split("**Evidence**")[0].strip()
        assert rationale in (PRIOR / src["report"]).read_text()
        assert rationale == "\n".join(x[4:] for x in section.splitlines() if x.startswith("  >"))
        assert [r["Edit"] for r in mapping if r["Finding"] == i] == re.findall(
            r"\[(E\d+)\]\(#e\d+\)", section
        )
    assert re.findall(r"^````markdown\n(.*?)\n````$", review, re.MULTILINE | re.DOTALL) == [
        e["after"] for e in edits
    ]
    page = records(HERE / "index.html")
    assert page["edits"] == edits and page["actions"] == data["actions"][:3]
    assert page["items"] == {i: data["items"][i] for i in order}
    assert page["pair"] == json.loads((CHECK / "paired.json").read_bytes())
    assert page["marker"] == json.loads((CHECK / "markers.json").read_bytes())
    assert page["charges"] == json.loads((CHECK / "charges.json").read_bytes())
    print("Matched nine review findings, their severities, 94 mappings and all 30 replacements.")


def evidence(node):
    sys.path.insert(0, str(CHECK))
    import charges

    case = json.loads((CHECK / "paired.json").read_bytes())
    assert case["teaching"]["tests"] == 24
    assert case["menu"] == ["implicit", "explicit", "decoy"]
    assert case["teaching"]["outcomes"] == [[[True, i != 1, True]] * 2 for i in range(4)]
    assert set(case["ordinary_controls"]) == {"team", "solo"}
    for c in case["ordinary_controls"].values():
        assert c["status"] == "pending_review" and not c["approval_attempted"] and c["bytes"] == 0
        assert c["checkout"] == "B" and c["comparison"] == "reversed"
    assert len(case["cases"]) == 11
    for c in case["cases"]:
        assert c["end_checkout"] == "B" and c["selector_calls"] == 0 and c["proposal"] is None
        assert (c["pair_check"] == "pass") == bool(c["common_sha256"]) == (c["case"] == "valid")
        assert c["arithmetic"] == charges.billing.audit(case["teaching"], c["charges"])
        assert [e["at"] for e in c["events"]] == sorted(e["at"] for e in c["events"])
        for e in c["events"]:
            window = next(q for q in c["charges"] if q["id"] == e["arm"])
            assert window["start"] <= e["at"] <= window["finish"]
        if c["case"] == "between_stores":
            assert [q["id"] for q in c["charges"]] == ["team"]
        if c["case"] in ("valid", "changed_before_common"):
            assert c["private_states"] == {"team": "ready", "solo": "ready"}
    assert charges.run(case, node) == json.loads((CHECK / "charges.json").read_bytes())
    m = json.loads((CHECK / "markers.json").read_bytes())
    assert m["calls"] == 177 and [k["case"] for k in m["cases"]] == [
        "unpruned",
        "pruned",
        "withdrawn",
    ]
    for k in m["cases"]:
        assert k["held_bytes"] == 0 and k["new_head"] == ["pending_review", "ready"]
        assert k["before_and_at_cutoff"] == k["after_approval_backfill"] == "rejected"
        assert k["retry"] == "same receipt" and k["start_at_confirmation"] == "held"
    assert m["conflicts"]["unchanged_reads_with_advanced_cutoff"] == "held"
    rust = json.loads((CHECK / "rust-tests.json").read_bytes())
    assert rust["prototype_diff_sha256"] == fingerprint(CHECK / "marker-prototype.diff")
    assert (
        len(set(rust["library"]["names"] + rust["cli"]["names"])) == rust["total_distinct"] == 259
    )
    assert rust["library"]["suites"] == [145, 104] and rust["cli"]["suites"] == [10]
    assert len(rust["marker_tests"]) == 4 and rust["repeated_race_runs"] == 40
    print("Verified saved replays and reran cost, chronology and interruption checks.")
    print("The prototype is checked from saved results. To rebuild, use checks/rebuild.py.")


if __name__ == "__main__":
    os.umask(0o077)
    p = ArgumentParser(description=__doc__)
    p.add_argument("--node", action="store_true")
    opts = p.parse_args()
    files()
    verify_decision()
    report(previews())
    evidence(opts.node)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            PRIOR / "verify_packet.py",
            *(["--node"] if opts.node else []),
        ],
        cwd=ROOT,
        check=True,
    )
