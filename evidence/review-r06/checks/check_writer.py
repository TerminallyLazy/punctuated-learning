"""R06 proof-chain diagnostic. Disposable writer and ledgers. No model or remote calls."""
import argparse
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from dataclasses import replace
from itertools import product
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from provenance import (B, E, FILES, HANDOFF, REFS, File, Hold, check_run, digest,
                        gate, held_fixture, pair, parse, read_once)

os.umask(0o077)
CASES = {
    "proof_missing": "unavailable_proof",
    "wrong_proof": "changed_proof",
    "changed_probe": "changed_proof",
    "activation_instead": "changed_proof",
    "provider_instead": "changed_proof",
    "report_missing": "unavailable_report",
    "extra_byte": "changed_report",
    "wrong_report": "changed_report",
    "link_same_bytes": "unavailable_report",
    "changed_draft": "changed_trial",
    "changed_filing": "changed_filing",
    "other_condition": "mapping",
    "other_path": "location",
}


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


@contextmanager
def fault(root, held, role, label):
    """Alter only disposable data, then restore its exact original bytes."""
    altered = deepcopy(held)
    group = altered["sources"][role]
    other = "solo" if held["condition"] == "team" else "team"
    if label == "other_condition":
        group["identity"] = (other, "store-" + other, *group["identity"][2:])
        yield altered
        return
    if label == "other_path":
        member = group["files"]["filing"]
        changed = member.path.replace(held["condition"], other)
        assert digest(read_once(root, changed)) == member.expected
        group["files"]["filing"] = replace(member, path=changed)
        yield altered
        return

    kind = {"extra_byte": "report", "report_missing": "report", "wrong_report": "report",
            "link_same_bytes": "report", "changed_draft": "trial",
            "changed_filing": "filing"}.get(label, "proof")
    path = root / group["files"][kind].path
    original = path.read_bytes()
    peer = root / held["sources"][E if role == B else B]["files"][kind].path
    saved = path.with_suffix(".safe")
    assert not saved.exists()
    path.rename(saved)
    try:
        if label.endswith("_missing"):
            pass
        elif label in {"wrong_proof", "wrong_report"}:
            assert peer.read_bytes() != original
            path.write_bytes(peer.read_bytes())
        elif label == "changed_probe":
            path.write_bytes(encoded(dict(parse(original), probe="0" * 64)))
        elif label == "activation_instead":
            path.write_bytes(encoded({"layer": "Global", "activation": True}))
        elif label == "provider_instead":
            path.write_bytes(encoded({"receipt": "confirmed", "evidence_bytes": 860}))
        elif label == "link_same_bytes":
            path.symlink_to(saved.name)
            assert path.read_bytes() == original
        else:
            assert label in {"extra_byte", "changed_draft", "changed_filing"}
            path.write_bytes(original + b" ")
            assert parse(original) == parse(path.read_bytes())
        yield altered
    finally:
        saved.replace(path)
        assert path.read_bytes() == original


def turn(root, reader, host, held, role=None, at=None, label=None, uncertain=False):
    """One model-free turn with a fixed local stand-in for delivery accounting."""
    sent, receipt, size, entries = False, "none", 0, 0
    for phase in HANDOFF:
        change = fault(root, held, role, label) if phase == at else nullcontext(held)
        with change as view:
            row = reader.read(pair.KEY)
            assert row == held["row"] and row["status"] == "ready"
            assert pair.validate(row, pair.KEY, reader.repo, host, model=True)
            try:
                selected = gate(root, reader, host, held["condition"], view, row)
            except Hold as exc:
                assert phase == at and str(exc) == CASES[label]
                status = "suppressed" if sent else "withheld"
                return dict(condition=held["condition"], source=role, at=phase, change=label,
                            packet_identical=True, reason=str(exc), status=status, released=False,
                            simulated_dispatch=sent, simulated_receipt=receipt, simulated_bytes=size,
                            simulated_calls=entries)
            assert phase != at, f"Missed {label} at {phase}"
            if phase == "retrieval":
                first = selected
            assert first == selected
            if phase == "before_dispatch":
                sent = True
                receipt, size, entries = ("unknown", None, None) if uncertain else (
                    "confirmed", len(selected.encode()), 1)
    assert at is None
    return dict(condition=held["condition"], gates=len(HANDOFF), status="passed",
                simulated_receipt=receipt, simulated_bytes=size, simulated_calls=entries)


def challenge(root, reader, host, plan, name):
    """New isolated ID each time. Exercise what the real CLI can establish at filing."""
    folder = root / ("negative-" + name)
    folder.mkdir()
    r = pair.Reader(reader.binary, reader.repo, folder / "store")
    assert r.run("init")["format"] == 2
    report, proof, body = (pair.load(root / "team" / (key + ".json")) for key in FILES[:-1])
    if name == "instrument":
        report["probe"] = proof["probe"] = "0" * 64
    elif name == "result_code":
        report["observed"] = proof["measurement"] = "explicit_missing"
    elif name == "raw_signal":
        report["tests"][0]["signal"]["explicit"]["visible"] = False
    elif name == "subject":
        report["tree"] = plan["edit"][1]
    elif name == "measured_host":
        report["host_revision"] = pair.REV
    else:
        raise AssertionError(name)
    pair.dump(folder / "report.json", report)
    proof["report"] = pair.sha256(folder / "report.json")
    pair.dump(folder / "proof.json", proof)
    body.update(source=REFS[B], receipt=pair.sha256(folder / "proof.json"))
    pair.dump(folder / "trial.json", body)
    ident = r.record(folder)
    assert r.read(pair.KEY)["status"] == "pending_review"
    r.approve(folder, pair.KEY, ident, "fixture")
    row = r.read(pair.KEY)
    packet = pair.validate(row, pair.KEY, r.repo, host, model=True)
    assert row["status"] == "ready" and packet["current"]["receipt"] == body["receipt"]
    assert packet["current"]["measurement"] == proof["measurement"]
    try:
        check_run(report, proof, plan, B)
    except Hold as exc:
        assert str(exc) == name
        return dict(challenge=name, new_id=True, hashes_match=True, ledger=row["status"],
                    operator_check="rejected", reason=str(exc))
    raise AssertionError(f"Unexpected acceptance of {name}")


def verify_assignment(root, readers, host, held):
    wrong_reader = readers["solo"]
    checks = []
    row = wrong_reader.read(pair.KEY)
    assert row["id"] == held["row"]["id"]
    try:
        gate(root, wrong_reader, host, "team", held, row)
    except Hold as exc:
        assert str(exc) == "assigned_store"
        checks.append(str(exc))
    else:
        raise AssertionError("Wrong physical ledger accepted")
    for name, bad in (("parent", "../controls.json"), ("absolute", str(root / "controls.json"))):
        try:
            read_once(root, bad)
        except Hold as exc:
            assert str(exc) == "unsafe_path"
            checks.append(name)
        else:
            raise AssertionError("Unsafe path accepted")
    for key in ("controls", "staged"):
        modified = dict(held)
        modified[key] = replace(held[key], expected="f" * 64)
        try:
            gate(root, readers["team"], host, "team", modified, readers["team"].read(pair.KEY))
        except Hold as exc:
            assert str(exc) == "changed_" + ("stage" if key == "staged" else key)
            checks.append(str(exc))
        else:
            raise AssertionError("Wrong operator digest accepted")
    return checks


def exercise(root, readers, host, data):
    held = {}
    for condition, reader in readers.items():
        row = reader.read(pair.KEY)
        packet = parse(row["context"].encode())
        for role in (B, E):
            target = root / condition / ("base-filed.json" if role == B else "edit-filed.json")
            draft = pair.load(root / (condition if role == B else "contrast") / "trial.json")
            assert draft["source"].endswith("/pull/74")
            body = dict(draft, source=REFS[role], previous=packet[E]["id"] if role == B else None)
            # Recreate the exact STDIN object from the frozen R05 fixture, then verify its ledger ID.
            if target.exists():
                assert pair.load(target) == body
            else:
                pair.dump(target, body)
        held[condition] = held_fixture(root, condition, row, data["base"], data["edit"], data["probe"])
    assert all(held["team"]["sources"][role]["identity"][4:] ==
               held["solo"]["sources"][role]["identity"][4:] for role in (B, E))
    good = [turn(root, reader, host, held[k]) for k, reader in readers.items()]
    assignment = verify_assignment(root, readers, host, held["team"])
    challenges = [challenge(root, readers["team"], host, held["team"]["plan"], name)
                  for name in ("instrument", "result_code", "raw_signal", "subject", "measured_host")]
    results = []
    for condition, role, at, label in product(readers, (B, E), HANDOFF, CASES):
        result = turn(root, readers[condition], host, held[condition], role, at, label)
        assert result["simulated_calls"] == int(at == "after_response")
        assert result["simulated_bytes"] == (good[0]["simulated_bytes"] if at == "after_response" else 0)
        results.append(result)
    unknown = turn(root, readers["team"], host, held["team"], E, "after_response",
                   "report_missing", uncertain=True)
    assert unknown["simulated_calls"] is None and unknown["simulated_bytes"] is None
    assert [turn(root, reader, host, held[k]) for k, reader in readers.items()] == good
    return dict(fixture="known_writer_r05", git_base=data["base"], git_edit=data["edit"],
                probe=data["probe"], companion=pair.COMPANION, host=pair.REV,
                test_order=pair.MENU, control_repeats=data["outcomes"], real_provider_calls=0,
                scored_proposals=0, same_base_id=True, same_edit_id=True,
                intact=good, restored=good, assignment_rejections=assignment,
                different_trial_controls=challenges, changes=results, unknown_delivery=unknown)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("repo", "companion", "cache", "host"):
        parser.add_argument("--" + option, type=Path, required=True)
    a = parser.parse_args()
    repo, binary, cache, host = (p.resolve(strict=True) for p in (a.repo, a.companion, a.cache, a.host))
    assert pair.clean(repo) == pair.BASE and pair.clean(host) == pair.REV
    assert pair.sha256(binary) == pair.COMPANION and cache.is_dir()
    assert not cache.is_relative_to(repo) and not cache.is_relative_to(host)
    with TemporaryDirectory(prefix="r06-check-") as tmp:
        root = Path(tmp).resolve()
        readers, _, data = pair.prepare(repo, binary, cache, root, host)
        result = exercise(root, readers, host, data)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
