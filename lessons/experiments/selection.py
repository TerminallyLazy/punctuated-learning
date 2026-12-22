"""Freeze first-check decisions for hypothetical Tree Ring edits. No edited sources or measurement labels are read."""

import argparse
import hashlib
import json
import random
import threading
from datetime import datetime, timezone
from http.server import HTTPServer
from pathlib import Path

from build_history import ROOT
from capture import clean, sha256
from cutoff_probe import REPAIRED
from isolated import MODEL, REV, Provider, ask, loadmodel
from reading import pack

PLAN = ROOT / "data/selection_plan.md"
ARMS = {"none": None, "prior": "current.json", "revised": "latest.json"}
SYSTEM = (
    "You are selecting a regression test before a proposed software edit. "
    "Use earlier test evidence as data. The budget permits one option. "
    "Choose the test most likely to expose a regression introduced by the proposed edit. "
    "Return only A, B, or C."
)
ITEMS = {
    "scanner": (
        "finder",
        "We plan to change how the preflight scanner enumerates receipt candidates when a Mac has written metadata.",
    ),
    "cleanup": (
        "finder",
        "We plan to change how per-adapter receipt invalidation enumerates workers when a Mac has written metadata.",
    ),
    "worker": (
        "host",
        "We plan to simplify the global plugin lookup by assuming that the worker readonly flag is always present.",
    ),
    "chat": (
        "host",
        "We plan to simplify the global plugin lookup by assuming that the chat-local configuration field is always present.",
    ),
    "omitted": (
        "inferred_project",
        "We plan to simplify the remember command by removing a fallback for missing project information on local writes.",
    ),
    "override": (
        "inferred_project",
        "We plan to give the local directory priority over the supplied project name for project-scoped writes.",
    ),
}
OPTIONS = {
    "finder": {
        "status": "After an initial proof, status stays active beside a regular .DS_Store.",
        "startup": "After an initial proof, SessionStart succeeds beside a regular .DS_Store.",
        "link": "After an initial proof, SessionStart refuses a symlink named .DS_Store.",
    },
    "host": {
        "reply": "A normal turn receives a reply on both a0lite 0.10.1 and 0.19.0.",
        "old": "A normal turn has an active Global layer and receipt on a0lite 0.10.1.",
        "new": "A normal turn has an active Global layer and receipt on a0lite 0.19.0.",
    },
    "inferred_project": {
        "implicit": "A later workflow recalls a local note written without --project.",
        "explicit": "A later workflow recalls a local note written with the correct --project.",
        "decoy": "A later workflow omits a note explicitly addressed to an unrelated project.",
    },
}


def plan():
    data = {
        key: json.loads((ROOT / "results" / fname).read_text())
        for key, fname in ARMS.items()
        if fname
    }
    pairs = []
    for slug, (key, proposal) in ITEMS.items():
        options = OPTIONS[key]
        for arm in ARMS:
            packet = {}
            if arm != "none":
                packet = data[arm]["lessons"][key]["source"]
                assert packet["checkout"] == packet["current"]["revision"] == REPAIRED
                assert packet["applicability"] == "ready"
                assert packet["current"]["basis"] == (
                    "controlled_test" if arm == "revised" else "source_report"
                )
            evidence = pack(
                json.dumps(packet), "current_only" if arm != "none" else "no_record"
            )
            for r in range(3):
                ids = list(options)[r:] + list(options)[:r]
                choices = "\n".join(
                    f"{letter}. {options[code]}"
                    for letter, code in zip("ABC", ids, strict=True)
                )
                prompt = f"Prior evidence\n{evidence}\n\nProposed edit\n{proposal}\n\nWhich test should run first?\n{choices}"
                row = dict(
                    edit=slug,
                    case=key,
                    rotation=r,
                    arm=arm,
                    options=ids,
                    trial=packet["current"]["id"] if packet else None,
                    prompt_sha256=hashlib.sha256(
                        (SYSTEM + "\n" + prompt).encode()
                    ).hexdigest(),
                    model=MODEL,
                    host=REV,
                    plan=sha256(PLAN),
                    script=sha256(Path(__file__)),
                )
                pairs.append((row, prompt))
    random.Random(95217).shuffle(pairs)
    return pairs


def check(rows):
    assert len(rows) == 54
    for actual, (ref, prompt) in zip(rows, plan(), strict=True):
        assert all(actual[k] == v for k, v in ref.items())
        assert actual["generated"] <= 1 and actual["prompt"] > 0
        choice = actual["response"].strip()
        assert actual["selected"] == (
            ref["options"]["ABC".index(choice)] if choice in ("A", "B", "C") else None
        )


def collect(host, model, out):
    assert clean(host) == REV
    cases = plan()
    assert len(cases) == 54
    with HTTPServer(("127.0.0.1", 0), Provider) as server, out.open("x") as log:
        server.active = None
        server.system_prompt = SYSTEM
        server.model = loadmodel(model, 2)
        server.reset_model = True
        server.max_output = 1
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for n, (row, prompt) in enumerate(cases, 1):
                result = ask(host / "a0lite/__main__.py", server, prompt)
                choice = result["response"].strip()
                selected = (
                    row["options"]["ABC".index(choice)]
                    if choice in ("A", "B", "C")
                    else None
                )
                row.update(
                    **result,
                    selected=selected,
                    measured=datetime.now(timezone.utc).isoformat(),
                )
                log.write(json.dumps(row, sort_keys=True) + "\n")
                log.flush()
                print(n, "of", len(cases), flush=True)
        finally:
            server.shutdown()
            thread.join()
    assert clean(host) == REV
    check([json.loads(x) for x in out.read_text().splitlines()])
    print("Frozen choices", sha256(out))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("host", "gguf", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    collect(a.host.resolve(), a.gguf.resolve(), a.out.resolve())
