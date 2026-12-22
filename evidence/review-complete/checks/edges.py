"""Exercise two narrow decisions using fixture signals and the original probe code.

The host modules are test doubles. No actual session, plugin or activation service runs.
The Finder example uses the six synthetic assertion slots in R08, with no software release.
"""

import asyncio
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
from unittest.mock import patch

if not __debug__:
    raise RuntimeError("Run without -O.")
ROOT = Path(__file__).resolve().parents[2]
R08 = ROOT / "review-r08/checks"
PILOT = ROOT / "Tree-Ring-Memory/scripts/repository_lessons"
EXP = ROOT / "lessons/experiments"
sys.path[:0] = [str(PILOT), str(EXP), str(R08)]
import finder
import host_turn
import intervention_host
import verify as fixtures


def probe(module, home, is_active):
    # Keep all signals but receipt-file presence and Global status fixed.
    llm = NS()
    agent = NS(messages=[])

    async def turn(question):
        agent.messages.append(await llm.complete([question], None, None))

    agent.turn = turn
    bridge = NS(active=["Global"] if is_active else [])
    core = NS(
        VERSION="fixture",
        extensions=NS(load=lambda: None),
        paths=NS(HOME=home),
        plugins=NS(loaded=[NS(name="terminallylazy/tree_ring_memory")]),
    )
    fake = {
        "core": core,
        "plugins.terminallylazy.tree_ring_memory.extensions": NS(tree_ring=bridge),
        "extensions": NS(agent=agent, chat=NS(new=lambda: None), llm=llm),
    }
    with (
        patch.dict(sys.modules, fake),
        patch.object(sys, "argv", ["fixture", str(home)]),
        patch.object(sys, "path", sys.path.copy()),
    ):
        try:
            result = asyncio.run(module.probe())
        except AssertionError:
            assert agent.messages == [{"role": "assistant", "content": "done"}]
            return "assertion stopped"
        assert result["ok"] and result["host"] == "fixture" and result["model_calls"] == 1
        return result["observed"]


def receipts():
    cases = {}
    for label, active, payload in [
        ("missing", True, None),
        ("malformed", True, b"{"),
        ("unrelated", True, b'{"store":"other","when":"2001-01-01"}'),
        ("unrelated_inactive_layer", False, b'{"store":"other"}'),
    ]:
        with TemporaryDirectory(prefix="receipts-") as tmp:
            home = Path(tmp)
            folder = home / "tree-ring-global/.tree-ring/activation/receipts/a0lite"
            folder.mkdir(parents=True)
            if payload is not None:
                (folder / "fixture.json").write_bytes(payload)
            values = {m.__name__: probe(m, home, active) for m in (host_turn, intervention_host)}
            if active and payload:
                assert values == {
                    "host_turn": "turn_delivered",
                    "intervention_host": "turn_and_global_receipt",
                }
            else:
                assert set(values.values()) == {"assertion stopped"}
            cases[label] = {"layer_active": active, **values}
    return cases


def finder_slots():
    base = fixtures.rows("PPPPPP")
    candidate = fixtures.rows("PPUUFF")
    result = finder.compare(base, candidate)
    assert (result["status"], result["failures"], result["link_hold"]) == (
        "unresolved",
        ["link"],
        True,
    )
    assert finder.catch(result, ["link"] * 3) is None
    executed = [slot for slot in candidate if slot["raw"]["prepared"]]
    assert len(executed) == 4
    try:
        finder.compare(base, executed)
    except ValueError as exc:
        message = str(exc)
        assert message == "expected each test and repeat in order"
    else:
        raise AssertionError("missing Finder slots passed")
    refusal = {test: finder.classify(test, fixtures.refusal(test)) for test in ("startup", "link")}
    assert refusal == {"startup": "fail", "link": "pass"}
    return {
        "six_slots": result,
        "only_prepared_slots": len(executed),
        "omitting_unprepared": message,
        "refusal": refusal,
    }


if __name__ == "__main__":
    os.umask(0o077)
    for mod, folder in [
        (fixtures, R08),
        (finder, R08),
        (host_turn, PILOT),
        (intervention_host, EXP),
    ]:
        assert Path(mod.__file__).resolve() == folder / (mod.__name__ + ".py")
    print(
        json.dumps(
            {"simulated_host": receipts(), "finder_fixture": finder_slots()},
            indent=2,
            sort_keys=True,
        )
    )
