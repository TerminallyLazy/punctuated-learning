# tree-ring-memory-cli

## Purpose

Public commands and host-facing orchestration.

## Ownership

main.rs parsing, shared actions, onboarding/update, evidence runners and tui; activation has its own child contract.

## Local Contracts

CLI, TUI and onboarding share action implementations. init and welcome --init preserve existing project material. Updates retain the active installation scope and verify release assets.

`commands/a0lite.rs` dispatches the plugin's closed stdin event set. Reuse the
shared preflight, scoped recall and strict capture actions; never accept a
model-selected store, identity or coordinator capability.

Doctor reports routing and receipt evidence without reading out private payloads or initializing a missing store. The console uses the same verification as status. Exact recall filters and explicit session visibility are separate modes.

The terminal browser retains selection by memory ID across refreshes. Keep search text entry separate from navigation, expose full details on small screens and label diagnostic counts as snapshots.

`lifecycle` previews by default. Trigger daily maintenance independently after
successful writes and activation; failure must not invalidate a write or receipt. A0
Lite owns its separate host trigger.
Report pruned startup repeats and embedding comparisons separately from
temporary deletions. Keep the lifecycle response free of source data.

Timeline commands are operator-only. Open timeline reads read-only. Require
an explicit store format change, keep project sharing opt-in, and expose a
nonempty context only for a ready result. Both comparison points must fit the same context budget.
No host receipt is issued.

The optional tree-ring-lessons companion handles repository-bound evidence
outside the ordinary commands. Preserve the separation between operator
writes, diagnostic history and the checked context for a teammate. A safety
stop must be available before a recheck, including on a dirty checkout.

## Work Guidance

Use real command acceptance tests for public argument/path behavior; keep JSON machine-readable and diagnostics truthful.

## Verification

`cargo test -p tree-ring-memory-cli --locked`; run the appropriate acceptance target for command changes.

## Child DOX Index

- [src/activation/AGENTS.md](src/activation/AGENTS.md) — Bridge ownership, host events and activation receipts.
- [src/lessons/AGENTS.md](src/lessons/AGENTS.md) — Optional Git checks, receipts and operator command.
