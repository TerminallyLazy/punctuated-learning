# tree-ring-memory-sqlite

## Purpose

Durable local storage and bounded recall.

## Ownership

Schema, write transactions, FTS, lifecycle maintenance, policy and session recall.

## Local Contracts

Preserve transaction durability, idempotent operations, coordinated-write authorization and schema-v3 writer fencing. Explicit RecallOptions remain conjunctive; SessionRecallScope applies the documented cross-session visibility rules. Filter scope, expiry, supersession, redaction and sensitivity before candidate limits.

DOX batch writes check existing project, source and root provenance within the write transaction. A conflict rejects the whole batch. Adoption of matching legacy records without root provenance requires the caller to verify the source project's own local store.

Keep group indexes out of working recall. Coalesce repeated results within a partition without deleting provenance. Validate both current records and their visibility in the authorized correction transaction.

Console review reads inventory and current eligibility together. Compare the SQLite data version and local write count on the same connection. Recheck timed expiry even without a write.

Lifecycle runs commit ring changes, weekly indexes, expired temporary deletions and the
per-partition daily marker together. Automatic runs use only existing compatible open stores (v3 or an enabled v4).
Explicit lifecycle apply requires coordinator authorization in coordinated stores.

Store only member and keeper IDs in the derived startup index. Refresh it in
the same transaction and partition as lifecycle changes. Invalidate either
endpoint on edit or deletion. Apply the index only to unfiltered startup
briefs. Focused search must still find alternate wording.

Timeline format changes are explicit, coordinated transactions. Preserve the
v3 default and accept v4 only with its topic index. Exclude dated records from
working recall. Resolve one or both dates from a complete series in the requested
partition and reject replacement writes to immutable observations.

The optional repository lesson ledger has a separate schema and file.
Serialize predecessor checks with insertion. Never replace a newer attempt
by falling back to an older one. A withdrawal clears all bodies in that
series. Read the head, predecessor and selected contrast in one snapshot.
Serialize suspension with approval and insertion. Keep a time cutoff after a
suspension or withdrawal. Require newer measurements even after body expiry.
Use format 2 for this ledger. A prototype upgrade is explicit and atomic.
Refuse it where missing cutoff information cannot be reconstructed.

## Work Guidance

Exercise concurrent writes and old-session recall where relevant. Do not weaken privacy or scope checks to fill a result budget.

## Verification

`cargo test -p tree-ring-memory-sqlite --locked`; performance changes also use `cargo run --release -p tree-ring-memory-sqlite --example performance_smoke -- 1000`.

## Child DOX Index

None. This document owns the full subtree.
