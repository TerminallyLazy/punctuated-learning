"""Compare the saved public quotation tasks with a fresh run. No access to a live ledger."""

import argparse
import json
import threading
from http.server import HTTPServer
from pathlib import Path

from capture import clean, sha256
from isolated import MODEL, REV, Provider, ask, loadmodel
from quote_eval import ROOT, SNAPSHOT, audit, checksum, items
from quote_reader import LABELS, SYSTEM, eligible, extract, prompt_data
from recipient import length

LOG = ROOT / "results/quotation.jsonl"


def tasks():
    assert audit(LOG) == json.loads(
        (ROOT / "results/quotation_summary.json").read_text()
    )
    snapshots = json.loads(SNAPSHOT.read_text())["lessons"]
    rows = [json.loads(line) for line in LOG.read_text().splitlines()]
    for row, (index, (k, when, _, q)) in reversed(
        list(zip(rows, items(), strict=True))
    ):
        sources = eligible(snapshots[k]["source"], when)
        prompt, used = prompt_data(sources, q)
        assert 0 < used == row["context_bytes"] <= 6000
        assert row["index"] == index
        yield row, sources, prompt


def run(host, model, out):
    assert clean(host) == REV
    with HTTPServer(("127.0.0.1", 0), Provider) as server, out.open("x") as f:
        server.active = None
        server.system_prompt = SYSTEM
        server.model = loadmodel(model, 2)
        server.reset_model = True
        server.max_output = 1
        task = threading.Thread(target=server.serve_forever, daemon=True)
        task.start()
        try:
            for count, (ref, sources, prompt) in enumerate(tasks(), 1):
                required = length(server.model, SYSTEM, prompt)
                assert required + 1 <= server.model.n_ctx()
                res = ask(host / "a0lite/__main__.py", server, prompt)
                assert res["prompt"] == required and res["generated"] <= 1
                data = extract(sources, res["response"].strip())
                row = dict(
                    index=ref["index"],
                    model=MODEL,
                    host=REV,
                    selection=data[0]["field"] if data else None,
                    digest=checksum(data),
                    prompt=checksum([SYSTEM, prompt]),
                    tokens=required,
                    generated=res["generated"],
                )
                f.write(json.dumps(row, sort_keys=True) + "\n")
                f.flush()
                print(count, "of 40", flush=True)
        finally:
            server.shutdown()
            task.join()
    assert clean(host) == REV


def score(log):
    trials = [json.loads(line) for line in log.read_text().splitlines()]
    changes = []
    keys = {v: k for k, v in LABELS.items()}
    for row, (ref, sources, prompt) in zip(trials, tasks(), strict=True):
        assert (
            row["index"] == ref["index"]
            and row["model"] == MODEL
            and row["host"] == REV
        )
        assert row["prompt"] == checksum([SYSTEM, prompt]) and row["generated"] <= 1
        assert row["selection"] in {*keys, None}
        match = extract(sources, keys.get(row["selection"], "D"))
        assert (
            row["digest"] == checksum(match)
            and (match[0]["field"] if match else None) == row["selection"]
        )
        if row["digest"] != ref["hash"] or row["tokens"] != ref["prompt_tokens"]:
            changes.append(
                dict(
                    index=ref["index"],
                    selection=row["selection"] != ref["selection"],
                    tokens=row["tokens"] != ref["prompt_tokens"],
                )
            )
    return dict(
        questions=len(trials),
        order="reverse of the live evaluation",
        differences=changes,
        inputs={
            p.name: sha256(p)
            for p in (LOG, Path(__file__), Path(__file__).with_name("isolated.py"))
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("host", "gguf", "out"):
        parser.add_argument("--" + k, type=Path, required=True)
    args = parser.parse_args()
    run(args.host.resolve(), args.gguf.resolve(), args.out)
    result = score(args.out)
    with args.out.with_name(args.out.stem + "_summary.json").open("x") as output:
        output.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(result)
