"""Descriptive extension to the two local incidents. No runtime model or policy changes."""

import argparse
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from http.server import HTTPServer
from pathlib import Path
from statistics import mean
import threading

from capture import Reader, clean, sha256
from cutoff_probe import KEY as STOP, SPEC, REPAIRED
from guide_version import KEY as GUIDE, DEFINITION
from isolated import Provider, MODEL, REV, ask, loadmodel
from reading import SYSTEM, pack

ROOT = Path(__file__).resolve().parents[1]
ARM = ["no_record", "current_only", "compact_pair"]
FIELDS = ["current", "past", "reason", "action", "scope"]
SPECS = {STOP: SPEC, GUIDE: DEFINITION}
BANK = {
    GUIDE: [
        [
            "What did the final guide check establish?",
            "The guide and both manifests agreed with the two binaries",
            "Only the newer manifest agreed with its binary",
            "One of the two binaries could not run",
        ],
        [
            "Which versions did the two earlier CLI runs actually report, in order?",
            "0.15.13 then 0.15.14",
            "0.15.14 then 0.15.14",
            "0.15.14 then 0.15.15",
        ],
        [
            "Why was the version claim wrong in the first draft?",
            "A candidate version was reused as the earlier version",
            "A Cargo file contained the wrong package name",
            "The older executable returned no version",
        ],
        [
            "A teammate wants to describe another transition. Which evidence should they collect first?",
            "The version from each binary and its own manifest",
            "The candidate version from the newer pull request",
            "The current plugin version and most recent receipt",
        ],
        [
            "Which conclusion goes beyond the evidence?",
            "The published packages on every platform have been verified",
            "The local guide was checked against two commits",
            "Two historical CLI binaries were compared",
        ],
    ],
    STOP: [
        [
            "What remained current after the last attempted import in the repaired system?",
            "The newly approved measurement",
            "The pre-stop measurement",
            "No measurement, because the entire series was withdrawn",
        ],
        [
            "After a new review on the first implementation, what could the operator do?",
            "Resubmit an older measurement and have it approved again",
            "Restore a prior result without review by reading it twice",
            "Import only measurements taken after the stop",
        ],
        [
            "What let the old measurement get through on the first build?",
            "Only the immediate predecessor was checked for a stop",
            "Suspension deleted the timestamp on every receipt",
            "The database ignored every approval request",
        ],
        [
            "A new result has been reviewed. An older file is now submitted. What must be checked?",
            "The measurement time against the latest stop for this lesson",
            "The import time against the date the branch was created",
            "The filename against other approved receipt names",
        ],
        [
            "Which conclusion goes beyond these checks?",
            "All earlier conversations were cleared when the lesson was stopped",
            "The recheck was interrupted before a new result was available",
            "There was an attempt to use a pre-stop measurement again",
        ],
    ],
}


def plan():
    rng = random.Random(79149)
    result = []
    for c, qs in BANK.items():
        for k, (question, *options) in zip(FIELDS, qs, strict=True):
            correct = options[0]
            rng.shuffle(options)
            for i in range(3):
                ordered = options[i:] + options[:i]
                target = "ABC"[ordered.index(correct)]
                q = (
                    question
                    + "\n"
                    + "\n".join(
                        f"{l}. {v}" for l, v in zip("ABC", ordered, strict=True)
                    )
                )
                for a in ARM:
                    result.append((c, k, i, a, q, target))
    rng.shuffle(result)
    return result


def render(c, a, context, question):
    evidence = pack(context, a)
    prompt = f"Case: {SPECS[c]['title']}\nEvidence\n{evidence}\n\nQuestion\n{question}"
    checksum = hashlib.sha256((SYSTEM + "\n" + prompt).encode()).hexdigest()
    return prompt, checksum, len(evidence.encode())


def run(reader, model, log):
    assert clean(reader.repo) == REPAIRED and clean(reader.host) == REV
    assert not log.exists()
    with HTTPServer(("127.0.0.1", 0), Provider) as srv, log.open("x") as out:
        srv.active = None
        srv.system_prompt = SYSTEM
        srv.model = loadmodel(model, 2)
        srv.reset_model = True
        srv.max_output = 1
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        try:
            for n, (c, k, i, a, q, target) in enumerate(plan(), 1):
                before = reader.read(c)
                assert before["status"] == "ready"
                prompt, checksum, size = render(c, a, before["context"], q)
                reply = ask(reader.host / "a0lite/__main__.py", srv, prompt)
                assert reader.read(c) == before
                record = dict(
                    checkout=REPAIRED,
                    entry=before["id"],
                    host=REV,
                    model=MODEL,
                    case=c,
                    kind=k,
                    rotation=i,
                    arm=a,
                    expected=target,
                    correct=reply["response"].strip() == target,
                    evidence_bytes=size,
                    prompt_sha256=checksum,
                    ended=datetime.now(timezone.utc).isoformat(),
                    **reply,
                )
                out.write(json.dumps(record, sort_keys=True) + "\n")
                out.flush()
                print(n, c, k, a, flush=True)
        finally:
            srv.shutdown()
            thread.join()


def score(log):
    records = [json.loads(s) for s in log.read_text().splitlines()]
    cases = json.loads((ROOT / "results/current.json").read_text())["lessons"]
    assert len(records) == len(plan()) == 90
    matrix = {}
    for r, (c, k, i, a, q, target) in zip(records, plan(), strict=True):
        assert [r[j] for j in ["case", "kind", "rotation", "arm", "expected"]] == [
            c,
            k,
            i,
            a,
            target,
        ]
        assert r["entry"] == cases[c]["id"] and (
            r["model"],
            r["host"],
            r["checkout"],
        ) == (MODEL, REV, REPAIRED)
        _, proof, size = render(c, a, json.dumps(cases[c]["source"]), q)
        assert (proof, size) == (r["prompt_sha256"], r["evidence_bytes"])
        assert r["generated"] <= 1 and r["correct"] == (r["response"].strip() == target)
        matrix.setdefault((c, k, i), {})[a] = r["correct"]
    result = {}
    for a in ARM:
        rr = [r for r in records if r["arm"] == a]
        assert Counter(r["expected"] for r in rr) == dict(A=10, B=10, C=10)
        items = {
            f"{c}/{k}": sum(matrix[c, k, i][a] for i in range(3))
            for c in BANK
            for k in FIELDS
        }
        result[a] = dict(
            robust=sum(v == 3 for v in items.values()),
            correct=sum(items.values()),
            items=items,
            tokens=round(mean(x["prompt"] for x in rr), 1),
        )
    for left, right in [(ARM[0], ARM[1]), (ARM[0], ARM[2]), (ARM[1], ARM[2])]:
        result[left + "_to_" + right] = dict(
            gains=sum(not x[left] and x[right] for x in matrix.values()),
            losses=sum(x[left] and not x[right] for x in matrix.values()),
        )
    result["plan_sha256"] = sha256(ROOT / "data/incident_plan.md")
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["repo", "store", "ledger", "host", "gguf"]:
        p.add_argument("--" + key, type=Path)
    p.add_argument("--log", type=Path, required=True)
    p.add_argument("--run", action="store_true")
    a = p.parse_args()
    if a.run:
        run(
            Reader(
                a.ledger.resolve(),
                a.repo.resolve(),
                a.store.resolve(),
                a.host.resolve(),
            ),
            a.gguf,
            a.log,
        )
    result = score(a.log)
    print(json.dumps(result, indent=2))
    if a.run:
        with a.log.with_name("incident_summary.json").open("x") as f:
            f.write(json.dumps(result, indent=2) + "\n")
