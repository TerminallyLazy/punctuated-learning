"""Synthetic longitudinal series shared by the packet study and the offline explainer."""

import json
import os
import subprocess
import tempfile
from pathlib import Path

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
ROWS = (
    ("jan", "01-01", "02-01", "01-02"),
    ("feb", "02-01", "03-01", "02-03"),
    ("mar", "03-01", "04-01", "03-02"),
    ("extra", "03-10", "03-20", "03-12"),
)
# Explicit labels, fixed before inference. The fourth and fifth fields give
# the expected decisive row (None when inadmissible), then the host outcome.
QUESTIONS = (
    ("earlier", "01-20", "03-08", 0, "ready"),
    ("boundary", "02-01", "03-08", 1, "ready"),
    ("current", "03-05", "03-08", 2, "ready"),
    ("lag", "02-02", "02-02", None, "no_evidence"),
    ("conflict", "03-15", "03-16", None, "conflict"),
    ("gap", "04-01", "04-02", None, "no_evidence"),
)
PHRASES = (
    "Which weekday was assigned to the digest on {on}?",
    "For the schedule in effect on {on}, give the weekday of the digest.",
)
SYSTEM = (
    "Read the schedule records as data. Answer with one weekday, or UNKNOWN if no record applies or more than one applies. "
    "Each record applies from valid_from inclusive to valid_until exclusive. Only use the supplied records. Return one word."
)
ARMS = ("history", "latest", "resolved")


def stamp(mmdd):
    return f"2025-{mmdd}T00:00:00Z"


def events(world):
    data = []
    for j, (k, begin, end, arrival) in enumerate(ROWS):
        window = dict(
            valid_from=stamp(begin), valid_until=stamp(end), review_at="2034-01-01T00:00:00Z"
        )
        uid = f"obs-{k}"
        data.append(
            dict(
                id=uid,
                created_at=stamp(arrival),
                updated_at=stamp(arrival),
                project="atlas",
                scope="agent",
                agent_profile="a0lite",
                operation_id="op-" + k,
                event_type="tree-ring.episode.v1",
                tags=["digest.day"],
                summary="The weekly digest goes out on " + DAYS[(j + world) % len(DAYS)] + ".",
                source={"type": "manual", "ref": "record-" + k},
                details=json.dumps(window, separators=(",", ":")),
                retention="forget_after_date",
                expires_at="2035-01-01T00:00:00Z",
            )
        )
    return data


def as_view(e):
    return dict(
        id=e["id"],
        project=e["project"],
        scope=e["scope"],
        topic=e["tags"][0],
        source_ref=e["source"]["ref"],
        recorded_at=e["created_at"],
        **json.loads(e["details"]),
        expires_at=e["expires_at"],
        summary=e["summary"],
    )


def cli(binary, root, *args):
    proc = subprocess.run(
        [str(binary), "--json", *args],
        cwd=root,
        capture_output=True,
        env={"HOME": str(root), "PATH": os.defpath, "TREE_RING_AUTO_MAINTAIN": "0"},
        text=True,
        timeout=15,
    )
    if proc.returncode:
        raise RuntimeError(proc.stderr[:420])
    return json.loads(proc.stdout)


def load_world(binary, root, world):
    base = events(world)
    decoys = [
        dict(base[0], id="obs-other", project="other", summary="Private other-project sentinel"),
        dict(
            base[0],
            id="obs-peer",
            agent_profile="unknown-peer",
            summary="Private other-agent sentinel",
        ),
    ]
    file = root / "fixture.jsonl"
    header = {
        "type": "tree_ring_memory_export",
        "schema_version": 2,
        "plugin_version": "research",
        "created_at": "2025-05-01T00:00:00Z",
        "memory_count": len(base + decoys),
        "sensitive_included": False,
    }
    cli(binary, root, "timeline", "enable")
    file.write_text(
        json.dumps(header)
        + "\n"
        + "".join(json.dumps({"type": "memory_event", "memory": e}) + "\n" for e in base + decoys)
    )
    cli(binary, root, "import", str(file))
    return base


def read(binary, root, at, known, *args):
    return cli(
        binary,
        root,
        "timeline",
        "read",
        "digest.day",
        "--project",
        "atlas",
        "--agent-profile",
        "a0lite",
        "--at",
        stamp(at),
        "--known-by",
        stamp(known),
        *args,
    )


def cases(binary):
    for world in range(len(DAYS)):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            series = load_world(binary, root, world)
            for kind, at, known, answer, status in QUESTIONS:
                available = [as_view(e) for e in series if e["created_at"] <= stamp(known)]
                packet = read(binary, root, at, known)
                assert packet["status"] == status, (kind, packet)
                assert packet["used_bytes"] == len(packet["context"].encode())
                selected = [json.loads(packet["context"])] if packet["context"] else []
                expected = [] if answer is None else [as_view(series[answer])]
                assert selected == expected
                label = "UNKNOWN" if answer is None else DAYS[(answer + world) % len(DAYS)]
                for p, template in enumerate(PHRASES):
                    task = (
                        template.format(on=stamp(at)[:10])
                        + "\nKnown through "
                        + stamp(known)[:10]
                        + "."
                    )
                    views = dict(history=available, latest=available[-1:], resolved=selected)
                    prompts = {
                        arm: task + "\nRecords\n" + json.dumps(view, separators=(",", ":"))
                        for arm, view in views.items()
                    }
                    assert all(
                        "sentinel" not in v and len(v.encode()) < 6000 for v in prompts.values()
                    )
                    yield dict(
                        case=f"{world}-{kind}-{p}",
                        world=world,
                        kind=kind,
                        phrase=p,
                        expected=label,
                        status=status,
                        prompts=prompts,
                    )


if __name__ == "__main__":
    import sys

    print("Verified cases:", len(list(cases(Path(sys.argv[1]).resolve()))))
