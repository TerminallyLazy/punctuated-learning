"""Exit only a disposable worker at three points in a public a0lite Writer exercise.

The parent recovers the durable meter and files. No private ledger, proposal, build or
candidate measurement is used. Stdout contains no prompt, model response or local path.
"""

import argparse
import json
import os
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from common import HERE, HOLD, ROOT, STOPS, STORES, assignment, ordering, timing

# isort: split
import probe as reader
from example import closed, compose, format_messages
from guard import assign, before_send, digest, expected, release

assert reader.HERE == ROOT / "review-r09/checks"
assert Path(reader.__file__).resolve() == reader.HERE / "probe.py"


def now():
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def put(out, data):
    out.write(data)
    out.flush()
    os.fsync(out.fileno())


def worker(mode, host, model):
    run = "r11-" + mode
    frozen, sources, packets = assignment(run)
    reader.host_identity(host)
    db = sqlite3.connect("operator.db")
    db.execute("pragma synchronous=FULL")
    engine = reader.loadmodel(model, 2)
    with open("decisions.jsonl", "xb") as log, open("delivery-order.jsonl", "xb") as obs:
        for i in range(9):
            slot = assign(frozen, i)
            if i == 8 and mode == "before_ninth":
                os._exit(STOPS[mode])
            start = now()
            with db:
                db.execute("insert into started values(?,?,?)", (i, slot.id, start))
            held = i == HOLD
            wire_calls = []
            size = calls = itok = otok = 0
            receipt = "none"
            gate = result = None
            if not held:
                canonical = expected(frozen, slot, sources.__getitem__)
                packet = packets.get(slot.arm)
                messages = compose(frozen, slot, packet)
                raw = format_messages(messages)
                count = len(engine.tokenize(raw, add_bos=True, special=True))
                before_send(
                    slot, slot, canonical, messages, raw, count, len(packet) if packet else 0
                )
                check = reader.receive

                def record_check(target, body, wire_calls=wire_calls, check=check):
                    # No store or operator stop in this fixture. Mark only verified bounds.
                    assert not wire_calls
                    wire_calls.append(1)
                    seen = check(target, body)
                    assert seen[0] == "confirmed"
                    wire_calls.append(2)
                    return seen

                with patch.object(reader, "receive", record_check):
                    gate, result = reader.timebox(host, engine, canonical, messages, "clean")
                assert wire_calls == [1, 2] and gate.calls == 1 and result["prompt"] == count
                assert result["generated"] in (0, 1)
                receipt, size = gate.receipt, gate.exposure
                calls, itok, otok = gate.calls, result["prompt"], result["generated"]
            end = now()
            meter = {
                "id": slot.id,
                "start": start,
                "finish": end,
                "permit": None,
                "state": "withheld" if held else "complete",
                "input_tokens": itok,
                "output_tokens": otok,
                "calls": calls,
                "tests": 0,
                "elapsed_ms": ordering.v1.millis(start, end),
                "operator_ms": 0,
            }
            event = {
                "cost": meter,
                "receipt": receipt,
                "bytes": size,
                "body": wire_calls if size else None,
            }
            with db:
                db.execute("insert into meters values(?,?)", (i, closed(event)))
            if i == 8 and mode == "after_usage":
                os._exit(STOPS[mode])  # Costs committed. No ninth choice exists.
            selection = release(
                slot,
                gate.render if gate else None,
                result["response"] if result else None,
                otok if result else None,
                dispatched=not held,
                confirmed=not held,
                final_ok=not held,
            )
            reason = (
                None if selection["released"] else "fixture_hold" if held else selection["status"]
            )
            decision = dict(
                kind="decision",
                v=2,
                run=run,
                proposal=slot.proposal,
                input=slot.input_digest,
                arm=slot.arm,
                rotation=slot.rotation,
                order=list(slot.order),
                expected=slot.binding(),
                observed=None if held else slot.binding(),
                cost=meter,
                dispatch=not held,
                reason=reason,
                receipt=receipt,
                evidence_bytes=size,
                **selection,
            )
            wire = closed(decision)
            companion = closed(timing(frozen, i, wire, event["body"]))
            ordering.inspect_pair(wire, companion, frozen, i, STORES, sources.__getitem__)
            with db:
                db.execute("insert into chosen values(?,?)", (i, digest(wire)))
            put(log, wire)
            if i == 8 and mode == "split_log":
                os._exit(STOPS[mode])  # Deliberately no final timing row or timing witness.
            with db:
                db.execute("insert into timed values(?,?)", (i, digest(companion)))
            put(obs, companion)
    engine.close()
    db.close()


def recover(mode, host, model, folder):
    db = sqlite3.connect(folder / "operator.db")
    db.executescript("""
        PRAGMA synchronous=FULL;
        CREATE TABLE started(n INTEGER PRIMARY KEY,id TEXT UNIQUE,start TEXT NOT NULL);
        CREATE TABLE meters(n INTEGER PRIMARY KEY,payload BLOB NOT NULL);
        CREATE TABLE chosen(n INTEGER PRIMARY KEY,proof TEXT NOT NULL);
        CREATE TABLE timed(n INTEGER PRIMARY KEY,proof TEXT NOT NULL);
    """)
    db.close()
    child = subprocess.run(
        [
            sys.executable,
            "-B",
            str(HERE / "live.py"),
            "--host",
            str(host),
            "--model",
            str(model),
            "--worker",
            mode,
        ],
        cwd=folder,
        check=False,
        timeout=360,
    )
    assert child.returncode == STOPS[mode], (mode, child.returncode)
    db = sqlite3.connect(folder / "operator.db")
    assert db.execute("pragma integrity_check").fetchall() == [("ok",)]
    meters = []
    for n, key, start, payload in db.execute(
        "select n,id,start,payload from started left join meters using(n) order by n"
    ):
        assert n == len(meters)
        obj = json.loads(payload)
        assert (obj["cost"]["id"], obj["cost"]["start"]) == (key, start)
        meters.append(obj)
    assert len(meters) == db.execute("select count(*) from meters").fetchone()[0]
    result = {"run": "r11-" + mode, "exit": child.returncode, "meters": meters}
    for table, path in (("chosen", "decisions.jsonl"), ("timed", "delivery-order.jsonl")):
        data = (folder / path).read_bytes().splitlines(keepends=True)
        pins = [x for x in db.execute("select n,proof from " + table + " order by n")]
        assert pins == [(i, digest(x)) for i, x in enumerate(data)]
        assert all(closed(json.loads(x)) == x for x in data)
        result[table] = [json.loads(x) for x in data]
        result[table + "_digests"] = [x[1] for x in pins]
    db.close()
    print(
        mode,
        len(result["chosen"]),
        len(result["timed"]),
        len(meters),
        sum(m["cost"]["calls"] for m in meters),
        "calls",
        file=sys.stderr,
        flush=True,
    )
    return result


def instruments():
    paths = [
        HERE / "live.py",
        HERE / "common.py",
        reader.HERE / "probe.py",
        reader.HERE / "example.py",
        reader.HERE / "guard.py",
        reader.HERE / "decisions.py",
        ordering.HERE / "ordering.py",
        reader.ADAPTER,
    ]
    return {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in paths}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--host", type=Path, required=True)
    args.add_argument("--model", type=Path, required=True)
    args.add_argument("--worker", choices=STOPS)
    opts = args.parse_args()
    host, model = opts.host.resolve(strict=True), opts.model.resolve(strict=True)
    if opts.worker:
        worker(opts.worker, host, model)
        return
    reader.host_identity(host)
    runs = []
    for mode in STOPS:
        with TemporaryDirectory(prefix="writer-interrupt-") as tmp:
            runs.append(recover(mode, host, model, Path(tmp)))
    reader.host_identity(host)
    print(
        json.dumps(
            {
                "host": reader.REV,
                "model": reader.MODEL,
                "profile": reader.PROFILE_ID,
                "instruments": instruments(),
                "runs": runs,
                "new_proposals": 0,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
