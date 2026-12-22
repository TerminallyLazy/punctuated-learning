# What the evidence establishes

[Reading guide](../index.html) · [Saved results](results.json) · [Verification code](verify.py) · [Review findings](../goldfish_review_report.md)

## Three separate checks

**A reply.** The [host probe](../../lessons/experiments/intervention_host.py#L27-L55) substitutes a scripted provider that returns “done”. It verifies delivery by checking one call and the final message. It inspects Global activation and the receipt separately. A completed reply alone leaves activation unknown.

**Global activation.** The [earlier experiment](../../lessons/data/intervention_plan.md#amendment-after-the-initial-host-check-stopped) tested 24 controlled configurations twice each. Each pair agreed. Four configurations stopped before a reply, four replied without an active Global layer or receipt, and 16 replied with both. These variants were deliberately selected. Their counts do not estimate everyday reliability.

| Controlled variant on a0lite 0.19.0 | Replies | Active Global layer | Global receipt | Specific project note |
|---|---:|---|---|---|
| [Older field access](../../lessons/results/interventions.json#L280-L311) | 2 of 2 | No | Absent | Untested |
| [Compatibility check](../../lessons/results/interventions.json#L472-L503) | 2 of 2 | Yes | Present | Untested |

The two variants used the same Tree Ring base revision, CLI binary, host revision and broad error handler. The plugin’s configuration access differed. Neither turn tested project-note retrieval. [Global preferences](../../Tree-Ring-Memory/docs/integrations/a0lite.md#L63-L72) can span projects. A [receipt with zero matches](../../Tree-Ring-Memory/docs/integrations/a0lite.md#L152-L156) can still document a completed check.

**A specific project note.** The [Writer check](../../lessons/experiments/selection_oracle.py#L75-L118) saved a known note and inspected a later workflow in the same project. In the [separate Writer run](../../review-r12/checks/observed/handoff.json), the explicitly supplied name became `Willow_A`. The second workflow expected `Willow-A` and missed the note. Inferred naming worked. Restoring the writer restored explicit recall. Each configuration was checked twice. The host and Writer runs were separate experiments.

## Can the team still use that result?

The lesson ledger answers another question. In [three reads of one approved ID](../../review-r13/checks/observed/operator.json), the tested commit returned `ready`. A documentation-only commit returned `recheck_revision`. A watched edit returned `changed_inputs`. Both later reads withheld all evidence. The changed revision alone did not establish a regression.

For a historical comparison, [SQLite](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L403-L409) looks up the selected ID for that lesson during approval. [Core](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358) checks identity, both time orderings, earlier eligibility, a matching check and probe, and opposite conclusive outcomes. The [SQLite test](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L642-L664) rejects a repeated outcome and accepts an earlier opposite result. The [CLI test](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs#L179-L222) retains the earlier ID while excluding the old guidance.

## Verify without compiling

From the extracted packet root, run this with Python 3.12 and assertions enabled. The script checks the earlier host, Writer and ledger records, the cited Rust conditions and the saved names of the 22 tests run for R14. It runs no new model session.

```bash
python3 -I -B review-r14/checks/verify.py
```

## Repeat the Rust tests

Set `TRM` to the absolute path of the [recovered Tree Ring Git checkout](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) with the full revision below. Use an idle Unix environment with Git, Bash, Python 3.12, cached locked Cargo dependencies and a trusted Rust toolchain. The recorded run used `nightly-2026-08-15`. Start at the extracted packet root. These commands create a clean temporary clone, target directory and two logs. They never use a live ledger.

```bash
set -euo pipefail
umask 077
RUN="$(mktemp -d)"
RUN="$(cd "$RUN" && pwd -P)"
git clone --quiet --no-tags --no-checkout --no-local "$TRM" "$RUN/subject"
(
  cd "$RUN/subject"
  git -c core.hooksPath=/dev/null switch --quiet --detach 3ad0746213952b8d98fb5f0e093b47f9cb843025
  test "$(git rev-parse HEAD^{tree})" = e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527
  test -z "$(git status --porcelain)"
  export CARGO_TARGET_DIR="$RUN/target"
  cargo test --offline --locked -p tree-ring-memory-core -p tree-ring-memory-sqlite \
    --lib --features repository-lessons -- lessons::tests:: > "$RUN/unit.log" 2>&1
  cargo test --offline --locked -p tree-ring-memory-cli --features repository-lessons \
    --test repository_lessons > "$RUN/cli.log" 2>&1
  test -z "$(git status --porcelain)"
)
python3 -I -B review-r14/checks/verify.py --logs "$RUN"
```

The run covers five core tests, seven SQLite tests and ten CLI tests. Only test names and source identities are retained in the packet. A passing run cannot establish human comprehension or transfer of learning to unfamiliar work.
