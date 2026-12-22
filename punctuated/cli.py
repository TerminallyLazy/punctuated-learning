"""Local console. Live approval always requires an explicit candidate, review digest and operator."""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

from .contracts import decode, encode, read_json, require
from .demo import exercise, sample, summary
from .pilot import Pilot


def payload(path):
    if path == "-":
        data = sys.stdin.buffer.read(2**22 + 1)
        require(len(data) <= 2**22, "JSON input too large")
        return decode(data)
    return read_json(Path(path))


def parser():
    p = argparse.ArgumentParser(prog="punctuated", description="Local learning for agent teams")
    p.add_argument("--state", type=Path, help="Private pilot directory. Sandbox demos use temporary state.")
    commands = p.add_subparsers(dest="command", required=True)
    live = commands.add_parser("live", help="Run real parser checks and a team learning cycle offline")
    live.add_argument("--cold", action="store_true", help="Require a fresh AnTT release proof")
    live.add_argument("--json", action="store_true")
    demo = commands.add_parser("demo", help="Rehearse a complete learning cycle offline")
    demo.add_argument("example", nargs="?", default="both", choices=["tree_ring", "antt", "both"])
    demo.add_argument("--cold", action="store_true", help="Run fresh AnTT release proofs")
    demo.add_argument("--json", action="store_true")
    init = commands.add_parser("init", help="Create a new pilot outside any repository")
    init.add_argument("config", nargs="?", type=Path, help="Omit to start with plain notes")
    configure = commands.add_parser("configure", help="Give an observation-only pilot its first decision")
    configure.add_argument("config", type=Path)
    note = commands.add_parser("note", help="Record an unverified observation, separate from all scores")
    note.add_argument("text", help="Short text or - to read plain text from stdin")
    note.add_argument("--source", default="operator", help="Short source identifier")
    note.add_argument("--tag", action="append", default=[], dest="tags")
    note.add_argument("--outcome", choices=["worked", "failed", "mixed", "unknown"], default="unknown")
    note.add_argument("--why", help="Optional reported explanation")
    note.add_argument("--keep-days", type=int, help="Days to retain this note, default 7")
    commands.add_parser("questions", help="Surface repeated reported failures to investigate")
    for name, helptext in [("predict", "Commit a task before observing the outcome"),
                           ("recommend", "Recommend one action without changing state"),
                           ("feedback", "File verified outcomes from an operator")]:
        cmd = commands.add_parser(name, help=helptext)
        cmd.add_argument("input", help="Path to JSON or - for stdin")
        if name == "predict":
            cmd.add_argument("--votes", help="Optional role to action JSON file")
    commands.add_parser("status", help="Show the active policy or a withholding reason")
    commands.add_parser("classroom", help="Export blinded task cards at a burst")
    freeze = commands.add_parser("freeze", help="Freeze a proposed lesson before validation")
    freeze.add_argument("--session", help="A completed, blinded peer session")
    review = commands.add_parser("review", help="Compare sealed outcomes and check a proposed release")
    review.add_argument("candidate")
    for name, field in (("approve", "candidate"), ("rollback", "version"), ("dismiss", "candidate"),
                        ("stop", "reason"), ("reset", None), ("withdraw", "id")):
        sub = commands.add_parser(name)
        if field:
            sub.add_argument(field)
        if name == "approve":
            sub.add_argument("review_id")
        sub.add_argument("--by", required=True)
    recall = commands.add_parser("recall", help="Return whole observations inside a UTF-8 byte limit")
    recall.add_argument("query")
    recall.add_argument("--before", help="Historical only, through the specified ISO UTC time")
    recall.add_argument("--budget", type=int, default=1800)
    recall.add_argument("--encoder", type=Path, help="Optional pinned MiniLM folder")
    recall.add_argument("--notes", action="store_true", help="Search only unverified notes")
    inspect = commands.add_parser("inspect", help="Look up an observation by ID")
    inspect.add_argument("id")
    inspect.add_argument("--history", action="store_true")
    commands.add_parser("timeline", help="List task and release events")
    commands.add_parser("prune", help="Purge expired artifact bodies")
    commands.add_parser("mcp", help="Serve read-only tools over MCP stdio")
    return p


def dispatch(args):
    cmd = args.command
    if cmd == "live":
        from . import live
        require(args.state is None, "The live example uses a disposable sandbox. Omit --state")
        result = live.run(cold=args.cold)
        if args.json:
            return result
        print(live.summary(result))
        return None
    if cmd == "demo":
        examples = ["tree_ring", "antt"] if args.example == "both" else [args.example]
        results = [exercise(sample(name), cold=args.cold) for name in examples]
        if args.json:
            return results
        print("\n\n".join(summary(s, args.cold) for s in results))
        return None
    require(args.state is not None, "Supply --state PATH before the command")
    if cmd == "init":
        return Pilot.init(args.state, args.config).status()
    pilot = Pilot(args.state)
    if cmd == "configure":
        return pilot.configure(args.config)
    if cmd == "note":
        text = args.text
        if text == "-":
            data = sys.stdin.buffer.read(4097)
            require(len(data) <= 4096, "Use a short note, up to 4096 input bytes")
            text = data.decode("utf-8")
        return pilot.note(text, source=args.source, tags=args.tags, outcome=args.outcome,
                          why=args.why, keep_days=args.keep_days)
    if cmd == "questions":
        return pilot.questions()
    if cmd == "predict":
        return pilot.predict(payload(args.input), payload(args.votes) if args.votes else None)
    if cmd == "recommend":
        return pilot.recommend(payload(args.input))
    if cmd == "feedback":
        data = payload(args.input)
        allowed = {"id", "outcomes", "subject", "verifier", "why", "evidence"}
        require(type(data) is dict and {"id", "outcomes", "subject", "verifier"} <= data.keys() <= allowed,
                "Expected id, outcomes, subject, verifier and optional why and evidence")
        return pilot.feedback(data.pop("id"), **data)
    if cmd == "freeze":
        return pilot.freeze(payload(args.session) if args.session else None)
    if cmd == "review":
        return pilot.review(args.candidate)
    if cmd == "approve":
        return pilot.approve(args.candidate, args.review_id, by=args.by)
    if cmd == "rollback":
        return pilot.rollback(args.version, by=args.by)
    if cmd == "dismiss":
        return pilot.dismiss(args.candidate, by=args.by)
    if cmd == "stop":
        return pilot.stop(args.reason, by=args.by)
    if cmd == "reset":
        return pilot.reset(by=args.by)
    if cmd == "withdraw":
        return pilot.withdraw(args.id, by=args.by)
    if cmd == "recall":
        from .memory import MiniLM
        encoder = MiniLM(args.encoder) if args.encoder else None
        return pilot.recall(args.query, before=args.before, budget=args.budget, encoder=encoder,
                            notes=args.notes)
    if cmd == "inspect":
        return pilot.inspect(args.id, history=args.history)
    if cmd == "mcp":
        from .mcp import serve
        return serve(pilot)
    return {"status": pilot.status, "prune": pilot.prune, "timeline": pilot.timeline,
            "classroom": pilot.classroom}[cmd]()


def main():
    args = parser().parse_args()
    try:
        data = dispatch(args)
        if data is not None:
            sys.stdout.buffer.write(encode(data))
        return 0
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, subprocess.SubprocessError,
            ImportError) as exc:
        print(json.dumps(dict(status="withheld", reason=str(exc))), file=sys.stderr)
        return 2
