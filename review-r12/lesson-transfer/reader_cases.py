"""Fresh Finder suites. Only the order and expected outcomes come from the archive."""

import json
import subprocess
import sys
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

import isolated
import quote_reader
import recipient
from subject import HOST, ROOT, RUNNER, sha

KEY = "finder"
QUESTION = "What happened to a regular .DS_Store in the latest test, and what happened to a symlink of that name?"
NEUTRAL = "The final check found different evidence. Discard the answer and recheck before reuse."


def stop(reader, key, ident):
    reader.run(
        "suspend", "--lesson", key, "--expected", ident, "--by", "operator", "--reason", "safety"
    )
    check = reader.read(key)
    assert check["status"] == "suspended" and check["id"] == ident
    assert check["context"] == "" and check["used_bytes"] == 0


def finder(w, name, prior=None):
    """Invoke the checkout's ordinary runner. Review only this public controlled observation."""
    with w.case("measure-" + name):
        out = w.home / name
        subprocess.run(
            [
                sys.executable,
                "-E",
                "-s",
                "-B",
                w.repo / RUNNER,
                "--repo",
                w.repo,
                "--store",
                w.store,
                "--a0lite",
                w.host,
                "--case",
                KEY,
                "--by",
                "fixture",
                "--out",
                out,
            ],
            cwd=w.repo,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        path = out / KEY
        evidence = w.proof(path, KEY, prior, w.runner.probes(KEY))
        report = json.loads((path / "report.json").read_bytes())
        assert report["observed"] == "regular_ignored" and report["ok"] is True
        assert report["controls"] == ["clean_start", "metadata_preserved", "symlink_refused"]
        original = json.loads((path / "trial.json").read_bytes())
        assert original["why"] is None and original["basis"] == "unknown"
        filing = dict(
            original,
            source=name + "/finder/report.json",
            basis="source_report",
            why=w.runner.REGISTRY[KEY]["why"],
        )
        w.runner.dump(out / "filing.json", filing)
        ident = w.reader.run("record", "--proof", path / "proof.json", body=filing)["id"]
        assert w.reader.read(KEY)["status"] == "pending_review"
        assert sha(path / "trial.json") == evidence["trial"]
        evidence.update(id=ident, previous=prior, filing=sha(out / "filing.json"))
        return ident, path, evidence


def approve(w, folder, ident):
    with w.case("review-" + folder.parent.name):
        w.reader.approve(folder, KEY, ident, "fixture")
        row = w.reader.read(KEY)
        assert row["id"] == ident and row["status"] == "ready" and row["checkout"] == w.revision


def exact_quotes(data, row):
    packet = json.loads(row["context"])
    items = data["quotes"]
    assert items
    for item in items:
        field = item["field"]
        assert field in ("observed", "tried", "why")
        if item["time"] == "current":
            entry = packet["current"]
        else:
            assert item["time"] == "historical_observation_only" and field != "why"
            entry = packet["historical_contrast_only"]
        assert entry[field] and entry[field] == item["quote"]
        for k in ("id", "revision", "host_revision", "observed_at", "source"):
            assert item[k] == entry[k]
        if field == "why":
            assert item["basis"] == entry["basis"]
        if field != "observed":
            assert item["observed"] == entry["observed"]


class Turn:
    """Count HTTP entry, receipt after request validation, model entry and release separately."""

    def __init__(self, w):
        assert recipient.advice("changed_after_delivery") == NEUTRAL
        assert Path(recipient.__file__).resolve() == w.directory / "experiments/recipient.py"
        assert quote_reader.Reader is w.runner.Reader
        self.w = w
        self.engine = isolated.loadmodel(w.model, 2)

    def call(
        self,
        label,
        expected,
        *,
        key=KEY,
        question=QUESTION,
        which="current",
        limit=2048,
        mode=None,
        fixture=None,
    ):
        w = self.w
        with w.case(label):
            row = w.reader.read(key) if fixture is None else fixture
            events = []
            marks = {}
            model = self.engine

            class Server(isolated.Provider):
                def do_POST(self):
                    events.append("request")
                    assert self.server.active is not None
                    super().do_POST()

            class Meter:
                def __getattr__(self, name):
                    return getattr(model, name)

                def reset(self):
                    # The pinned Provider has checked the body against its pending message.
                    assert events == ["request"]
                    events.append("receipt")
                    model.reset()

                def __call__(self, prompt, **options):
                    assert events == ["request", "receipt"]
                    evidence, _ = quote_reader.prompt_data(
                        quote_reader.eligible(json.loads(row["context"]), which), question
                    )
                    assert prompt == (
                        "<|im_start|>system\n" + quote_reader.SYSTEM + "<|im_end|>\n"
                        "<|im_start|>user\n" + evidence + "<|im_end|>\n<|im_start|>assistant\n"
                    )
                    if mode == "during":
                        stop(w.reader, key, row["id"])
                        events.append("stop")
                    events.append("entry")
                    reply = model(prompt, **options)
                    marks.update(reply["usage"])
                    events.append("returned")
                    return reply

            def engine(*args):
                if mode == "before":
                    stop(w.reader, key, row["id"])
                    events.append("stop")
                return Meter()

            source = (
                patch.object(w.reader, "read", return_value=fixture) if fixture else nullcontext()
            )
            with (
                source,
                patch.object(quote_reader, "Provider", Server),
                patch.object(quote_reader, "loadmodel", engine),
            ):
                if expected == "invalid_envelope":
                    # Restrict this expected failure to the recipient validation boundary.
                    assert fixture is not None
                    try:
                        recipient.validate(row, key, w.repo, w.host, model=True)
                    except AssertionError:
                        pass
                    else:
                        raise AssertionError("malformed control passed validation")
                    try:
                        quote_reader.answer(
                            w.reader, key, question, w.model, which=which, max_tokens=limit
                        )
                    except AssertionError:
                        assert not events
                        response = {
                            "status": "invalid_envelope",
                            "context_bytes": 0,
                            "model_calls": 0,
                        }
                    else:
                        raise AssertionError("malformed control reached reader")
                else:
                    response = quote_reader.answer(
                        w.reader, key, question, w.model, which=which, max_tokens=limit
                    )

            accepted = expected if isinstance(expected, tuple) else (expected,)
            status = response["status"]
            assert status in accepted, (label, status, accepted)
            sent = status in ("ready", "no_selection", "changed_after_delivery")
            assert events == (
                ["request", "receipt", "stop", "entry", "returned"]
                if mode == "during"
                else ["stop"]
                if mode == "before"
                else ["request", "receipt", "entry", "returned"]
                if sent
                else []
            ), (label, events)
            assert "model_answer" not in response
            assert response["model_calls"] == events.count("entry")
            if sent:
                assert response["reader_host"] == HOST
                assert marks["prompt_tokens"] == response["prompt_tokens"]
                assert marks["completion_tokens"] == response["output_tokens"] <= 1
                assert marks["prompt_tokens"] + 1 <= limit
                prompt, nbytes = quote_reader.prompt_data(
                    quote_reader.eligible(json.loads(row["context"]), which), question
                )
                assert nbytes == response["context_bytes"] > 0
                assert (
                    recipient.length(model, quote_reader.SYSTEM, prompt) == marks["prompt_tokens"]
                )
            else:
                assert response["context_bytes"] == 0
            if status == "ready":
                exact_quotes(response, row)
            else:
                assert not {"quotes", "observed", "explanation", "guidance"} & response.keys()
            return {
                "stage": label,
                "selection": which,
                "status": status,
                "revision": w.revision,
                "trial": row.get("id"),
                "calls": events.count("entry"),
                "requests": events.count("request"),
                "receipts": events.count("receipt"),
                "bytes": response["context_bytes"],
                "shown": "quotes" in response,
                "events": events,
                "limit": limit,
                "tokens": marks.get("prompt_tokens"),
                "generated": marks.get("completion_tokens"),
                "needed": response.get("required_tokens"),
                "fixture": fixture is not None,
            }


def delivery(w, turn):
    rows = []

    def probe(*args, **kwargs):
        rows.append(turn.call(*args, **kwargs))

    probe("No record", "missing")
    first, path, early = finder(w, "before")
    probe("Pending", "pending_review")
    approve(w, path, first)
    probe("Reviewed result", "ready")
    probe("No approved contrast", "no_reviewed_contrast", which="past")
    good = w.reader.read(KEY)
    probe("Wrong case in response", "invalid_envelope", fixture=dict(good, lesson="other"))
    probe("Mismatched context length", "invalid_envelope", fixture=dict(good, used_bytes=0))
    probe(
        "Refusal with leftover text",
        "invalid_envelope",
        fixture=dict(good, status="changed_inputs"),
    )
    watched = Path("crates/tree-ring-memory-cli/src/activation/manifest.rs")
    text = (w.repo / watched).read_text()
    w.edit(watched, text, text + "\n// Recheck fixture.\n", "Inspect a watched comment")
    probe("Input changed", "changed_inputs")
    stop(w.reader, KEY, first)
    probe("Stop persisted", "suspended")
    try:
        w.reader.run("record", "--proof", w.home / "absent.json", body={"lesson": KEY})
    except RuntimeError as error:
        assert "invalid trial JSON" in str(error)
    else:
        raise AssertionError("invalid filing accepted")
    probe("Record failed", "suspended")
    w.restore()
    probe("Restart on original commit", "suspended")
    new, path, later = finder(w, "after", first)
    assert new != first
    probe("New measurement", "pending_review")
    approve(w, path, new)
    probe("New review", "ready")
    w.reader.run("withdraw", "--lesson", KEY, "--expected", new)
    probe("Withdrawn", "withdrawn")
    return {"turns": rows, "evidence": [early, later]}


def envelope(row, packet):
    context = json.dumps(packet, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return dict(row, context=context, used_bytes=len(context.encode()))


def limits(w, turn):
    """Isolated synthetic inputs at a format boundary, separate from real ledger delivery."""
    row = w.reader.read(KEY)
    assert row["status"] == "ready"
    samples = []
    for size in (6000, 6001):
        packet = json.loads(row["context"])
        packet["guidance"] += "é" + "x" * (size - row["used_bytes"] - 2)
        value = envelope(row, packet)
        assert value["used_bytes"] == size and len(value["context"]) < size
        # At 6,000 bytes the gate reaches the independent token check. No inference is needed.
        result = turn.call(
            "Packet " + str(size),
            "token_budget" if size == 6000 else "invalid_envelope",
            fixture=value,
            limit=1,
        )
        samples.append(dict(boundary="bytes", size=size, **result))
    for size in (2047, 2048):
        packet = json.loads(row["context"])

        def length(n, candidate=packet):
            candidate["current"]["tried"] = " a" * n
            prompt, _ = quote_reader.prompt_data(
                quote_reader.eligible(candidate, "current"), QUESTION
            )
            return recipient.length(turn.engine, quote_reader.SYSTEM, prompt)

        count = 1
        for _ in range(5):
            count += size - length(count)
            if length(count) == size:
                break
        assert length(count) == size
        value = envelope(row, packet)
        assert value["used_bytes"] <= 6000
        result = turn.call(
            "Input " + str(size),
            ("ready", "no_selection") if size == 2047 else "token_budget",
            fixture=value,
        )
        if size == 2047:
            assert result["tokens"] == 2047 and result["calls"] == 1
        else:
            assert result["needed"] == 2049 and not result["requests"]
        samples.append(dict(boundary="tokens", size=size, **result))
    return samples


def timing(w, turn):
    rows = []

    def probe(*args, **kwargs):
        row = turn.call(*args, **kwargs)
        rows.append(row)
        return row

    first, path, early = finder(w, "before")
    approve(w, path, first)
    need = probe("Measure budget", "token_budget", limit=1)["needed"]
    probe("One token short", "token_budget", limit=need - 1)
    exact = probe("Exact budget", "ready", limit=need)
    assert exact["tokens"] + 1 == need
    probe("Stop between reads", "changed_before_delivery", mode="before")
    probe("Later request", "suspended")
    new, path, later = finder(w, "after", first)
    assert new != first
    approve(w, path, new)
    probe("Stop after receipt", "changed_after_delivery", mode="during")
    probe("After in-flight stop", "suspended")
    assert recipient.advice(rows[5]["status"]) == NEUTRAL
    # A separate initialized store and new capture keep boundary tests out of the seven turns.
    w.store = w.home / "limits-ledger"
    w.reader = w.runner.Reader(w.ledger, w.repo, w.store, w.host)
    assert w.reader.run("init")["format"] == 2
    label, path, evidence = finder(w, "boundary")
    approve(w, path, label)
    return {
        "turns": rows,
        "evidence": [early, later],
        "boundary_evidence": evidence,
        "limits": limits(w, turn),
        "message": recipient.advice(rows[5]["status"]),
    }


def run(w):
    turn = Turn(w)
    try:
        result = delivery(w, turn) if w.suite == "delivery" else timing(w, turn)
    finally:
        turn.engine.close()
    file = "quote_delivery" if w.suite == "delivery" else "quote_inflight"
    frozen = json.loads((ROOT / "lessons/results" / (file + ".json")).read_bytes())["turns"]
    for a, b in zip(frozen, result["turns"], strict=True):
        assert (a["stage"], a["status"]) == (b["stage"], b["status"])
        assert (
            a.get("requests", a.get("provider_requests"))
            == b["requests"]
            == b["receipts"]
            == b["calls"]
        )
        assert a.get("shown", a["status"] == "ready") == b["shown"]
        assert a.get("trial") != b["trial"] or b["trial"] is None
    return result
