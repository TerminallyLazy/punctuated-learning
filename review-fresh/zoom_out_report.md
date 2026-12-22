# Architecture review of the complete design

Two independent readers reviewed [lines 1–362](design/2026-12-21-tree-ring-repository-lessons-design.md#L1-L362) in Stage 5. Each checked access to the [75 assigned inputs](context.txt) and inspected relevant sources. The architecture reviewer also verified the 46 listed research digests. Neither performed builds or ran the project. Both returned findings. Their three major observations describe two problems. The remaining two observations are nits.

## Architecture

### Z01 · Major · Teaching has no documented measurement command

[Lines 266, 282–284, 296 and 326–333](design/2026-12-21-tree-ring-repository-lessons-design.md#L282-L296) require measured controls on the clean base, the isolated edit and the restoration before the operator approves the lessons and selects a proposal. The [only measurement interface](design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L333) needs that proposal and nine sealed decisions. The old [Finder check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L240-L272) and [boundary probe](../lessons/experiments/boundary.py#L116-L124) require link refusal for success and cannot supply the new independent link outcome.

Bind the teaching edit to the frozen plan. Specify a teaching invocation accepting only the plan, closed predictions and teaching fixtures. Have it produce controls and drafts. Keep the nine-decision prerequisite for measuring a future candidate. Both invocations must call the same versioned checks.

### Z02 · Major · Capture would read reviewed text to obtain one ID

[Lines 215 and 347](design/2026-12-21-tree-ring-repository-lessons-design.md#L215) direct the runner to discard the context returned by `Reader.read(key)`. The [runner contract](../Tree-Ring-Memory/scripts/repository_lessons/AGENTS.md#L13) restricts this lookup to current identifiers. [Reader.read](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L123-L126) uses the default budget. A ready head can therefore return the whole packet to Python.

Use [Reader.run](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L78-L94) with `recall --lesson KEY --bytes 0`, validating the key and ID and requiring zero body bytes. The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L184-L225) retains the ID and the [core](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L441-L451) withholds oversized context. This limits what crosses the process boundary. The CLI still evaluates the entry internally and returns metadata. Test a ready head, a missing key, a retained marker and both listing overflows.

### Z03 · Nit · Check the exact message given to each reader

[Lines 265, 285–289 and 329–331](design/2026-12-21-tree-ring-repository-lessons-design.md#L285-L289) bind the common input and the approved packet separately. An incorrect excerpt could still be sent with the right menu. Use the existing [rendering digest](../lessons/experiments/selection.py#L98-L127) and [provider message check](../lessons/experiments/isolated.py#L56-L65). Compare the exact rendered condition, rotation and excerpt against the expected message at dispatch, retaining only a digest. Include a wrong-condition test.

## Inventive Catalyst

### I01 · Major · Separate the two entry points while sharing the assertions

[Lines 266, 283–285, 296 and 327–333](design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L333) leave the earlier measurement unreachable through the documented command. The [archived oracle](../lessons/experiments/selection_oracle.py#L164-L190) also validates decisions before it builds the baseline. Independently confirms Z01.

Keep a single implementation of assertions, repeats and outcome rules. Test that teaching rejects a candidate and candidate measurement rejects an unsealed log. The extra input path needs its own validation and regression coverage.

### I02 · Nit · Detect a suspension that overlaps ordinary capture

[Lines 195, 215, 222 and 349](design/2026-12-21-tree-ring-repository-lessons-design.md#L195) already tell the operator to discard overlapping work. [Capture](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L217-L251) timestamps after measurement. The [cutoff check](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L307-L315) uses that timestamp, while [suspension](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L375) keeps the ID. A run spanning the stop can pass those checks.

Compare ID and [suspension time](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L189-L204) before and after measuring. Fail closed on change or a failed read. Test the same ID with a new stop time. This costs another read, can discard work and cannot date an external measurement. Keep the trusted operator’s discard rule and treat any extra metadata read as a separate decision under the runner contract in Z02.

## Scope

The two proposals concerning capture interact. A zero-byte read keeps reviewed text out of the runner. Acting on additional suspension metadata would require an explicit contract for that field. No reviewer proposed changing approval authority, the experimental comparison or the archive. All five observations are recommendations for the author. The review copy remains frozen.
