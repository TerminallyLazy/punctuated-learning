"""A narrow local reference check for the known R05 writer fixture, not a production reader."""
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import sys

if not __debug__:
    raise RuntimeError("Use Python without -O")
sys.path.insert(0, str(Path.cwd() / "review-r345/checks"))
import check_pair as pair
from proof_archive import reconstruct, tree

B, E = "current", "historical_contrast_only"
REFS = {B: "round-01/base/report.json", E: "round-01/edit/report.json"}
HANDOFF = ("retrieval", "before_dispatch", "after_response")
FILES = ("report", "proof", "trial", "filing")


class Hold(ValueError):
    """The expected evidence cannot be established."""


def require(ok, reason):
    if not ok:
        raise Hold(reason)


def digest(data):
    return sha256(data).hexdigest()


def parse(data):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "duplicate_field")
        return dict(pairs)

    def invalid(_):
        raise Hold("invalid_number")

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def read_once(root, rel):
    """Only operator-supplied relative paths. No writes are concurrent in this test."""
    parts = rel.split("/")
    require(all(p not in {"", ".", ".."} and "\\" not in p for p in parts), "unsafe_path")
    flags = os.O_RDONLY | os.O_NOFOLLOW
    directory = os.open(root, flags | os.O_DIRECTORY)
    try:
        for p in parts[:-1]:
            child = os.open(p, flags | os.O_DIRECTORY, dir_fd=directory)
            os.close(directory)
            directory = child
        fd = os.open(parts[-1], flags | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, "rb") as stream:
            before = os.fstat(fd)
            require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "unsafe_member")
            raw = stream.read(1_048_577)
            after = os.fstat(fd)
            require(before.st_size == len(raw) <= 1_048_576 and
                    before.st_mtime_ns == after.st_mtime_ns and
                    before.st_ctime_ns == after.st_ctime_ns, "unstable_member")
            return raw
    finally:
        os.close(directory)


@dataclass(frozen=True)
class File:
    path: str
    expected: str

    @classmethod
    def held(cls, root, path):
        return cls(path, digest(read_once(root, path)))

    def get(self, root, label):
        try:
            raw = read_once(root, self.path)
        except OSError as exc:
            raise Hold("unavailable_" + label) from exc
        require(digest(raw) == self.expected, "changed_" + label)
        return parse(raw)


def instant(value):
    parsed = datetime.fromisoformat(value)
    require(parsed.utcoffset() == UTC.utcoffset(None), "time_zone")
    return parsed


def derive(tests):
    require(len(tests) == 2, "repeat_count")
    outcomes = []
    for number, test in enumerate(tests, 1):
        require(test["repeat"] == number and instant(test["start"]) <= instant(test["end"]), "timing")
        signals = test["signal"]
        require(set(signals) == set(pair.MENU), "menu")
        require(all(type(s["visible"]) is bool for s in signals.values()), "signal_type")
        passed = {k: signals[k]["visible"] != (k == "decoy") for k in pair.MENU}
        require(set(test["passed"]) == set(passed) and
                all(test["passed"][k] is v for k, v in passed.items()), "raw_signal")
        outcomes.append(passed)
    require(outcomes[0] == outcomes[1], "repeat_disagreement")
    return outcomes[0]


def check_run(report, proof, plan, role):
    """Use the planned instrument and raw signals even if the file hashes agree."""
    expected = plan["base" if role == B else "edit"]
    require(report["probe"] == proof["probe"] == plan["probe"] == pair.probe(), "instrument")
    require([report["revision"], report["tree"]] == expected and proof["revision"] == expected[0],
            "subject")
    require(report["host_revision"] is proof["host_revision"] is None, "measured_host")
    require(report["case"] == proof["lesson"] == plan["key"] == pair.KEY and
            proof["check"] == "trm." + pair.KEY, "check")
    require(instant(report["observed_at"]) == instant(proof["observed_at"]) ==
            instant(report["tests"][-1]["end"]), "observation_time")
    passed = derive(report["tests"])
    require(passed == {"implicit": True, "explicit": role == B, "decoy": True}, "writer_results")
    ok = all(passed.values())
    require(report["ok"] is ok and proof["outcome"] == ("worked" if ok else "failed"), "outcome")
    code = "all_passed" if ok else "explicit_missing"
    require(report["observed"] == proof["measurement"] == code, "result_code")
    return passed


def expected_text(passed):
    spec = pair.known.boundary.SPECS[pair.KEY]
    return "Both runs agreed. " + " ".join(
        k + " " + ("passed" if passed[k] else "failed") + ". " +
        spec["conditions"][k][0 if passed[k] else 1] for k in pair.MENU
    )


def assigned_paths(condition, role):
    require(condition in ("team", "solo") and role in (B, E), "assignment")
    sub = condition if role == B else "contrast"
    filed = "base" if role == B else "edit"
    return {**{k: f"{sub}/{k}.json" for k in FILES[:-1]}, "filing": f"{condition}/{filed}-filed.json"}


def held_fixture(root, condition, row, base, edit, instrument):
    """Private operator state derived before the fault injections. No inference from a citation."""
    request = pair.check_order.fixture(base, edit, instrument, pair.KEY)
    for p in request["predictions"]:
        p["forecast"] = [[True, True, True], [True, False, True], [True, True, True]]
    request["seal"]["predictions"] = pair.check_order.rows_digest(request["predictions"])
    pair.check_order.check(request, lambda mode: mode)
    sources = {}
    packet = parse(row["context"].encode())
    for role in (B, E):
        paths = assigned_paths(condition, role)
        sources[role] = {
            "files": {k: File.held(root, path) for k, path in paths.items()},
            "identity": (condition, "store-" + condition, pair.KEY, role, packet[role]["id"], REFS[role]),
        }
    return dict(condition=condition, plan=request["plan"], seal=request["seal"], sources=sources,
                controls=File.held(root, "controls.json"), staged=File.held(root, "edit-stage.json"),
                context=digest(row["context"].encode()), row=row)


def check_source(root, repo, condition, role, packet, held, controls):
    ref, source = held["sources"][role], packet[role]
    require(ref["identity"] == (condition, "store-" + condition, pair.KEY, role,
                                source["id"], source["source"]), "mapping")
    files = ref["files"]
    require({k: v.path for k, v in files.items()} == assigned_paths(condition, role), "location")
    values = {k: files[k].get(root, k) for k in FILES}
    report, proof, draft, filing = (values[k] for k in FILES)
    require(files["proof"].expected == source["receipt"] == filing["receipt"] == draft["receipt"],
            "proof_receipt")
    require(files["report"].expected == proof["report"], "report_digest")
    passed = check_run(report, proof, held["plan"], role)
    tree(repo, proof)  # Read Git objects at each recorded revision, without changing the checkout.
    require(set(filing["watch"]) == set(proof["inputs"]), "manifest")
    run = controls["runs"][3 if role == B else 1]
    require(run["tests"] == report["tests"] and run["binary"] == report["binary"] and
            run["commit"] == report["revision"] and run["check"] == proof["check"] and
            run["tree"] == report["tree"] and run["probe"] == proof["probe"], "controls")
    if role == B:
        require(report["controls"] == held["controls"].expected and
                filing["guidance"] == packet["guidance"], "base_controls")
    else:
        require(report["stage_digest"] == held["staged"].expected and
                source["receipt"] == controls["contrast_proof"], "edit_stage")
    previous = packet[E]["id"] if role == B else None
    require(filing == dict(draft, source=REFS[role], previous=previous), "filing")
    require(source["source"] == filing["source"] and source["contributor"] == filing["by"],
            "attribution")
    for key in ("tried", "observed", "basis", "why", "outcome", "revision", "host_revision"):
        require(source[key] == filing[key], "filing_" + key)
    for key in ("lesson", "check", "revision", "host_revision", "outcome"):
        require(proof[key] == filing[key], "proof_" + key)
    require(instant(filing["observed_at"]) == instant(proof["observed_at"]) ==
            instant(source["observed_at"]), "source_time")
    require(source["measurement"] == proof["measurement"] and
            source["observed"] == expected_text(passed), "observation")
    entry = {"description": filing, "proof": proof}
    require(reconstruct(entry, filing["guidance"]) == source["id"], "reconstructed_id")


def gate(root, reader, host, condition, held, row):
    require(held["condition"] == condition and reader.store == root / ("store-" + condition),
            "assigned_store")
    packet = pair.validate(row, pair.KEY, reader.repo, host, model=True)
    require(packet is not None and packet[E] is not None, "incomplete_pair")
    require(digest(row["context"].encode()) == held["context"] and row == held["row"], "packet")
    controls = held["controls"].get(root, "controls")
    staged = held["staged"].get(root, "stage")
    require(controls["inputs"] == staged["inputs"] == held["seal"] and
            pair.check_order.digest(pair.check_order.encode(held["plan"])) == held["seal"]["plan"],
            "plan")
    require(controls["stage_digest"] == held["staged"].expected and
            controls["runs"][1] == staged["edit"], "stage")
    require([r["stage"] for r in controls["runs"]] ==
            ["baseline", "edit", "restoration", "approval"], "stage_order")
    for i, run in enumerate(controls["runs"]):
        require([run["commit"], run["tree"]] == held["plan"]["edit" if i == 1 else "base"] and
                run["probe"] == held["plan"]["probe"], "control_identity")
        require(derive(run["tests"]) == {"implicit": True, "explicit": i != 1, "decoy": True},
                "control_results")
    for role in (B, E):
        check_source(root, reader.repo, condition, role, packet, held, controls)
    return pair.project(packet)[0]
