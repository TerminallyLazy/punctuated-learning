"""Hand-labelled trial definitions. Explanations are reviewer hypotheses or source reports."""

CLI = "crates/tree-ring-memory-cli/src/"
ACT = CLI + "activation/"
SQL = "crates/tree-ring-memory-sqlite/src/"
CORE = "crates/tree-ring-memory-core/src/"
CASES = {
    "continuity": {
        "title": "Recall across workflows",
        "pr": 60,
        "watch": [ACT + "preflight.rs", SQL + "lib.rs", SQL + "session_recall.rs"],
        "terms": [
            "session",
            "project",
            "preflight",
            "lost note",
            "handoff",
            "forgotten context",
        ],
        "tried": "Saved a project note under one workflow and started another with the same agent profile.",
        "before": "Preflight missed the note in the new workflow. The unrelated project stayed hidden.",
        "after": "Preflight returned the note and withheld the unrelated project.",
        "why": "The earlier selection depended on workflow and session identity. The repair separates the origin of a note from its visibility.",
        "lesson": "Check the project and profile first when a later workflow misses a note. A matching session ID was unnecessary here.",
    },
    "local_root": {
        "title": "Equivalent activation paths",
        "pr": 64,
        "watch": [ACT + "bridge.rs", CLI + "actions/integrations.rs"],
        "terms": [
            "relative path",
            "absolute root",
            "activate",
            "path normalization",
            "project-local",
        ],
        "tried": "Activated the existing Codex bridge with .tree-ring and . and repeated with both paths absolute.",
        "before": "The relative pair was rejected. The absolute pair worked without changing hooks.",
        "after": "Both forms reached the configured state and left the hooks unchanged.",
        "why": "The activation boundary compared paths before consistently resolving equivalent local forms.",
        "lesson": "For an existing local activation, test the relative path pair as well as the absolute pair and compare hook bytes.",
    },
    "owner_edit": {
        "title": "Owner edits around the managed block",
        "pr": 67,
        "watch": [ACT + "bridge.rs", CLI + "agent_awareness.rs"],
        "terms": ["AGENTS.md", "instructions", "link", "ownership", "review", "marker"],
        "tried": "Added owner instructions above and below a newly generated AGENTS.md reference and ran link.",
        "before": "Link requested user review even though the managed block was intact. The file stayed intact.",
        "after": "Link accepted the surrounding edits and preserved the full file.",
        "why": "New activations track the marked block. Earlier activations treated the generated file as wholly owned.",
        "lesson": "For a newly initialized project, check the managed block separately from the surrounding text. Verify legacy ownership before applying this conclusion to an older project.",
    },
    "same_name": {
        "title": "Two source roots with the same name",
        "pr": 69,
        "watch": [CORE + "dox.rs", SQL + "lib.rs"],
        "terms": [
            "DOX",
            "collision",
            "source provenance",
            "duplicate project",
            "shared store",
            "sync",
        ],
        "tried": "Synced two different roots named project into one store using the same project label, section and relative file.",
        "before": "The second sync succeeded and the second root’s instructions entered the store.",
        "after": "The second sync reported a provenance conflict. The first instructions remained and the second were absent.",
        "why": "A project label and relative path cannot distinguish these sources. The repair checks a fingerprint of the canonical source root.",
        "lesson": "Keep the source roots separate. On a provenance conflict, inspect both roots before reconciling them.",
    },
    "absent_root": {
        "title": "An inherited hook with no local store",
        "pr": 71,
        "watch": [ACT + "lifecycle.rs", CLI + "main.rs"],
        "terms": [
            "worktree",
            "startup",
            "missing root",
            "hook",
            "uninitialized",
            "manifest",
        ],
        "tried": "Called the Codex SessionStart CLI boundary with an absent local root, then with a malformed activation manifest.",
        "before": "The absent root produced a missing-manifest error. The malformed root also failed.",
        "after": "The absent root produced a silent skip without creating a store. The malformed root still failed.",
        "why": "The lifecycle entry point now distinguishes an uninitialized checkout from a broken existing installation.",
        "lesson": "A missing local store can legitimately yield no startup context. A malformed existing store still needs investigation.",
    },
    "finder": {
        "title": "Finder metadata beside receipts",
        "pr": 78,
        "watch": [ACT + "manifest.rs", ACT + "preflight.rs"],
        "terms": [
            "Finder",
            ".DS_Store",
            "macOS",
            "startup",
            "receipts",
            "storage unavailable",
            "symlink",
        ],
        "tried": "Started the a0lite hook cleanly, then beside a regular .DS_Store, then beside a symlink with that name.",
        "before": "Clean startup worked. Both the regular file and symlink produced a storage error.",
        "after": "Startup accepted the regular file without modifying it and rejected the symlink.",
        "why": "Receipt enumeration treated Finder metadata as a worker entry. The revised scan distinguishes a regular file from a link.",
        "lesson": "For receipt failures, inspect the entry type. This check permits regular Finder metadata only. A symlink still fails.",
    },
    "host": {
        "title": "The same plugin on a different host",
        "pr": 77,
        "watch": ["extensions/tree_ring.py", "plugin.json"],
        "terms": [
            "a0lite",
            "readonly",
            "core.config",
            "turn",
            "plugin",
            "compatibility",
            "first message",
        ],
        "tried": "Loaded the Tree Ring plugin into a fresh a0lite process and requested a turn through a scripted provider.",
        "before": "The turn hit a missing core.config.readonly attribute before the provider was called.",
        "after": "The provider received one call, the turn completed and global Tree Ring recall produced a receipt.",
        "why": "The older plugin reads core.config.readonly directly. Newer hosts omit that field. The repair tolerates an absent field.",
        "lesson": "When a turn fails before reaching the provider, compare the host revision with the plugin’s configuration checks. Verify a receipt as well as a completed turn.",
    },
}


# The first panel remains frozen. This extra case is a transfer test that
# arose after discovering an implicit assumption in the original write path.
REGISTRY = dict(CASES)
REGISTRY["inferred_project"] = {
    "title": "Writing without an explicit project label",
    "pr": 74,
    "watch": [
        CLI + "main.rs",
        CLI + "actions/remember.rs",
        ACT + "mod.rs",
        ACT + "preflight.rs",
        SQL + "session_recall.rs",
    ],
    "terms": [
        "implicit",
        "project label",
        "alias",
        "spaces",
        "Unicode",
        "omitted",
        "--project",
    ],
    "tried": "Omitted --project on local writes, then opened a new workflow. Tested a hyphenated name, a space and a Unicode name.",
    "before": "All three writes lacked a project label and the next workflow missed the notes. The unrelated note was hidden.",
    "after": "All three notes returned to the next workflow. Each unrelated project note stayed hidden.",
    "why": "The repair resolves project identity consistently when writing locally and when reading at startup. Some names use a safe alias.",
    "lesson": "Inspect the stored project label before blaming recall. Test an omitted --project separately from an explicit label, including names with spaces and Unicode.",
}


def link(case):
    return "https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/" + str(
        REGISTRY[case]["pr"]
    )
