"""Post-hoc transfer check. Only the explicitly time-labelled incident questions, including the 0/3 miss."""

from argparse import ArgumentParser
from datetime import datetime, timezone
import hashlib
from http.server import HTTPServer
import json
from pathlib import Path
import threading

from capture import Reader, clean
from focus import quotation
from incidents import plan, SPECS, ROOT
from isolated import Provider, REV, MODEL, ask, loadmodel
from reading import SYSTEM
from cutoff_probe import REPAIRED


def items():
    return [r for r in plan() if r[1] in ("current", "past") and r[3] == "compact_pair"]


def render(case, kind, question, context):
    txt = quotation(context, kind)
    prompt = f"Case: {SPECS[case]['title']}\nEvidence\n{txt}\n\nQuestion\n{question}"
    return (
        prompt,
        hashlib.sha256((SYSTEM + "\n" + prompt).encode()).hexdigest(),
        len(txt.encode()),
    )


def run(reader, gguf, path):
    assert clean(reader.repo) == REPAIRED and clean(reader.host) == REV
    with HTTPServer(("127.0.0.1", 0), Provider) as server, path.open("x") as out:
        server.active = None
        server.system_prompt = SYSTEM
        server.reset_model = True
        server.max_output = 1
        server.model = loadmodel(gguf, 2)
        task = threading.Thread(target=server.serve_forever, daemon=True)
        task.start()
        try:
            for c, k, i, _, q, expected in items():
                obs = reader.read(c)
                assert obs["status"] == "ready"
                prompt, checksum, size = render(c, k, q, obs["context"])
                result = ask(reader.host / "a0lite/__main__.py", server, prompt)
                assert obs == reader.read(c)
                data = dict(
                    case=c,
                    kind=k,
                    rotation=i,
                    entry=obs["id"],
                    arm="quote",
                    expected=expected,
                    host=REV,
                    model=MODEL,
                    checkout=REPAIRED,
                    prompt_sha256=checksum,
                    evidence_bytes=size,
                    correct=result["response"].strip() == expected,
                    ended=datetime.now(timezone.utc).isoformat(),
                    **result,
                )
                out.write(json.dumps(data, sort_keys=True) + "\n")
                out.flush()
                print(c, k, i, flush=True)
        finally:
            server.shutdown()
            task.join()


def summarize(path):
    reference = [
        x
        for x in map(
            json.loads, (ROOT / "results/incidents.jsonl").read_text().splitlines()
        )
        if x["kind"] in ("current", "past") and x["arm"] == "compact_pair"
    ]
    extra = list(map(json.loads, path.read_text().splitlines()))
    public = json.loads((ROOT / "results/current.json").read_text())["lessons"]
    assert len(reference) == len(extra) == len(items()) == 12
    for first, later, (c, k, i, _, q, target) in zip(
        reference, extra, items(), strict=True
    ):
        assert all(
            first[name] == later[name]
            for name in (
                "case",
                "kind",
                "rotation",
                "model",
                "host",
                "expected",
                "entry",
                "checkout",
            )
        )
        assert later["generated"] <= 1 and later["correct"] == (
            later["response"].strip() == target
        )
        _, checksum, size = render(c, k, q, json.dumps(public[c]["source"]))
        assert checksum == later["prompt_sha256"] and size == later["evidence_bytes"]
    data = {}
    for mode, rows in [("compact_pair", reference), ("quote", extra)]:
        totals = {
            c + "/" + k: sum(
                x["correct"] for x in rows if (x["case"], x["kind"]) == (c, k)
            )
            for c in SPECS
            for k in ["current", "past"]
        }
        data[mode] = dict(
            items=totals,
            correct=sum(totals.values()),
            tokens=round(sum(x["prompt"] for x in rows) / 12, 1),
        )
    data["gains"] = sum(
        b["correct"] and not a["correct"] for a, b in zip(reference, extra)
    )
    data["losses"] = sum(
        a["correct"] and not b["correct"] for a, b in zip(reference, extra)
    )
    return data


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = ArgumentParser(description=__doc__)
    for key in ["repo", "store", "ledger", "host", "gguf", "log"]:
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    run(
        Reader(
            a.ledger.resolve(), a.repo.resolve(), a.store.resolve(), a.host.resolve()
        ),
        a.gguf,
        a.log,
    )
    result = summarize(a.log)
    print(result)
    with a.log.with_name("incident_focus_summary.json").open("x") as f:
        f.write(json.dumps(result, indent=2) + "\n")
