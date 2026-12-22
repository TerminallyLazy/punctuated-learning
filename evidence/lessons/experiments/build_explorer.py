"""Assemble one offline HTML file from measured rows. No network requests at page load."""

import json
from pathlib import Path
from catalog import REGISTRY, link
from guide_version import KEY, DEFINITION
from seed import ROOT
from reader_cards import cards
from cutoff_probe import FIRST, REPAIRED, KEY as STOP, SPEC

TEXT = {
    "continuity": ("Explicit project", 1),
    "inferred_project": ("Inferred project", 15),
    "local_root": ("Relative paths", 5),
    "owner_edit": ("Owner edits", 8),
    "same_name": ("Duplicate names", 10),
    "absent_root": ("Missing store", 12),
    "finder": ("Finder metadata", 19),
    "host": ("Plugin and host", 17),
    "guide_version": ("Guide accuracy", 22),
    "stop_cutoff": ("Safety stop", 24),
}


def read(file):
    return json.loads((ROOT / "results" / file).read_text())


def quotation_cards(lessons):
    from quote_eval import checksum
    from quote_reader import LABELS, eligible, extract

    tests = json.loads((ROOT / "data/quotation_questions.json").read_text())
    attempts = [
        json.loads(s)
        for s in (ROOT / "results/quotation.jsonl").read_text().splitlines()
    ]
    mapping = {v: k for k, v in LABELS.items()}
    cards = []
    for index, row in enumerate(sorted(attempts, key=lambda a: a["index"])):
        key, when, expected, question = tests[index]
        assert (row["index"], row["lesson"], row["time"], row["expected"]) == (
            index,
            key,
            when,
            expected,
        )
        src = eligible(lessons[key]["source"], when)
        received = extract(src, mapping.get(row["selection"], "D"))
        assert (
            len(src) == (2 if when == "both" else 1)
            and checksum(received) == row["hash"]
        )

        def content(items):
            if not items:
                return None
            if len(items) == 1:
                return items[0]["quote"]
            return "\n\n".join(
                ("Current" if item["time"] == "current" else "Earlier observation")
                + " · "
                + item["revision"][:7]
                + "\n"
                + item["quote"]
                for item in items
            )

        cards.append(
            dict(
                case=key,
                time=when,
                question=question,
                wanted=expected,
                chosen=row["selection"],
                reference=content(extract(src, mapping.get(expected, "D"))),
                response=content(received),
                basis=src[0][1]["basis"],
                revision=src[0][1]["revision"],
                trial=src[0][1]["id"],
            )
        )
    assert len(cards) == len(tests) == 40
    return cards


def build():
    final = read("latest.json")
    first = read("current.json")
    archive = read("proof_archive.json")
    guide = read("final.json")
    assert final["revision"] == REPAIRED
    before = read("live.json")
    panel = read("replay.json")
    versions = read("identity.json")
    tags = [str(i) for i in range(59, 79)] + ["T", "P", "G", "S", "C"]
    subjects = panel["snapshots"] + [
        dict(revision=before["finder"]["current"], version="0.15.18"),
        dict(revision=guide["revision"], version="0.15.18"),
        dict(revision=FIRST, version="0.15.18"),
        dict(revision=REPAIRED, version="0.15.18"),
    ]
    names = [f"PR #{i}" for i in range(59, 79)] + [
        "Timeline branch",
        "First pilot",
        "Guide correction",
        "First safety stop",
        "Cutoff fix",
    ]
    revisions = [
        dict(tag=tag, sha=row["revision"], version=row["version"], caption=caption)
        for tag, row, caption in zip(tags, subjects, names, strict=True)
    ]
    cases = {}
    for k, (short, pivot) in TEXT.items():
        live = final["lessons"][k]
        spec = DEFINITION if k == KEY else (SPEC if k == STOP else REGISTRY[k])
        states = {}
        for host in panel["hosts"] if k == "host" else ["fixed"]:
            rows = []
            for idx, rev in enumerate(revisions):
                x = None
                if idx < 21:
                    if k == "inferred_project":
                        match = versions["rows"][idx]["inferred"]
                        assert match["revision"] == rev["sha"]
                    else:
                        match = next(
                            (
                                r
                                for r in panel["checks"]
                                if r["revision"] == rev["sha"]
                                and r["case"] == k
                                and r.get("host", "fixed") == host
                            ),
                            None,
                        )
                    if match:
                        x = dict(
                            ok=match["ok"],
                            measure=match["observed"],
                            hash=match["digest"],
                            origin="replay result",
                        )
                        if k == "host":
                            x.update(calls=match["model_calls"])
                elif host in ("fixed", "0.19.0"):
                    record = None
                    if idx == 21:
                        if k in before:
                            x = dict(
                                ok=True,
                                measure=before[k]["measurement"],
                                hash=before[k]["receipt"],
                                origin="pilot receipt",
                            )
                        elif k == KEY:
                            record = guide["lessons"][k]["source"][
                                "historical_contrast_only"
                            ]
                    elif idx == 22 and k != STOP:
                        record = guide["lessons"][k]["source"]["current"]
                    elif idx == 23 and k == STOP:
                        record = live["source"]["historical_contrast_only"]
                    elif idx == 24:
                        record = live["source"]["current"]
                    if record:
                        assert record["revision"] == rev["sha"]
                        x = dict(
                            ok=record["outcome"] == "worked",
                            measure=record["measurement"],
                            hash=record["receipt"],
                            origin="local test receipt",
                        )
                    if k == "host" and x:
                        x.update(calls=1)
                rows.append(x)
            states[host] = rows
        cases[k] = dict(
            short=short,
            pivot=pivot,
            title=spec["title"],
            tried=live["source"]["current"]["tried"],
            ref="C" if k == STOP else ("G" if k == KEY else "#" + str(spec["pr"])),
            why=live["source"]["current"]["why"],
            basis=live["source"]["current"]["basis"],
            lesson=live["source"]["guidance"],
            earlier_reason=first["lessons"][k]["source"]["current"]["why"],
            earlier_guidance=first["lessons"][k]["source"]["guidance"],
            before=spec["before"],
            after=spec["after"],
            pr=spec["pr"],
            url=link(k) if k not in (KEY, STOP) else "",
            watch=live["watch"],
            states=states,
        )
    data = dict(
        revisions=revisions,
        cases=cases,
        entries=sum(d["records"] for d in final["lessons"].values()),
        hosts=panel["hosts"],
        scores=panel["scores"],
        stress=read("stress.json"),
        reading=read("reader_summary.json"),
        routes=read("routing-ten.json")["results"],
        handoff=read("handoff.json"),
        cutoff=read("cutoff.json"),
        delivery=read("quote_delivery.json"),
        inflight=read("quote_inflight.json")["turns"],
        quotation=read("quotation_summary.json"),
        questions=quotation_cards(final["lessons"]),
        fresh=read("first_use.json"),
        cadence=read("cadence.json"),
        ranking=read("cadence_focus.json")["policies"],
        rehearsal={
            k: v
            for k, v in read("rehearsal.json").items()
            if k
            in (
                "current",
                "earlier",
                "procedure",
                "reason",
                "question",
                "selected",
                "blocked",
            )
        },
        compare=read("comparison.json"),
        incidents=read("incident_summary.json"),
        incident_focus=read("incident_focus_summary.json"),
        cards=cards(),
        costs=read("costs.json")["results"],
        coverage=[
            [
                r["title"],
                r["subset_passed"],
                r["report"]["ok"],
                r["legacy"]["inferred_project"][0]["ok"],
                r["legacy"]["continuity"][0]["ok"],
                r["pending"]["comparison"],
            ]
            for r in read("coverage.json")["stages"]
        ],
        episodes=read("latest_index.json")["series"],
        descriptions={
            key: {
                k: item["description"][k]
                for k in ("tried", "observed", "why", "source", "receipt")
            }
            for key, item in archive.items()
        },
        finder_routes=[
            [
                r["scanner"],
                r["adapter"],
                r["all_receipts"],
                r["tests"][0]["status"]["regular"],
                r["tests"][0]["startup"]["ok"],
            ]
            for r in read("finder_paths.json")["cells"]
        ],
        host_routes=[
            [
                r["revision"][:7],
                r["host"],
                r["compatibility"],
                r["broad_handler"],
                r["results"][0]["model_calls"],
                r["results"][0]["receipt"],
            ]
            for r in read("interventions.json")["host"]
        ],
    )
    for key in ("replication", "selection"):
        extra = ROOT / "results" / (key + "_summary.json")
        if extra.is_file():
            data[key] = read(extra.name)
    focus = ROOT / "results/focus_summary.json"
    if focus.exists():
        data["focus"] = read("focus_summary.json")
    return data


if __name__ == "__main__":
    folder = Path(__file__).parent
    src = (folder / "explorer.html").read_text()
    js = (folder / "explorer.js").read_text()
    encoded = json.dumps(build(), ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    page = src.replace("__DATA__", encoded).replace("__APP__", js)
    (ROOT / "lesson_lab.html").write_text(page)
