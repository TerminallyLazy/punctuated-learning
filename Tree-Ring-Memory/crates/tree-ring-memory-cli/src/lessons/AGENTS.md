# Repository lesson companion

## Purpose

Give a local operator a checked read path for team experiments on one repository.

## Ownership

The optional tree-ring-lessons command, Git inspection, private paths, receipt verification, approvals and diagnostic output. The core crate owns the value model. The SQLite crate owns the isolated ledger.

## Local Contracts

Use upgrade-v1 only on explicit operator request. Never execute a command from a stored lesson. Verify the full tested commit, file identities, host when specified and latest attempt. Keep strict recall as the default. Return empty context on a hold. A persisted suspension takes effect even on checkout rollback. Never clear it by approving or retrying the old observation. Keep operator history and dependency suggestions separate from agent context. Do not silently activate a host or open the ordinary memory database.

## Work Guidance

Keep test measurements distinct from causal interpretation. Do not turn a changed file into an automatic rejection or a suggested dependency into an automatic edit. Use only clean trusted checkouts for approval.

## Verification

`cargo test -p tree-ring-memory-cli --locked --features repository-lessons --test repository_lessons` exercises actual command and Git behavior. The [operator guide](../../../../docs/protocol/repository-lessons.md) describes the whole workflow.

## Child DOX Index

None. This document owns the companion subtree.
