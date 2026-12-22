"""Record a finite synthetic demonstration using the compiled CLI for every control combination."""

import collections
import json
import sys
import tempfile
from pathlib import Path

from fixture import as_view, cli, events, stamp

DATES = ["01-20", "02-01", "02-02", "02-20", "03-05", "03-15", "04-01"]
CUTOFFS = ["01-25", "02-02", "02-03", "03-08", "03-12", "03-16", "04-02"]
VIEWS = ["agent", "peer", "team", "review", "expired", "withdrawn"]
BUDGETS = [6000, 200]


def capture(binary):
    packets = []
    cases = []
    comparisons = {}
    comparison_counts = collections.Counter()
    stats = collections.Counter()
    for view in VIEWS:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cli(binary, root, "timeline", "enable")
            source = events(0)
            if view in ["expired", "review"]:
                w = json.loads(source[1]["details"])
                w["review_at"] = stamp("05-01")
                source[1]["details"] = json.dumps(w)
                if view == "expired":
                    source[1]["expires_at"] = stamp("06-01")
            team = dict(
                events(0)[1],
                id="obs-team",
                agent_profile="publisher",
                operation_id="team-1",
                source={"type": "manual", "ref": "team-brief"},
                scope="project",
                summary="The shared digest goes out on Friday.",
            )
            rows = source + [team]
            header = {
                "type": "tree_ring_memory_export",
                "schema_version": 2,
                "plugin_version": "research",
                "created_at": "2025-05-01T00:00:00Z",
                "memory_count": len(rows),
                "sensitive_included": False,
            }
            raw = [header] + [dict(type="memory_event", memory=e) for e in rows]
            (root / "facts.jsonl").write_text("".join(json.dumps(e) + "\n" for e in raw))
            cli(binary, root, "import", "facts.jsonl")
            if view == "withdrawn":
                cli(
                    binary,
                    root,
                    "forget",
                    "obs-feb",
                    "--mode",
                    "redact",
                    "--reason",
                    "fictional withdrawal",
                )
            actor = "other-agent" if view == "peer" else "a0lite"
            for at in DATES:
                for known in CUTOFFS:
                    for budget in BUDGETS:
                        args = [
                            "timeline",
                            "read",
                            "digest.day",
                            "--project",
                            "atlas",
                            "--agent-profile",
                            actor,
                            "--at",
                            stamp(at),
                            "--known-by",
                            stamp(known),
                            "--max-bytes",
                            str(budget),
                        ]
                        if view == "team":
                            args.append("--shared")
                        result = cli(binary, root, *args)
                        assert result["used_bytes"] == len(result["context"].encode()) <= budget
                        exp = [team] if view == "team" else ([] if view == "peer" else source)
                        exp = [
                            x
                            for x in exp
                            if x["created_at"] <= stamp(known)
                            and json.loads(x["details"])["valid_from"]
                            <= stamp(at)
                            < json.loads(x["details"])["valid_until"]
                            and not (x["id"] == "obs-feb" and view in ["withdrawn", "expired"])
                        ]
                        state = (
                            "no_evidence"
                            if not exp
                            else (
                                "conflict"
                                if len(exp) > 1
                                else "needs_review"
                                if view == "review" and exp[0]["id"] == "obs-feb"
                                else "over_budget"
                                if budget == 200
                                else "ready"
                            )
                        )
                        assert result["status"] == state, (args, view, state, result)
                        if state == "ready":
                            assert json.loads(result["context"]) == as_view(exp[0])
                        else:
                            assert result["context"] == ""
                        if result not in packets:
                            packets.append(result)
                        cases.append(packets.index(result))
                        stats[state] += 1
                        for later in DATES[DATES.index(at) + 1 :]:
                            answer = cli(binary, root, *args, "--compare-to", stamp(later))
                            assert len(answer["context"].encode()) == answer["used_bytes"] <= budget
                            left = state if state != "over_budget" else "ready"
                            rhs = [
                                e
                                for e in (
                                    [team] if view == "team" else ([] if view == "peer" else source)
                                )
                                if e["created_at"] <= stamp(known)
                                and json.loads(e["details"])["valid_from"]
                                <= stamp(later)
                                < json.loads(e["details"])["valid_until"]
                                and not (e["id"] == "obs-feb" and view in ["withdrawn", "expired"])
                            ]
                            right = (
                                "no_evidence"
                                if not rhs
                                else "conflict"
                                if len(rhs) > 1
                                else "needs_review"
                                if view == "review" and rhs[0]["id"] == "obs-feb"
                                else "ready"
                            )
                            status = (
                                left
                                if left != "ready"
                                else right
                                if right != "ready"
                                else "over_budget"
                                if budget == 200
                                else "ready"
                            )
                            assert answer["status"] == status, (args, later, view, status, answer)
                            if status == "ready":
                                unique = [as_view(exp[0])]
                                if rhs[0]["id"] != exp[0]["id"]:
                                    unique.append(as_view(rhs[0]))
                                assert json.loads(answer["context"]) == dict(
                                    known_by=stamp(known).replace("Z", ".000000000Z"),
                                    points=[
                                        dict(at=stamp(at), source_index=0),
                                        dict(at=stamp(later), source_index=len(unique) - 1),
                                    ],
                                    sources=unique,
                                )
                            else:
                                assert answer["context"] == ""
                            code = "-".join(
                                map(
                                    str,
                                    [
                                        DATES.index(at),
                                        CUTOFFS.index(known),
                                        VIEWS.index(view),
                                        BUDGETS.index(budget),
                                        DATES.index(later),
                                    ],
                                )
                            )
                            if answer not in packets:
                                packets.append(answer)
                            comparisons[code] = packets.index(answer)
                            comparison_counts[status] += 1
        print(view, sum(stats.values()), flush=True)
    assert len(cases) == 588 and len(comparisons) == 1764
    return dict(
        comparisons=comparisons,
        comparison_counts=dict(comparison_counts),
        dates=DATES,
        cutoffs=CUTOFFS,
        views=VIEWS,
        budgets=BUDGETS,
        packets=packets,
        cases=cases,
        counts=dict(stats),
        observations=[as_view(e) for e in events(0)],
    )


if __name__ == "__main__":
    data = capture(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2) + "\n")
    print(data["counts"])
