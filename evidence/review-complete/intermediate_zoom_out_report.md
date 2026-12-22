# Stage 8 · Second architecture review

**Revise before running the transfer study.** A private optional ledger, explicit operator approval and checked quotations fit Tree Ring’s [local-first design](../Tree-Ring-Memory/README.md#L5-L9) and [project guidance](../Tree-Ring-Memory/AGENTS.md#L70-L77). The filing sequence contains a blocking ancestry conflict. Ordinary captures also omit signals that the operator needs for review.

The reviewer read the [full frozen design](design/2026-12-21-tree-ring-repository-lessons-design.md#L1-L621), [Stage 5](zoom_out_report.md) and the [101-file inventory](context.txt). No edits intervened. Only new findings receive IDs below.

## Second architecture review · `egm-zoom-out`

### M01 · Blocker · The required investigation fails on the study’s restored base

**Design lines** [257](design/2026-12-21-tree-ring-repository-lessons-design.md#L257), [269](design/2026-12-21-tree-ring-repository-lessons-design.md#L269), [284–291](design/2026-12-21-tree-ring-repository-lessons-design.md#L284-L291), [385–387](design/2026-12-21-tree-ring-repository-lessons-design.md#L385-L387), [467–470](design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470), [480](design/2026-12-21-tree-ring-repository-lessons-design.md#L480), [604](design/2026-12-21-tree-ring-repository-lessons-design.md#L604)

Every eligible teaching pair starts with a failure on E, a child of B, followed by a success on the original B. The operator procedure requires `investigate` before approval and instructs the operator to stop on an error. The pending B filing and retained E predecessor qualify as a reversal. The command then asks Git for the changed files. That operation requires both revisions to be ancestors of the current checkout. E cannot be an ancestor of its sole parent B. This blocks both study approvals even though the ledger can approve the valid contrast.

Use the comparison already returned by the pending `recall` and the independently verified B–E change and control records for this study case. Reserve `investigate` for histories it supports. Keep approval on the original clean B. Exercise the complete operator sequence with E as a child and B as the actual checkout. The amended handoff example restores the code in another child and calls approval directly, so it cannot catch this conflict.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [193–201](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L193-L201), [394–409](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L394-L409) · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [221–245](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L221-L245), [329–358](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L329-L358), [431–433](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L431-L433) · CLI [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [209–217](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L209-L217), [229–253](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L229-L253), [425–430](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L425-L430) · [checkout.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) [92–108](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L92-L108), [222–227](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L222-L227) · [repository_lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs) [364–377](../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs#L364-L377) · [handoff_cases.py](../review-r12/lesson-transfer/handoff_cases.py) [82–95](../review-r12/lesson-transfer/handoff_cases.py#L82-L95), [249–252](../review-r12/lesson-transfer/handoff_cases.py#L249-L252)

### M02 · Major · Ordinary reports omit evidence needed to recompute the verdict

**Design lines** [19](design/2026-12-21-tree-ring-repository-lessons-design.md#L19), [36](design/2026-12-21-tree-ring-repository-lessons-design.md#L36), [87](design/2026-12-21-tree-ring-repository-lessons-design.md#L87), [100](design/2026-12-21-tree-ring-repository-lessons-design.md#L100), [227–230](design/2026-12-21-tree-ring-repository-lessons-design.md#L227-L230), [254–257](design/2026-12-21-tree-ring-repository-lessons-design.md#L254-L257), [605](design/2026-12-21-tree-ring-repository-lessons-design.md#L605)

The operator must recompute each verdict from the controls before approval. For `continuity`, the successful and failed examples both retain exactly `other_project_hidden` in `controls`. The tested note’s visibility survives only through the result labels being checked. The ordinary host probe asserts Global activity and receipt presence, then returns a successful result, host and call count without those two signals. The fixture is disposable. An operator can check the report digest and trust the reviewed probe, but cannot independently derive these verdicts from the saved controls.

For new runs retain the few decisive signals alongside the result, such as target visibility, decoy isolation, completed reply, Global activity and receipt presence. Reuse the existing research probes’ approach and keep transcripts out of the report. Test a consistent digest chain whose reported outcome contradicts the saved signals. Describe historical reports according to the evidence they actually preserve.

**Evidence** · [checks.py](../Tree-Ring-Memory/scripts/repository_lessons/checks.py) [22–24](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L22-L24), [88–109](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L88-L109), [274–310](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L274-L310) · [host_turn.py](../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) [41–54](../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py#L41-L54) · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [151–168](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L151-L168), [217–252](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L217-L252) · [replay.json](../lessons/results/replay.json) [121–139](../lessons/results/replay.json#L121-L139), [230–237](../lessons/results/replay.json#L230-L237), [1915–1922](../lessons/results/replay.json#L1915-L1922) · [selection_oracle.py](../lessons/experiments/selection_oracle.py) [114–118](../lessons/experiments/selection_oracle.py#L114-L118) · [intervention_host.py](../lessons/experiments/intervention_host.py) [43–64](../lessons/experiments/intervention_host.py#L43-L64)

### M03 · Nit · Separate the full demonstration from single-key recovery

**Design lines** [122](design/2026-12-21-tree-ring-repository-lessons-design.md#L122), [142](design/2026-12-21-tree-ring-repository-lessons-design.md#L142), [235–253](design/2026-12-21-tree-ring-repository-lessons-design.md#L235-L253), [264](design/2026-12-21-tree-ring-repository-lessons-design.md#L264), [322](design/2026-12-21-tree-ring-repository-lessons-design.md#L322), [594](design/2026-12-21-tree-ring-repository-lessons-design.md#L594)

Step 4 directs a recovering operator back to step 1, which calls for `continuity`, `inferred_project` and the entire eight-check batch with a host. Reading that sequence literally makes recovery of a single local lesson depend on an available a0lite checkout and on the other keys’ lookups. The proposed batch discards all drafts if one lookup fails. The existing command already accepts a single case and requires a host only when the host case is selected.

Label the full sequence as a demonstration or acceptance run. For an isolated recovery, select the affected key with its store and applicable host. Keep the full batch available for deliberate multi-key work. Verify local recovery while an unrelated host is unavailable.

**Evidence** · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [217–224](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L217-L224), [255–259](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L255-L259), [291–315](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L291-L315) · [AGENTS.md](../Tree-Ring-Memory/scripts/repository_lessons/AGENTS.md) [19–21](../Tree-Ring-Memory/scripts/repository_lessons/AGENTS.md#L19-L21) · [concepts_brief.md](../lessons/concepts_brief.md) [25](../lessons/concepts_brief.md#L25), [58–60](../lessons/concepts_brief.md#L58-L60)

## Initial findings checked again

These confirmations refer to the original [Stage 5 evidence](zoom_out_report.md). They do not add findings to the matrix.

| Initial IDs | Second review |
|---|---|
| Z01, I01 | Major. Expiry takes precedence over suspension. A marker alone cannot prove that an incident cutoff was committed. Decide when a new cutoff is required before adding a ledger operation. Withdrawal deletes the series and cannot safely replace routine suspension. |
| Z02, I03 | Major in this review. The reviewer agrees with Z02’s rating because a reviewed observation can contain a result attributed to the wrong host. I03 retains its original Nit rating. Derive menu scores privately and keep the model-facing facts local to 0.19.0. |
| I02 | Major. An unavailable host can prevent the CLI reaching SQLite. Omit that option for suspension and diagnostic confirmation. Require the exact suspended ID. |
| Z03 | Nit. Keep the amended suite together. Document the helper and inventory it needs. |
| Z04 | Nit. Check the outer response before decoding loses duplicate values. The [recipient](../lessons/experiments/recipient.py#L104-L110) checks a different layer, the embedded context. |
| Z05 | Nit. Keep registration in one adapter. Adapt existing ID reconstruction, Git manifest and proof checks while preserving the original bytes and Rust serialization. |

## Scope and gaps

The reviewer read the persona and zoom-out standard. All 102 entries including the initial report were present. Searches covered Tree Ring, the experiments, the listed amended suite and Punctuated Learning’s source and tests. They identified reusable components and no complete transfer controller in those searches. The reviewer performed static analysis, ran no project code, did not verify every archive digest and saw no other review reports.
