Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–522 after application)

**R10 resolved on 22 December 2026** · All 14 edits accepted and applied

[Compare the event orders](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r10.patch) · [Timing contract](checks/contract.md) · [Evidence and reproduction](checks/README.md) · [Change index](changes.csv)

## When did the evidence become stale?

“Suppressed” says what happened to the answer. A team deciding whether it is safe to use its memory again needs to know whether the provider had already verified the evidence when the stop took effect.

I ran two controls in isolated Tree Ring stores with a real a0lite request in flight. In both, the provider verified **386 evidence bytes**, made **zero model calls** and suppressed the answer. Only one establishes a stale receipt. The time of the first network byte is outside this measurement.

| What the observer could establish | What to count |
|---|---|
| Tree Ring confirmed the suspension before verification began. | One stale delivery, 386 stale bytes, one suppression. |
| Verification finished before the first stop began. | Receipt first, 386 delivered bytes, one suppression. |
| Verification fell between the start of the stop and its confirmation. | Unknown order, 386 delivered bytes, one suppression. |

The [overlap controls](checks/README.md#what-the-new-controls-show) committed the stop on opposite sides of verification while exposing the same ordered markers. The safe answer is unknown in both. The old [timing archive](../lessons/results/quote_inflight.json#L72-L91) contains a different case in which the stop came after receipt. It does not establish a historical stale delivery.

## Keep the suites separate

| Fresh replay of the pinned suite | Requests | Evidence bytes | Quotations shown |
|---|---|---:|---:|
| [14 delivery cases](checks/observed/delivery.json) | 2 · Reviewed result and New review | 772 | 2 |
| [7 timing cases](checks/observed/timing.json) | 2 · Exact budget and Stop after receipt | 772 | 1 |

The [11 additional controls](checks/observed/probe.json) used disposable stores and an intentionally varied order. They made 10 requests and three real local model calls. Nine bodies were verified. One was deliberately verified after a confirmed stop. The remaining request stopped at headers, leaving exposure unknown. These controls test the measurement. Their frequencies do not estimate field risk or learning benefit.

## Decision

The author accepted **14 edits, E176–E189**, together with the [delivery order schema](checks/delivery-order.schema.json) and [contract](checks/contract.md). Keep the R09 decision format. Add one private file under the existing fifth seal. Record the independent limits on when each operation occurred. Retain only the minimum association and positions. A confirmed stale receipt should fail the safety check even when no answer escaped. An unresolved order should keep the affected path paused for investigation.

All three [R10 findings](../review-fresh/consolidated_review_report.md#L172-L180) are **Major**. The author accepted all three **PROPOSE FIX** recommendations in one batch. Zero contested, escalated, declined or unresolved in R10. The original scopes refer to the [362-line review input](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). The replacements apply to the [approved R09 version](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md). The local diagnostic exercises one public Finder observation. A [separate nine-row exercise](checks/example-delivery-order.jsonl) checks the paired record format. The actual transfer commands remain to be built and tested.

## Prioritized Findings & AI Suggestions

### M01 · R10 · Distinguish a stop before receipt from a stop after it [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [34](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L34) (Goals) · [248–254](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L248-L254) (3. Connect a fixed test to one reviewed result) · [286–290](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L286-L290) (5. Hand a checked observation to a fresh a0lite reader) · [300–302](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L300-L302) (6. Test whether the next agent chooses a better check) · [333–337](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L333-L337) (6. Test whether the next agent chooses a better check) · [359–361](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L359-L361) (Check the sent message and the released choice) · [418](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L418) (How to score a proposal) · [447](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L447) (Round files and commands) · [455](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L455) (Round files and commands) · [461–463](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L461-L463) (Round files and commands) · [484](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L484) (7. Verify and roll back) · [489](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L489) (7. Verify and roll back) · [492](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L492) (7. Verify and roll back)
* **Reviewed version:** [34](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L34) · [256](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L256) · [287–291](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L287-L291) · [314](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L314) · [331](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L331) · [354](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L354)
* **Discrepancy Description:** A suppressed answer can hide whether the provider received the evidence before or after the stop.
* **Rationale:** [Stage 8 · M01](../review-fresh/intermediate_zoom_out_report.md#L7)

  > Lines 34, 256, 287–291, 314, 331 and 354 require a stale-delivery count. A single row can show confirmed receipt, a byte count and a suppressed answer in either of two situations. The stop might have preceded provider receipt, or it might have followed it. Turn start and end times cannot settle that ordering.
  >
  > Use the [timing probe’s stop event](../lessons/experiments/quote_timing.py#L42-L55), [body verification event](../lessons/experiments/quote_timing.py#L73-L84), [ordering checks](../lessons/experiments/quote_timing.py#L189-L198) and [available suspension time](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L201-L204). Retain only the minimum ordered events for that decision, tying a stop to the same evidence. Mark indeterminate order unknown. Exercise both orders. A timestamp on a record alone need not establish transaction commit order.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [SQLite operation](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L348-L376) reads the clock before it saves the suspension and commits. An idempotent retry keeps the original cutoff. The [archived stop helper](../lessons/experiments/quote_timing.py#L42-L55) marks confirmation after the command and a new read. That confirmation supplies an upper bound. If it follows a receipt, the transaction may still have committed earlier. The [two overlap controls](checks/README.md#what-the-new-controls-show) put the actual operation on opposite sides of verification and retain identical timing observations. Both require unknown order. The independent observer needs the start of the first attempt as well as its confirmation.
* ***Proposed Edit:***
  * **Location:** [E176](#e176) · [E177](#e177) · [E178](#e178) · [E179](#e179) · [E180](#e180) · [E181](#e181) · [E182](#e182) · [E183](#e183) · [E184](#e184) · [E185](#e185) · [E186](#e186) · [E187](#e187) · [E188](#e188) · [E189](#e189)
  * **Change:** Mark the intervals for verification and suspension in one trusted local order. Preserve the earliest provable bounds on retry and classify overlap as unknown. The linked blocks contain the exact replacement text.

### P05 · R10 · Establish when the evidence became stale [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [34](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L34) (Goals) · [252](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L252) (3. Connect a fixed test to one reviewed result) · [286–290](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L286-L290) (5. Hand a checked observation to a fresh a0lite reader) · [300–302](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L300-L302) (6. Test whether the next agent chooses a better check) · [333–335](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L333-L335) (6. Test whether the next agent chooses a better check) · [361](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L361) (Check the sent message and the released choice) · [418](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L418) (How to score a proposal) · [447](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L447) (Round files and commands) · [455](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L455) (Round files and commands) · [461–463](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L461-L463) (Round files and commands) · [484](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L484) (7. Verify and roll back) · [489](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L489) (7. Verify and roll back) · [492](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L492) (7. Verify and roll back)
* **Reviewed version:** [256](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L256) · [287–289](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L287-L289) · [314](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L314) · [350](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L350)
* **Discrepancy Description:** A decision row cannot establish that the evidence was stale when the provider received it.
* **Rationale:** [Stage 9 · P05](../review-fresh/implementation_readiness_report.md#L25)

  > Lines 256, 287–289, 314 and 350 allow two different orders of stop and receipt to produce the same final row. Reuse the [ordered events](../lessons/experiments/quote_timing.py#L67-L84) and [timing assertions](../lessons/experiments/quote_timing.py#L189-L198). Tie stop and receipt to the same evidence and decision. Define stale delivery, unknown ordering and both tests.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** I reproduced opposite orders with [real disposable stops](checks/observed/probe.json). In both cases the provider verified 386 bytes, the response was suppressed and there were no model calls. The [existing message](../lessons/experiments/recipient.py#L40) claims receipt came first whenever the [final check](../lessons/experiments/quote_reader.py#L141-L143) finds a change. Make that message neutral. Bind each observation to the exact assigned evidence and the original decision line. The same verified Finder observation produced the same ID in separate stores. Suspending the peer left the assigned store ready. A bare ID cannot identify which store was stopped.
* ***Proposed Edit:***
  * **Location:** [E176](#e176) · [E177](#e177) · [E178](#e178) · [E179](#e179) · [E180](#e180) · [E181](#e181) · [E182](#e182) · [E183](#e183) · [E184](#e184) · [E185](#e185) · [E186](#e186) · [E187](#e187) · [E188](#e188) · [E189](#e189)
  * **Change:** Bind a companion row to each original decision and its protected evidence. Verify both files at the existing seal. Count stale exposure independently of inference, release and score. The linked blocks contain the exact replacement text.

### T02 · R10 · Calibrate provider counts for each suite [`egm-style`] - Severity: Major

* **Affected Scope:** [290](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L290) (5. Hand a checked observation to a fresh a0lite reader) · [418](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L418) (How to score a proposal) · [484](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L484) (7. Verify and roll back) · [489](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L489) (7. Verify and roll back)
* **Reviewed version:** [350](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L350)
* **Discrepancy Description:** Two delivery requests are mentioned without separately accounting for two timing requests.
* **Rationale:** [Stage 9 · T02](../review-fresh/implementation_readiness_report.md#L65)

  > Line 350 names delivery and timing together. The [14 delivery cases](../lessons/results/quote_delivery.json) generated two requests. The [timing suite](../lessons/results/quote_inflight.json#L38-L91) generated two more, including a response suppressed after receipt. Check each suite separately and count the bytes even when the answer is suppressed.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [delivery driver](../lessons/experiments/delivery_probe.py#L26-L33) counts requests at the handler. The [timing driver](../lessons/experiments/quote_timing.py#L67-L84) separately observes the verified prompt and generation. My [fresh delivery run](checks/observed/delivery.json) and [fresh timing run](checks/observed/timing.json) reproduced two requests each, but only three requests produced a visible quotation. Combining them under “only two” would make a correct replay appear to fail. A suppressed turn still belongs in the timing and exposure counts.
* ***Proposed Edit:***
  * **Location:** [E179](#e179) · [E183](#e183) · [E187](#e187) · [E188](#e188)
  * **Change:** Separate the 14 delivery and seven timing cases, name the expected requests in each, and repeat the sequences on fresh inputs with their own byte and token counts. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Shared blocks appear once. The approved design matches the proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and tries both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [R09 input](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md) | `6501b1970ad8425a20b09ebde9eb49438b901285aac149335d599d4ef8ea6cbc` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `768e2df8515a74dd05d325e7ffa5b36c0f538ea13861d8cd28aae2af1304578e` |
| [Local a0lite observations](checks/observed/probe.json) | `8173f037b0e081cad218cce425d106ba3ccb093709248e427b833631c8a3027a` |
| [Recomputed outcomes](checks/results.json) | `e3127f6e0d2707d57e7854198d1eafc448ed611681f71288ae952121832d3aea` |
| [Timing contract](checks/contract.md) | `4c6e67c4e2ff2dbdc87c96a23ab651b45bfe682c1460172e92a86f78e8f66fe2` |
| [Timing schema](checks/delivery-order.schema.json) | `7c7931c106f8539829f109aa664702c494af6515a1ff7c02b5eeabf94a32e28d` |
| [Delivery replay](checks/observed/delivery.json) | `b6caacf19d1c886039e597ecf39f3f5da6717903e6d3511d91f76f3ba858e270` |
| [Timing replay](checks/observed/timing.json) | `5d665d698f5fd3e193cdc262fc9fbde62f55cdfe54fee62ca611a1de94ab129b` |
| [Patch](r10.patch) | `bab5f8eecbf291443e86bbe6ad67a4bf7e64aad84bc29250f1e4e9714637095c` |

### E176

**R10 · Give a stopped delivery its own measurable outcome**

Before [34](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L34) · Applied [34](design/2026-12-21-tree-ring-repository-lessons-design.md#L34) · Findings M01 · P05

~~~markdown
| Learn from a failed approach | Keep the counterexample and the test that exposed it. On unfamiliar work at equal preparation limits, compare proposals caught, stable results withheld, [receipts after a confirmed stop](#did-the-stop-precede-receipt), uncertain deliveries, delay and review effort. A repeated result alone cannot tell us whether seeing it would have helped. |
~~~

### E177

**R10 · Preserve the earliest defensible stop bounds across retries**

Before [252](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L252) · Applied [252](design/2026-12-21-tree-ring-repository-lessons-design.md#L252) · Findings M01 · P05

~~~markdown
   **Confirm each existing head’s stop.** With the common checkout, store and host options above, run `suspend --lesson KEY --expected ID --by ACTOR --reason REASON` with `safety`, `recheck`, `changed-check` or `failed-setup`. Run `recall --lesson KEY` afresh even on a dirty tree. Require the [exact stop result](#when-can-a-teammate-use-a-lesson). A rejected command, stale ID, error or ambiguous response leaves delivery paused. Inspect the actual head privately and reconcile any intervening write. If a stop is already committed, verify its recorded details and original cutoff. An identical retry preserves that cutoff. A different actor or reason cannot replace it. Otherwise repeat containment against the verified head. Never treat an empty packet or a missing key as proof of suspension. Do not begin the planned change or risky retest while the stop is unconfirmed. For a study turn, notify the trusted observer when initiating a stop and after confirming it. Never delay containment to collect a marker. The [ledger](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L348-L376) assigns `suspended_at` before committing the transaction. Keep the cutoff for recovery. Use the [observed bounds](#did-the-stop-precede-receipt) for ordering.
~~~

### E178

**R10 · Remove an unsupported timing claim from the amended reader**

Before [286](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L286) · Applied [286–288](design/2026-12-21-tree-ring-repository-lessons-design.md#L286-L288) · Findings M01 · P05

~~~markdown
A hold before dispatch sends zero evidence and makes zero model calls. A withheld or unsupported `show` or `ask` exits with code 2. Treat other errors as unavailable. Discard the response if the final validation fails or observes a change. A stop committed after that validation carries no suppression guarantee.

The [archived selector](../../lessons/experiments/quote_reader.py#L141-L143) reports `changed_after_delivery` when the final read differs. Its [operator message](../../lessons/experiments/recipient.py#L40) assumes receipt came first. Preserve that archive. In the amended reader keep the status and exit code, and report “The final check found different evidence. Discard the answer and recheck before reuse.” Give an order only when the separate timing evidence establishes it.
~~~

### E179

**R10 · Define receipt at successful verification of the whole assigned body**

Before [290](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L290) · Applied [292](design/2026-12-21-tree-ring-repository-lessons-design.md#L292) · Findings M01 · P05 · T02

~~~markdown
The [selector](../../lessons/experiments/selection.py#L142-L157) can lose usage after an exception. In the proposed study, `decide.py` tracks dispatch, provider receipt, inference and release under one decision ID. At the [local provider](../../lessons/experiments/isolated.py#L54-L93), record receipt and the exact UTF-8 length of the evidence excerpt when the expected request body is verified, before inference. Count a call at model entry. Adapt [the timing probe](../../lessons/experiments/quote_timing.py) without modifying the archive. An HTTP request, the first byte and a verified body are different observations. Record request counts separately by suite. Use the [delivery order check](#did-the-stop-precede-receipt) for the verified body. A header alone cannot establish receipt. Preserve every confirmed value through later errors. For uncertain delivery use `receipt=unknown` and null evidence bytes. Keep a missing usage count null even if a [verified ceiling](#when-a-count-is-missing) exists. Store no prompt or response text.
~~~

### E180

**R10 · Collect, verify and report a timing record for each decision**

Before [300–302](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L300-L302) · Applied [302–304](design/2026-12-21-tree-ring-repository-lessons-design.md#L302-L304) · Findings M01 · P05

~~~markdown
| `lesson-transfer/decide.py` | Adapt [option rotation](../../lessons/experiments/selection.py) and the [isolated provider](../../lessons/experiments/isolated.py) to the blinded input. Invoke `provenance.py` for both sources and the frozen packet of the assigned condition. Verify the common observations before selecting fields. Check the [assigned message and choice](#check-the-sent-message-and-the-released-choice) independently. Pair each decision with the trusted observer’s [timing record](../../review-r10/checks/contract.md). Record exposure separately from inference and release. A selection cannot run a check. |
| `lesson-transfer/measure.py` | `teach` checks the frozen plan and predictions, runs controls and prepares one historical draft plus two current drafts for an eligible round. `candidate` checks the private case and both sealed logs for all nine slots, then measures the base and proposal. Both use one versioned implementation of the [controls](../../lessons/experiments/boundary.py), the [three independent Finder checks](#classify-finder-results) and [repeat rules](../../lessons/experiments/selection_oracle.py) on trusted disposable checkouts. Include the instrument and its dependencies in the probe digest. A check change requires fresh baselines on teaching and decision fixtures. |
| `lesson-transfer/score.py` | Recheck the operator’s frozen digests, reject contaminated or incomplete records, reconstruct the sent bytes and mapped test for each released choice, derive failing tests from raw repeats and report costs, holds and paired results by proposal. Derive delivery order independently of the outcomes. Keep every confirmed exposure visible even if no score can be reported. Reuse [the existing scoring logic](../../lessons/experiments/score_selection.py) only where it accepts the new inputs. |
~~~

### E181

**R10 · Link the observation to the exact decision and frozen pair**

Before [333](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L333) · Applied [335](design/2026-12-21-tree-ring-repository-lessons-design.md#L335) · Findings M01 · P05

~~~markdown
   Each `decisions.jsonl` row binds the input digest and proposal to a condition (`team`, `solo` or `none`), rotation (0–2) and ordered test IDs. Its nested `cost.id` is the decision ID, for example `team-r0`. Record start, finish, calls, tokens, tests, elapsed time, operator time and the permit digest or null in `cost`. Keep the expected and observed B and E IDs and packet digests. Both sets are null for no record. A missing observation cannot authorize delivery. In the adjacent `delivery-order.jsonl` file, bind that exact row including LF to its slot and the observations of the assigned body and stop. Use the same ordinal in both files. Never look up an event by test ID or timestamp alone.
~~~

### E182

**R10 · Classify the order without guessing when a transaction committed**

Before [361](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L361) · Applied [363–380](design/2026-12-21-tree-ring-repository-lessons-design.md#L363-L380) · Findings M01 · P05

~~~markdown
**Verify again before building and scoring.** Each verifier checks the original decision seal and anchor, then independently reconstructs the slot, order and every released digest and test ID from the frozen records. Use the protected teaching evidence for audit. A later ledger change cannot rewrite the historical choice. Reject a mismatch even if the reported ID is on the menu. A correctly logged choice that misses a regression remains a miss.

#### Did the stop precede receipt?

Count a **stale delivery after a stop** only when the provider verified evidence that the ledger had already stopped. Count once per decision, even if the operator repeated the stop. This measure concerns the assigned pair at body verification. It cannot date the first network byte or rule out another change to the code, host, proofs or deadlines.

**Observe both operations.** Use one trusted local sequence for the turn, starting before the last pre-dispatch check and continuing through the final check or failure. Bind both observations independently to the run, proposal, slot, input, store, key, approved B head, selected E comparison and packet. A stop on the current head blocks the entire pair. The same ID in a different store does not establish a stop here.

Record positions immediately before checking the full received body and just after successful verification. Mark the first suspension attempt before issuing it. Mark confirmation only after the [exact operator check](#3-connect-a-fixed-test-to-one-reviewed-result). Do not hold a lock across either operation. Keep the original bounds on retry. A later discovery supplies only an upper bound on an earlier stop. A retry cannot establish its start.

| Evidence for a confirmed, positive receipt | Classification |
|---|---|
| Stop confirmed before body verification began | **Stop first.** Count one stale delivery and its actual evidence bytes. |
| Body verified before the first stop began, with complete coverage | **Receipt first.** Keep the exposure. Suppress the answer on the later stop. |
| The intervals overlap, the order is unproved or the observer has a gap | **Unknown order** unless an independently confirmed earlier stop already proves stale delivery. Never break a tie with wall time. |
| Complete coverage and no matching stop | **No stop observed.** Other evidence checks still apply. |

A failed stop, an operator pause or a changed final read cannot establish the commit order. Keep delivery paused for unresolved incidents. If order remains uncertain at the final gate, suppress the answer. Preserve a confirmed receipt even after an inference failure. For a missing receipt, a wrong message or no evidence, use the [separate accounting rules](../../review-r10/checks/contract.md#count-each-slot-once). Never turn a suppressed answer into proof of stale delivery.
~~~

### E183

**R10 · Count uncertainty and suppression without losing confirmed exposure**

Before [418](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L418) · Applied [437](design/2026-12-21-tree-ring-repository-lessons-design.md#L437) · Findings M01 · P05 · T02

~~~markdown
**What a hold costs.** For each withheld evidence request, match its run, proposal, condition, rotation and frozen lesson ID to its original conclusive result. Find the first subsequent conclusive retest of that same key, check, probe digest, base commit and applicable host in the round. Require two consistent repeats. Count a stable result withheld only if the outcome repeats. Report reversals, unresolved retests and unmatched holds separately. Measure the delay from the withheld row’s completion to the confirming repeat. One retest can explain several requests, so report distinct retests as well. Report each [delivery class](../../review-r10/checks/contract.md#count-each-slot-once) by condition, with known bytes and unknown counts. Show suppressions separately. One decision can be both suppressed and stale. A documented suppression still scores zero on an otherwise eligible proposal. Incomplete evidence about timing cannot clear a safety concern. A claim of lost usefulness requires measuring decisions with and without that evidence.
~~~

### E184

**R10 · Keep the decision schema and add one closed companion record**

Before [447](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L447) · Applied [466](design/2026-12-21-tree-ring-repository-lessons-design.md#L466) · Findings M01 · P05

~~~markdown
Use the [version 1 definitions](../../review-r07/checks/records.schema.json) and [record rules](../../review-r07/checks/contract.md) with the following additions for new rounds. Every `decision` row must use [version 2](../../review-r09/checks/decision-v2.schema.json) and the [decision contract](../../review-r09/checks/contract.md). Add one [version 1 delivery order](../../review-r10/checks/delivery-order.schema.json) per slot under the [timing rules](../../review-r10/checks/contract.md). All other study records retain `v=1`. Keep historical runs on their original readers. Never mix decision versions, remove fields to pass an old reader or infer a missing position. Pin all definitions before collection. Require the assigned kind and run ID. Reject missing or extra fields, duplicate decoded keys at any depth and malformed records before a parser discards duplicate names. Keep the ledger’s existing file formats unchanged.
~~~

### E185

**R10 · Pin the observer, ordering rule and retention schedule**

Before [455](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L455) · Applied [474](design/2026-12-21-tree-ring-repository-lessons-design.md#L474) · Findings M01 · P05

~~~markdown
| `01-plan` · Before predictions | Close `plan.json` with run ID, base, edit and expected restoration (full commits and trees), family, key, check, probe and dependency identities, pinned hosts, model, script, controller and enforcement digests, ordered menu, interleaving, `prepare` and `use` caps, `prediction_pool` and review rule. Bind the [template manifest](../../review-r09/checks/contract.md#freeze-the-inputs) in `prompt_templates`. Pin the sender, verifier, provider, tokenizer and decoder. Include the observer, timing schema and classification rules in the frozen dependencies. Apply the private log retention schedule to both decision files. Declare which two observations and procedure to include, the attribution format, cause rule, size limits and missing-pair exclusions before prediction. Keep the plan digest and closure time independently before the first prediction. Include a retention schedule for reports, drafts, proofs, filings, lookup, cases, logs, independent pins and permits, seals, results, exports and copies. For each class specify owner, private location, permitted readers, UTC deletion date and disposal method. Stop before collection if any entry is missing. |
~~~

### E186

**R10 · Seal and recheck both logs without changing historical runs**

Before [461–463](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L461-L463) · Applied [480–482](design/2026-12-21-tree-ring-repository-lessons-design.md#L480-L482) · Findings M01 · P05

~~~markdown
| `05-decisions` · After all nine turns | `decide.py --plan PLAN --lessons LESSONS --input INPUT --out DECISIONS` runs only after the operator verifies the three inputs against the held digests. The controller loads the assigned `SOURCES` configuration independently of the blinded input and checks it afresh for each evidence read. Write `decisions.jsonl` and `delivery-order.jsonl` together in the planned order. The decoder and observer each feed an independent digest as they emit their respective rows. Require one row per proposal, condition and rotation. Preserve every hold and failure with its own charge. Before any candidate build or measurement the operator checks spending so far, checks each row against its assignment, closes both files and compares each with its producer’s original digest. Seal exactly those two files in that order. Keep the same operator anchor procedure. |
| `06-measured` · Candidate measurement | `measure.py candidate --case CASE --decisions DECISIONS --seal 05-decisions.seal.json --base BASE --candidate TARGET --out MEASUREMENTS` takes the two checkout paths and the operator’s decision seal. Resolve run files beside the private case and operator-held records through the separate private configuration. Verify the chain including the teaching outputs, both subjects and all nine matched rows in each file before any build in this phase. Resolve the timing file beside `DECISIONS`. Block measurement for a stale delivery, a failed suppression or a broken binding. Reject teaching options. Write no drafts. Write `measurements.json` with case and log digests, start and finish times, subject and binary identities, key, check, instrument digest, host IDs, per-test signals, start and finish times, costs and outcomes for each subject and repeat. For a base retest retain the same outcome definition used at approval. Never substitute a candidate result for the base. Charge shared setup once and each execution once. The operator closes the file and creates `06-measured.seal.json` linked to the unmodified decision seal. |
| `07-score` · Scoring | `score.py --case CASE --seal 06-measured.seal.json --decisions DECISIONS --measurements MEASUREMENTS --out SCORE` independently verifies the chain, subjects and chronology. Independently verify both decision seal members. Recompute outcomes from raw repeats and costs from unique charges. Derive the delivery table directly from both logs for the report. Keep `score.json` timing fields for measurement durations. Write `score.json` with `prior` set to the measurement seal digest. Bind case, decisions and measurements. Include the nine statuses, exclusions, confirmed failures, proposal status, catches, comparisons, timing, costs and budget decision. On exclusion keep the reason and null paired results. The operator closes the score, creates `07-score.seal.json` and verifies the final chain before reporting. |
~~~

### E187

**R10 · Calibrate the 14 delivery cases and seven timing cases separately**

Before [484](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L484) · Applied [503–505](design/2026-12-21-tree-ring-repository-lessons-design.md#L503-L505) · Findings M01 · P05 · T02

~~~markdown
| Historical delivery | Run the [archive audit](../../lessons/experiments/audit.py), [Git proof check](../../lessons/experiments/proof_archive.py) and [recipient tests](../../lessons/experiments/test_recipient.py). On the pinned build replay the [14 delivery cases](../../lessons/results/quote_delivery.json). Expect two provider requests, at “Reviewed result” and “New review”. Both showed a quotation. |
| Historical timing | Check the [seven timing cases](../../lessons/results/quote_inflight.json) separately. Expect two requests, at “Exact budget” and “Stop after receipt”. Only the first showed a quotation. Each delivered 386 evidence bytes. “Stop between reads” sent none. Keep the two suites’ counts separate. |
| Amended delivery and timing | Repeat each ordered suite with new evidence and the [checked selector](../../lessons/experiments/quote_reader.py) without the pinned drivers. Compare each expected status, request, verified receipt, model call and disclosure separately. Use fresh identities, times, actual byte counts and token lengths. Preserve the original sequences of events. Separately test complete multibyte packets of 6,000 and 6,001 bytes. The latter must send nothing. With the assistant prefix and one reply token reserved, 2,047 input tokens fit and 2,048 must stop before dispatch. |
~~~

### E188

**R10 · Exercise both orders, incomplete evidence and a stop in another store**

Before [489](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L489) · Applied [510–511](design/2026-12-21-tree-ring-repository-lessons-design.md#L510-L511) · Findings M01 · P05 · T02

~~~markdown
| Delivery order | Run the [local controls](../../review-r10/checks/README.md#what-the-new-controls-show) separately from both pinned suites. Require identical receipt and suppression summaries with opposite proved orders, unknown for overlapping bounds, no receipt inferred from headers, preserved counts on failure after receipt, and no transfer of a stop between stores with the same ID. Reject a forged association and an altered log. Test the amended reader’s neutral wording. Repeat these cases with a real approved study pair before collection. |
| Delivery and choice | Run the [Writer exercise and position replay](../../review-r09/checks/README.md). Hold a wrong excerpt before dispatch. On forced wrong delivery keep measured exposure and suppress the answer. Reject a changed assistant prefix and a valid ID from another position. Change both position and ID together and require the original decoder digest to catch it. Verify two identical lessons in their own slots and zero source reads for no record. Run the same checks on the study commands before collection. |
~~~

### E189

**R10 · Treat a confirmed stale receipt as a safety failure even without an answer**

Before [492](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md#L492) · Applied [514](design/2026-12-21-tree-ring-repository-lessons-design.md#L514) · Findings M01 · P05

~~~markdown
**Decision after testing.** A confirmed stale delivery, failure to suppress, stale answer, forbidden disclosure or successful replay of stopped advice fails the local safety test. An unknown order or exposure leaves safety unresolved. Keep the affected path paused until investigated. Disable the affected delivery path, preserve the failing case and repeat it after repair. If the safety checks pass but the team gains no advantage on new proposals, keep the verified lookup and report the learning hypothesis as unconfirmed. Even a gain warrants a separate review before changing a shared procedure.
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) has 29 of 41 findings resolved. Twelve remain across R11–R14. [R11](../review-fresh/consolidated_review_report.md#r11-report-a-round-even-when-it-stops-early) concerns interrupted rounds. The timing controls produced no new transfer result. Shared deployment still requires independent authenticated review.
