"""Is the previous chat still a source after redaction? No real host or provider data."""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from host_restart import REV, run
from session_gate import ResumeGate, View

MARK = "amber diagram"
SCRIPT = r"""
from core.extensions import wrap,before
from extensions import agent,compact
import os,json
from pathlib import Path

@before('extensions.agent.turn',order=-10000)
async def prepared(call):
    if os.environ.get('TEST_COMPACT')=='yes':
        assert agent.messages
        # Exercise A0 Lite's own summarization and message replacement.
        await compact.summarize('Keep the recalled project decision.')

@wrap("extensions.llm.complete",order=-10000)
async def record_inputs(call,proceed):
    items=call.args[0]
    if len(call.args)==2:
        assert 'amber diagram' in str(items)
        result='Prior copy of the project decision, amber diagram.'
    else:
        assert len(call.args)==3
        details=dict(
            new_attachment='Project memory (' in str(items[-1]),
            new_record='amber diagram' in str(items[-1]),
            prior_record='amber diagram' in str(items[:-1]),
            from_summary='Prior copy of the project decision' in str(items[:-1]),
        )
        Path(os.environ['RESULT_PATH']).write_text(json.dumps(details))
        result='acknowledged'
    return {'role':'assistant','content':result}
"""


def exercise(root, app, cwd, cmd, tree):
    report = {}

    def turn(tag, resume=None, compact=False):
        dest = root / (tag + ".json")
        args = [sys.executable, "-IB", app / "__main__.py"]
        if resume:
            args.append("--chat=" + resume)
        raw = cmd(
            [*args, "pipe"],
            stdin=json.dumps(dict(message="review the current state")) + "\n",
            settings=dict(TEST_COMPACT="yes" if compact else "no", RESULT_PATH=str(dest)),
        )
        events = [json.loads(line) for line in raw.splitlines()]
        assert events[-1] == {"done": True} and any(
            e.get("assistant") == "acknowledged" for e in events
        ), events
        session = next(e["session"] for e in events if "session" in e)
        if resume:
            assert session == resume
        report[tag] = json.loads(dest.read_text())
        assert report[tag]["new_attachment"]
        return session

    obs = tree(
        "remember",
        "The project uses an amber diagram.",
        "--scope",
        "project",
        "--event-type",
        "decision",
        "--project",
        "atlas",
    )
    guard = ResumeGate()
    now = datetime.now(timezone.utc)
    allowed = View("agent", "audit", "atlas", 1, now + timedelta(hours=1))
    original = turn("first")
    summarized = turn("other")
    compact_late = turn("third")
    for chat in [original, summarized, compact_late]:
        guard.register_new(chat, [allowed], now)
    assert guard.permit(summarized, [allowed], now)
    turn("compact_before", summarized, compact=True)
    assert report["first"]["new_record"] and report["other"]["new_record"]
    assert report["compact_before"]["from_summary"]
    count = guard.invalidate("atlas")
    assert count == 3
    tree("forget", obs["id"], "--mode", "redact", "--reason", "synthetic owner withdrawal")
    assert tree("recall", MARK) == []
    turn("after_new")
    turn("after_resume", original)
    turn("after_resume_compacted", summarized)
    turn("after_late_compaction", compact_late, compact=True)
    assert report["after_late_compaction"]["from_summary"]
    replacement = View("agent", "audit", "atlas", 2, now + timedelta(hours=1))
    for chat, key in [(original, "after_gate"), (summarized, "after_gate_compacted")]:
        allowed_resume = guard.permit(chat, [replacement], datetime.now(timezone.utc))
        assert not allowed_resume
        fresh = turn(key, chat if allowed_resume else None)
        assert fresh != chat
        assert not report[key]["prior_record"]
    assert not any(v["new_record"] for k, v in report.items() if k.startswith("after_"))
    assert not report["after_new"]["prior_record"]
    return dict(
        host=REV,
        record="ordinary project decision",
        method="scripted completion, explicit copy in A0 Lite compaction",
        controller_blocked=count,
        provider_saw=report,
    )


if __name__ == "__main__":
    host, archive, out = [Path(s).resolve() for s in sys.argv[1:]]
    data = run(host, archive, scenario=exercise, extension=SCRIPT)
    print(data)
    out.write_text(json.dumps(data, indent=2) + "\n")
