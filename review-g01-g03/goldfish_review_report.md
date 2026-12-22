Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–665 after application)

**Resolved on 22 December 2026 · G01 and G02 together, then G03 · All 30 edits applied**

[Compare all 30 edits](index.html) · [Evidence and reproduction](checks/README.md) · [Approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Combined patch](g01-g03.patch) · [Original review](../review-complete/consolidated_review_report.md)

## Decision

**The author approved both batches in order.** Keep ordinary investigations strict. Use independent evidence to review the teaching reversal on its actual base. Keep both conditions private until the common review passes. When a lesson expires or is withdrawn, verify the cutoff before allowing a new measurement.

| Order | Decision | What it changes |
|---|---|---|
| 1 · G01 and G02 | [14 edits, E236–E249](#e236) · [After G02](after-g02/2026-12-21-tree-ring-repository-lessons-design.md) · [Patch](g01-g02.patch) | On the same worktree, finish team E → B and then solo E → B. Verify both IDs from private history and the exact reviewed change. Close both charges and common review before selecting work. |
| 2 · G03 | [16 edits, E250–E265](#e250) · [After G03](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Incremental patch](g03-after-g02.patch) | Keep retained attempts on the suspension path. Add operator-only cutoff inspection and conditional advancement for expired or withdrawn heads. Resolve unexpected loss before proceeding. |

**Evidence boundary.** Both stores reached `ready` on B in a controlled replay. A subsequent source change still blocked the pair. The [marker commands](checks/README.md#terminal-markers) ran only in a disposable prototype. They require the amended client and private operator receipts. No agent chose an unfamiliar task, no learning benefit was measured and no shared deployment is authorized.

**Disposition.** The author accepted 30 edits for nine **PROPOSE FIX** findings, including four Blocker and five Major ratings. None were contested, escalated, declined or left unresolved in this batch. Each edit appears once. The remaining [18 actions](../review-complete/consolidated_review_report.md#reading-the-priorities) cover 44 findings. G04 is next.

The original [621-line input](../review-evidence/after-r14/2026-12-21-tree-ring-repository-lessons-design.md) and [pre-approval records](before-approval.zip) preserve the review. The intermediate copy contains E236–E249. The applied design also contains E250–E265. Reviewer titles, rationales and line references retain their original meaning.

## Prioritized Findings & AI Suggestions

### M01 · G01 · The required investigation fails on the study’s restored base [`egm-zoom-out`] - Severity: Blocker

* **Affected Scope:** [257](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L257) (3. Connect a fixed test to one reviewed result) · [269](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L269) (File and approve one observation) · [284–291](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L284-L291) (File and approve one observation) · [385–387](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L385-L387) (6. Test whether the next agent chooses a better check) · [467–470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470) (Filing the teaching pair) · [480](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L480) (Verify the assigned evidence) · [604](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L604) (How to test an amended build)
* **Discrepancy Description:** The required investigation fails on the study’s restored base
* **Rationale:** [Stage 8 · M01](../review-complete/intermediate_zoom_out_report.md#L9)

  > Every eligible teaching pair starts with a failure on E, a child of B, followed by a success on the original B. The operator procedure requires `investigate` before approval and instructs the operator to stop on an error. The pending B filing and retained E predecessor qualify as a reversal. The command then asks Git for the changed files. That operation requires both revisions to be ancestors of the current checkout. E cannot be an ancestor of its sole parent B. This blocks both study approvals even though the ledger can approve the valid contrast.
  >
  > Use the comparison already returned by the pending `recall` and the independently verified B–E change and control records for this study case. Reserve `investigate` for histories it supports. Keep approval on the original clean B. Exercise the complete operator sequence with E as a child and B as the actual checkout. The amended handoff example restores the code in another child and calls approval directly, so it cannot catch this conflict.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The changed-file check in [`Repo::changes`](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L222-L226) requires both commits in the current history. The [ancestry control](../review-complete/checks/ancestry.json) passed only on a descendant with B’s tree. Using it would change the tested revision. On the [actual Writer edit](checks/README.md#original-base), the ordinary command stopped in both controls. The alternative was chosen before recording in fresh ledgers and succeeded on B itself.
* ***Proposed Edit:***
  * Location: [129](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L129) · [257](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L257) · [269](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L269) · [387](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L387) · [467](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467) · [469](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L469) · [470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L470) · [471](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L471) · [478](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L478) · [479](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L479) · [480](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L480) · [604](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L604)
  * Change: Apply the exact replacement blocks [E236](#e236) · [E237](#e237) · [E238](#e238) · [E239](#e239) · [E240](#e240) · [E241](#e241) · [E242](#e242) · [E243](#e243) · [E244](#e244) · [E245](#e245) · [E246](#e246) · [E249](#e249).

### K01 · G01 · Investigation fails on the required original base [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [257](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L257) (3. Connect a fixed test to one reviewed result) · [269](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L269) (File and approve one observation) · [284–289](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L284-L289) (File and approve one observation) · [467–470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470) (Filing the teaching pair)
* **Discrepancy Description:** Investigation fails on the required original base
* **Rationale:** [Stage 9 · K01](../review-complete/implementation_readiness_report.md#L91)

  > The procedure requires `investigate` and a stop on error. E is a child of B. When the opposite result is filed on B with the same check and probe, the core identifies a reversal. The CLI asks Git for changes. Its history check rejects E on B. Neither store can reach approval by following the instructions.
  >
  > Specify a teaching-only investigation using the verified B and E objects. Explicitly account for this ancestry refusal and require exact approval and strict recall on B. Test both the refusal and the successful pair in each store.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The pending [CLI response](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L188-L225) reports `reversed` without the previous ID. [Private history](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L459-L474) supplies the two rows. The operator can independently reconstruct the IDs and verify both raw Git objects, the full change, reports and proof chain before explicit approval. [Changing the expected parent, mode, report or either ID](checks/paired.json) blocked the pair. The procedure never continues from a failed ordinary investigation.
* ***Proposed Edit:***
  * Location: [129](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L129) · [257](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L257) · [269](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L269) · [387](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L387) · [467](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467) · [469](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L469) · [470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L470) · [471](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L471) · [478](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L478) · [479](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L479) · [480](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L480) · [604](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L604)
  * Change: Apply the exact replacement blocks [E236](#e236) · [E237](#e237) · [E238](#e238) · [E239](#e239) · [E240](#e240) · [E241](#e241) · [E242](#e242) · [E243](#e243) · [E244](#e244) · [E245](#e245) · [E246](#e246) · [E249](#e249).

### P01 · G02 · The two checkout visits cannot be charged as written [`egm-implementation-readiness`] - Severity: Blocker

* **Affected Scope:** [467–470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470) (Filing the teaching pair) · [506–513](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L506-L513) (How to count the work) · [544](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L544) (Round files and commands) · [556](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L556) (Round files and commands)
* **Discrepancy Description:** The two checkout visits cannot be charged as written
* **Rationale:** [Stage 9 · P01](../review-complete/implementation_readiness_report.md#L9)

  > Each store gets one `filing_cost` with one start and finish. Both E filings must finish before either B filing. The two intervals must therefore overlap, but the charge record requires serial work and elapsed time for the full interval.
  >
  > Keep version 1 by completing the team’s E→B visit, then the solo E→B visit. Restore B even on error. Record physical times, require disjoint charges and verify the costs after a stop between stores.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** One charge per store must include every switch, confirmation and cleanup step. [Both readers](../review-complete/checks/filing.json) rejected all four schedules that file both E entries first. In the [measured sequence](checks/README.md#filing-order-and-costs), the team’s 554 ms, solo’s 716 ms and the common review’s 203 ms occupied three strictly separated intervals. A stop between stores incurred 690 ms for the team visit and no solo filing.
* ***Proposed Edit:***
  * Location: [387](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L387) · [467](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467) · [469](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L469) · [470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L470) · [471](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L471) · [510](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L510) · [556](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L556) · [604](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L604)
  * Change: Apply the exact replacement blocks [E239](#e239) · [E240](#e240) · [E241](#e241) · [E242](#e242) · [E243](#e243) · [E247](#e247) · [E248](#e248) · [E249](#e249).

### K02 · G03 · Recovery requires a suspension unavailable for some heads [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) (2. Isolate the feature and define a valid attempt) · [242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L242) (3. Connect a fixed test to one reviewed result) · [247](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L247) (3. Connect a fixed test to one reviewed result) · [251](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L251) (3. Connect a fixed test to one reviewed result) · [256–264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L256-L264) (3. Connect a fixed test to one reviewed result) · [594](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L594) (How to test an amended build)
* **Discrepancy Description:** Recovery requires a suspension unavailable for some heads
* **Rationale:** [Stage 9 · K02](../review-complete/implementation_readiness_report.md#L101)

  > An expired entry, pruned expiry or withdrawn series can supply a predecessor ID. The CLI cannot confirm suspension without a retained entry. A risky retest can remain paused indefinitely despite the operator having the correct ID.
  >
  > Separate retained heads, terminal markers and unexpectedly missing heads. Specify independent incident and cutoff evidence for fresh measurement, including the response to lost evidence. Test both forms of expiry, withdrawal and expiry following suspension. Keep destructive withdrawal deliberate.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** [Decoding an expiry](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L126-L148) hides the body before cleanup. [Suspension](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L341-L356) requires it. [The original control](../review-complete/checks/containment.json) confirmed the refusal even though the marker could name a successor. The proposal keeps the key closed until an independent record accounts for the old cutoff and a separate transaction establishes the new one. The amended commands remain a proposal.
* ***Proposed Edit:***
  * Location: [109](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L109) · [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) · [184](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L184) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) · [241–242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L242) · [247](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L247) · [258](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258) · [262](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L262) · [264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) · [322](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L322) · [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598) · [617](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L617)
  * Change: Apply the exact replacement blocks [E251](#e251) · [E252](#e252) · [E254](#e254) · [E255](#e255) · [E256](#e256) · [E257](#e257) · [E259](#e259) · [E260](#e260) · [E261](#e261) · [E262](#e262) · [E264](#e264) · [E265](#e265).

### K09 · G02 · The two checkout visits conflict with the filing intervals [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [467–470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470) (Filing the teaching pair) · [506–513](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L506-L513) (How to count the work) · [544](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L544) (Round files and commands) · [556](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L556) (Round files and commands)
* **Discrepancy Description:** The two checkout visits conflict with the filing intervals
* **Rationale:** [Stage 9 · K09](../review-complete/implementation_readiness_report.md#L171)

  > Each condition pays for its own filing. With both E filings first and both B filings second, a single timed interval per condition will overlap the other interval. The existing reader charges team then solo before common review.
  >
  > Use contiguous filing per condition or version the format and reader to accept separate E and B charges. Check the physical schedule and both caps with a complete two-store example.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [version 1 reader](../review-r07/checks/read.py#L408-L414) charges team, solo and common review in that order. Serial visits in the reverse order also fail. With the observed spans inside an otherwise fictional round, Python and JavaScript [accepted a 963 ms common limit](checks/charges.json), excluded 962 ms and rejected a shared endpoint. The independent interruption check kept a single terminal entry on retry and no proposal. These limits test arithmetic. Production capacity remains unmeasured.
* ***Proposed Edit:***
  * Location: [387](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L387) · [467](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467) · [469](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L469) · [470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L470) · [471](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L471) · [510](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L510) · [556](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L556) · [604](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L604)
  * Change: Apply the exact replacement blocks [E239](#e239) · [E240](#e240) · [E241](#e241) · [E242](#e242) · [E243](#e243) · [E247](#e247) · [E248](#e248) · [E249](#e249).

### Z01 · G03 · Recovery can demand an impossible suspension [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) (When can a teammate use a lesson?) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) (2. Isolate the feature and define a valid attempt) · [242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L242) (3. Connect a fixed test to one reviewed result) · [247](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L247) (3. Connect a fixed test to one reviewed result) · [258–264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264) (3. Connect a fixed test to one reviewed result) · [597–598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L597-L598) (How to test an amended build)
* **Discrepancy Description:** Recovery can demand an impossible suspension
* **Rationale:** [Stage 5 · Z01](../review-complete/zoom_out_report.md#L11)

  > Step 4 requires a confirmed `suspended` result for every existing head before a risky recheck. An expired or withdrawn head still has an ID, but the store returns no entry, even before an expired body is pruned. Suspension requires that entry. Retrying cannot satisfy the procedure. This can also strand an incident if a previously suspended entry expires while work is paused.
  >
  > Use the existing distinction between a retained attempt and a marker. Require confirmed suspension for retained attempts. For a verified expired or withdrawn marker, keep delivery closed, reconcile the marker and any existing cutoff against the incident record, then permit only a fresh authorized measurement naming that marker. An unexpected disappearance or unverifiable stop stays closed. Test a risky recheck starting from each marker and a restart after a suspended body expires.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** [Time status](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L329-L343) gives expiry priority over suspension. The [pilot trace](../review-complete/checks/containment.json) shows a successful stop, an expired confirmation read and a rejected retry. Backfill was still refused. The operator needs the original request and a separate cutoff check. Missing evidence leaves the incident open. A later marker confirmation cannot establish the order of the earlier stop.
* ***Proposed Edit:***
  * Location: [37–38](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L37-L38) · [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) · [142](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L142) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) · [241–242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L242) · [247](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L247) · [258](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258) · [262](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L262) · [264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) · [322](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L322) · [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598)
  * Change: Apply the exact replacement blocks [E250](#e250) · [E252](#e252) · [E253](#e253) · [E255](#e255) · [E256](#e256) · [E257](#e257) · [E259](#e259) · [E260](#e260) · [E261](#e261) · [E262](#e262) · [E264](#e264).

### I01 · G03 · Containment and recovery depend on a retained evidence body [`egm-inventive-catalyst`] - Severity: Major

* **Affected Scope:** [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) (When can a teammate use a lesson?) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) (2. Isolate the feature and define a valid attempt) · [242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L242) (3. Connect a fixed test to one reviewed result) · [258–264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Containment and recovery depend on a retained evidence body
* **Rationale:** [Stage 5 · I01](../review-complete/zoom_out_report.md#L59)

  > **False compromise.** The procedure requires `suspended` for every existing head before a risky retest. Expired and withdrawn heads remain valid predecessors, yet neither can reach that status. SQLite returns no entry for either, even before pruning an expired body, and `suspend` requires a retained entry. Expiry also takes precedence over suspension. A head that expires between suspension and confirmation can stall recovery indefinitely.
  >
  > **Proposed resolution.** Separate verification of a durable stop from access to the evidence body. Define a terminal-marker branch that verifies the exact store, key, ID, state and zero bytes. Where an incident requires a new cutoff, advance and verify it transactionally against that marker without restoring evidence or withdrawing the whole history. Require a fresh measurement after confirmation and explicit approval. Test expiry before suspension, expiry during confirmation, pruning, withdrawal and a competing successor.
  >
  > **Secondary liabilities.** A separate cutoff operation needs retry and clock-rollback rules, an operator receipt and tests for races with pruning and recording. It must prevent an expired but unpruned body from becoming usable after a clock correction.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** An expired but unpruned approved body can become visible after a clock correction. The [prototype](checks/marker-prototype.diff) checked a past instant before and after installing the cutoff, reopened the store and required the original body to remain byte-identical. It also raced the update against a successor, a second cutoff and pruning. [The tests](checks/rust-tests.json) depend on the amended client and one trusted operator. Earlier readers do not enforce this guard.
* ***Proposed Edit:***
  * Location: [109](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L109) · [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) · [184](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L184) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) · [249](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L249) · [258](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258) · [262](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L262) · [264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) · [434](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L434) · [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598) · [617](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L617)
  * Change: Apply the exact replacement blocks [E251](#e251) · [E252](#e252) · [E254](#e254) · [E255](#e255) · [E258](#e258) · [E259](#e259) · [E260](#e260) · [E261](#e261) · [E263](#e263) · [E264](#e264) · [E265](#e265).

### D02 · G03 · Mandatory suspension has no recovery path for an expired head [`egm-design`] - Severity: Major

* **Affected Scope:** [37–38](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L37-L38) (Goals) · [109](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L109) (What earns a ring) · [123–127](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L127) (When can a teammate use a lesson?) · [142](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L142) (When the team interrupts routine work)
* **Discrepancy Description:** Mandatory suspension has no recovery path for an expired head
* **Rationale:** [Stage 7 · D02](../review-complete/critic_report.md#L19)

  > The procedure requires a fresh read showing `suspended` on the expected ID before changing a check or running a risky retest. Once the head expires, the ledger cannot produce that confirmation, even before pruning. A trusted operator following the instructions must either leave the pause in force indefinitely or improvise a way around the gate. Expiry by itself also creates no new stop cutoff.
  >
  > Distinguish retained heads from expired and withdrawn markers. Specify what the operator must confirm before proceeding when suspension is impossible, how the new measurement must postdate containment, and which predecessor to use. Make the data loss from withdrawal explicit. Exercise expiry both before and after pruning.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** [Withdrawal](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L476-L496) removes the entire series and creates a new ID. Expiry merely hides the body. The [operator exercises](checks/markers.json) retained the correct existing marker in both situations, rejected pre-cutoff evidence and required fresh approval. Keeping a minimal private receipt preserves the recovery evidence without copying lesson text.
* ***Proposed Edit:***
  * Location: [37–38](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L37-L38) · [109](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L109) · [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) · [142](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L142) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) · [258](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258) · [262](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L262) · [264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) · [322](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L322) · [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598)
  * Change: Apply the exact replacement blocks [E250](#e250) · [E251](#e251) · [E252](#e252) · [E253](#e253) · [E255](#e255) · [E259](#e259) · [E260](#e260) · [E261](#e261) · [E262](#e262) · [E264](#e264).

### P07 · G03 · Expired and withdrawn heads lack a containment procedure [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) (2. Isolate the feature and define a valid attempt) · [241–249](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L249) (3. Connect a fixed test to one reviewed result) · [258–264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264) (3. Connect a fixed test to one reviewed result) · [594](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L594) (How to test an amended build) · [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598) (How to test an amended build)
* **Discrepancy Description:** Expired and withdrawn heads lack a containment procedure
* **Rationale:** [Stage 9 · P07](../review-complete/implementation_readiness_report.md#L69)

  > The runner accepts marker IDs but step 4 requires every existing head to confirm `suspended`. SQLite cannot suspend an entry whose lookup yields only a marker, including an unpruned expiry.
  >
  > Describe how to verify each marker, resolve any earlier incident and cutoff and permit a new measurement while delivery stays closed. Test expired, pruned, withdrawn and concurrently superseded heads. None proves successful suspension.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The runner can receive identical ID and status before and after a measurement even when a stop advanced the cutoff in between. [The same-ID control](checks/README.md#terminal-markers) caught that change with an independent read and withheld the filing. A changed head, wrong store or missing intent also stayed closed. This check belongs to the operator. The ordinary runner still sees only the minimum predecessor data.
* ***Proposed Edit:***
  * Location: [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) · [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) · [241–242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L242) · [247](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L247) · [249](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L249) · [258](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258) · [262](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L262) · [264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) · [434](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L434) · [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598)
  * Change: Apply the exact replacement blocks [E252](#e252) · [E255](#e255) · [E256](#e256) · [E257](#e257) · [E258](#e258) · [E259](#e259) · [E260](#e260) · [E261](#e261) · [E263](#e263) · [E264](#e264).

## Exact replacements

Each block replaces the indicated original lines. The two patches apply in sequence. The combined patch produces the same result from the original. The separate prototype diff is experimental and was never applied to Tree Ring itself.

## G01 and G02 · Review the reversal and account for both filings

### E236

**State the ancestry limit** · M01, K01

Replace [129](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L129) under “When can a teammate use a lesson?”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L130-L130).

````markdown
`investigate` compares consecutive attempts. Its [changed-file check](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L218-L231) requires both revisions in the checkout history. For a teaching edit followed by its parent, use the [teaching procedure](#filing-the-teaching-pair) from the outset. A change of check name or implementation digest starts a new baseline. Opposite conclusive outcomes on the same check establish a reversal. A different measurement with the same outcome is recorded separately.
````

### E237

**Select the investigation before filing** · M01, K01

Replace [257](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L257) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L274-L274).

````markdown
3. **Compare and approve.** Use `investigate` for ordinary consecutive measurements. For the planned child-to-parent teaching pair only, follow [the separate investigation](#filing-the-teaching-pair). All proof, dependency, clock and human review checks still apply. Test each proposed cause. A new check name or digest starts a baseline. On the exact tested clean checkout, verify the relevant external dependency versions, configuration and service state against the run record. If a material dependency is unknown or changed, withhold approval and follow step 4 before remeasurement. Review the proof, limits and caution. A filed failure without guidance needs a successor naming its ID before it can supply advice. For a text-only correction preserve the proof, observation time and both original day counts. Recheck the original deadlines at approval. An inconclusive result needs a fresh measurement. Use the [full approval command](#file-and-approve-one-observation) only for a conclusive finding with guidance. Supply the exact ID of the filing you inspected. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. The [approval command](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L348-L378) receives only the head proof. The operator must independently resolve and check the comparison before approving the pair. Confirm `ready` and the approved ID on a fresh recall before delivery.
````

### E238

**Keep ordinary failures terminal** · M01, K01

Replace [269](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L269) under “File and approve one observation”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L296-L296).

````markdown
**One ordinary observation.** Run one block at a time as the trusted local operator. Stop on any error or unexpected result. These examples assume an initialized private store. Set `TRM_LEDGER` to the companion executable, `TRM_REPO` to the tested checkout and `TRM_STORE` to its store. Use absolute paths. For host evidence set `TRM_HOST` to the measured a0lite checkout. Otherwise leave it unset for this filing. Rebuild the array if any path changes. For a [teaching pair](#filing-the-teaching-pair), reuse the array setup below and follow that procedure before running any filing command. Never switch procedures after a refusal.
````

### E239

**Freeze the two conditions together** · M01, K01, P01, K09

Replace [387](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L387) under “6. Test whether the next agent chooses a better check”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L414-L414).

````markdown
3. **Approve two comparisons.** While still on B, `teach` runs every assertion twice more for approval. Require two fresh passes per assertion. Use that measurement for both current drafts. Keep E’s failure and identity separate. For a hold during preparation, missing control, failed setup, overrun or unproved compliance, [close the interruption](#how-to-report-an-interrupted-round) with the incurred costs. Leave the proposal ID null before case closure. The operator completes the [team filing and then the solo filing](#filing-the-teaching-pair). Require two approved B heads, each with its designated E comparison. Verify the common facts and preparation limits. Require the verified `03-lessons` seal for both packets before naming a proposal. Only then select the next eligible unfamiliar Tree Ring proposal in that family on B. Exclude teaching edits and known replays. Record exclusions before scoring. Commit privately to the target before choices. Give all conditions the same description and menu. Only the two evidence conditions receive reviewed fields. A change to the planned base ends the round and requires fresh measurements, approval and a new plan.
````

### E240

**Set the single allowed schedule** · M01, K01, P01, K09

Replace [467](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L467) under “Filing the teaching pair”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L494-L496).

````markdown
When reviewing the plan, pin the full unfiltered B–E change independently using the Git checks in step 3. Use one clean worktree path and two distinct, fresh, owner-only ledgers. Assign each to its condition. Exclude other writers and keep all agent reads disabled. With the four teaching stages complete and `controls.json` closed, start on B. Complete **team E → B**, then **solo E → B**, then perform the common review. Start and finish each visit on the original B. Use the same measured files and deadlines throughout. Run no new test during filing.

**Why the teaching investigation differs.** E must have B as its only parent. On B, `investigate` [refuses this reversal](../../review-complete/checks/README.md#why-the-study-stops-at-the-restored-base) because E lies outside B’s history. Do not invoke that command in this study. Choose this procedure in the plan. An actual command error always stops the round. A later commit that restores B’s files is ineligible.
````

### E241

**File one historical attempt and restore the worktree** · M01, K01, P01, K09

Replace [469](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L469) under “Filing the teaching pair”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L498-L501).

````markdown
**Repeat steps 1–4 for one store at a time.** Use the [operator’s array](#file-and-approve-one-observation) with the assigned store, repository and applicable host. Rebuild the array for the second store. Run commands separately and check every result. Use strict reads without `--allow-unchanged`.

1. **Start on B.** Reserve one `filing_cost` ID for this store before its first check or switch. Require a clean B, the assigned empty ledger and a strict `missing` read for the planned key. Check the pinned commits, trees and reviewed change. Verify the assigned E files, original clocks and closed controls. The [companion](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L328-L338) refuses to record E from B.
2. **File at E and return to B.** Switch to clean E. Save and hash the E filing copy with its neutral source, `previous=null` and no guidance. Run `"${lesson[@]}" record --proof "$E_PROOF" < "$E_FILING"` and bind its full `E_ID` to this store. Require `recall --lesson "$KEY"` to return the same key and ID, `tested=checkout=E`, `code_status=ready`, `comparison=first`, `pending_review`, empty context and zero bytes. Never approve E. In cleanup, including after failure, restore and verify the original clean B commit and tree. Do not discard unexpected changes. If restoration cannot be verified, quarantine the worktree and stop.
````

### E242

**Investigate, approve and charge the pair on B** · M01, K01, P01, K09

Replace [470](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L470) under “Filing the teaching pair”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L502-L510).

````markdown
3. **File and investigate on B.** Verify the B approval measurement. Give its filing copy the neutral B reference and `previous=E_ID` from this store. Save and hash it. Run `"${lesson[@]}" record --proof "$B_PROOF" < "$B_FILING"`. Require a distinct full `B_ID`. Repeat the strict pending check for B with `tested=checkout=B` and `comparison=reversed`. That result omits the previous ID. Before approval the operator must perform all three checks below.
   - Run `"${lesson[@]}" history --lesson "$KEY"` privately. Require `operator_only=true` and exactly two attempts, B then E. Match both row and entry IDs, key, filing order, B’s predecessor and E’s null predecessor. Require both bodies, no approval or suspension and `time_status=ready` on both. This field checks time only. Keep history out of reader inputs.
   - [Verify both sources](#verify-the-assigned-evidence) against their saved bytes and history entries. Recompute both IDs. Check that both trials share the check, probe and applicable host. Verify the earlier conclusive failure on E, the later success on B, both original schedules, the dependencies and the controls for any cause. Reject an intervening filing or a changed observation.
   - Verify the raw Git objects without replacements. Match both full commits and trees to the plan. Inspect `git --no-replace-objects cat-file commit "$E"` for exactly one parent, B. Compare the complete output of `git --no-replace-objects diff-tree -r --raw --no-commit-id --no-abbrev --no-ext-diff --no-textconv --no-renames -z "$B" "$E" --` in the assigned checkout with the independently reviewed change. Match every path, change type, mode and old and new object ID. Preserve NUL delimiters. Do not filter by watched paths or require E in B’s history.
4. **Pause for the operator.** Recheck the unchanged pending head, clean B, dependencies and both clocks. After explicit review of the evidence and B guidance, use `"${lesson[@]}" approve --lesson "$KEY" --expected "$B_ID" --contrast "$E_ID" --by "$REVIEWER" --proof "$B_PROOF"`. Require the B acknowledgement and a fresh strict `ready` read. Validate B as current and E only as `historical_contrast_only`, including both assigned IDs, revisions, original dates, opposite outcomes and the B procedure. Finish this store’s charge after verification and cleanup. Its approval alone never opens a reader.

**Review both stores together.** On clean B, charge the common review separately. Reopen both pairs and all assigned sources, recheck both schedules for each pair and compare the common observations and B procedure with the original reports. Require identical formatted facts before explanations. Check both caps, close the lookup and packets and verify `03-lessons` before choosing a proposal. Leave each delivery subject to its own evidence gates.

**Stop on any error, interruption or mismatch.** Restore B safely and account for the work through cleanup. Keep partial approvals private. Close admissions to this run and [record one interruption](#how-to-report-an-interrupted-round) with the actual reason, last verified seal, original charge IDs, partial work and unknowns. If filing stopped before `03-lessons`, retain `last=teach` for a verified `02-teach` and `proposal=null`. Never invent a second visit, finish a failed round on retry or substitute one store for the other.
````

### E243

**Keep selection behind the study gates** · M01, K01, P01, K09

Replace [471](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L471) under “Filing the teaching pair”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L511-L511).

````markdown
**Read by purpose.** At an eligible decision, give the assigned pair to the test selector, which may release only a test ID or abstain. A test choice recommends what to run. It cannot establish that the test failed on B. For a factual request about one revision, validate the whole packet first and then use the [direct field selector](../../lessons/experiments/quote_reader.py#L25-L90) for that period only. Return the exact attributed observation, or both labelled observations for an explicit comparison. If the time reference is unclear, ask which revision is meant. Do not let the selector write a new finding.
````

### E244

**Use independent assignments before the lookup exists** · M01, K01

Replace [478](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L478) under “Verify the assigned evidence”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L518-L518).

````markdown
2. **Open only operator-selected files.** During filing and common review use the operator’s private assignments and pinned digests. At closure compare the complete lookup to those assignments and pin its digest independently. From then on verify the lookup against that digest. Resolve its relative members beneath the assigned owner-only root. Reject absolute paths, traversal, links, aliases, absent files and unstable reads. A declared shared E file may be referenced by both assignments. Never derive locations from packet text, candidates, agents or model output. Expose only the neutral reference to the reader.
````

### E245

**Bind the exact filing bytes before approval** · M01, K01

Replace [479](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L479) under “Verify the assigned evidence”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L519-L519).

````markdown
3. **Check bytes before interpreting them.** Before recording, save each finished filing copy, pin its digest and send those exact bytes on standard input. For each role, reopen and hash the report, proof, draft, filing and required controls from stable file handles. Parse the exact bytes just hashed. Compare each SHA-256 with the operator’s original. Require the report hash to equal `proof.report` and the proof hash to equal `draft.receipt`, the filing’s `receipt` and, once available, that role’s returned `receipt`. After approval hash the validated `context` string as UTF-8 with no added newline. At freeze retain this digest per condition. At delivery require that frozen value. Never substitute reconstructed JSON or a replacement file’s own digest.
````

### E246

**Verify preapproval evidence without a future packet** · M01, K01

Replace [480](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L480) under “Verify the assigned evidence”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L520-L520).

````markdown
4. **Check identity and meaning.** Require the original plan and implementation digests, including dependencies. Match both `proof.probe` and `report.probe` to the planned probe. Compare key (`report.case`), check, full revision, tree, binary, applicable host or null and UTC observation instant across the records that carry them. Compare `proof.inputs` to the watched manifest measured at that source’s revision. Check the earlier tree through its pinned Git objects without switching away from B during investigation or delivery. For each stage, verify the closed controls and recompute the outcome from the required raw repeats. Match the derived result code to `report.observed`, `proof.measurement` and the stored measurement when recorded. Check the returned `measurement` once a packet exists. Check `report.ok` and the filed outcome against that verdict. Check the pending trial against the saved filing and its stored inputs, probe and measurement against the proof. In an approved packet `observed` is prose. Match it, the procedure, reference, explanation and attribution to the reviewed filing. Confirm the allowed draft edits and the observation ID. Neither matching bytes nor agreement between agents establishes cause.
````

### E247

**Count every filing interval exactly once** · P01, K09

Replace [510](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L510) under “How to count the work”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L550-L550).

````markdown
| Preparation, two conditions | Both prediction passes and one continuous `filing_cost` per store, including both switches, source checks, operator review, approval, reads and cleanup | Setup, 24 teaching executions and the separate common review in `lessons.shared` |
````

### E248

**Order physical times and record closure** · P01, K09

Replace [556](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L556) under “Round files and commands”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L596-L596).

````markdown
| `03-lessons` · Before choosing a proposal | Use [one serial order](#filing-the-teaching-pair). Close `controls.json` before the team filing starts. Finish team before solo starts and solo before the common review starts. Finish all review charges before closing `sources.json`, then close `lessons.json`. Require strict separation on the physical UTC clock. Use distinct reserved IDs and record each full interval from start through finish and round its elapsed milliseconds up once. Bind plan, predictions, controls and lookup. For each ledger bind both source IDs, report, proof, draft and filing digests, original deadlines, source references, check, probe, host, revision, conclusive outcome and its derivation. Include the expected packet digest per condition, a shared digest over the identical formatted facts before any explanation, a separate filing charge per condition and common review charges. Verify the exact pair in each store using the [source check](#verify-the-assigned-evidence). For every resource and each arm require `2 × private + shared ≤ 2 × cap`, even on interruption. Seal `controls.json`, `sources.json` and `lessons.json` in that order. Keep `SOURCES` private. Exclude physical paths from the reader’s packet. Freeze the digest before naming a proposal. |
````

### E249

**Exercise valid and interrupted paths** · M01, K01, P01, K09

Replace [604](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L604) under “How to test an amended build”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L646-L648).

````markdown
| Teaching pair | Reproduce the known writer edit in disposable ledgers with agreeing predictions. Require `basis=unknown` and no `why`. Verify the same failed `explicit` assertion and revision E, passing B result and B procedure in both conditions. Check both exact period quotes independently. A test choice must never be returned as a current observation. Reject filing E from B. Test a missing failure before proposal selection, loss of the comparison between turns and after dispatch, mismatched common text, 6,000 versus 6,001 packet bytes and 2,047 versus 2,048 formatted input tokens plus a reply token. Preserve the assigned slot and actual exposure. Require zero ledger reads in the no-record arm. |
| Teaching investigation | Use the [disposable Writer replay](../../review-g01-g03/checks/README.md#original-base). In separate controls require `investigate` to refuse on B in both ledgers and stop there. In new ledgers require both ordered visits to reach explicit contrast approval and an exact strict pair on B itself. A descendant with identical files cannot replace B. Withhold both packets on a wrong parent, changed diff, altered report, wrong ID, wrong predecessor, extra entry, missed deadline or changed source during common review. |
| Filing costs | Check [all six schedules](../../review-complete/checks/README.md#which-filing-order-can-be-charged) with both version 1 readers. Require only team E → B followed by solo E → B. Verify time receipts, distinct charges and both caps at the limit and one unit over. Interrupt at each E, between stores and in common review. Require restored B or quarantine, charged partial work including cleanup, no unstarted visit, one interruption even on retry, no proposal or selector call and no lessons seal. |
````

## G03 · Contain an expired or withdrawn head

### E250

**Define recovery even when only an ID remains** · D02, Z01

Replace [37–38](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L37-L38) under “Goals”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L37-L38).

````markdown
| Know when advice no longer applies | Withhold guidance on an untested revision or mismatched host. A changed file calls for a recheck. Before changing a check or running a risky retest, block delivery and confirm [containment](#when-can-a-teammate-use-a-lesson) for each affected key. A changed check starts a new baseline. Only opposite conclusive outcomes from the same version of a check establish a reversal. A setup error supplies no result. |
| Recover safely after a stop | Exercise a retained head, an expired head before and after pruning, and a withdrawal. Restart, roll back the checkout and try to resubmit old evidence after a fresh approval. The stopped advice must remain unavailable. An unrelated key may remain usable only if delivery is isolated and that key passes its own checks. Otherwise pause all delivery until containment is confirmed. |
````

### E251

**Preserve a small private record of each stop** · D02, K02, I01

Replace [109](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L109) under “What earns a ring”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L109-L110).

````markdown
| Trial body and review | The operator’s [owner-only store](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) binds `repository-lessons.sqlite` to one worktree outside both checkouts. Keep measurement and filing times distinct. | At review due, withhold evidence. At expiry, the body can be removed with `prune --apply`. The ledger evaluates the windows on that trial. The operator checks both dates against the original schedule for the measurement. A separately authorized `withdraw` removes the entire series and creates a new ID. Preserve minimal identifiers and stop cutoffs while the ledger exists. |
| Stop requests and receipts | Keep durable, owner-only incident notes outside the ledger and runner. Bind the store and checkout, key, expected ID and state, incident, operator, reason, pause, prior cutoff, requested action, outcome and confirmation time. Retain original UTC precision. Include no lesson text. | Keep the minimum audit trail through restarts, expiry and pruning while the ledger exists. Protect and retire its copies with the ledger. If the record is missing or uncertain, keep the affected key closed. |
````

### E252

**Separate retained, terminal and missing heads** · K02, Z01, I01, D02, P07

Replace [123–125](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125) under “When can a teammate use a lesson?”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L124-L126).

````markdown
| A contradiction, safety concern, unverified dependency, planned check change or risky retest | Stop new deliveries, end affected sessions and discard outstanding responses. Pause all local lesson delivery if isolation is uncertain. Follow [step 4](#3-connect-a-fixed-test-to-one-reviewed-result) for each affected store and key. | A retained attempt needs confirmed suspension. An expired or withdrawn marker needs verified identity and a durable cutoff for this incident. Both require a fresh read with empty `context` and integer `used_bytes=0`. A failed command can leave advice `ready`. |
| A committed stop | The checkout returns to its original revision or a stopped body expires | Preserve the stop across restart. Expiry can hide the suspension. Reconcile the marker against the incident record. A missing known head, changed ID or unexplained cutoff keeps the key closed. |
| The operator has confirmed the stop and discarded overlapping work | Authorize a new capture strictly after confirmation and the cutoff. Name the confirmed suspended or terminal ID as the first predecessor. [Prepare the filing copy](#what-earns-a-ring) for the measured outcome. | On the tested checkout and applicable host, confirm the new ID, `pending_review` and zero usable bytes. Keep delivery paused. Only a conclusive result with guidance can proceed to [review and approval](#file-and-approve-one-observation). Require `ready` for that exact approved ID on a fresh read before use. |
````

### E253

**Keep team investigation behind the same check** · D02, Z01

Replace [142](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L142) under “When the team interrupts routine work”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L143-L143).

````markdown
Between reviews, agents collect candidate findings while the deployed model, instructions and required checks stay fixed. Recheck ordinary changes when requested. Open a short [team investigation](../../lessons/team_round.md) when a contradiction, missed failure or disagreement could change the next action. For suspect advice, a planned change to a check or a risky retest, first [pause delivery and verify each affected head](#when-can-a-teammate-use-a-lesson), even when only a marker remains. Discard affected work already in progress. A test run alone cannot suspend advice.
````

### E254

**Place the new commands on the implementation plan** · K02, I01

Replace [184](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L184) under “1. Establish the baseline”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L185-L185).

````markdown
**The branch already contains the local companion.** Reproduce the historical result first. After any edit, use the [amended acceptance commands](#how-to-test-an-amended-build) with the full commit chosen by the operator. The next revision must [support recovery from a marker](#stopping-a-terminal-marker), [read each requested predecessor by key](#3-connect-a-fixed-test-to-one-reviewed-result), [update the operator instructions](#4-keep-the-operating-instructions-consistent), [verify the handoff](#5-hand-a-checked-observation-to-a-fresh-a0lite-reader) after those edits and [test whether a lesson improves a future decision](#6-test-whether-the-next-agent-chooses-a-better-check). The historical tests cannot settle that last question.
````

### E255

**Define two operator commands and one atomic write** · K02, Z01, I01, D02, P07

Replace [217](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L217) under “2. Isolate the feature and define a valid attempt”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L218-L233).

````markdown
- **Prune expired records.** Expired text is already unavailable. Run `prune` to see the number of eligible bodies in `expired_payloads` with `applied: false`. Only when removal is intended, run `prune --apply`. It clears the bodies eligible at execution time and returns the number removed with `applied: true`. Run `prune` again to check the remaining count. New expiries can change the count between calls. Keys, IDs and stop cutoffs remain. Expiry and pruning create no new cutoff. Reserve `withdraw` for separately authorized removal. It deletes the entire series and installs a new marker and cutoff. Any later authorized attempt must name that marker and postdate the cutoff. No background cleanup is assumed.

#### Stopping a terminal marker

**Proposed companion change.** On [the pilot build](../../review-complete/checks/README.md#what-can-the-operator-confirm), `suspend` needs a retained entry. Expiry hides it even before pruning. An expired or withdrawn ID remains a valid predecessor. Until the amended companion is verified, leave risky work on such markers paused. Never use withdrawal, pruning or a direct database edit as a substitute.

Add two operator-only commands in [the lessons CLI](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and [SQLite ledger](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs). Use the same bound checkout, private store and applicable host options. Keep format 2 and the ordinary recall output unchanged.

| Proposed command | Contract |
|---|---|
| `stop-status --lesson KEY --expected ID` | Read the binding, exact current head and latest per-key cutoff in one snapshot. Return only `operator_only=true`, `lesson`, `id`, `time_status` and UTC `cutoff` or null. An expired head can have no prior cutoff. A withdrawal or suspension must have one. Fail on missing or different identity, invalid time or clock conflict. Time status alone cannot authorize use. |
| `stop-marker --lesson KEY --expected ID --status STATE --prior P --through T` | Accept only `expired` or `withdrawn`. P is the exact prior UTC cutoff or `none` for a verified absence. T is the operator’s fixed UTC instant after pausing and verifying the marker. Preserve all fractional digits through nanoseconds and use `Z`. Return the same five fields with cutoff T only after commit. |

Use one immediate write transaction. Recheck the binding, key, latest ID and terminal state. Require the current cutoff to equal P, `P < T` when P exists, and `T ≤ trusted ledger time`. Reject a missing withdrawal cutoff. For an unpruned expiry, validate the stored entry and require that it was already expired at T. Update only the cutoff. Preserve the ID, all bodies, any earlier suspension and the operator’s prior receipt. A racing successor, changed cutoff or failed check aborts the write. Pruning may serialize on either side if the same verified marker survives. No lookup followed by an unconditional write is safe.

Check the clock against the cutoff in the same snapshot as each key read, including history, scans, comparisons and approval. If the clock is earlier, fail without evidence. At or after T the unpruned body is already expired. Enforce this with the amended client throughout recovery and subsequent use. The [isolated prototype](../../review-g01-g03/checks/README.md#terminal-markers) exercises the transaction and rollback checks. It supplies no independent review authority.
````

### E256

**Keep zero-byte lookup separate from authorization** · K02, Z01, P07

Replace [241–242](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L242) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L257-L259).

````markdown
| `missing` | Require no `id` field, even null. An unexpected absence is an incident. Never treat loss of a known head as a first capture. |
| `expired`, `withdrawn` | Require the terminal marker ID. The same lookup covers an expired body before and after pruning. It cannot establish a cutoff. |
| `suspended`, `review_due`, `pending_review`, `contrast_unavailable` | Require the retained head ID. |
````

### E257

**Require independent approval to remeasure** · K02, Z01, P07

Replace [247](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L247) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L264-L264).

````markdown
**Compare before drafting.** Keep only the ID or absence and status in memory for the pair. Abort on a read error, invalid response or change to either value, including a same-ID suspension. Skip measurement if the first read fails. Stage the run in a private directory beside the requested output. Publish it only after all selected keys finish both required reads and drafting. If a later read fails, discard the staged files and leave the requested path absent. A measured failure with valid predecessors may still produce a draft. Inspect the current head and restart in a fresh directory. Pass only the stable ID as `previous`, including a retained marker. Use null only after two missing reads or when no store was supplied. Without a store, skip both reads. For recovery always use the assigned store. A stable suspended or terminal ID identifies the predecessor. Only the operator can authorize recovery under step 4.
````

### E258

**Detect a cutoff change with an unchanged ID** · I01, P07

Replace [249](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L249) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L266-L266).

````markdown
The reads cannot reserve a key or prove when an external test began. Preserve the operator’s overlap rule through filing and the [transactional checks](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L299-L315) on predecessor and cutoff. A marker cutoff can advance without changing either runner response. During recovery the operator must verify the same incident, head, state and cutoff before starting and again before filing, with exclusive control through the write. Discard overlapping work on any change or gap and repeat containment. Keep cutoff and incident data out of the runner. Keep the listing limits and [archived research runner](../../lessons/experiments/boundary.py#L242-L248) unchanged.
````

### E259

**Start closed and bind the previous incident** · K02, Z01, I01, D02, P07

Replace [258](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L258) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L275-L275).

````markdown
4. **Contain and recover.** The trusted operator must stop sending lessons before a check change or risky retest. Apply the same pause immediately for suspect results or unverified material dependencies. Stop affected readers and forwarding processes, close sessions that received the lesson, cancel queued work and suppress in-flight answers. Include every key and store using that dependency. Only a verified first capture can proceed from absence. Keep the key closed until its first approval. If a previously known head disappears, treat that as an unresolved incident. Pin each store independently of the checkout, since multiple stores can share a checkout. Record the affected keys, expected IDs, actor, reason and pause in private incident notes. Exclude other writers. Preserve prior requests and receipts. Across a restart, begin closed and reconcile open incidents before use. Already delivered bytes cannot be recalled.
````

### E260

**Give the operator explicit stop and recovery branches** · K02, Z01, I01, D02, P07

Replace [262](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L262) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L279-L289).

````markdown
   **Classify the head privately.** These steps describe the amended client. On the historical build, use the existing retained suspension procedure and keep unresolved incidents closed. Use the common checkout, store and applicable host options above. Check the original assignment and incident record. Run `recall --lesson KEY --bytes 0` and the proposed `stop-status --lesson KEY --expected ID` for each existing head. Check the exact key, ID, zero-byte response and prior cutoff. Reconcile an earlier withdrawal with its authorized receipt and new ID. A missing known head, ambiguous store, unexpected successor, unaccounted cutoff, clock conflict or unverifiable history keeps delivery and risky work paused. Inspect the actual head and reconcile any intervening write before starting a new request.

   **Retained attempt.** Save the request and run `suspend --lesson KEY --expected ID --by ACTOR --reason REASON` with `safety`, `recheck`, `changed-check` or `failed-setup`. Confirm with a fresh `recall --lesson KEY` even on a dirty tree. Require that key and ID, `suspended`, empty context and integer zero bytes. Check that `suspended_at` matches the stored cutoff and that actor and reason match the independent record. Verify an existing stop against its original receipt. An identical retry preserves its cutoff. Never replace the actor or reason.

   **Expired or withdrawn marker.** Do not attempt to suspend a marker. Verify its state and original identity against the expiry schedule or authorized withdrawal. Reconcile the prior cutoff P, including a verified absence, with the independent record. For each new containment incident require [a marker stop](#stopping-a-terminal-marker). Save the exact request durably before issuing it. Choose T from the trusted UTC clock after the pause, marker check and any P. Run `stop-marker --lesson KEY --expected ID --status STATE --prior P --through T`. Verify the committed T with a separate `stop-status` and repeat the exact zero-byte recall for the same store, key, ID and terminal state. Save a receipt binding the original request, prior cutoff, T and confirmation time. Ordinary predecessor lookup outside a stop never advances a cutoff.

   **If expiry intervenes**, stop the retained procedure. An expired read cannot confirm or disprove suspension. A prior successful suspension can be reconciled from the exact ID, acknowledged request, uninterrupted exclusive writer record, original attempt bounds and matching durable cutoff. Preserve that cutoff and any uncertainty about order. Continue with a distinct marker request only after accounting for the prior operation. If expiry happened before any write, require the independently verified unchanged prior cutoff. If the evidence is insufficient, stay closed.

   **After a failure or lost response**, keep the pause. On restart recheck the independent request and both reads. If a marker request already committed T, require the exact original intent, exclusive writer record and matching identity. Verify and reuse the original receipt or finish its first confirmation now. Never backdate confirmation. Only a still-matching P and the original unchanged request with no completion allow another write attempt. Any other value or conflict requires investigation. Never choose a later T just to make a retry succeed. An empty read cannot replace a missing independent intent or prove the commit time.

   **For a study turn**, notify the trusted observer before a suspension and after its exact confirmation. Report any gap, expiry or marker recovery separately. Never delay containment for instrumentation. Use [observed bounds](#did-the-stop-precede-receipt) for ordering. The [suspension timestamp](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L348-L376) and T can both precede commit.
````

### E261

**Remeasure after confirmation and review the new head** · K02, Z01, I01, D02, P07

Replace [264](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) under “3. Connect a fixed test to one reviewed result”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L291-L291).

````markdown
   **Reopen deliberately.** After confirmation, recheck unaffected keys independently before resuming them. Keep each affected key paused through checkout rollback, a failed setup and a return to the old dependency. After every affected stop is confirmed, authorize a new run in a fresh directory at step 1. Require independent evidence that the run started strictly after both the cutoff and confirmation, and that the observation followed that start. Discard overlaps, including a run that finished after confirmation but began earlier. Use the confirmed suspended or terminal ID as the first predecessor. Keep delivery closed through a new pending ID with zero bytes. Recheck the dependency and follow steps 2–3. Resume that key only after explicit approval and fresh strict recall of the new ID on the tested checkout and host. Record the resolution. Never retry an old approval to recover.
````

### E262

**Update the future operator guide** · D02, K02, Z01

Replace [322](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L322) under “4. Keep the operating instructions consistent”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L349-L349).

````markdown
**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “Before a risky replay, the operator must block delivery and confirm a stop for each affected result. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Document how to locate the run report and check the proof, add a caution before filing, and verify external dependencies. Identify the trusted account, retention schedule and duties for copies. Show single-key recapture with a store when a full listing fails. In `scripts/repository_lessons/AGENTS.md` limit stored-key lookup to predecessor identification. Permit the runner to validate zero context and compare the ID and status transiently across measurement. Record only the predecessor ID in the trial. Keep lesson text, status and other lookup metadata out of run files and logs. Only an external test observer may retain the lookup sequence for synthetic keys in a disposable acceptance run. Leave that observer out of ordinary use. Show how to stop affected sessions, block all delivery when isolation fails, confirm retained suspensions, verify terminal cutoffs and reconcile rejected or interrupted stops. Include both new commands, the independent incident record and the rule for unexpected absence. Include the fresh read, discard and reopening rules from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.
````

### E263

**Keep cutoff time separate from observed commit order** · I01, P07

Replace [434](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L434) under “Did the stop precede receipt?”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L461-L461).

````markdown
Record positions immediately before checking the full received body and just after successful verification. Mark the first suspension attempt before issuing it. The version 1 study observer requires a confirmed suspension on the assigned head. Mark confirmation only after the [exact operator check](#3-connect-a-fixed-test-to-one-reviewed-result). Do not hold a lock across either operation. Keep the original bounds on retry. A later discovery supplies only an upper bound on an earlier stop. A retry cannot establish its start. Keep marker recovery in the incident record. Expiry, withdrawal and a marker cutoff cannot fill a missing suspension interval. Suppress the answer and preserve any gap in coverage.
````

### E264

**Exercise expiry, restart, conflicts and time reversal** · K02, Z01, I01, D02, P07

Replace [598](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L598) under “How to test an amended build”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L638-L640).

````markdown
| Durable stop | Use separate disposable stores for the [historical interruption and delayed retry](../../lessons/results/cutoff.json) at `f8b4fb6` and `3ad0746`. Keep the former as a failure control. In format 2, confirm a stop on a dirty tree, restore the checkout and reopen. Suspend between the runner’s two reads. Require the same ID, a changed status and no draft. Discard all overlapping work even if the stop falls outside the reads. After confirmation, verify a fresh measurement uses the suspended predecessor and postdates the cutoff. Reject pre-stop backfill even after a fresh approval and pruning. Preserve the newer head and an unrelated eligible key. If A is the disputed source paired with B, stop B and approve a new C without A. Verify A is absent from the delivered packet. |
| Marker recovery | Use [separate fixtures](../../review-g01-g03/checks/README.md#terminal-markers) for expiry before and after pruning, withdrawal and expiry between suspension and confirmation. Verify exact identity, zero bytes, prior cutoff and independent intent. Test a lost response before and after commit and a restart. Require the same cutoff and receipt on reconciliation. Reject an earlier or equal observation even after a new approval. Verify new work begins after confirmation, names the marker, stays pending and needs explicit review. Never delete a body to complete containment. |
| Marker conflicts | Race pruning, a competing successor and another cutoff request against a marker stop. Check both commit orders. Reject stale requests and leave the winner intact. Change just the cutoff between two identical runner reads and discard that work. Test an unknown prior, wrong store, missing incident or head, time reversal before expiry of an approved unpruned body and a return to T. Require zero delivery throughout. A new terminal ID cannot establish the old head’s stop order. |
````

### E265

**Exclude earlier clients on rollback** · K02, I01

Replace [617](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md#L617) under “How to test an amended build”. [View in the approved design copy](design/2026-12-21-tree-ring-repository-lessons-design.md#L661-L661).

````markdown
**Rollback.** Stop reader delivery, end affected sessions and stop using the companion. Use the default build. Retain stop records while the ledger exists and never reopen it with an earlier reader or writer. Older format 2 readers lack the proposed clock check. If exclusive use of the amended client cannot be assured, leave the store offline. If an eligible result cannot be established, leave the lesson unavailable. Handle separate artifacts and copies under their own retention rules. Neither a passing experiment nor approval of this plan enables a shared deployment.
````
