#!/usr/bin/env python3
"""Read-only shortcuts for the prepared Cloud workspace. Every show or ask rechecks the local ledger."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
LAB = BASE / "lesson-pilot"
MEM = BASE / "scratch/memory"
sys.path.insert(0, str(HERE / "experiments"))
from capture import Reader
from recipient import CASES as REGISTRY
from recipient import advice, validate


def path(name, default):
    return Path(os.environ.get("TRM_" + name, str(default))).absolute()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="inspect checked status only")
    for key, help_text in [
        ("show", "read a checked evidence pair"),
        ("ask", "send one stdin question to a fresh tool-free local a0lite reader"),
    ]:
        sp = commands.add_parser(key, help=help_text)
        sp.add_argument("case", choices=list(REGISTRY))
        sp.add_argument(
            "--time",
            choices=["both", "current", "past"],
            default=("both" if key == "show" else "current"),
            help="choose the latest finding, earlier observation or both",
        )
        if key == "show":
            sp.add_argument(
                "--field",
                choices=["observed", "tried", "why"],
                help="copy a checked field with provenance and no model call. For why, use --time current.",
            )
        else:
            sp.add_argument(
                "--max-tokens",
                type=int,
                default=2048,
                help="whole context including one reserved selection token",
            )
    sp = commands.add_parser(
        "find",
        help="type a question into stdin to locate a possible check. Returns no memory.",
    )
    sp.add_argument(
        "--semantic", action="store_true", help="also use the pinned local MiniLM files"
    )
    a = p.parse_args()
    repo = path("REPO", BASE / "Tree-Ring-Memory")
    host = path("HOST", MEM / "a0lite")
    binary = path("LEDGER", LAB / "bin/lessons-v2")
    store = path("STORE", LAB / "ledger-v2")
    if a.action == "find":
        prog = (
            path("ENCODER_PYTHON", MEM / ".venv/bin/python")
            if a.semantic
            else Path(sys.executable)
        )
        options = ["--models", path("MODELS", MEM / "models")] if a.semantic else []
        return subprocess.call(
            [prog, "-B", HERE / "experiments/route.py", "--all-cases", *options]
        )
    if not binary.is_file() or not store.is_dir():
        raise SystemExit(
            "No prepared workspace here. See REPRODUCE.md for a local checkout, ledger and executable."
        )
    # A local-only check can be read before a0lite has been cloned. If the
    # selected trial names a host, the ledger withholds it when none is supplied.
    available_host = host if (host / ".git").exists() else None
    reader = Reader(binary, repo, store, available_host)
    if a.action == "list":
        for item in reader.run("scan")["lessons"]:
            k = item["lesson"]
            print(f"{k:20} {item['status']:22} {REGISTRY.get(k, {}).get('title', '')}")
        return 0
    if a.action == "show":
        item = reader.read(a.case)
        packet = validate(item, a.case, repo, host)
        if packet is None:
            result = {
                k: item[k]
                for k in ("status", "lesson", "check", "changed_paths")
                if k in item
            }
            result["action"] = advice(item["status"])
            print(json.dumps(result, indent=2))
            return 2
        if a.field:
            from quote_reader import LABELS, eligible, extract

            sources = eligible(packet, a.time)
            code = next(key for key, name in LABELS.items() if name == a.field)
            quotes = extract(sources, code)
            result = {
                "status": "ready"
                if quotes
                else "missing_field"
                if sources
                else "no_reviewed_contrast",
                "lesson": a.case,
                "time": a.time,
                "field": a.field,
                "checkout": item["checkout"],
                "model_calls": 0,
            }
            if quotes:
                result["quotes"] = quotes
            elif sources and a.field == "why" and a.time != "current":
                result["action"] = (
                    "Only a current explanation can be shown. Use --time current."
                )
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0 if quotes else 2
        if a.time != "both":
            from focus import quotation

            if a.time == "past" and not packet.get("historical_contrast_only"):
                print("No reviewed historical contrast.")
                return 2
            print(quotation(item["context"], a.time))
            return 0
        fact = packet["current"]
        old = packet.get("historical_contrast_only")
        print(REGISTRY[a.case]["title"], "·", item["status"])
        print("Checked commit", item["tested"], "· review by", item["review_due"])
        if fact["host_revision"]:
            print("a0lite", fact["host_revision"])
        print("\nAttempt\n" + fact["tried"])
        print("\nCurrent observation · " + fact["outcome"] + "\n" + fact["observed"])
        print(
            "\nExplanation · "
            + fact["basis"].replace("_", " ")
            + "\n"
            + (fact["why"] or "No explanation was established.")
        )
        print("\nGuidance\n" + packet["guidance"])
        print("\nSource", fact["source"], "\nTrial", item["id"])
        if old:
            print(
                "\nHistorical observation only · "
                + old["revision"][:12]
                + " · "
                + old["outcome"]
                + "\n"
                + old["observed"]
            )
            print("Earlier check", old["id"], "·", old["source"])
        return 0
    if a.action == "ask":
        if available_host is None:
            print(
                json.dumps(
                    {
                        "status": "missing_host",
                        "lesson": a.case,
                        "model_calls": 0,
                        "context_bytes": 0,
                        "action": "The model requires the pinned a0lite checkout. Use show for a local-only observation.",
                    },
                    indent=2,
                )
            )
            return 2
        return subprocess.call(
            [
                path("READER_PYTHON", MEM / ".reader/bin/python"),
                "-B",
                HERE / "experiments/quote_reader.py",
                "--repo",
                repo,
                "--store",
                store,
                "--ledger",
                binary,
                "--host",
                host,
                "--gguf",
                path("GGUF", MEM / "models/second.gguf"),
                "--case",
                a.case,
                "--time",
                a.time,
                "--max-tokens",
                str(a.max_tokens),
            ]
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    try:
        raise SystemExit(main())
    except (
        OSError,
        RuntimeError,
        AssertionError,
        TypeError,
        KeyError,
        ValueError,
        subprocess.SubprocessError,
    ):
        print(
            "No usable evidence. Clear previous context and check the ledger and checkout.",
            file=sys.stderr,
        )
        raise SystemExit(2)
