Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–383 after application)

**R01 and R02 resolved on 22 December 2026** · All 15 changes accepted and applied

[Compare the edits](index.html) · [Read the frozen approved copy](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Inspect the patch](tree-ring-r01-r02.patch) · [Reproduce the checks](checks/README.md)

**Resolution.** The author accepted all nine R01 edits (E73–E81) and all six R02 edits (E82–E87). Each was applied once to the [362-line design after A14](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md), which matches the [reviewers’ input](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). The resulting 383-line design matches the approved proposal byte for byte. All 343 lines outside the 19 replaced source lines are unchanged. Project code, archived experiments and review authority remain unchanged.

| Decision | Applied design correction | Evidence and remaining limit |
|---|---|---|
| [R01 · Teaching](../review-fresh/consolidated_review_report.md#r01-give-teaching-its-own-measurement-command) | Start with one fixed teaching edit and four closed predictions. Measure the restored base afresh and prepare two drafts. Require nine sealed decisions only when testing a future proposal. [E73](#e73)–[E81](#e81) | The [known writer edit](checks/teaching.json) broke explicit recall twice. Restoration and review measurements passed. The fixture used scripted predictions and approvals. No agent learning was measured. |
| [R02 · Recapture](../review-fresh/consolidated_review_report.md#r02-read-the-predecessor-without-receiving-the-lesson) | Request zero lesson bytes around each measurement. Compare ID and status in memory. A missing result reserves nothing. Keep the competing-write transaction and operator overlap rule. [E82](#e82)–[E87](#e87) | [All eight checks](checks/capture.json) completed beyond both listing limits. A same-ID stop prevented drafting. A fresh successor needed approval. The harness called existing functions. The ordinary script still needs implementation and acceptance. |

**Scope of approval.** The [ten observations](../review-fresh/traceability.csv) include three blocker ratings, four majors and three nits. All ten **PROPOSE FIX** recommendations are accepted. None were contested, escalated, declined or left unresolved within this batch. [Fifteen shared replacements](changes.csv) cover 19 original lines. The patch applied in one batch. This batch left 31 observations open. The author subsequently accepted R03–R05, including the rule for giving both readers the same historical failure. The [review status](../review-fresh/consolidated_review_report.md) records 26 observations still open under R06–R14.

**How to read the report.** Scope links refer to the preserved 362-line review input. Applied ranges refer to the approved 383-line copy. Descriptions reproduce the matrix and rationales quote the stage reports, with local links adjusted for this folder. The justification and requested change follow each quotation. The exact replacement text appears once under each edit number. The original suggestion labels record what was accepted.

## Prioritized Findings & AI Suggestions

### P01 · R01 · The teaching phase cannot be run as written [`egm-implementation-readiness`] - Severity: Blocker

* **Affected Scope:** [266](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L266) (6. Test whether the next agent chooses a better check) · [282–284](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284) (6. Test whether the next agent chooses a better check) · [296](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L296) (6. Test whether the next agent chooses a better check) · [326–330](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L326-L330) (Round files and commands)
* **Discrepancy Description:** The measurement command cannot execute the teaching phase before a case and nine decisions exist.
* **Rationale:** [Stage 9 · P01](../review-fresh/implementation_readiness_report.md#L9)

  > Lines 266, 282–284, 296 and 326–330 require new measurements before any proposal exists. The only documented invocation requires a private candidate case and nine closed decisions. The [archived helper](../lessons/experiments/boundary.py#L193-L196) refuses an unfamiliar fingerprint. Specify inputs and outputs for a teaching mode, edit and restoration identities, per-repeat records and draft generation. Teaching must work without a candidate. Measuring one must still reject an unclosed log.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A proposal must remain unknown until both lessons are approved. Requiring its identity at the first build makes the teaching path impossible. In the [writer rehearsal](checks/teaching.json), four scripted rows were enough to test the base, edit and restoration, repeat the clean measurement for approval and prepare two separate filings. Both approvals were simulated. This establishes that a future case is unnecessary for those steps.
* ***Proposed Edit:***
  * **Location:** [E74](#e74) · [E75](#e75) · [E76](#e76) · [E77](#e77) · [E78](#e78) · [E79](#e79) · [E80](#e80) · [E81](#e81)
  * **Change:** Document the complete teaching path and a later candidate command, including output files, stage identities, repeated controls and a separate review of each draft by the local operator. See the linked replacements for exact text.

### K01 · R01 · The archived helper cannot create the new teaching draft [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [282–284](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284) (6. Test whether the next agent chooses a better check) · [296](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L296) (6. Test whether the next agent chooses a better check) · [326–330](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L326-L330) (Round files and commands)
* **Discrepancy Description:** The teaching phase cannot produce Finder drafts through the only command or its archived helper.
* **Rationale:** [Stage 9 · K01](../review-fresh/implementation_readiness_report.md#L35)

  > Lines 282–284, 296 and 326–330 leave teaching dependent on decisions that need approved lessons. The [boundary helper](../lessons/experiments/boundary.py#L193-L212) also rejects a changed probe and temporarily registers the extra key. [The writer](../lessons/experiments/capture.py#L140-L145) needs that registered definition. Specify a pre-decision entry point, a fixed teaching edit and restoration, and the two condition drafts using the same checks as later measurement. Keep the archive unchanged.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The helper deliberately checks its original instrument. The [Finder rehearsal](checks/finder.json) confirmed that it rejects the new probe before writing. A temporary copy of the fixed key let the existing writer issue two drafts with the measured probe. Cleanup ran on both success and error. Keeping the helper frozen preserves the meaning of earlier results. Regular-file failure classification remains open under R08.
* ***Proposed Edit:***
  * **Location:** [E74](#e74) · [E75](#e75) · [E76](#e76) · [E78](#e78) · [E79](#e79)
  * **Change:** Define registration, the measured probe, evidence chain, cleanup and two private draft destinations. See the linked replacements for exact text.

### K02 · R02 · The missing-key path returns before the second read [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [215](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L215) (3. Connect a fixed test to one reviewed result) · [223](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L223) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Missing-key reads return before the second snapshot. The transaction protects the first write.
* **Rationale:** [Stage 9 · K02](../review-fresh/implementation_readiness_report.md#L39)

  > Lines 215 and 223 promise another snapshot before every recall result. The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L406) returns `missing` with no ID, an empty body and zero bytes immediately. Existing heads go through the second check. The [transaction](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L299-L315) detects a conflicting first insertion. State this distinction. The missing path cannot leak stale context.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [missing branch](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L390) has no entry to revalidate. In the [capture rehearsal](checks/capture.json) a competing first filing after both reads defeated a different trial with a null predecessor. A competing insertion between reads prevented even the draft. The [transaction](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L299-L315) also preserves an exact current retry. These are distinct guarantees.
* ***Proposed Edit:***
  * **Location:** [E82](#e82) · [E83](#e83) · [E84](#e84) · [E86](#e86)
  * **Change:** Distinguish both recall branches, preserve the transactional write check and test both first-write races. See the linked replacements for exact text.

### Z01 · R01 · Teaching has no documented measurement command [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [266](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L266) (6. Test whether the next agent chooses a better check) · [282–284](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284) (6. Test whether the next agent chooses a better check) · [296](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L296) (6. Test whether the next agent chooses a better check) · [326–333](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L326-L333) (Round files and commands)
* **Discrepancy Description:** The only measurement command needs the future candidate and decisions before teaching can start.
* **Rationale:** [Stage 5 · Z01](../review-fresh/zoom_out_report.md#L7)

  > [Lines 266, 282–284, 296 and 326–333](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L282-L296) require measured controls on the clean base, the isolated edit and the restoration before the operator approves the lessons and selects a proposal. The [only measurement interface](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L333) needs that proposal and nine sealed decisions. The old [Finder check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L240-L272) and [boundary probe](../lessons/experiments/boundary.py#L116-L124) require link refusal for success and cannot supply the new independent link outcome.
  >
  > Bind the teaching edit to the frozen plan. Specify a teaching invocation accepting only the plan, closed predictions and teaching fixtures. Have it produce controls and drafts. Keep the nine-decision prerequisite for measuring a future candidate. Both invocations must call the same versioned checks.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** An operator following the only documented command would need the result of a later step. Specifying the two input sets makes the order executable. One implementation of Finder’s three assertions is essential because an assertion can fail while its fixture is valid. The [baseline check](checks/check_finder.py) exercises the passing case and the adapter only.
* ***Proposed Edit:***
  * **Location:** [E73](#e73) · [E74](#e74) · [E75](#e75) · [E76](#e76) · [E77](#e77) · [E78](#e78) · [E79](#e79) · [E80](#e80) · [E81](#e81)
  * **Change:** Remove the future case from teaching and name the inputs, outputs and shared assertions of both commands. See the linked replacements for exact text.

### I01 · R01 · Separate the two entry points while sharing the assertions [`egm-inventive-catalyst`] - Severity: Major

* **Affected Scope:** [266](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L266) (6. Test whether the next agent chooses a better check) · [283–285](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L283-L285) (6. Test whether the next agent chooses a better check) · [296](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L296) (6. Test whether the next agent chooses a better check) · [327–333](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L327-L333) (Round files and commands)
* **Discrepancy Description:** Sharing the test code creates a cycle if both uses require the same nine decisions.
* **Rationale:** [Stage 5 · I01](../review-fresh/zoom_out_report.md#L25)

  > [Lines 266, 283–285, 296 and 327–333](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L333) leave the earlier measurement unreachable through the documented command. The [archived oracle](../lessons/experiments/selection_oracle.py#L164-L190) also validates decisions before it builds the baseline. Independently confirms Z01.
  >
  > Keep a single implementation of assertions, repeats and outcome rules. Test that teaching rejects a candidate and candidate measurement rejects an unsealed log. The extra input path needs its own validation and regression coverage.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Separating the prerequisites should leave the measurement rules unchanged. The [order model](checks/order.json) admits the teaching and candidate sequences and rejects 22 invalid requests before its build callback. That model covers chronology and binding only. The proposal also requires checking the real commands and shared probe in the future suite.
* ***Proposed Edit:***
  * **Location:** [E73](#e73) · [E74](#e74) · [E75](#e75) · [E76](#e76) · [E77](#e77) · [E78](#e78) · [E79](#e79) · [E80](#e80) · [E81](#e81)
  * **Change:** Set phase-specific prerequisites and require failures before a build in that phase. See the linked replacements for exact text.

### T01 · R01 · Identify the teaching edit before prediction [`egm-style`] - Severity: Major

* **Affected Scope:** [282–284](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284) (6. Test whether the next agent chooses a better check) · [326–328](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L326-L328) (Round files and commands)
* **Discrepancy Description:** The plan omits the identity of the teaching edit to which both conditions commit their predictions.
* **Rationale:** [Stage 9 · T01](../review-fresh/implementation_readiness_report.md#L61)

  > Lines 282–284 and 326–328 require a chosen edit but omit its identity from the plan. Recording the tested revision afterward cannot establish which edit the readers were asked to predict. Bind its exact digest or revision and the expected restoration to the plan. Repeat those identifiers in the control report.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A matching tree alone could describe another commit. The [order model](checks/check_order.py) rejects a restoration with the original tree but a different commit and rejects an edit with an unchanged tree. The writer replay returned to the exact base. Its attempt to request a manifest for the child failed there, consistent with the [history check](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L328-L338). The control report preserves the failed edit’s own identity.
* ***Proposed Edit:***
  * **Location:** [E73](#e73) · [E75](#e75) · [E76](#e76) · [E79](#e79) · [E81](#e81)
  * **Change:** Bind base, edit and restoration commits and trees at plan closure. Verify them and repeat them in the results. See the linked replacements for exact text.

### Z02 · R02 · Capture would read reviewed text to obtain one ID [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [215](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L215) (3. Connect a fixed test to one reviewed result) · [347](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L347) (7. Verify and roll back)
* **Discrepancy Description:** A full ready packet can enter the capture process during a predecessor ID lookup.
* **Rationale:** [Stage 5 · Z02](../review-fresh/zoom_out_report.md#L13)

  > [Lines 215 and 347](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L215) direct the runner to discard the context returned by `Reader.read(key)`. The [runner contract](../Tree-Ring-Memory/scripts/repository_lessons/AGENTS.md#L13) restricts this lookup to current identifiers. [Reader.read](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L123-L126) uses the default budget. A ready head can therefore return the whole packet to Python.
  >
  > Use [Reader.run](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L78-L94) with `recall --lesson KEY --bytes 0`, validating the key and ID and requiring zero body bytes. The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L184-L225) retains the ID and the [core](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L441-L451) withholds oversized context. This limits what crosses the process boundary. The CLI still evaluates the entry internally and returns metadata. Test a ready head, a missing key, a retained marker and both listing overflows.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Discarding the default packet after receipt still brings reviewed text into the capture process. With a zero-byte request the [core](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L441-L451) forms the packet inside the companion and withholds its text. An approved entry yielded `over_budget` with its ID in the [real run](checks/capture.json). The proposal permits validation of metadata for this lookup only. No status from this path authorizes delivery.
* ***Proposed Edit:***
  * **Location:** [E82](#e82) · [E83](#e83) · [E84](#e84) · [E85](#e85) · [E86](#e86) · [E87](#e87)
  * **Change:** Replace the default packet read with a zero-byte lookup. Specify the response rules, minimum retained data and regression cases. See the linked replacements for exact text.

### I02 · R02 · Detect a suspension that overlaps ordinary capture [`egm-inventive-catalyst`] - Severity: Nit

* **Affected Scope:** [195](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L195) (2. Isolate the feature and define a valid attempt) · [215](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L215) (3. Connect a fixed test to one reviewed result) · [222](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L222) (3. Connect a fixed test to one reviewed result) · [349](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L349) (7. Verify and roll back)
* **Discrepancy Description:** A stop during measurement can preserve the ID and precede the runner’s timestamp.
* **Rationale:** [Stage 5 · I02](../review-fresh/zoom_out_report.md#L31)

  > [Lines 195, 215, 222 and 349](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L195) already tell the operator to discard overlapping work. [Capture](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L217-L251) timestamps after measurement. The [cutoff check](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L307-L315) uses that timestamp, while [suspension](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L375) keeps the ID. A run spanning the stop can pass those checks.
  >
  > Compare ID and [suspension time](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L189-L204) before and after measuring. Fail closed on change or a failed read. Test the same ID with a new stop time. This costs another read, can discard work and cannot date an external measurement. Keep the trusted operator’s discard rule and treat any extra metadata read as a separate decision under the runner contract in Z02.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Compare the transient pair of ID and status. The [pinned implementation](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L375) stores the first suspension once. A retry cannot replace its time. [Time checks](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L329-L343) give suspension priority over a review deadline and [expiry hides the body](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L129-L151). A changed status conservatively costs a rerun, including on expiry. The [rehearsal](checks/capture.json) caught a stop with a stable ID. This choice avoids reading or logging a stop time in the runner. Revisit it if a future store permits replacing a stop on the same ID. The operator still discards overlapping work.
* ***Proposed Edit:***
  * **Location:** [E83](#e83) · [E85](#e85) · [E86](#e86) · [E87](#e87)
  * **Change:** Compare the ID and status on both sides of measurement. Keep manual overlap controls and require a new post-stop observation. See the linked replacements for exact text.

### D04 · R02 · Listing limits can interrupt recovery [`egm-design`] - Severity: Nit

* **Affected Scope:** [73](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L73) (Components and interfaces) · [87](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L87) (What earns a ring) · [111](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L111) (When can a teammate use a lesson?) · [146](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L146) (Rejected by author for the local pilot)
* **Discrepancy Description:** The feature omits how the current listing limit can interrupt recovery.
* **Rationale:** [Stage 7 · D04](../review-fresh/critic_report.md#L23)

  > Lines 73, 87, 111 and 146 promise exact-key reads. The [ordinary runner](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L266-L280) calls the [bounded listing](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L433-L455) before measuring. It can fail at 257 series. Identify the current limitation and use the [per-key pattern](../lessons/experiments/boundary.py#L242-L248). If an interim offline capture path is documented, explicitly verify its predecessor and any intervening stop.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [ordinary runner](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L266-L281) lists all heads before entering its loop. Exact-key recapture worked with 257 series and 513 attempts in the [fixture](checks/capture.json), including a pruned predecessor, a stop and a fresh approval. The 513-attempt boundary applies to operator history. It does not cause the ordinary runner’s scan failure. The amended script itself still needs R12 acceptance.
* ***Proposed Edit:***
  * **Location:** [E82](#e82) · [E83](#e83) · [E84](#e84) · [E85](#e85) · [E86](#e86)
  * **Change:** State the existing scan limitation, require per-key recapture with a store and test both listing boundaries. See the linked replacements for exact text.

### T03 · R02 · Scope the final snapshot check [`egm-style`] - Severity: Nit

* **Affected Scope:** [223](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L223) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** The current recall path returns missing immediately without a second snapshot check.
* **Rationale:** [Stage 9 · T03](../review-fresh/implementation_readiness_report.md#L69)

  > Line 223 appears to cover every recall. The [missing branch](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L390) returns immediately. Qualify the guarantee for retained heads or make a new check explicit.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The original sentence extends a check on existing heads to a key with no row. A missing response carries zero evidence and reserves nothing. Naming the second snapshot only for an existing head prevents an operator from treating absence as a lock. This wording also resolves K02 without changing either rating.
* ***Proposed Edit:***
  * **Location:** [E83](#e83) · [E84](#e84) · [E86](#e86)
  * **Change:** Limit the final Git and snapshot checks to existing heads and specify the empty missing-key result. See the linked replacements for exact text.

## Exact replacements

The [patch](tree-ring-r01-r02.patch) targets `docs/designs/2026-12-21-tree-ring-repository-lessons-design.md`. The patch was applied once. Its ranges refer to the historical input. The verifier replays it against that input in a temporary directory.

| File | SHA-256 |
|---|---|
| [Before · 362 lines](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md) | `2367ae3de252d7ad7ed27515083126ebd982d4ce93ef46009f3c4c2a63e9424a` |
| [Applied · 383 lines](design/2026-12-21-tree-ring-repository-lessons-design.md) | `f9dfe244e2272cae3a4f53f6b7fc495178241b397922bc9052b26894f06087f1` |
| [Patch](tree-ring-r01-r02.patch) | `d99b5c4401e856292dd1a1c1b113c945749f6c893f556013a7acf95908cdbc5a` |

### E73

**R01 · Identify the teaching edit before anyone predicts**

Previous lines [128–129](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L128-L129) · Applied lines [128–129](design/2026-12-21-tree-ring-repository-lessons-design.md#L128-L129). Findings Z01 · I01 · T01.

~~~markdown
1. Freeze the base, one teaching edit and the expected restoration before either condition predicts. Both see the same edit and test menu. The builder and challenger predict independently. A solo agent takes both turns in sequence. Each pass predicts every test outcome and names a result that would refute its claim. Close all four predictions before testing.
2. The operator runs `measure.py teach` without a future proposal. Test the base, edit and restoration, then measure the restored base again for review. Save each observation and the check that exposed a failure. Apply the same rule to both pairs of predictions. Record a cause only when the controlled edit distinguishes the claims. Leave it unknown otherwise.
~~~

### E74

**R01 · Use two commands with one set of assertions**

Previous lines [266](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L266) · Applied lines [280](design/2026-12-21-tree-ring-repository-lessons-design.md#L280). Findings Z01 · I01 · P01 · K01.

~~~markdown
| `lesson-transfer/measure.py` | `teach` checks the frozen plan and predictions, runs controls and writes two drafts. `candidate` checks the private case and nine sealed decisions, then measures the base and proposal. Both use one versioned implementation of the [controls](../../lessons/experiments/boundary.py), independent Finder assertions below and [repeat rules](../../lessons/experiments/selection_oracle.py) on trusted disposable checkouts. Include the instrument and its dependencies in the probe digest. A check change requires fresh baselines on teaching and decision fixtures. |
~~~

### E75

**R01 · Prove that a malformed request cannot start a build**

Previous lines [268](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L268) · Applied lines [282](design/2026-12-21-tree-ring-repository-lessons-design.md#L282). Findings Z01 · I01 · P01 · K01 · T01.

~~~markdown
| `lesson-transfer/test_transfer.py` | Run teaching with four predictions and no proposal. Verify the fourth measurement, both draft chains and cleanup after success and failure. Before the first build in each phase, reject a mixed command, changed plan, wrong edit or restoration, missing prediction, altered digest, unsealed log or eight decisions. Require the same probe in both phases. Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test reply without proof, link-only failure in both repeats and a separate failed fixture. |
~~~

### E76

**R01 · Run the three controls and a separate approval measurement**

Previous lines [282–284](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284) · Applied lines [296–298](design/2026-12-21-tree-ring-repository-lessons-design.md#L296-L298). Findings Z01 · I01 · P01 · K01 · T01.

~~~markdown
1. **Freeze the teaching plan.** Choose a family, key and ordered menu. Pin a clean base B and a single reviewed teaching edit E whose sole parent is B. Record both commits and trees. Verify that the trees differ by exactly the intended change. Restoration means checking out B itself, including its original tree. Give both conditions the same problem, edit, menu, role prompts and total limits. Require identical positive caps for input plus output tokens, test executions, elapsed seconds and operator minutes. Split the prediction budget equally between passes. Charge shared tests equally and count failed attempts. Use separate fresh builder and challenger sessions. The solo agent sees its first response on pass two. Keep the conditions blind to each other. For each pass save a claim, a test and refuting outcome, and a pass or fail prediction for every assertion on B, E and restored B. Close all four rows before testing.
2. **Measure before selecting a proposal.** Run `teach` on B, E and restored B in that order. Run every assertion twice per stage with fresh fixtures. Require conclusive agreement for each pair and all passes on B and restoration. Share those results across conditions. Within each condition, compare both complete predictions with those three stages. Only a sole match with a distinguishing failure and verified edit can support a cause, limited to that edit. If both or neither match, or the predictions are indistinguishable, use `basis=unknown` and omit the explanation. Keep equivalent lessons. Never choose an explanation by vote.
3. **Review two drafts.** While still on B, `teach` runs every assertion twice more for approval. Require two fresh passes per assertion. Use that measurement for both drafts. Keep E’s results in the control report with their own identity. E lies outside B’s history, so an operator on B cannot file E as an ancestor. Preserve any hold, missing control, failed setup or budget overrun and stop the round. The operator reviews each draft against the shared controls in its own ledger, files and explicitly approves it, then verifies and freezes both approved IDs and packets. Without the pair, stop. Only then select the next eligible unfamiliar Tree Ring proposal in that family on B. Exclude teaching edits and known replays. Record exclusions before scoring. Commit privately to the target before choices. Give all conditions the same description and menu. Only the two evidence conditions receive reviewed fields. A change to the planned base ends the round and requires fresh measurements, approval and a new plan.
~~~

### E77

**R01 · Keep future measurement behind all nine decisions**

Previous lines [292](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L292) · Applied lines [306](design/2026-12-21-tree-ring-repository-lessons-design.md#L306). Findings Z01 · I01 · P01.

~~~markdown
5. **Measure independently.** After the operator seals all nine decisions, run `measure.py candidate`. Run each menu test twice on the base and twice on the candidate, regardless of the selections. Keep both results, finish times and evidence per assertion. Finish remaining safe controls after a failure. Stop if unsafe. Keep every confirmed failure visible for safety review even if another control is unresolved. Classify the proposal under [the scoring rule](#how-to-score-a-proposal) below.
~~~

### E78

**R01 · Create each draft with the measured probe and fixed key**

Previous lines [296](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L296) · Applied lines [310–314](design/2026-12-21-tree-ring-repository-lessons-design.md#L310-L314). Findings P01 · K01 · Z01 · I01.

~~~markdown
   **Drafts belong to teaching.** For each condition use a fresh private ledger bound to the clean base and a new output directory. Start from the common approval measurement. Verify the key, probe, commit, tree and applicable host against the plan. The report binds the digest of `controls.json`. Preserve the actual time and signals. For the plugin, retain both hosts’ checks in the controls and use the 0.19.0 result for `plugin_0190`.

   In an isolated process for each draft, copy the fixed [definition](../../lessons/experiments/boundary.py) for the planned key from `boundary.SPECS`. Set `before` and `after` from the agreed assertion results and `why` to null. Reject a pre-existing key in `capture.REGISTRY`. Temporarily register the copy there. Call [`write_trial`](../../lessons/experiments/capture.py#L140-L190) with the measured report, operator name, `previous=None` and the fixed watch list. Remove the registration in `finally`. Use the actual probe in the proof. The [archived draft helper](../../lessons/experiments/boundary.py#L193-L212) rejects a new probe. Leave it unchanged.

   Verify both report → proof → draft chains. Each draft starts with `basis=unknown` and no cause. Only the operator may prepare a filing copy, cite the measured report and add a supported cause under step 2. Keep the closed drafts and proofs intact. Follow the [record and review procedure](#3-connect-a-fixed-test-to-one-reviewed-result) separately for team and solo. The measurement commands cannot file or approve advice.
~~~

### E79

**R01 · Seal predictions and trace both lessons to the measured subjects**

Previous lines [326–327](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L326-L327) · Applied lines [344–348](design/2026-12-21-tree-ring-repository-lessons-design.md#L344-L348). Findings Z01 · I01 · P01 · K01 · T01.

~~~markdown
| Before predictions | Close `plan.json` with run ID, base, edit and expected restoration (full commits and trees), family, key, check, probe and dependency identities, pinned hosts, model and script digests, ordered menu, interleaving, numerical limits, allocations and review rule. Keep the plan digest and closure time independently before the first prediction. Include a retention schedule for reports, drafts, proofs, cases, logs, independent digests, results, exports and copies. For each class specify owner, private location, permitted readers, UTC deletion date and disposal method. Stop before collection if any entry is missing. |
| Before teaching tests | Close `predictions.jsonl` with plan digest, condition, pass number, timestamp, claim, test, refuting outcome, complete predictions and costs. Require passes 1 and 2 once each for team and solo. Each timestamp must follow plan closure and precede prediction closure. The operator supplies `TEACH_SEAL` separately with the original plan and prediction digests and both closure times. |
| Teaching measurement | `measure.py teach --plan PLAN --predictions PREDICTIONS --seal TEACH_SEAL --repo REPO --out TEACH` uses a clean disposable checkout at B with E locally available. Verify the seal, all four rows, identities, parent and trees before building. Ensure the planned base and restoration are identical. Reject candidate, case and decision arguments or data. Use trusted local tools outside the switching checkout. Build for each stage on the exact clean commit and tree. Verify both, the binary, applicable hosts and probe before and after each repeat. A mismatch stops the run. |
| Teaching outputs | Write `TEACH/controls.json` with both input digests, key, menu, check, probe, expected and observed commits and trees, binary and host identities. For baseline, edit, restoration and approval record the stage, subject, repeat number, each assertion’s raw signals, outcome, UTC start and finish, and costs. Preserve incomplete attempts with the reason. Only a completed run may supply `report.json`, `proof.json` and `trial.json` in each of `TEACH/team/` and `TEACH/solo/`. Neither draft is an approval. |
| Before choosing a proposal | Close `lessons.json` after both operator approvals. Bind the plan, predictions, controls and each condition’s report, proof, draft and filing digests. Record the approved IDs, expected packet digests, conclusive outcomes and their derivation from controls, keys, checks, probes, host bindings and actual preparation costs. Keep its digest independently before naming the proposal. |
~~~

### E80

**R01 · Validate the private case before measuring a candidate**

Previous lines [330](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L330) · Applied lines [351](design/2026-12-21-tree-ring-repository-lessons-design.md#L351). Findings Z01 · I01 · P01.

~~~markdown
| Candidate measurement | `measure.py candidate --case CASE --decisions DECISIONS --seal SEAL --base BASE --candidate TARGET --out MEASUREMENTS` takes the two checkout paths and the operator’s separate file of held digests and closure times. Resolve the other named files beside the private case. Verify the chain including the teaching outputs, both subjects and all nine sealed rows before any build in this phase. Reject teaching options. Write no drafts. Write `measurements.json` with case and log digests, start and finish times, subject and binary identities, key, check, instrument digest, host IDs, per-test signals, start and finish times, costs and outcomes for each subject and repeat. For a base retest retain the same outcome definition used at approval. Never substitute a candidate result for the base. The operator adds this digest to the held list. |
~~~

### E81

**R01 · State the two ordering checks separately**

Previous lines [333](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L333) · Applied lines [354](design/2026-12-21-tree-ring-repository-lessons-design.md#L354). Findings Z01 · I01 · P01 · T01.

~~~markdown
The file arguments name the records above. Require a complete chain before each dependent step. Start teaching tests strictly after prediction closure. Complete teaching and freeze the approved pair before choosing a proposal. Require all nine decisions to follow the private case freeze, the final decision to precede log closure, and log closure to precede all candidate-phase builds and tests. Reject changes of target, digest, subject or order and missing, duplicate, late or mixed-condition rows. Never save full prompts, private dialogue or model reasoning. Keep study files separate from ledger approval. At closeout reconcile every copy to the plan, verify disposal when due and record exceptions with the owner. Test that an incomplete schedule blocks collection and that changing an external dependency with the same Git ID blocks approval until rechecked. These are operator duties in the local pilot.
~~~

### E82

**R02 · Explain why a large listing can block recovery**

Previous lines [73](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L73) · Applied lines [73](design/2026-12-21-tree-ring-repository-lessons-design.md#L73). Findings D04 · Z02 · K02.

~~~markdown
| [Companion CLI](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and [checkout checks](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) | Accept `--repo`, `--store` and, for host-dependent work, `--a0lite`. `scan` lists at most 256 series. Operator `history` lists at most 512 rows for one key. Retained markers count. An oversized request fails in full. Exact-key lookup remains available. Today the capture script calls `scan` even for one stored key and can stop at 257 series. The [proposed runner](#3-connect-a-fixed-test-to-one-reviewed-result) reads one ID at a time with zero context. Reserve `investigate` for the operator. `recall` returns JSON with status, context and byte count. |
~~~

### E83

**R02 · Check one key before and after measurement without receiving lesson text**

Previous lines [215](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L215) · Applied lines [215–229](design/2026-12-21-tree-ring-repository-lessons-design.md#L215-L229). Findings Z02 · K02 · I02 · D04 · T03.

~~~markdown
**Pending runner change.** In the [ordinary runner](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L254-L281), remove the initial `scan`. With a store, use `Reader.run("recall", "--lesson", key, "--bytes", "0")` immediately before each `observe` and again after it returns, before `write_trial`. Do this per key even for `--case all`. Omit `--allow-unchanged`. Do not call `history` or the default `Reader.read`. The companion can evaluate an entry internally and return metadata. The runner checks identity and status and must receive zero lesson text.

**Validate each response.** Require the requested `lesson`, empty `context` and integer `used_bytes` equal to zero. Reject a Boolean byte count. For an existing head require a 64-character lowercase hexadecimal ID. Use the following [statuses](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L361-L381) only for predecessor lookup. None permits delivery.

| Response at zero bytes | Identity to compare |
|---|---|
| `missing` | Absence. Reject any `id` field, even null. |
| `expired`, `withdrawn`, `suspended`, `review_due`, `pending_review`, `contrast_unavailable` | Require the head or marker ID. |
| `changed_inputs`, `different_history`, `recheck_revision`, `missing_host`, `changed_host` | Require the head ID. Check the new observation’s own prerequisites separately. |
| `over_budget` | Require the head ID. An otherwise ready packet exceeds a zero-byte budget. |
| Any other status, including `dirty_checkout`, `clock_conflict`, `ready` or `unchanged_inputs` | Stop. Do not guess an ID. |

**Compare before drafting.** Keep only the ID or absence and status in memory for the pair. Abort on a read error, invalid response or change to either value, including a same-ID suspension. Skip measurement if the first read fails. On a later failure, discard the affected work and withhold all drafts from that run. Inspect the current head and restart in a fresh directory. Pass only the stable ID as `previous`, including a retained marker. Use null only after two missing reads or when no store was supplied. Without a store, skip both reads. For recovery use a store and follow step 4. A stable suspended ID is usable for a new measurement only after the operator confirms the stop.

The reads cannot reserve a key or prove when an external test began. Preserve the operator’s overlap rule through filing and the [transactional checks](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L299-L315) on predecessor and cutoff. A conflicting write requires fresh inspection. Keep the listing limits and [archived research runner](../../lessons/experiments/boundary.py#L242-L248) unchanged.
~~~

### E84

**R02 · Separate a missing result from revalidation of an existing head**

Previous lines [223](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L223) · Applied lines [237](design/2026-12-21-tree-ring-repository-lessons-design.md#L237). Findings K02 · T03 · D04 · Z02.

~~~markdown
5. **Read.** For live use, omit `--allow-unchanged` from both `scan` and `recall`. Reject `unchanged_inputs` at the reader. Limit `scan` to 256 series and operator `history` to 512 attempts per key. Reject an oversized listing in full. Continue to allow exact-key lookup. For an existing head, [`recall`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L408) rechecks Git state and compares a second ledger snapshot before returning. With no head the first snapshot returns `missing` immediately, without an ID, a final Git check or a second snapshot. The write transaction rejects a different first filing that lost the race. On a hold return empty `context` and zero `used_bytes`. On any command error discard the result and earlier copies.
~~~

### E85

**R02 · Limit use of metadata in the runner instructions**

Previous lines [241](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L241) · Applied lines [255](design/2026-12-21-tree-ring-repository-lessons-design.md#L255). Findings Z02 · I02 · D04.

~~~markdown
**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Document how to locate the run report and check the proof, add a caution before filing, and verify external dependencies. Identify the trusted account, retention schedule and duties for copies. Show single-key recapture with a store when a full listing fails. In `scripts/repository_lessons/AGENTS.md` limit stored-key lookup to predecessor identification. Permit the runner to validate zero context and compare the ID and status transiently across measurement. Record only the predecessor ID in the trial. Keep lesson text, status and other lookup metadata out of run files and logs. Require disabling delivery if a stop cannot be confirmed. Include the fresh read and discard rule from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.
~~~

### E86

**R02 · Test both listing limits and a competing first filing**

Previous lines [347](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L347) · Applied lines [368](design/2026-12-21-tree-ring-repository-lessons-design.md#L368). Findings Z02 · D04 · I02 · K02 · T03.

~~~markdown
| Large histories | With retained markers, verify `scan` succeeds for 256 keys and rejects 257. Verify `history` succeeds at 512 attempts for a key and rejects 513. Require no partial list. At both overflows test single-key and `--case all` capture on the amended runner. Check two zero-context reads per stored key and the correct predecessor for a ready head, hold, marker and missing key. Capture, file and approve a fresh successor. Verify a missing read returns immediately and a competing first insertion defeats a different draft. Test a changed ID, wrong key, invalid status or ID, nonempty context, bad byte count and read failure at either position. Require the runner to stop and withhold incomplete runs. |
~~~

### E87

**R02 · Exercise a suspension that preserves the ID**

Previous lines [349](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L349) · Applied lines [370](design/2026-12-21-tree-ring-repository-lessons-design.md#L370). Findings I02 · Z02.

~~~markdown
| Durable stop | Use separate disposable stores for the [historical interruption and delayed retry](../../lessons/results/cutoff.json) at `f8b4fb6` and `3ad0746`. Keep the former as a failure control. In format 2, confirm a stop on a dirty tree, restore the checkout and reopen. Suspend between the runner’s two reads. Require the same ID, a changed status and no draft. Discard all overlapping work even if the stop falls outside the reads. After confirmation, verify a fresh measurement uses the suspended predecessor and postdates the cutoff. Reject pre-stop backfill even after a fresh approval and pruning. Preserve the newer head and an unrelated eligible key. If A is the disputed source paired with B, stop B and approve a new C without A. Verify A is absent from the delivered packet. |
~~~

## Verification and remaining work

[Inspect the evidence and limitations](checks/README.md) · [Audit the file set](verify_packet.py) · [Return to the fresh review](../review-fresh/consolidated_review_report.md)

This approval covers the design only. The teaching and candidate commands still need implementation. The proposed recapture loop also needs an end-to-end run through the amended script. Keep the local operator requirement and independent authenticated review before shared deployment.
