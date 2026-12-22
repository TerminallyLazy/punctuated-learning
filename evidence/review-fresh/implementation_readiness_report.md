# Implementation readiness

**Changes required before running the proposed transfer study.** All three independent reviewers read [lines 162–362](design/2026-12-21-tree-ring-repository-lessons-design.md#L162-L362) and checked all [75 assigned paths](context.txt). The readiness and codebase reviewers applied the implementation readiness standard. The style reviewer used the style rubric. This was a read-only review. No assigned file was missing. Together they reported three blocker findings, eleven major findings and three nits.

Both implementation reviewers found the teaching dependency cycle. One reviewer also treated the missing-key read contract as a blocker. The style reviewer called the same wording a nit. Keep both ratings. The tested consequence is a mismatch in the promised checks, with no evidence returned by the missing branch.

## Implementation readiness

### P01 · Blocker · The teaching phase cannot be run as written

Lines 266, 282–284, 296 and 326–330 require new measurements before any proposal exists. The only documented invocation requires a private candidate case and nine closed decisions. The [archived helper](../lessons/experiments/boundary.py#L193-L196) refuses an unfamiliar fingerprint. Specify inputs and outputs for a teaching mode, edit and restoration identities, per-repeat records and draft generation. Teaching must work without a candidate. Measuring one must still reject an unclosed log.

### P02 · Major · The controller cannot locate the proof to verify it

Lines 287 and 320–331 omit the trusted path for each condition. The [validated source](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L383-L391) exposes `receipt` and `measurement`. The [proof](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L176) contains the probe and report digests. Specify exact comparisons against the frozen files at each gate. Test missing and substituted proofs with unchanged approved IDs. Withhold before dispatch or suppress after it, preserving any exposure.

### P03 · Major · The strict file formats and cost rules need a common definition

Lines 289, 301, 316 and 320–333 require exact validation but describe only groups of fields. Define names, types, nesting, null values and versioning for the separate seal, budgets, predictions, assertion signals and condition costs. Resolve the tension between saving each file once and adding the measurement digest later. Define shared and failed costs under each cap. Supply one valid complete example and malformed variants so independent implementations agree.

### P04 · Major · Distinguish Finder refusal from an inconclusive check

Lines 275, 292–296 and 305–308 specify the link decision in detail. The [existing startup check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L254-L271) treats the same diagnostic as failure on a regular file and success on a link. Define pass, measured failure and unresolved cases separately for status, startup and link. Include altered metadata, an inactive status, an expected refusal on a link and an unexpected refusal on a regular file.

### P05 · Major · Establish when the evidence became stale

Lines 256, 287–289, 314 and 350 allow two different orders of stop and receipt to produce the same final row. Reuse the [ordered events](../lessons/experiments/quote_timing.py#L67-L84) and [timing assertions](../lessons/experiments/quote_timing.py#L189-L198). Tie stop and receipt to the same evidence and decision. Define stale delivery, unknown ordering and both tests.

### P06 · Major · Assign a runnable amended acceptance procedure

Lines 215, 264–268 and 339–351 describe the intended new subject and outcomes. [Delivery](../lessons/experiments/delivery_probe.py#L45-L46) and [coverage](../lessons/experiments/coverage_trial.py#L67-L79) select the historical commit. The [SQLite overflow test](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L667-L695) cannot validate the amended Python runner. The proposed README already owns the instructions. Give it exact procedures or name the allowed test file for ordinary capture, delivery, timing and handoff. Cover a wrong key, malformed ID and a later lookup failure after the first key under `--case all`.

## Codebase details

### K01 · Blocker · The archived helper cannot create the new teaching draft

Lines 282–284, 296 and 326–330 leave teaching dependent on decisions that need approved lessons. The [boundary helper](../lessons/experiments/boundary.py#L193-L212) also rejects a changed probe and temporarily registers the extra key. [The writer](../lessons/experiments/capture.py#L140-L145) needs that registered definition. Specify a pre-decision entry point, a fixed teaching edit and restoration, and the two condition drafts using the same checks as later measurement. Keep the archive unchanged.

### K02 · Blocker · The missing-key path returns before the second read

Lines 215 and 223 promise another snapshot before every recall result. The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L406) returns `missing` with no ID, an empty body and zero bytes immediately. Existing heads go through the second check. The [transaction](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L299-L315) detects a conflicting first insertion. State this distinction. The missing path cannot leak stale context.

### K03 · Major · Verify actual proof bytes, including the planned instrument

Lines 287, 320 and 327–329 do not supply a proof representation or trusted path. The [source](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L384-L391) and [recipient](../lessons/experiments/recipient.py#L42-L47) omit the probe field. Verify the exact [proof](../lessons/experiments/capture.py#L162-L176) against the independently held digest and the current receipt. Compare its contents with the plan and source. Test swapped proofs and a mismatched probe.

### K04 · Major · Scoring depends on the regular-file outcomes

Lines 275, 292–296 and 303–308 need explicit treatment of recognized inactive status, regular-file refusal and metadata mutation. The existing [startup check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L254-L272) and [status path](../lessons/experiments/boundary.py#L116-L124) are distinct. Classify each assertion separately and test the three single failures. Confusing measured failure with uncertainty changes the set of eligible proposals.

### K05 · Major · Exercise the amended ordinary runner itself

Lines 215, 264–268 and 347 have no named file for these tests. The [SQLite test](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L667-L693) and [CLI fixture](../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs#L74-L97) do not invoke the Python path. Run `--case all` above the listing limit. Reject a wrong key, missing or malformed ID on a nonmissing response and a failed read before that key’s measurement. The [archived lookup](../lessons/experiments/boundary.py#L242-L248) uses `.get("id")` and cannot establish these checks.

### K06 · Major · Unknown token use can prevent a budget verdict

Lines 285–291, 301, 322 and 329–331 permit unknown costs while requiring verified compliance. [Model entry](../lessons/experiments/isolated.py#L79-L93) precedes usage accounting, and [a later error](../lessons/experiments/isolated.py#L139-L156) can suppress a result. Require a justified upper bound for every uncertain cost if it is to qualify under the cap. Exclude the whole comparison when compliance cannot be established. Test both outcomes, leaving unknown actuals unknown.

## Style and scope of claims

### T01 · Major · Identify the teaching edit before prediction

Lines 282–284 and 326–328 require a chosen edit but omit its identity from the plan. Recording the tested revision afterward cannot establish which edit the readers were asked to predict. Bind its exact digest or revision and the expected restoration to the plan. Repeat those identifiers in the control report.

### T02 · Major · Calibrate provider counts for each suite

Line 350 names delivery and timing together. The [14 delivery cases](../lessons/results/quote_delivery.json) generated two requests. The [timing suite](../lessons/results/quote_inflight.json#L38-L91) generated two more, including a response suppressed after receipt. Check each suite separately and count the bytes even when the answer is suppressed.

### T03 · Nit · Scope the final snapshot check

Line 223 appears to cover every recall. The [missing branch](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L390) returns immediately. Qualify the guarantee for retained heads or make a new check explicit.

### T04 · Nit · Do not exclude unequal spending within caps

Line 301 places an exclusion instruction next to the permission to spend different amounts. Attach the instruction to invalid rows or unequal allocations. Retain valid comparisons where actual costs differ within identical caps.

### T05 · Nit · Distinguish shorthand from runnable commands

Lines 220–221 omit arguments required by [record and approve](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L62-L77). Show the proof path and trial input for filing. Include the key, actor, proof and expected ID for approval, or clearly mark both passages as references to individual options.

## Independent checks after the reviews

The assigned reading list excluded several files named by the manifest. The two implementation reviewers reported those limits. I verified [the Finder status fixture](../lessons/experiments/finder_paths.py#L23-L52), [the pinned handoff fixture](../lessons/experiments/handoff_test.py#L12-L22), [the original selection log](../lessons/results/selection.jsonl) and [the measured edits](../lessons/results/selection_edits.json) against [the archive manifest](../lessons/MANIFEST.sha256). I inspected the fixtures and reproduced the [archived scoring check](../review-major/checks/scoring.json). These are separate checks by the review coordinator.

The [missing-key test](checks/lookup.json) prepared two first drafts on a disposable ledger. The first committed and the second was rejected at filing. The [offline audit](checks/protocol.json) also confirmed the two sets of request counts and the historical menu mappings. No amended runner, independent teaching study or new model result is claimed.
