"""Offline R09 exercises. No network, model, deployment or writable ledger required."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path

from decisions import SHAPE, Witness, inspect, v1, verify_log
from example import SOURCE, closed, compose, format_messages, prepare
from guard import (
    HERE,
    PROFILE_ID,
    Reject,
    assign,
    at_entry,
    before_send,
    decode,
    digest,
    expected,
    frame,
    profile,
    receive,
    release,
)
from history import replay, writer

if not __debug__:
    raise RuntimeError("Use Python without -O.")
ROOT = HERE.parents[1]
FROZEN, SOURCES, PACKETS = prepare()


def read(path):
    return json.loads(
        path.read_bytes(),
        object_pairs_hook=v1.unique,
        parse_float=v1.invalid,
        parse_int=v1.number,
        parse_constant=v1.invalid,
    )


def refused(fn, *args):
    try:
        fn(*args)
    except Reject as error:
        return str(error)
    raise AssertionError("An invalid case passed")


def proof(n):
    return expected(FROZEN, assign(FROZEN, n), SOURCES.__getitem__)


def specimen(n, answer="A", mode="normal"):
    """Fictional costs, time, input and store bindings. Never present this as a complete round."""
    s = assign(FROZEN, n)
    exp = proof(n)
    dispatch = mode != "early"
    calls = int(mode not in ("early", "wrong_frame", "wrong_message", "unknown"))
    receipt = {"early": "none", "wrong_message": "mismatch", "unknown": "unknown"}.get(
        mode, "confirmed"
    )
    final = release(
        s,
        digest(frame(*exp[:2])) if calls else None,
        answer,
        calls,
        dispatched=dispatch,
        confirmed=receipt == "confirmed",
        final_ok=mode == "normal",
    )
    status = final["status"]
    reason = None if final["released"] else (mode if mode != "normal" else status)
    cost = {
        "id": s.id,
        "state": status if status in ("suppressed", "withheld") else "complete",
        "start": f"2026-12-22T00:00:0{n}.000000Z",
        "finish": f"2026-12-22T00:00:0{n}.005000Z",
        "permit": None,
        "input_tokens": 200 * calls,
        "output_tokens": calls,
        "calls": calls,
        "elapsed_ms": 5,
        "tests": 0,
        "operator_ms": 1,
    }
    byte_count = exp[2] if dispatch else 0
    if mode == "wrong_message":
        byte_count = proof(0)[2]
    if receipt == "unknown":
        byte_count = None
    return {
        "kind": "decision",
        "v": 2,
        "run": s.run,
        "proposal": s.proposal,
        "input": s.input_digest,
        "arm": s.arm,
        "rotation": s.rotation,
        "order": list(s.order),
        "expected": s.binding(),
        "observed": s.binding(),
        "dispatch": dispatch,
        "reason": reason,
        "cost": cost,
        "receipt": receipt,
        "evidence_bytes": byte_count,
        **final,
    }


def checked_blob(rows):
    witness = Witness()
    log = b""
    for n, row in enumerate(rows):
        encoded = closed(row)
        witness.feed(n, encoded)
        log += encoded
    return log, witness.finish()


def example_rows():
    return [
        specimen(0, "B"),
        specimen(1, "B"),
        specimen(2, "D"),
        specimen(3, "A"),
        specimen(4, "?"),
        specimen(5, "B", "late"),
        specimen(6, "C", "early"),
        specimen(7, "C"),
        specimen(8, "C"),
    ]


def check_profile():
    for key in ("id", "sha256", "packet", "utc", "charge", "count"):
        assert SHAPE["$defs"][key] == v1.SCHEMA[key]
    legacy = v1.SCHEMA["decision"]
    assert (
        set(SHAPE["required"])
        == set(legacy["required"]) | {"option_index", "render_sha256"}
        == set(SHAPE["properties"])
    )
    assert SHAPE["additionalProperties"] is False and SHAPE["properties"]["v"] == {"const": 2}
    for key, definition in legacy["properties"].items():
        if key not in ("receipt", "v", "evidence_bytes"):
            assert SHAPE["properties"][key] == definition
    assert SHAPE["properties"]["receipt"]["enum"] == legacy["properties"]["receipt"]["enum"] + [
        "mismatch"
    ]
    files = (
        b"Illustrative teaching templates only.\n",
        (HERE / "profile.json").read_bytes(),
        (HERE / "decision-v2.schema.json").read_bytes(),
        (HERE / "contract.md").read_bytes(),
    )

    def manifest(blobs):
        return digest(
            b"trm-decision-2\n" + b"".join(digest(part).encode() + b"\n" for part in blobs)
        )

    tag = manifest(files)
    for n in range(4):
        copy = list(files)
        copy[n] = copy[n][:-1]
        assert manifest(copy) != tag
    assert digest(files[1]) == PROFILE_ID

    # Extract the two objects independently from the displayed evidence. Only the cause differs.
    def facts(n):
        block = proof(n)[1].split(b"\n", 2)[1]
        first, why = block.rsplit(b',"cause_for_E":', 1)
        return first + b"}", why

    base, cause = facts(0)
    other, unknown = facts(1)
    assert base == other and cause != unknown
    for arm in ("team", "solo"):
        record = SOURCES[arm]
        assert base == closed({k: record[k] for k in ("current", "historical")})[:-1]
    return {
        "schema": digest(files[2]),
        "profile": PROFILE_ID,
        "contract": digest(files[3]),
        "illustrative_template_manifest": tag,
        "shared_facts": digest(base),
    }


def check_receiving():
    def body(n):
        slot = assign(FROZEN, n)
        return compose(FROZEN, slot, PACKETS.get(slot.arm))

    totals = Counter()
    for n in range(9):
        target = proof(n)
        msg = body(n)
        payload = closed({"messages": msg})
        assert receive(target, payload) == ("confirmed", target[2])
        totals["exact"] += 1
        for alt in range(n // 3 * 3, n // 3 * 3 + 3):
            if alt == n:
                continue
            assert receive(target, closed({"messages": body(alt)})) == ("mismatch", proof(alt)[2])
            totals["wrong_excerpt"] += 1
        assert receive(target, closed({"messages": body((n + 4) % 9)})) == ("mismatch", None)
        totals["indeterminate_exposure"] += 1
        bad = [
            b"not-json",
            payload.replace(b'{"messages":', b'{"me\\u0073sages":[],"messages":'),
            payload.replace(b'"role":"system"', b'"role":"x","role":"system"'),
            closed({"messages": msg + msg[1:]}),
            closed({"messages": list(reversed(msg))}),
            closed({"messages": [msg[0], {**msg[1], "role": "assistant"}]}),
            closed({"messages": [{**msg[0], "name": "extra"}, msg[1]]}),
            closed({"messages": msg, "tools": [{"name": "unexpected"}]}),
        ]
        for wrong in bad:
            refused(receive, target, wrong)
            totals["rejected_envelope"] += 1
    # Check the independent excerpt limit with actual serialized bytes.
    s = assign(FROZEN, 1)
    for length in (6000, 6001):
        records = deepcopy(SOURCES)
        records["solo"]["current"]["tried"] += "x" * (length - proof(1)[2])
        actual = expected(FROZEN, s, records.__getitem__)
        assert actual[2] == length
        messages = [
            {"role": role, "content": value.decode()}
            for role, value in zip(("system", "user"), actual[:2], strict=True)
        ]
        # Isolate this bound using a synthetic token count. No delivery or cost claim.
        args = (s, s, actual, messages, frame(*actual[:2]), 2047, 6000)
        if length == 6000:
            assert before_send(*args) == length
        else:
            assert refused(before_send, *args) == "excerpt_budget"
    return dict(totals)


def check_history_and_source(live):
    assert live["instruments"] == {
        p.name: digest(p.read_bytes())
        for p in [
            ROOT / "lessons/experiments/isolated.py",
            HERE / "guard.py",
            HERE / "example.py",
            HERE / "probe.py",
        ]
    }
    assert live["host"] == "aa2de23cd864334f21992e3c3800eb288ee7d34a"
    assert live["model"] == "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
    assert live["source"] == digest(SOURCE.read_bytes()) and live["profile"] == PROFILE_ID
    assert live["new_proposals"] == live["ledger_operations"] == live["new_teaching_rounds"] == 0
    assert live["single_token_letters"] == 4
    cases = live["cases"]
    assert [x["case"] for x in cases] == ["clean"] * 9 + [
        "wrong_excerpt",
        "caller_echo",
        "changed_prefix",
        "late_hold",
        "restored",
    ]
    counts = Counter()
    for n, x in enumerate(cases):
        assert set(x) == {
            "calls",
            "case",
            "dispatch",
            "entry_match",
            "excerpt_bytes",
            "input_tokens",
            "legacy_body_check",
            "option_index",
            "output_tokens",
            "receipt",
            "released",
            "render_sha256",
            "selected",
            "sender_match",
            "slot",
            "status",
        }
        i = n if n < 9 else 1
        s = assign(FROZEN, i)
        assert x["slot"] == s.id
        assert x["sender_match"] is (n not in (9, 10))
        assert x["dispatch"] is (n != 9)
        assert x["legacy_body_check"] is (None if n == 9 else True)
        assert x["entry_match"] is (None if n == 9 else n not in (10, 11))
        assert x["receipt"] == {9: "none", 10: "mismatch"}.get(n, "confirmed")
        assert x["excerpt_bytes"] == (0 if n == 9 else proof(0 if n == 10 else i)[2])
        assert all(
            type(x[k]) is int and x[k] >= 0
            for k in ("excerpt_bytes", "calls", "input_tokens", "output_tokens")
        )
        assert x["calls"] == x["output_tokens"] == int(n not in (9, 10, 11))
        assert x["input_tokens"] == {"team": 443, "solo": 407, "none": 135}[s.arm] * x["calls"]
        assert x["input_tokens"] <= 2047 and bool(x["input_tokens"]) == bool(x["calls"])
        if 9 <= n <= 12:
            assert x["status"] == ("withheld" if n == 9 else "suppressed")
        else:
            assert x["status"] in ("selected", "abstain", "invalid")
        assert x["released"] is (x["status"] == "selected")
        if x["released"]:
            idx = x["option_index"]
            assert type(idx) is int and idx in (0, 1, 2) and x["selected"] == s.order[idx]
            assert x["render_sha256"] == digest(frame(*proof(i)[:2]))
        else:
            assert x["option_index"] is x["render_sha256"] is x["selected"] is None
        counts[x["status"]] += 1
    assert cases[-1] == {**cases[1], "case": "restored"}
    assert counts == {"selected": 5, "abstain": 5, "withheld": 1, "suppressed": 3}
    totals = {
        k: sum(x[k] for x in cases)
        for k in ("calls", "dispatch", "input_tokens", "output_tokens", "excerpt_bytes")
    }
    assert totals == {
        "calls": 11,
        "dispatch": 13,
        "input_tokens": 3769,
        "output_tokens": 11,
        "excerpt_bytes": 9092,
    }
    return {
        "types": dict(counts),
        "totals": totals,
        "sha256": digest((HERE / "live.json").read_bytes()),
    }


def check_sending():
    faults = Counter()
    controls = Counter()
    examples = {}
    for n in range(9):
        slot = assign(FROZEN, n)
        lookups = []

        def source(arm, lookups=lookups):
            lookups.append(arm)
            return SOURCES[arm]

        correct = expected(FROZEN, slot, source)
        packet = PACKETS.get(slot.arm)
        size = len(packet) if packet else 0
        msg = compose(FROZEN, slot, packet)
        wire = format_messages(msg)
        assert before_send(slot, slot, correct, msg, wire, 2047, size) == correct[2]
        assert at_entry(correct, wire) == digest(wire)
        assert lookups == ([] if slot.arm == "none" else [slot.arm])
        if slot.arm == "none":
            assert correct[2] == size == 0
            assert b"run/current" not in wire and b"run/contrast" not in wire
        for field in (
            slot.input_digest,
            slot.run,
            slot.proposal,
            slot.arm + "-r" + str(slot.rotation),
        ):
            assert field.encode() not in wire
        if packet:
            for item in slot.packet:
                assert item.encode() not in wire
        examples[slot.id] = {"exposure": correct[2], "source_reads": len(lookups)}
        controls["matched"] += 1
        if packet:
            assert before_send(slot, slot, correct, msg, wire, 2047, 6000) == correct[2]
            controls["limit_6000"] += 1
        faults["order"] += int(
            refused(before_send, slot, assign(FROZEN, (n + 1) % 9), correct, msg, wire, 100, size)
            == "wrong_assignment"
        )
        faults["context"] += int(
            refused(before_send, slot, slot, correct, msg, wire, 2048, size) == "context_budget"
        )
        faults["packet"] += int(
            refused(before_send, slot, slot, correct, msg, wire, 100, 6001) == "packet_budget"
        )
        next_r = next(i for i in range(9) if assign(FROZEN, i).arm == slot.arm and i != n)
        alternative = compose(FROZEN, assign(FROZEN, next_r), packet)
        others = assign(FROZEN, (n // 3) * 3 + ((n + 1) % 3))
        swapped = compose(FROZEN, others, PACKETS.get(others.arm))
        for k, attempt in [
            ("different evidence", swapped),
            ("wrong rotation", alternative),
            ("wrong system", [dict(msg[0], content=msg[0]["content"] + " "), msg[1]]),
            (
                "wrong description",
                [
                    msg[0],
                    dict(msg[1], content=msg[1]["content"].replace("A familiar", "A different")),
                ],
            ),
            ("wrong role", msg[::-1]),
            ("extra message", msg + msg[:1]),
            ("extra field", [dict(msg[0], name="extra"), msg[1]]),
            (
                "dropped abstention",
                [msg[0], dict(msg[1], content=msg[1]["content"].rsplit("\n", 1)[0])],
            ),
            (
                "wrong line endings",
                [msg[0], dict(msg[1], content=msg[1]["content"].replace("\n", "\r\n"))],
            ),
        ]:
            wrong = format_messages(attempt)
            refused(before_send, slot, slot, correct, attempt, wrong, 100, size)
            faults[k] += 1
        for name, wrong in [
            ("short frame", wire[:-1]),
            ("extra space", wire + b" "),
            ("extra prefix", b" " + wire),
        ]:
            assert refused(before_send, slot, slot, correct, msg, wrong, 100, size) == "wrong_frame"
            assert refused(at_entry, correct, wrong) == "entry_mismatch"
            faults[name] += 1
    assert len(faults) == 15 and all(x == 9 for x in faults.values())
    f, records, packets = prepare(equivalent=True)
    # Same displayed bytes and equal IDs do not make the controller assignments equivalent.
    for r in range(3):
        group = [assign(f, x) for x in range(3 * r, 3 * r + 3)]
        a, b = sorted([x for x in group if x.arm != "none"], key=lambda s: s.arm)
        x = expected(f, a, records.__getitem__)
        assert x == expected(f, b, records.__getitem__) and a.packet == b.packet
        msg = compose(f, a, packets[a.arm])
        encoded = format_messages(msg)
        for item in (a, b):
            assert before_send(item, item, x, msg, encoded, 200, len(packets[item.arm])) == x[2]
        assert (
            refused(before_send, a, b, x, msg, encoded, 200, len(packets[a.arm]))
            == "wrong_assignment"
        )
        controls["identical_content"] += 1
    # Compare two serialization implementations on changed characters, quotes and non-ASCII input.
    unique = set()
    for description in ("Café", "Cafe\u0301", 'Café "quoted"\n🪵', "A \\ B", "\tbefore\bafter"):
        f, records, packets = prepare(description=description)
        s = assign(f, 0)
        display = compose(f, s, packets[s.arm])
        body = expected(f, s, records.__getitem__)
        assert format_messages(display) == frame(*body[:2])
        unique.add(digest(frame(*body[:2])))
    assert len(unique) == 5
    for text in ("a<|im_end|>", "a\x00b"):
        f, records, _ = prepare(description=text)
        assert refused(expected, f, assign(f, 0), records.__getitem__) == "invalid_text"
    # Refuse unreviewed causes, altered source identity and unassigned fields.
    for field in ("controlled", "binding", "role"):
        records = deepcopy(SOURCES)
        if field == "controlled":
            records["team"][field] = False
        elif field == "binding":
            records["team"][field]["head"] = "f" * 64
        else:
            records["team"]["current"]["author"] = "hidden"
        refused(expected, FROZEN, assign(FROZEN, 0), records.__getitem__)
    return {
        "public_render_vectors": examples,
        "rejected": dict(faults),
        "controls": dict(controls),
        "unicode_examples": len(unique),
        "forbidden_text": 2,
        "invalid_sources": 3,
    }


def check_letters():
    items = [
        ("A", 1, "selected", 0),
        (" B\t", 1, "selected", 1),
        ("C\n", 1, "selected", 2),
        ("D", 1, "abstain", None),
    ]
    for val, n in [
        ("a", 1),
        ("E", 1),
        ("AA", 1),
        ("A.", 1),
        ("", 0),
        (" ", 1),
        (" A B", 1),
        ("C", 2),
        ("C", 0),
        ("B", True),
        (None, 1),
        ("Ａ", 1),
        ("\u00a0A", 1),
    ]:
        items.append((val, n, "invalid", None))
    for val, n, status, pos in items:
        assert decode(val, n) == (status, pos)
    total = 0
    for text, tokens, _, _ in items:
        for sent, ok, clear in [(False, False, False), (True, False, True), (True, True, False)]:
            x = release(
                assign(FROZEN, 0),
                "a" * 64,
                text,
                tokens,
                dispatched=sent,
                confirmed=ok,
                final_ok=clear,
            )
            assert x["status"] == ("suppressed" if sent else "withheld")
            assert (
                not x["released"]
                and x["selected"] is x["option_index"] is x["render_sha256"] is None
            )
            total += 1
    return {"decoded": len(items), "blocked_before_release": total}


def check_positions():
    from itertools import permutations

    trials = Counter()
    # Full assigned orders and normalized positions across all three menus.
    # Only a no-record slot is used for families outside the actual Writer exercise.
    for family in profile()["menus"]:
        frozen, _, _ = prepare(key=family)
        for n in (2, 4, 6):
            s = assign(frozen, n)

            def forbid(_):
                raise AssertionError("Unexpected source read")

            template = expected(frozen, s, forbid)
            for i, letter in enumerate("ABC"):
                row = specimen(n, letter)
                row.update(
                    input=s.input_digest,
                    order=list(s.order),
                    selected=s.order[i],
                    render_sha256=digest(frame(*template[:2])),
                )
                for offered, code in product(permutations(s.order), s.order):
                    x = {**row, "order": list(offered), "selected": code}
                    arguments = (closed(x), frozen, n, forbid)
                    if offered != s.order:
                        assert refused(inspect, *arguments) == "wrong_order"
                        trials["wrong_order"] += 1
                    elif code != s.order[i]:
                        assert refused(inspect, *arguments) == "wrong_mapping"
                        trials["wrong_id"] += 1
                    else:
                        assert inspect(*arguments) == (code, False)
                        trials["accepted"] += 1
    assert trials == {"accepted": 27, "wrong_id": 54, "wrong_order": 405}
    return dict(trials)


def check_decisions():
    rows = example_rows()
    data, anchor = checked_blob(rows)
    binding = SOURCES.__getitem__
    result = verify_log(data, anchor, FROZEN, binding)
    assert [x[1] for x in result] == [row["selected"] for row in rows]
    assert len({r["cost"]["id"] for r in rows}) == 9
    # Corrupt positions and the stored rendering while keeping expected packet IDs unchanged.
    failures = Counter()
    evaluation = []
    for n in range(9):
        for letter in "ABC":
            s = assign(FROZEN, n)
            x = specimen(n, letter)
            idx = x["option_index"]
            choice = s.order[idx]
            assert inspect(closed(x), FROZEN, n, binding) == (choice, False)
            for alternative in ((idx + 1) % 3, (idx + 2) % 3):
                for key, value in [
                    ("selected", s.order[alternative]),
                    ("option_index", alternative),
                ]:
                    assert (
                        refused(inspect, closed({**x, key: value}), FROZEN, n, binding)
                        == "wrong_mapping"
                    )
                    failures["wrong_" + key] += 1
                # A mutually consistent replacement passes a mapping-only audit. It must
                # still fail when compared with the authoritative decoder's log commitment.
                correct = rows.copy()
                correct[n] = x
                _, tag = checked_blob(correct)
                correct[n] = {**x, "selected": s.order[alternative], "option_index": alternative}
                changed, _ = checked_blob(correct)
                assert inspect(closed(correct[n]), FROZEN, n, binding) == (
                    s.order[alternative],
                    False,
                )
                assert refused(verify_log, changed, tag, FROZEN, binding) == "witness_mismatch"
                failures["coordinated_change"] += 1
            wrong = digest(frame(*proof((n + 1) % 9)[:2]))
            assert wrong != x["render_sha256"]
            assert (
                refused(inspect, closed({**x, "render_sha256": wrong}), FROZEN, n, binding)
                == "wrong_render"
            )
            failures["wrong_render"] += 1
    assert failures == {
        "wrong_selected": 54,
        "wrong_option_index": 54,
        "coordinated_change": 54,
        "wrong_render": 27,
    }
    for status, answer, mode in [
        ("abstain", "D", "normal"),
        ("invalid", "?", "normal"),
        ("withheld", "A", "early"),
        ("suppressed", "A", "late"),
        ("suppressed", "B", "unknown"),
        ("suppressed", "B", "wrong_message"),
        ("suppressed", "B", "wrong_frame"),
    ]:
        r = specimen(1, answer, mode)
        wrong = mode in ("wrong_message", "wrong_frame")
        assert r["status"] == status
        assert inspect(closed(r), FROZEN, 1, binding) == (None, wrong)
        for key, value in [
            ("selected", "explicit"),
            ("render_sha256", "b" * 64),
            ("option_index", 0),
            ("released", True),
        ]:
            refused(inspect, closed({**r, key: value}), FROZEN, 1, binding)
            failures["unreleased_disclosure"] += 1
        edited = rows.copy()
        edited[1] = r
        block, tag = checked_blob(edited)
        if wrong:
            assert refused(verify_log, block, tag, FROZEN, binding) == "contaminated"
        else:
            assert verify_log(block, tag, FROZEN, binding)[1] == ("solo-r0", None)
        evaluation.append(
            {
                "status": status,
                "reason": r["reason"],
                "receipt": r["receipt"],
                "exposure": r["evidence_bytes"],
                "contaminated": wrong,
            }
        )
    oversize = specimen(1, "A", "wrong_message")
    for count in (0, 6001, None):
        assert inspect(closed({**oversize, "evidence_bytes": count}), FROZEN, 1, binding) == (
            None,
            True,
        )
    for key, value in [
        ("version", 1),
        ("v", 1),
        ("v", True),
        ("order", []),
        ("proposal", "other"),
        ("arm", "solo"),
        ("rotation", True),
        ("released", 1),
        ("input", "e" * 64),
        ("render_sha256", "a" * 63),
        ("option_index", True),
        ("option_index", 1.0),
        ("option_index", -1),
        ("option_index", 3),
        ("option_index", None),
        ("selected", None),
        ("selected", "not_in_menu"),
        ("receipt", "mismatch"),
        ("receipt", "unknown"),
        ("evidence_bytes", 0),
        ("reason", "fault"),
        ("expected", None),
        ("dispatch", False),
        ("observed", None),
        ("answer", "A"),
        ("prompt", "unexpected"),
        ("response", "unexpected"),
    ]:
        refused(inspect, closed({**rows[0], key: value}), FROZEN, 0, binding)
        failures["bad_member"] += 1
    encoded = closed(rows[0])
    for key in ("option_index", "render_sha256"):
        bad = rows[0].copy()
        del bad[key]
        refused(inspect, closed(bad), FROZEN, 0, binding)
        failures["missing_field"] += 1
    for bad in [
        b"\xef\xbb\xbf" + encoded,
        encoded.rstrip(b"\n"),
        encoded + b"\n",
        encoded[:-1] + b"\r\n",
        b'{"option_\\u0069ndex":2,' + encoded[1:],
        encoded.replace(b'"option_index":1', b'"option_index":1e0'),
        encoded.replace(b'"id":"team-r0"', b'"id":"team-r0","id":"team-r0"'),
        encoded.replace(b'"option_index":1', b'"option_index":-0'),
    ]:
        assert bad != encoded
        refused(inspect, bad, FROZEN, 0, binding)
        failures["wire"] += 1
    for wrong in (
        data[:-1],
        data + encoded,
        data[len(encoded) :],
        b"".join(map(closed, rows[::-1])),
    ):
        refused(verify_log, wrong, anchor, FROZEN, binding)
        failures["log"] += 1
    w = Witness()
    refused(w.finish)
    refused(w.feed, 1, encoded)
    w.feed(0, encoded)
    refused(w.feed, 0, encoded)
    for malformed in (encoded[:-1], encoded * 2, bytearray(encoded)):
        assert refused(Witness().feed, 0, malformed) == "bad_witness_line"
    for answer, mode in [("?", "normal"), ("D", "normal"), ("A", "late"), ("B", "wrong_frame")]:
        x = specimen(1, answer, mode)
        x["evidence_bytes"] = proof(0)[2]
        assert refused(inspect, closed(x), FROZEN, 1, binding) == "wrong_exposure"
        failures["wrong_nonselection_exposure"] += 1
    for reason in ("entry_mismatch", "render_unverified"):
        x = specimen(1, "B", "wrong_frame")
        x["reason"] = reason
        assert inspect(closed(x), FROZEN, 1, binding) == (None, True)
        assert (
            refused(inspect, closed({**specimen(1, "D"), "reason": reason}), FROZEN, 1, binding)
            == "contradictory_reason"
        )
    for reason in ("entry_mismatch", "wrong_frame"):
        x = specimen(1, "B", "unknown")
        assert (
            refused(inspect, closed({**x, "reason": reason}), FROZEN, 1, binding)
            == "missing_confirmation"
        )
    return {"bad_cases": dict(failures), "nonselections": evaluation, "synthetic_log": anchor}


def run(node=False, fresh=None):
    live = read(HERE / "live.json")
    metrics = check_history_and_source(live)
    if fresh is not None:
        repeated = read(fresh)
        assert check_history_and_source(repeated) == metrics
        assert json.dumps(repeated, sort_keys=True) == json.dumps(live, sort_keys=True)
    log, anchor = checked_blob(example_rows())
    assert log == (HERE / "example-decisions.jsonl").read_bytes() and digest(log) == anchor
    result = {
        "format": check_profile(),
        "history": replay(),
        "v1_fiction": writer(node),
        "local": metrics,
        "rendering": check_sending(),
        "receipt": check_receiving(),
        "menu": check_positions(),
        "decisions": check_decisions(),
        "decoding": check_letters(),
    }
    if node:
        outcome = json.loads(
            subprocess.check_output(["node", str(HERE / "crosscheck.mjs")], cwd=HERE, timeout=15)
        )
        assert outcome == {"rows": 9, "attempts": 14, "released": 5, "archived": 54}
    return result


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument(
        "--node", action="store_true", help="Also run the independent JavaScript checks"
    )
    cmd.add_argument("--fresh", type=Path, help="Optional JSON output from probe.py")
    cmd.add_argument("--emit", action="store_true", help="Emit computed diagnostics")
    args = cmd.parse_args()
    result = run(args.node, args.fresh)
    data = json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.emit:
        sys.stdout.write(data)
    else:
        assert data.encode() == (HERE / "results.json").read_bytes()
        print("Verified 54 historical selections, 14 local controls and 9 synthetic decisions.")
        print("Checked 135 dispatch faults and 486 order and ID combinations across three menus.")
        print("Verified 54 coordinated replacements against independent log digests.")
        if args.node:
            print("JavaScript cross-checks agree. No transfer study or shared deployment.")


if __name__ == "__main__":
    main()
