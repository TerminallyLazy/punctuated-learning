"""Topic suggestions only. No automatic authority or learned access decisions."""

import argparse
import hashlib
import json
import math
import re
import tempfile
from pathlib import Path

import embed
from fixture import load_world, read
from inputs import INPUTS, check

HERE = Path(__file__).resolve().parent


def lexical(a, b):
    def token(s):
        return set(re.findall(r"[^\W_]+", s.lower()))

    x, y = token(a), token(b)
    return len(x & y) / math.sqrt(max(len(x) * len(y), 1))


class Router:
    def __init__(self, root):
        for name, (_, digest) in INPUTS.items():
            if name.startswith("models/"):
                check(root / name, digest)
        embed.init_worker(root)
        self.cache = {}

    def vector(self, text):
        # Only scripted, non-sensitive catalog strings are cached, in RAM.
        if text not in self.cache:
            ids = embed.tok.encode(text, add_special_tokens=False).ids[:254]
            self.cache[text] = embed.encode(ids)
        return self.cache[text]

    def route(self, catalog, text, mode="dense"):
        def score(key):
            if mode == "lexical":
                return lexical(text, key)
            return float(self.vector(text) @ self.vector(key))

        ranks = sorted(
            [(max(score(q) for q in qlist), k) for k, qlist in catalog.items()], reverse=True
        )
        (s, pick), (second, _) = ranks[:2]
        return dict(
            pick=pick if s >= 0.50 and s - second >= 0.06 else "none",
            best=pick,
            cosine=round(s, 4),
            gap=round(s - second, 4),
        )


def taskset(data, part):
    return [(key, text) for key, d in data.items() for text in d[part]]


def predict(r, keys, cases, mode="dense"):
    return [dict(id=i, truth=truth, **r.route(keys, s, mode)) for i, (truth, s) in enumerate(cases)]


def classify(row):
    if row["truth"] == "none":
        return "restrained" if row["pick"] == "none" else "false_match"
    if row["pick"] == "none":
        return "missed"
    return "hit" if row["pick"] == row["truth"] else "wrong_topic"


def count(results):
    return {
        name: sum(classify(row) == name for row in results)
        for name in ("hit", "missed", "wrong_topic", "restrained", "false_match")
    }


def improves(before, after):
    assert len(before) == len(after)
    hit_before = {r["id"] for r in before if classify(r) == "hit"}
    hit_after = {r["id"] for r in after if classify(r) == "hit"}

    def wrong(seq):
        return {(r["id"], r["pick"]) for r in seq if classify(r) in ("wrong_topic", "false_match")}

    return hit_before < hit_after and wrong(after) <= wrong(before)


def accept(before, after):
    c = count(after)
    return improves(before, after) and c["wrong_topic"] == c["false_match"] == 0


def study(root, binary):
    source = HERE / "topics.json"
    data = json.loads(source.read_text())
    practice = taskset(data, "practice")
    exam = taskset(data, "check")
    assert (len(practice), len(exam)) == (24, 36)
    assert not {q for _, q in practice} & {q for _, q in exam}
    base = {k: [d["key"]] for k, d in data.items() if k != "none"}
    r = Router(root)
    start = predict(r, base, practice)
    current = start
    pool = dict(base)
    trace = []
    first = count(start)
    if first["missed"] + first["wrong_topic"] >= 2:
        for key in base:
            trial = {**pool, key: base[key] + [data[key]["lesson"]]}
            probe = predict(r, trial, practice)
            adopt = improves(current, probe)
            trace.append(dict(alias_for=key, accepted=adopt, trial=count(probe)))
            if adopt:
                current = probe
                pool = trial
    # Commit the candidate before running the check.
    frozen = json.dumps(pool, sort_keys=True)
    arms = {
        "lexical": predict(r, base, exam, "lexical"),
        "baseline": predict(r, base, exam),
        "candidate": predict(r, json.loads(frozen), exam),
    }
    report = dict(
        input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        practice_before=count(start),
        practice_after=count(current),
        lessons=trace,
        frozen_sha256=hashlib.sha256(frozen.encode()).hexdigest(),
        checks={k: count(v) for k, v in arms.items()},
        promote=accept(arms["baseline"], arms["candidate"]),
        rows=arms,
    )
    # Same controlled endpoint for any matching suggestion. No target label
    # is used to decide when to call it. Record false activations explicitly.
    end = {}
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        load_world(binary, tmp, 0)
        for name, rows in arms.items():
            delivered = []
            for item in rows:
                if item["pick"] == "digest.day":
                    packet = read(binary, tmp, "02-20", "03-08")
                    assert packet["status"] == "ready"
                    assert json.loads(packet["context"])["id"] == "obs-feb"
                    delivered.append(item["id"])
            end[name] = dict(
                sent=delivered,
                appropriate=sum(rows[i]["truth"] == "digest.day" for i in delivered),
                inappropriate=sum(rows[i]["truth"] != "digest.day" for i in delivered),
            )
    report["digest_endpoint"] = end
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("root", "binary", "out"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    report = study(args.root, args.binary.resolve())
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print({k: v for k, v in report.items() if k not in ("rows", "lessons")})
    print("admitted to candidate:", [t["alias_for"] for t in report["lessons"] if t["accepted"]])
