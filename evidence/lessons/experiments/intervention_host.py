"""Intervention probe, derived from host_turn.py. One offline turn through a pinned a0lite with Tree Ring installed in a scratch HOME.

Follows scripts/probe-a0lite.py in Tree Ring Memory (MIT, TerminallyLazy).
Unrecognized errors abort the experiment. No model credentials or network needed.
"""

import asyncio
import json
import sys
from pathlib import Path


async def probe():
    app = Path(sys.argv[1])
    sys.argv = [str(app / "__main__.py")]
    sys.path.insert(0, str(app))
    from core import VERSION, extensions, paths, plugins

    extensions.load()
    from plugins.terminallylazy.tree_ring_memory.extensions import tree_ring

    from extensions import agent, chat, llm

    assert "terminallylazy/tree_ring_memory" in [p.name for p in plugins.loaded]
    calls = []

    async def scripted(messages, on_text, schemas):
        calls.append(len(messages))
        return {"role": "assistant", "content": "done"}

    llm.complete = scripted
    chat.new()
    missing = False
    try:
        await agent.turn("Confirm the integration is up.")
    except AttributeError as error:
        if "has no attribute 'readonly'" not in str(error) or "core.config" not in str(
            error
        ):
            raise
        assert not calls
        missing = True
    if not missing:
        assert len(calls) == 1 and agent.messages[-1]["content"] == "done"
    active = "Global" in tree_ring.active
    proof = any(
        (paths.HOME / "tree-ring-global/.tree-ring/activation/receipts/a0lite").rglob(
            "*.json"
        )
    )
    assert active == proof and not (missing and active)
    outcome = (
        "readonly_missing"
        if missing
        else ("turn_and_global_receipt" if active else "turn_without_global_receipt")
    )
    return dict(
        observed=outcome,
        ok=bool(calls) and active,
        host=VERSION,
        model_calls=len(calls),
        global_active=active,
        receipt=proof,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for this probe")
    print("OBSERVED", json.dumps(asyncio.run(probe())))
