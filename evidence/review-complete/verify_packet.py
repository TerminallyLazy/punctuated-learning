"""Verify the frozen design, earlier packet, stage reports and evidence. Python 3.12."""

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O.")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHECKS = HERE / "checks"
SOURCE = "2026-12-21-tree-ring-repository-lessons-design.md"
APPROVED = "ec50cdea2bb1615e08702ae487b88278b40f6280f24e659fc75d7cd1f829fc70"
PRIOR = "fb9354618168dc64f2bd81e957acbd55d3c9e7bc1f598927c9bcd480f1c38c48"
REPORTS = {
    5: (
        "zoom_out_report.md",
        8,
        "03f470dbc55ec809ee1922992fcdc4c59c6c2f5e1c0fd6dbdbc9bd8841963098",
    ),
    6: (
        "comprehension_report.md",
        5,
        "af78b2d3916da02a46d13c334a04bec789e047f77782b142196e5797773620ca",
    ),
    7: ("critic_report.md", 9, "765913beee7574faf3ad41303f45f95b1e993094b2fa2618c87fbb4d219e3251"),
    8: (
        "intermediate_zoom_out_report.md",
        3,
        "7b81362e0f45e994b9cbf1e67e697b55ec01e3a40ecafa035153c3b90671050a",
    ),
    9: (
        "implementation_readiness_report.md",
        28,
        "1dd06e3f8dcd3ed6ab3d37ad3bdb002b7a487f4483d2eec92a4abe5757fe8527",
    ),
}
LEVELS = ["Blocker", "Major", "Nit"]
TRACES = ["ancestry", "filing", "containment", "chronology", "dispute"]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return path.read_text(encoding="utf-8")


def load(path):
    return json.loads(read(path))


def manifest(path):
    assert path == path.resolve(strict=True)
    entries = {}
    for row in read(path).splitlines():
        expected, ref = row.split("  ", 1)
        assert re.fullmatch("[a-f0-9]{64}", expected)
        item = ROOT / ref
        assert item.is_relative_to(ROOT) and ref == item.relative_to(ROOT).as_posix()
        assert item == item.resolve(strict=True) and item.is_file() and item not in entries
        assert digest(item) == expected, ref
        entries[item] = expected
    return entries


def packet():
    prior = ROOT / "review-r14/packet.sha256"
    assert digest(prior) == PRIOR
    previous = manifest(prior)
    assert len(previous) == 508
    previous[prior] = PRIOR
    index = HERE / "packet.sha256"
    current = manifest(index)
    extra = {
        p for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p != index
    }
    assert set(current) == set(previous) | extra
    assert all(current[p] == v for p, v in previous.items())
    assert (
        digest(HERE / "inputs.sha256")
        == "ccbb4a875c8a35ecb4de06f7d61f6ff3e5e3cc2c6576ce99f3b2d0cef54058ed"
    )
    inputs = manifest(HERE / "inputs.sha256")
    assert len(inputs) == 101 and set(inputs) <= set(previous)
    assert [p.relative_to(ROOT).as_posix() for p in inputs] == read(
        HERE / "context.txt"
    ).splitlines()
    assert (
        digest(HERE / "references/punctuated/contracts.py")
        == "431620440f0b328c8d0974114f77459cd618be6b8a1fc8129361de318cf2dffa"
    )
    for p in (ROOT / "review-evidence/after-r14", ROOT / "review-r14/design", HERE / "design"):
        assert digest(p / SOURCE) == APPROVED
    assert read(ROOT / "review-r14/goldfish_review_report.md").startswith("Status: resolved\n")
    print(
        f"Verified {len(current)} packet entries including {len(previous)} R14 files and {len(inputs)} context files.",
        flush=True,
    )


def coverage():
    text = read(HERE / "consolidated_review_report.md")
    html = read(HERE / "index.html")
    payload = html.split('<script type="application/json" id="records">', 1)[1].split(
        "</script>", 1
    )[0]
    data = json.loads(payload)
    lines = data["lines"]
    assert data["design"] == "design/" + SOURCE
    assert lines == read(HERE / "design" / SOURCE).splitlines()
    assert len(lines) == 621 and lines[179] == "## Detailed Implementation Plan"
    assert data["traces"] == {k: load(CHECKS / (k + ".json")) for k in TRACES}
    with (HERE / "traceability.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    items = data["items"]
    assert len(rows) == len(items) == 53
    assert [r["Finding"] for r in rows] == list(items)
    assert Counter(i["level"] for i in items.values()) == {"Blocker": 4, "Major": 33, "Nit": 16}
    for n, (name, count, source_hash) in REPORTS.items():
        path = HERE / name
        assert digest(path) == source_hash, name
        found = re.findall(r"^### ([A-Z][0-9]{2}) · ", read(path), re.MULTILINE)
        assert len(found) == count
        assert found == [j for j, v in items.items() if v["stage"] == n]
    actions = {t["id"]: t for t in data["actions"]}
    assert len(actions) == len(data["actions"]) == 21
    assert (
        list(actions)
        == re.findall(r"^### (G[0-9]{2})$", text, re.MULTILINE)
        == [f"G{i:02}" for i in range(1, 22)]
    )
    assert Counter(a["level"] for a in actions.values()) == {"Blocker": 3, "Major": 15, "Nit": 3}
    assert Counter(i for a in actions.values() for i in a["ids"]) == Counter(items.keys())
    for key, a in actions.items():
        block = re.split(r"^##", text.split(f"### {key}\n\n", 1)[1], 1, flags=re.MULTILINE)[0]
        assert a["level"] == min((items[k]["level"] for k in a["ids"]), key=LEVELS.index)
        for field in ("title", "risk", "proposal", "test", "evidence", "label"):
            assert a[field] in block, (key, field)
        for j in a["ids"]:
            i = items[j]
            assert f"[{j}]({i['report']}#L{i['line']}) ({i['level']})" in block
    for r in rows:
        ident = r["Finding"]
        x = items[ident]
        a = actions[r["Action"]]
        assert ident == x["id"] and ident in a["ids"]
        assert r["Status"] == ("Resolved in design" if a["id"] in {"G01", "G02", "G03"} else "Open")
        assert (
            r["Action title"] == a["title"]
            and r["Action severity"] == a["level"]
            and r["Evidence"] == a["evidence"]
        )
        assert x["stage"] == int(r["Stage"]) and REPORTS[x["stage"]][0] == x["report"]
        assert x["line"] == int(r["Report line"]) and x["report"] == r["Stage report"]
        assert x["title"] == r["Observation"] and x["level"] == r["Reviewer severity"]
        assert x["persona"] == r["Persona"] and x["role"] == r["Reviewer"]
        assert ", ".join(x["scope"]) == r["Design lines"]
        report = read(HERE / x["report"])
        seq = report.splitlines()
        assert seq[x["line"] - 1] == f"### {ident} · {x['level']} · {x['title']}"
        assert x["body"] in report and f"## {x['role']} · `{x['persona']}`" in report
        for ref in x["scope"]:
            y = list(map(int, ref.split("-")))
            assert 1 <= y[0] <= y[-1] <= 621
            assert x["stage"] != 7 or y[-1] <= 179
            assert x["stage"] != 9 or y[0] >= 180
            assert f"({data['design']}#L{ref.replace('-', '-L')})" in seq[x["line"] + 1]
        assert (
            f"| [{ident}]({x['report']}#L{x['line']}) | {x['stage']} | {x['level']} | {x['title']} | [{a['id']}](#{a['id'].lower()}) | {a['level']} |"
            in text
        )
    print(
        "Verified the 621-line design, five stage reports, 53 findings, 3 resolved and 18 open actions and viewer data.",
        flush=True,
    )


def evidence(binary, node):
    def repeat(k, *args, partial=False):
        command = [sys.executable, "-I", "-B", str(CHECKS / (k + ".py")), *args]
        response = subprocess.run(
            command, cwd=ROOT, check=True, stdout=subprocess.PIPE, timeout=180
        )
        baseline = CHECKS / (k + ".json")
        if partial:
            assert json.loads(response.stdout) == {"duplicate": load(baseline)["duplicate"]}
        else:
            assert response.stdout == baseline.read_bytes(), k

    for name in ("attribution", "signals", "edges"):
        repeat(name)
    for name in ("study", "filing"):
        repeat(name, *(["--node"] if node else []))
    repeat("formats", partial=True)
    print(
        "Verified saved captures, simulated signals, draft decoder, enrollment and schedules.",
        flush=True,
    )
    if node:
        print(
            "Python and JavaScript agreed on two fictional enrollments and six filing schedules.",
            flush=True,
        )
    if binary is None:
        print(
            "CLI results checked against the packet only. Pass --binary to repeat the CLI exercises."
        )
        return
    exe = binary.resolve(strict=True)
    assert exe.is_file() and os.access(exe, os.X_OK)
    for name in ("ancestry", "containment", "chronology", "dispute", "formats"):
        repeat(name, str(exe))
        print(f"CLI replay matched {name}.json.", flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--node", action="store_true", help="also run the JavaScript reference reader")
    cli.add_argument("--binary", type=Path, help="trusted tree-ring-lessons executable")
    options = cli.parse_args()
    packet()
    coverage()
    evidence(options.binary, options.node)
