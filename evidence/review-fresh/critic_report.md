# Feature review

Three independent reviewers assessed [lines 1–161](design/2026-12-21-tree-ring-repository-lessons-design.md#L1-L161) in Stage 7. They checked access to all [75 supplied files](context.txt) and consulted relevant code and evidence. Design and structure used the feature specification standard. Style used its own rubric. They reported **four major findings and seven nits**. All three reviews completed without builds or project execution.

## Design

### D01 · Major · Changing an external check need not invalidate a ready record

Lines 31, 74, 103, 109–113 and 126 describe a new baseline when a check changes. [Recall checks the checkout](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L181-L219). The [external check implementation](../lessons/experiments/boundary.py#L92-L101) can change independently. Comparing stored probe digests only works once a new observation exists. Until then the original may remain live, including after a failed retest.

Bring the [operator’s stop triggers](../lessons/operator.md#L61-L73) into the feature description. Pause and confirm suspension **before** changing the test or starting a risky retest. State what happens when an external dependency changes or cannot be verified.

### D02 · Major · A longer window can reopen an old measurement

Lines 87, 92 and 97 conflate an exact retry with a successor using the same proof. The [proof fields](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L130-L177) omit the windows. [Trial identity](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L175-L204) includes the trial. The [record](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L291-L336) and [approval](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L389-L416) checks protect a committed cutoff, but an elapsed review date alone does not impose the original window on a different entry.

Make policy changes prospective. Keep a measurement’s original absolute deadlines across rewording or refiling. Require a new measurement after a deadline. Say explicitly whether this is an operator duty or a storage invariant. Test both an exact retry and a changed successor.

### D03 · Nit · Replace the default source before recording

Lines 81, 90 and 132 require a retrievable run reference. The [draft writer](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L177) starts with a [catalog link](../Tree-Ring-Memory/scripts/repository_lessons/catalog.py#L161-L164). The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L177) checks the format of the report digest without reading the report. Point to the step where the operator replaces the citation with the run reference and verifies both reports against the proofs. Preserve the archived example.

### D04 · Nit · Listing limits can interrupt recovery

Lines 73, 87, 111 and 146 promise exact-key reads. The [ordinary runner](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L266-L280) calls the [bounded listing](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L433-L455) before measuring. It can fail at 257 series. Identify the current limitation and use the [per-key pattern](../lessons/experiments/boundary.py#L242-L248). If an interim offline capture path is documented, explicitly verify its predecessor and any intervening stop.

## Structure

### S01 · Nit · Link both implementations of the comparison rule

Line 88 names two components and links to one. Link [the SQLite approval check](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L403-L409) and [the core comparison rules](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358) separately.

### S02 · Nit · Keep the extra checks with the command that makes them

Lines 121–122 place a sentence about rechecking after the advice to use `show --field`. [Show](../lessons/live.py#L89-L126) makes a local checked read. The [ask wrapper](../lessons/experiments/quote_reader.py#L122-L143) makes the extra checks. Move the recommendation to step 3 or name `ask` in step 4.

The structural reviewer checked 34 linked files, all four tables, the diagram fence, heading nesting and seven alternatives. The target of the line 130 scoring link was beyond the assigned range. The full-document link check separately verified [the heading at line 299](design/2026-12-21-tree-ring-repository-lessons-design.md#how-to-score-a-proposal). The standard does not require a separate risk heading.

## Style

### F01 · Major · Calibrate the promise of recovery

Lines 111–113 imply that a pending record can proceed to approval. [Failure drafts lack guidance](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L183-L185). Core [forbids guidance on inconclusive trials](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L145-L149) and [requires guidance for approval](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L314-L324). Specify when to add a caution before filing a measured failure. Require fresh measurement for an inconclusive result.

### F02 · Major · Name the command that checks at dispatch

Line 122 assigns a safety-sensitive action to “It” immediately after naming `show --field`. Specify that [the ask wrapper](../lessons/experiments/quote_reader.py#L122-L144) rechecks before dispatch and after the response. Keep the timing limits beside it. The local display makes no model call. This overlaps S02 at a different severity.

### F03 · Nit · Clarify which component has access

Line 75 leaves the reader unsure who can read the ledger. The wrapper checks the record. The model session has no tools or ledger access. [Model questions use a0lite 0.19.0](../lessons/REPRODUCE.md#L129). The [host check](../lessons/experiments/recipient.py#L130-L137) leaves `plugin_0101` available for direct inspection on its matching host.

### F04 · Nit · State who changes the source field

Line 81 describes a convention as if the [draft](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L177) already follows it. Name the operator who replaces the catalog link before filing. Overlaps D03.

### F05 · Nit · Move the dependency warning to the decision

Line 115 names a limit of Git checks. Place the warning beside line 103 and say when the operator must withhold guidance and recheck a material dependency. Overlaps D01.

## Cross-check against the complete document

These checks were made after the independent passes. Three feature concerns already have partial answers in the plan. [Line 215](design/2026-12-21-tree-ring-repository-lessons-design.md#L215) proposes per-key reads, [lines 220–222](design/2026-12-21-tree-ring-repository-lessons-design.md#L220-L222) describe the source, missing guidance and risky rechecks, and [lines 250–254](design/2026-12-21-tree-ring-repository-lessons-design.md#L250-L254) distinguish the commands. Prefer a short cross-reference at the feature decision. Avoid a second, conflicting procedure.

On disposable data, [the policy check](checks/policy.json) confirmed both major design observations. Changing a file outside the checkout left the prior read ready. A 31-day observation was due at 30 days and could be approved under a new 60-day window using identical proof without a stop. This intentionally contravenes the operator rule at line 221. An explicit stop still blocked reuse of the old measurement. These tests establish the enforcement boundary, independently of the reviewers’ static assessments.
