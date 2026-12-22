# Checking A13 and A14

The [check script](check_cleanup.py) compares the pinned command’s help with the Cargo metadata and runs five cleanup commands on a disposable Git project and private ledger. The [output](result.json) contains counts and build information. No user records were opened.

## What the operator sees

| Operation | `applied` | `expired_payloads` |
|---|---|---:|
| Preview | false | 2 |
| Preview again | false | 2 |
| Remove eligible bodies | true | 2 |
| Preview remaining count | false | 0 |
| Repeat removal | true | 0 |

The test checks recall and operator history before cleanup and after every step. Expired entries return zero usable bytes, expose no text and retain their IDs. A separate approved lesson stays ready. This fixture has no new expiries during cleanup. The [storage operation](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L499-L518) evaluates eligibility again on each call. The earlier count does not reserve a fixed set for deletion.

Cargo reported one CLI feature, `repository-lessons`. It forwards the corresponding feature to the core and SQLite crates. The companion requires this feature. The ordinary `tree-ring` executable remains the default. The test also checked help for each of the 12 companion subcommands. Reviewer authority is an author decision in the [design](../../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#overview), outside the reach of the command-line tests.

## Reproduction

Use the workspace root with Python 3.11 or newer, Git, Cargo, the [pinned source checkout](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion), and the matching Unix companion. The script reuses the [disposable fixture helper](../../review-major/checks/check_ledger.py). It rejects a different executable. The distribution omits executables, private ledgers and the full Cargo workspace. Recover the checkout before running if needed.

~~~sh
python3 -B review-minor/checks/check_cleanup.py \
  --binary scratch/lessons/build/debug/tree-ring-lessons
~~~

The command assumes the companion is at its location in the original workspace and Cargo is on the path. Use the equivalent absolute binary path on a recovered system. The original verification used `cargo metadata --locked --offline --no-deps --format-version 1` on Cargo 1.99.0-nightly. A local rebuild may produce a different binary digest and must be evaluated as a separate subject.
