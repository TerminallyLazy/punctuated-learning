"""Repeat fixed public multiple-choice prompts in fresh a0lite pipes. No ledger access."""

from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from http.server import HTTPServer
import json
from pathlib import Path
import random
import threading

import balanced
from catalog import REGISTRY
from comparison import compare, summarize_arm, read
import focus
import incidents
from isolated import Provider, ask, REV, MODEL, loadmodel
from capture import clean
from reading import pack, SYSTEM
import reading
from score import rows
from seed import ROOT

GROUPS = {
    "first": ["reading"],
    "matched": ["balanced", "extra"],
    "focus": ["focus"],
    "incidents": ["incidents", "incident_focus"],
}


def material(group):
    source = read(
        {
            "first": "initial_evidence.json",
            "matched": "final.json",
            "focus": "final.json",
            "incidents": "current.json",
        }[group]
    )
    registry = incidents.SPECS if group == "incidents" else REGISTRY
    if group == "first":
        questions = {(c, k, 0): (q, t) for c, k, a, q, t in reading.jobs()}
        heads = None
    else:
        build = incidents.plan if group == "incidents" else balanced.jobs
        questions = {(c, k, i): (q, t) for c, k, i, a, q, t in build()}
        heads = source["lessons"]
    jobs = []
    for src in GROUPS[group]:
        for n, row in enumerate(rows(src + ".jsonl")):
            c, k, i, a = row["case"], row["kind"], row.get("rotation", 0), row["arm"]
            q, target = questions[c, k, i]
            assert (
                target == row["expected"]
                and row["model"] == MODEL
                and row["host"] == REV
            )
            if heads is None:
                packet = source[c]
            else:
                packet = heads[c]["source"]
                if group == "matched":
                    packet["current"]["revision"] = row["checkout"]
                else:
                    assert packet["current"]["id"] == row["entry"]
            raw = json.dumps(
                packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            )
            text = focus.quotation(raw, k) if a == "quote" else pack(raw, a)
            prompt = f"Case: {registry[c]['title']}\nEvidence\n{text}\n\nQuestion\n{q}"
            assert (
                row["prompt_sha256"]
                == sha256((SYSTEM + "\n" + prompt).encode()).hexdigest()
            )
            assert row["evidence_bytes"] == len(text.encode())
            jobs.append((src, n, prompt, row))
    assert len(jobs) == dict(first=112, matched=288, focus=96, incidents=102)[group]
    random.Random(78239).shuffle(jobs)
    return jobs


def repeat(host, model, group, log, limit):
    jobs = material(group)
    assert clean(host) == REV
    if limit:
        if limit < 1 or limit > len(jobs):
            raise ValueError("invalid limit")
        jobs = jobs[:limit]
    with HTTPServer(("127.0.0.1", 0), Provider) as server, log.open("x") as out:
        server.active = None
        server.system_prompt = SYSTEM
        server.model = loadmodel(model, 2)
        server.reset_model = True
        server.max_output = 8 if group == "first" else 1
        task = threading.Thread(target=server.serve_forever, daemon=True)
        task.start()
        try:
            for counter, (src, n, prompt, r) in enumerate(jobs, 1):
                result = ask(host / "a0lite/__main__.py", server, prompt)
                record = {
                    k: r[k]
                    for k in (
                        "case",
                        "kind",
                        "arm",
                        "host",
                        "model",
                        "prompt_sha256",
                        "expected",
                    )
                }
                record.update(
                    source=src,
                    index=n,
                    rotation=r.get("rotation", 0),
                    correct=result["response"].strip() == r["expected"],
                    **result,
                    ended=datetime.now(timezone.utc).isoformat(),
                )
                out.write(json.dumps(record, sort_keys=True) + "\n")
                out.flush()
                print(counter, src, n, record["arm"], flush=True)
        finally:
            server.shutdown()
            task.join()
    assert clean(host) == REV


def audit(group, path, limit=None):
    records = [json.loads(r) for r in path.read_text().splitlines()]
    planned = material(group)
    if limit:
        planned = planned[:limit]
    assert len(records) == len(planned)
    changes = []
    matrix = {}
    for (src, n, _, ref), trial in zip(planned, records, strict=True):
        assert (trial["source"], trial["index"]) == (src, n)
        assert all(
            ref[x] == trial[x]
            for x in (
                "case",
                "kind",
                "arm",
                "host",
                "model",
                "prompt_sha256",
                "expected",
            )
        )
        assert trial["correct"] == (trial["response"].strip() == ref["expected"])
        assert trial["generated"] <= (8 if group == "first" else 1)
        if trial["response"] != ref["response"] or trial["prompt"] != ref["prompt"]:
            changes.append(
                dict(
                    source=src,
                    index=n,
                    choice_changed=trial["response"] != ref["response"],
                    prompt_length_changed=trial["prompt"] != ref["prompt"],
                    score_changed=trial["correct"] != ref["correct"],
                )
            )
        matrix.setdefault((ref["case"], ref["kind"], ref.get("rotation", 0)), {})[
            ref["arm"]
        ] = trial
    report = dict(
        group=group,
        choices=len(records),
        record_differences=changes,
        response_changes=sum(x["choice_changed"] for x in changes),
        score_changes=sum(x["score_changed"] for x in changes),
        prompt_length_changes=sum(x["prompt_length_changed"] for x in changes),
        totals=dict(Counter(x["arm"] for x in records if x["correct"])),
    )
    if group == "matched" and not limit:
        keys = ["no_record", "current_only", "compact_pair"]
        assert len(matrix) == 96 and all(set(r) == set(keys) for r in matrix.values())
        report.update({k: summarize_arm(matrix, k) for k in keys})
        report["pair_vs_current"] = compare(matrix, "current_only", "compact_pair")
        report["plan_sha256"] = sha256(
            (ROOT / "data/replication_plan.md").read_bytes()
        ).hexdigest()
    return report


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("group", choices=GROUPS)
    p.add_argument("--host", type=Path)
    p.add_argument("--gguf", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--limit", type=int)
    p.add_argument("--score-only", action="store_true")
    a = p.parse_args()
    if not a.out:
        print("Reconstructed", len(material(a.group)), "prompt digests")
    else:
        if not a.score_only:
            repeat(a.host.resolve(), a.gguf.resolve(), a.group, a.out, a.limit)
        result = audit(a.group, a.out, a.limit)
        print(result)
        if not a.score_only:
            with a.out.with_name(a.out.stem + "_summary.json").open("x") as f:
                f.write(json.dumps(result, indent=2) + "\n")
