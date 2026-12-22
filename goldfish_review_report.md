Status: resolved

# Goldfish Annotated Review Report

**A01–A06 applied on 21 December 2026** · [Updated design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · [Compare the changes](tree-ring-blocker-changes.html) · [Applied patch](tree-ring-blockers.patch)

The author accepted the six consolidated blocker actions together. All **32 findings** in this batch were accepted. There were **0 contested, 0 escalated, 0 declined and 0 outstanding** in the batch. The 32 replacements were applied once each, including those shared by several actions. The saved design matches the reviewed patch byte for byte.

**Remaining work** · [Eight actions](consolidated_review_report.md#traceability-matrix) cover 30 other findings. Settle A07 and A08 before collecting scored decisions. The prospective experiment is still pending. The pilot continues under one trusted operator. Shared deployment requires independent, authenticated review.

**Scope** · The design changed from [286 lines](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md) to [329 lines](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md). No repository code, operator ledger, archived study or a0lite installation changed. The tests below distinguish baseline observations from checks required of a future implementation.

## Decisions at a glance

| Blocker | Applied design change | Acceptance check |
|---|---|---|
| **A01** · Stop and recovery | Confirm the stopped ID on a new read. Discard captures already under way. Verify any older source separately. | A dirty tree and a committed stop both return zero bytes. Only the stopped key reports `suspended` after restoration. A disputed observation is absent from the recovered answer. |
| **A02** · Build identity | Preserve the original replay and give the amended checkout its own acceptance procedure. | A report issued for `3ad0746` fails acceptance on any different intended revision. An intentional child edit is measured under its own ID. |
| **A03** · Fair comparison | Predeclare equal total budgets and how to turn two predictions into one reviewed finding. Freeze a separate blinded decision input. | A tied explanation stays unknown. Replacing the candidate, editing the log, revealing a target or collecting a late decision invalidates the comparison. |
| **A04** · Lesson identity and exposure | Match every read to the approved packet for that condition. Track dispatch, receipt, model entry and release separately. | A newly approved successor between turns gets zero calls for the mismatched slot. A failure after verified receipt preserves the exposure count and releases no answer. |
| **A05** · Host and menu | Pin model input to 0.19.0. Keep 0.10.1 as a measured control and direct lookup. Use the separate research probe for partial success. | A normal reply without Global proof remains visible. It cannot earn proof credit. A model request for the 0.10.1 lesson is blocked. |
| **A06** · Finder | Give each assertion an independent fixture and preserve both repeats. Version the new check. | Two confirmed link acceptances count as a regression and credit the link choice. A broken setup remains unresolved. No acceptance was observed on the real baseline. |

**Approved study rules.** The two teaching roles share the same total limits as the two solo passes. The operator sets numerical limits before the round. Only a unique prediction supported by a controlled edit may justify an explanation. A no-record reference sees no lesson. The model never receives the target. The operator holds the frozen file digests separately. The new measurements use the existing a0lite harness and the proposed local study programs. This adds no storage service or second host setting.

**Limits of the local pilot.** Discarding overlapping work, keeping a disputed source out of a later comparison, and protecting the private case and expected digests remain operator duties. The current ledger does not enforce those duties. A stop observed after transmission cannot undo provider receipt.

## Evidence checked before approval

| Check | Result and boundary |
|---|---|
| Source identity | The original design and all 67 original linked inputs matched [their recorded hashes](review-evidence/inputs.sha256). The six review documents and [finding list](review-evidence/traceability.csv) matched the review packet. |
| Existing recovery test | Replayed [the cutoff test](lessons/experiments/cutoff_probe.py) with the format 2 binary matching [the archived digest](lessons/results/cutoff.json). All eight events matched, including rejection of the delayed pre-stop submission. |
| Disposable three-attempt series | A was the older observation paired with B. With a dirty watched file, B returned `changed_inputs` and zero bytes. After suspension B returned `suspended` and zero bytes. The same state survived restore and reopen. The new C returned `pending_review` with zero bytes, then `ready` without A after explicit approval. The operator deliberately omitted A. This does not demonstrate automatic revocation of A. |
| Current test menu | Repeated [the four boundary cases](lessons/experiments/boundary.py) twice with the executable and host pins from [the archived selection study](lessons/results/selection_edits.json). Writer and Finder passed. Both local a0lite hosts replied and showed Global activation and a receipt with scripted providers. |
| Reader and simulation checks | The 12 [recipient tests](lessons/experiments/test_recipient.py) passed. The five [simulated checks](review-evidence/reproduction.md) reproduced their expected outputs. The overlap and unexpected link outcomes are simulated. No new model inference, amended Rust build or prospective transfer trial was run. |

## Prioritized Findings & AI Suggestions

The six consolidated blockers contain **32 original findings**. Six were rated Blocker, 21 Major and five Nit. The author accepted all 32 **PROPOSE FIX** recommendations. The original reviewer ratings and recommendations are preserved below.

The scope of this decision is the six consolidated actions, including their supporting observations. **A07–A14 remain queued** with 30 findings. That includes K10, which the reviewer rated Blocker and the consolidated review grouped under the A13 pruning wording correction. This batch leaves K10’s rating and disposition untouched.

[Exact replacement text](#exact-replacement-text) · [Original finding matrix](review-evidence/traceability.csv) · [Applied unified diff](tree-ring-blockers.patch)

Each description comes from the matrix. Each rationale quotes the relevant stage report. Affected scopes refer to the frozen original. Follow an E-number to see the accepted text and its new location in the updated design. Shared replacements appear once.

### K1 · A02 · Keep pinned commands out of amended acceptance [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [226](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L226), [266](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L266), [274–275](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L274-L275) (4. Keep the operating instructions consistent)
* **Discrepancy Description:** Keep pinned commands out of amended acceptance
* **Rationale:** [Coverage](lessons/experiments/coverage_trial.py) lines 67–79, [rehearsal](lessons/rehearse.py) line 145 and [timing](lessons/experiments/quote_timing.py) lines 30–32 and 142–145 require `3ad0746`. [Delivery](lessons/experiments/delivery_probe.py) lines 45–46 and 154–164 switches to that commit. Specify a separate amended test and make it verify the requested revision, binary, fresh ledger and evidence throughout. [Stage 9 · K1](implementation_readiness_report.md#L55)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A tool that switches back to 3ad0746 can succeed while testing the wrong commit. Verify the expected commit, tree and binaries around each amended case and record intentional child revisions.
* ***Proposed Edit:***
  * **Location:** [E10](#e10) (L266) · [E12](#e12) (L274–275)
  * **Change:** Separate the two verification paths · Require fresh delivery and writer tests for the actual subject. The referenced blocks below give the exact text.

### P2 · A03 · Separate blinded input from frozen manifest [`egm-implementation-readiness`] - Severity: Blocker

* **Affected Scope:** [248–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248-L251), [257–262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L262) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Separate blinded input from frozen manifest
* **Rationale:** The plan puts the target in `case.json` and forbids the decision program from seeing it. File names alone leave the engineer to invent the boundary, the unique row key, the digest format and how to prove when the choices were final. A replaced log must not supply its own expected digest. [Stage 9 · P2](implementation_readiness_report.md#L23)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The proposal code, identity and expected outcome cannot be inputs to the decision program. A separate private case, blinded input and operator-held log digest prevent the scorer from accepting a replacement log as its own reference.
* ***Proposed Edit:***
  * **Location:** [E16](#e16) (L255–257) · [E17](#e17) (L262) · [E21](#e21) (L248) · [E32](#e32) (L251)
  * **Change:** Remove discretion in claim selection and blind the future case · Specify complete program handoffs and trusted digests · Use a checked decision controller · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### P1 · A04 · Pin the approved ID at every read [`egm-implementation-readiness`] - Severity: Blocker

* **Affected Scope:** [248–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248-L251), [256–258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L256-L258), [262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L262) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Pin the approved ID at every read
* **Rationale:** The [handoff](lessons/experiments/handoff.py) lines 23–27 validates the latest head. [Quote selection](lessons/experiments/quote_reader.py) lines 122–144 compares reads within a request. A successor approved between turns can pass both checks. In `decide.py` bind each read to the condition, lesson ID, base, check and applicable host chosen in advance. Compare before dispatch and again on return. Withhold a mismatch, discard a late response and keep exposure information. Test a valid same-base successor between rotations and a stop during dispatch. [Stage 9 · P1](implementation_readiness_report.md#L19)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The experiment needs frozen identities across all three rotations, plus fresh validation within each turn. A matching revision alone cannot establish the intended lesson.
* ***Proposed Edit:***
  * **Location:** [E17](#e17) (L262) · [E21](#e21) (L248) · [E22](#e22) (L258) · [E32](#e32) (L251)
  * **Change:** Specify complete program handoffs and trusted digests · Use a checked decision controller · Pin the same evidence across all nine turns · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### K3 · A05 · Restrict model evidence to compatible hosts [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [230](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230), [235–237](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L235-L237), [257–258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L258) (5. Hand a checked observation to a fresh a0lite reader)
* **Discrepancy Description:** Restrict model evidence to compatible hosts
* **Rationale:** [The single host input](lessons/live.py) at lines 62–83 and 177–190 must meet both [model and source requirements](lessons/experiments/recipient.py). Restrict model-facing plugin evidence to 0.19.0. A 0.10.1 record may be inspected directly on that host. Verify zero calls for a mismatched model read. [Stage 9 · K3](implementation_readiness_report.md#L57)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The old-host record passes matching direct validation but cannot satisfy the pinned model validator. Treat zero calls as the expected result for an attempted old-host model request.
* ***Proposed Edit:***
  * **Location:** [E27](#e27) (L230) · [E28](#e28) (L253) · [E32](#e32) (L251)
  * **Change:** Use one host setting without cross-host delivery · Fix the evidence key, menu and plugin outcomes before teaching · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### K4 · A05 · Use research probe for reply without proof [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [198](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L198) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Use research probe for reply without proof
* **Rationale:** The ordinary [host turn](Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) lines 35–54 recognizes a specific pre-contact failure or full success. Reply without Global proof raises and [capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) reports an inconclusive result. Use the [research instrument](lessons/experiments/intervention_host.py) lines 43–64 via [boundary](lessons/experiments/boundary.py) lines 126–137 for separate contact, active layer and receipt signals. [Stage 9 · K4](implementation_readiness_report.md#L58)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The ordinary script treats a reply without Global proof as a failed assertion. The research script reports this state explicitly, allowing the controller to score reply and proof separately.
* ***Proposed Edit:***
  * **Location:** [E26](#e26) (L198) · [E28](#e28) (L253) · [E32](#e32) (L251)
  * **Change:** Distinguish the ordinary host probe from the experimental one · Fix the evidence key, menu and plugin outcomes before teaching · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### K2 · A06 · Classify confirmed Finder acceptance separately [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [249](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L249), [257–259](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L259) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Classify confirmed Finder acceptance separately
* **Rationale:** [Checks](Tree-Ring-Memory/scripts/repository_lessons/checks.py) lines 27–29 and 263–272 and [the oracle](lessons/experiments/selection_oracle.py) lines 121–130 assume link refusal for every completed return. In `measure.py` isolate this assertion, complete both repeats and test a link-only failure with all other controls passing. [Stage 9 · K2](implementation_readiness_report.md#L56)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A double acceptance with passing controls must be detectable and must fail the safety criterion. No real acceptance was observed on the pinned baseline.
* ***Proposed Edit:***
  * **Location:** [E29](#e29) (L249) · [E30](#e30) (L259) · [E32](#e32) (L251)
  * **Change:** Version the independent assertion · Separate a measured Finder failure from an unavailable test · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### D1 · A01 · Reject runs overlapping a stop [`egm-design`] - Severity: Major

* **Affected Scope:** [14](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L14), [30](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L30), [98–104](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L98-L104) (Overview)
* **Discrepancy Description:** Reject runs overlapping a stop
* **Rationale:** [Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 217–251 and 267–280 selects the predecessor before testing and stamps `observed_at` after testing. The [research runner](lessons/experiments/boundary.py) lines 144–190 also stamps at the end. [SQLite](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 307–315, 357–374 and 400–402 keeps the same ID at suspension and checks the recorded time. A pre-stop result could therefore be stamped after the cutoff. This is a timing analysis. No approval bypass was attempted. [Stage 7 · D1](critic_report.md#L13)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The capture timestamp is written after testing. A stop leaves the ID in place, so a run that straddles the stop can satisfy the stored time comparison. The operator must start again.
* ***Proposed Edit:***
  * **Location:** [E02](#e02) (L98–100) · [E03](#e03) (L115) · [E04](#e04) (L184) · [E05](#e05) (L205–207) · [E06](#e06) (L273)
  * **Change:** Separate write receipts from proof of containment · Put the stop before a risky investigation · Specify the clock’s limit · Give the operator an ordered recovery procedure · Exercise delayed, overlapping and disputed work. The referenced blocks below give the exact text.

### F1 · A01 · Read after writes to verify a hold [`egm-style`] - Severity: Major

* **Affected Scope:** [98](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L98), [100](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L100) (When can a teammate use a lesson?)
* **Discrepancy Description:** Read after writes to verify a hold
* **Rationale:** [Write replies](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) at lines 345–346 and 434–441 omit context. Demonstrate a fresh `recall --lesson KEY` after each write. Confirm `suspended` after the stop and `pending_review` for a valid new attempt on the tested checkout. In both cases require empty context and zero usable bytes. [Stage 7 · F1](critic_report.md#L51)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The observed write acknowledgements lack the fields needed to verify a hold. A separate recall also catches an intervening change to the head.
* ***Proposed Edit:***
  * **Location:** [E02](#e02) (L98–100) · [E05](#e05) (L205–207)
  * **Change:** Separate write receipts from proof of containment · Give the operator an ordered recovery procedure. The referenced blocks below give the exact text.

### M4 · A01 · Keep a disputed historical source out of recovery [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [77–84](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L77-L84), [98–104](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L98-L104), [184–186](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L184-L186), [206–207](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L206-L207), [235–236](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L235-L236) (What earns a ring)
* **Discrepancy Description:** Keep a disputed historical source out of recovery
* **Rationale:** [SQLite suspension](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 353–369 affects the head. Approval lines 400–409 checks the cutoff on the new measurement. [Historical eligibility](Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) lines 345–357 can still accept an older, individually unsuspended source. A team that doubts that earlier observation could accidentally select it again. [Stage 8 · M4](intermediate_zoom_out_report.md#L23)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Stopping B blocks the pair served by B. An earlier A can remain selectable when C is reviewed. Inspect the evidence for A and exclude a disputed source during recovery. This depends on the trusted operator.
* ***Proposed Edit:***
  * **Location:** [E01](#e01) (L84) · [E06](#e06) (L273)
  * **Change:** Check the source of a historical comparison · Exercise delayed, overlapping and disputed work. The referenced blocks below give the exact text.

### S1 · A01 · Stop before risky testing [`egm-structural`] - Severity: Major

* **Affected Scope:** [98](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L98), [113–119](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L113-L119) (When can a teammate use a lesson?)
* **Discrepancy Description:** Stop before risky testing
* **Rationale:** The team procedure jumps from predictions to testing. Put a stop and fresh read before a risky investigation. Disable delivery on failed confirmation. See the [team instructions](lessons/team_round.md#how-to-run-the-next-round-with-a-team) and [operator guide](lessons/operator.md#stop-advice-before-a-risky-recheck). [Stage 7 · S1](critic_report.md#L41)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The intervention can start from the team section alone. The prerequisite belongs before the first risky test as well as in recovery.
* ***Proposed Edit:***
  * **Location:** [E03](#e03) (L115) · [E07](#e07) (L204) · [E05](#e05) (L205–207)
  * **Change:** Put the stop before a risky investigation · Make the exception visible at entry · Give the operator an ordered recovery procedure. The referenced blocks below give the exact text.

### T1 · A01 · Verify suspended status and ID as well as bytes [`egm-style`] - Severity: Major

* **Affected Scope:** [184](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L184), [207–208](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L207-L208) (2. Isolate the feature and define a valid attempt)
* **Discrepancy Description:** Verify suspended status and ID as well as bytes
* **Rationale:** An empty response on a dirty tree can mean temporary mismatch. Verify the expected ID, `suspended` status, empty context and zero bytes on a fresh read, as in the [CLI tests](Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs) lines 428–437. Disable delivery if unconfirmed. [Stage 9 · T1](implementation_readiness_report.md#L71)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** In the disposable check both changed inputs and suspension yielded zero bytes. Status and expected ID distinguish a persisted stop from an ordinary hold.
* ***Proposed Edit:***
  * **Location:** [E02](#e02) (L98–100) · [E05](#e05) (L205–207) · [E06](#e06) (L273)
  * **Change:** Separate write receipts from proof of containment · Give the operator an ordered recovery procedure · Exercise delayed, overlapping and disputed work. The referenced blocks below give the exact text.

### K9 · A02 · Isolate the old watch list and offline override [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [208](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L208), [271–272](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L271-L272) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Isolate the old watch list and offline override
* **Rationale:** [Checkout assessment](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) lines 208–217 allows `unchanged_inputs` with `--allow-unchanged`. Specify strict `scan` and `recall` for live use. The [normal watch list](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 51–54 now includes the writer. Recreate the old omission in the [disposable stress fixture](lessons/experiments/stress.py) lines 39–67 and 89–103. Compare strict and offline reads, then verify the expanded watch identifies the edit. [Stage 9 · K9](implementation_readiness_report.md#L63)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The normal continuity watch already includes the writer. Only a disposable setup with the old list can demonstrate what the old shortcut missed. Keep both live commands strict.
* ***Proposed Edit:***
  * **Location:** [E08](#e08) (L208) · [E11](#e11) (L272)
  * **Change:** Keep the offline exception out of live reads · Test the missed dependency without weakening live checks. The referenced blocks below give the exact text.

### M1 · A02 · Pinned replay cannot accept a later build [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [155–159](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L155-L159), [226](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L226), [230](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230), [266–275](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L266-L275) (1. Establish the baseline)
* **Discrepancy Description:** Pinned replay cannot accept a later build
* **Rationale:** [Delivery](lessons/experiments/delivery_probe.py) lines 45–46 and 154–164 switches a clone to `3ad0746`. [Timing tests](lessons/experiments/quote_timing.py) lines 30–31 and 142–157, [writer coverage](lessons/experiments/coverage_trial.py) lines 67–79 and [rehearsal](lessons/rehearse.py) line 145 require that revision. A successful baseline run cannot clear an amended checkout. [Stage 8 · M1](intermediate_zoom_out_report.md#L11)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Changing the reproduction inputs would destroy the comparison to the frozen build. A second procedure with new subject identities preserves the historical test.
* ***Proposed Edit:***
  * **Location:** [E10](#e10) (L266) · [E12](#e12) (L274–275)
  * **Change:** Separate the two verification paths · Require fresh delivery and writer tests for the actual subject. The referenced blocks below give the exact text.

### P6 · A02 · Verify the intended amended revision [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [226](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L226), [266–275](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L266-L275) (4. Keep the operating instructions consistent)
* **Discrepancy Description:** Verify the intended amended revision
* **Rationale:** The [recovery guide](lessons/REPRODUCE.md) lines 57–61 checks the original commit, tree and exact protocol bytes. The [measurement program](lessons/experiments/selection_oracle.py) lines 164–181 also pins its base. Distinguish historical commands from amended acceptance. The latter needs an explicit new commit, private fresh capture paths, a separate ledger and assertions about the new live handoff. [Stage 9 · P6](implementation_readiness_report.md#L41)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Changing even the protocol text breaks the byte comparison in the recovery guide. Rebuild and recheck the new checkout separately, with its own ledger and reports.
* ***Proposed Edit:***
  * **Location:** [E09](#e09) (L226) · [E10](#e10) (L266) · [E12](#e12) (L274–275)
  * **Change:** Verify both operator edits · Separate the two verification paths · Require fresh delivery and writer tests for the actual subject. The referenced blocks below give the exact text.

### C3 · A03 · Two predictions must yield one lesson fairly [`egm-comprehension`] - Severity: Major

* **Affected Scope:** [117–119](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L117-L119), [255–258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L255-L258) (When the team interrupts routine work)
* **Discrepancy Description:** Two predictions must yield one lesson fairly
* **Rationale:** The teaching round produces a builder prediction, a challenger prediction and two solo responses. The next step refers to “the two claims” and later to one frozen record per condition. It never explains how each condition’s competing predictions become a single reviewed lesson under the same key, especially when the agents propose different tests. That decision determines which evidence the next reader sees and could introduce an operator preference into the comparison. [Stage 6 · C3](comprehension_report.md#L18)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A fresh reader could not infer how the operator turns two predictions into one record. A shared prediction format and a unique matching result keep that choice independent of operator preference.
* ***Proposed Edit:***
  * **Location:** [E13](#e13) (L117–118) · [E16](#e16) (L255–257) · [E17](#e17) (L262)
  * **Change:** Agree on a single rule before revealing predictions · Remove discretion in claim selection and blind the future case · Specify complete program handoffs and trusted digests. The referenced blocks below give the exact text.

### K7 · A03 · Specify interfaces, budgets, timing and retests [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [247–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L247-L251), [255–262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L255-L262) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Specify interfaces, budgets, timing and retests
* **Rationale:** [Collection](lessons/experiments/selection.py) lines 71–120 and [measurement](lessons/experiments/selection_oracle.py) lines 164–207 assume six edits, 54 decisions and a pinned base. Define new interfaces, fields, unique proposal / condition / rotation rows, order, exact digested bytes and error handling. Require numerical caps and their allocation before teaching. Match each blocked read to its retest and define the delay clock. [Stage 9 · K7](implementation_readiness_report.md#L61)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The archived programs use a fixed set of six edits. New proposals need declared inputs, frozen bytes, unique rows, cost limits and clocks. Hold-to-retest time is separate from time to confirmed failure.
* ***Proposed Edit:***
  * **Location:** [E14](#e14) (L247) · [E15](#e15) (L250) · [E16](#e16) (L255–257) · [E17](#e17) (L262) · [E22](#e22) (L258) · [E31](#e31) (L260) · [E32](#e32) (L251)
  * **Change:** Document inputs and ownership · Separate the scorer’s inputs from the reader’s · Remove discretion in claim selection and blind the future case · Specify complete program handoffs and trusted digests · Pin the same evidence across all nine turns · Define the retest match, costs and delay · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### F4 · A04 · State the cutoff for suppression [`egm-style`] - Severity: Major

* **Affected Scope:** [111](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L111) (How a teammate retrieves a small, dated answer)
* **Discrepancy Description:** State the cutoff for suppression
* **Rationale:** [Final validation](lessons/experiments/quote_reader.py) lines 141–150 can suppress a response if it sees the stop. It cannot guarantee suppression after that check or retrieve [evidence already received](lessons/results/quote_inflight.json). [Stage 7 · F4](critic_report.md#L54)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The final check can observe a stop that has already committed. It cannot enforce a stop occurring after that check or reverse a completed transmission.
* ***Proposed Edit:***
  * **Location:** [E18](#e18) (L111) · [E20](#e20) (L239)
  * **Change:** Bound what a late stop can prevent · Separate provider exposure from release of a choice. The referenced blocks below give the exact text.

### I2 · A04 · Keep confirmed exposure on error [`egm-inventive-catalyst`] - Severity: Major

* **Affected Scope:** [230–239](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230-L239), [258–262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L258-L262), [274](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L274) (5. Hand a checked observation to a fresh a0lite reader)
* **Discrepancy Description:** Keep confirmed exposure on error
* **Rationale:** The [local provider](lessons/experiments/isolated.py) reads the request before inference. The [wrapper](lessons/experiments/quote_reader.py) at lines 128–147 and 181–187 can lose receipt counts on an exception. The [timing record](lessons/results/quote_inflight.json) shows 386 evidence bytes received before a late stop suppressed an answer. That test covers completed generation. A failure after receipt still needs separate accounting. [Stage 5 · I2](zoom_out_report.md#L38)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The simulated exception paths lost counters after handoff. A verified request body establishes receipt even if inference fails. Preserve known counts and distinguish uncertainty from zero.
* ***Proposed Edit:***
  * **Location:** [E20](#e20) (L239) · [E22](#e22) (L258) · [E32](#e32) (L251)
  * **Change:** Separate provider exposure from release of a choice · Pin the same evidence across all nine turns · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### K5 · A04 · Match every read to the frozen condition [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [248](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248), [256–258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L256-L258), [262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L262) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Match every read to the frozen condition
* **Rationale:** [Validation](lessons/experiments/recipient.py) lines 120–129 and [selection](lessons/experiments/quote_reader.py) lines 100–124 and 141–143 permit a new valid head between calls. Test the frozen arm, key, ID, base and host against each read. An intervening successor must cause a hold before any new transmission. [Stage 9 · K5](implementation_readiness_report.md#L59)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Test a successor approved on the same base. A held slot may record the unexpected ID for diagnosis. It must never expose the new record to the reader.
* ***Proposed Edit:***
  * **Location:** [E21](#e21) (L248) · [E22](#e22) (L258) · [E32](#e32) (L251)
  * **Change:** Use a checked decision controller · Pin the same evidence across all nine turns · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### M2 · A04 · Verify frozen IDs across rotations [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [248–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248-L251), [256–258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L256-L258), [262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L262), [276](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L276) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Verify frozen IDs across rotations
* **Rationale:** The [reader](lessons/experiments/handoff.py) lines 23–27 obtains the latest head. The [validator](lessons/experiments/recipient.py) lines 120–129 checks that the response agrees with itself. The [selector](lessons/experiments/quote_reader.py) lines 100–144 checks stability within a request. A new approved ID between calls can satisfy all three tests and violate the frozen study conditions. [Stage 8 · M2](intermediate_zoom_out_report.md#L17)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The current head can change between clean, individually valid reads. Compare the lesson and packet against the original condition on every turn.
* ***Proposed Edit:***
  * **Location:** [E21](#e21) (L248) · [E22](#e22) (L258) · [E32](#e32) (L251)
  * **Change:** Use a checked decision controller · Pin the same evidence across all nine turns · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### D5 · A05 · Add exact-key route and pinned host [`egm-design`] - Severity: Major

* **Affected Scope:** [12](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L12), [68–71](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L68-L71), [97](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L97), [108–111](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L108-L111), [121](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L121) (Overview)
* **Discrepancy Description:** Add exact-key route and pinned host
* **Rationale:** [Search](lessons/experiments/route.py) lines 29–40 cannot find `writer_boundaries` among the ten public cards. The [separate runner](lessons/experiments/boundary.py) supplies this exact key. Show both entry routes and a direct read such as `show writer_boundaries --time current --field why`. [Model validation](lessons/experiments/recipient.py) lines 130–137 requires a0lite 0.19.0 even for local questions. The [0.10.1 case](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) permits only direct inspection on its matching host. [Stage 7 · D5](critic_report.md#L31)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The writer example uses an exact key outside search. Provide the direct quote path and explain the host pinned for optional model selection.
* ***Proposed Edit:***
  * **Location:** [E23](#e23) (L54–55) · [E24](#e24) (L71) · [E25](#e25) (L110) · [E27](#e27) (L230) · [E28](#e28) (L253)
  * **Change:** Show the two ways to reach the same checked read · Name the second capture route and the reader’s host · Give a working exact-key lookup · Use one host setting without cross-host delivery · Fix the evidence key, menu and plugin outcomes before teaching. The referenced blocks below give the exact text.

### P3 · A05 · Define host, evidence key and menu per family [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [230–237](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230-L237), [248–249](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248-L249), [257–259](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L259) (5. Hand a checked observation to a fresh a0lite reader)
* **Discrepancy Description:** Define host, evidence key and menu per family
* **Rationale:** [Selection](lessons/experiments/selection.py) lines 52–68 uses `inferred_project`, `finder` and `host`. [Boundary tests](lessons/experiments/boundary.py) lines 25–28 and 112–141 add four different keys. [Reader settings](lessons/live.py) provide one host. [Validation](lessons/experiments/recipient.py) lines 130–137 pins model use to 0.19.0. Specify each family’s key, measured host and mapping to the three assertions. Keep the older host as a separate control with direct lookup. [Stage 9 · P3](implementation_readiness_report.md#L29)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Research keys differ from the historical study’s family names. Fix the evidence source and menu before predictions so both conditions receive comparable inputs.
* ***Proposed Edit:***
  * **Location:** [E27](#e27) (L230) · [E28](#e28) (L253)
  * **Change:** Use one host setting without cross-host delivery · Fix the evidence key, menu and plugin outcomes before teaching. The referenced blocks below give the exact text.

### T2 · A05 · One reader host limits model use [`egm-style`] - Severity: Major

* **Affected Scope:** [230](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230), [237](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L237) (5. Hand a checked observation to a fresh a0lite reader)
* **Discrepancy Description:** One reader host limits model use
* **Rationale:** Two host roles can imply two settings. The [pinned reader](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) has one. For host evidence use `show` on the measured host. `ask` requires 0.19.0. Keep `plugin_0101` direct-only. [Stage 9 · T2](implementation_readiness_report.md#L72)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A single setting cannot point at two different hosts in one turn. Document the one eligible path for a model and the separate direct inspection path.
* ***Proposed Edit:***
  * **Location:** [E24](#e24) (L71) · [E27](#e27) (L230)
  * **Change:** Name the second capture route and the reader’s host · Use one host setting without cross-host delivery. The referenced blocks below give the exact text.

### Z1 · A05 · One host input limits model eligibility [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [230–237](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230-L237), [257–259](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L259) (5. Hand a checked observation to a fresh a0lite reader)
* **Discrepancy Description:** One host input limits model eligibility
* **Rationale:** [The wrapper](lessons/live.py) at lines 62–83 and 177–198 passes the same host to recall and inference. [Recipient validation](lessons/experiments/recipient.py) at lines 130–137 requires that host to match the model pin and any recorded host. The [guide](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) limits `plugin_0101` to direct inspection. Synthetic validation admitted its matching direct read and rejected its model read. [Stage 5 · Z1](zoom_out_report.md#L26)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The same path supplies the host for recall and inference. Limit model decisions to an eligible measured host while preserving the other version as a control.
* ***Proposed Edit:***
  * **Location:** [E24](#e24) (L71) · [E27](#e27) (L230) · [E28](#e28) (L253)
  * **Change:** Name the second capture route and the reader’s host · Use one host setting without cross-host delivery · Fix the evidence key, menu and plugin outcomes before teaching. The referenced blocks below give the exact text.

### I1 · A06 · Independent link check with controls [`egm-inventive-catalyst`] - Severity: Major

* **Affected Scope:** [249–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L249-L251), [257–260](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L260) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Independent link check with controls
* **Rationale:** The [menu](lessons/experiments/selection.py) offers a choice to check whether startup refuses a symbolic link. The [existing fixture](Tree-Ring-Memory/scripts/repository_lessons/checks.py) at lines 22–29 and 240–272 requires refusal before it returns. Every completed return names the refusal as successful. Unexpected acceptance raises an exception. The [boundary runner](lessons/experiments/boundary.py) at lines 116–124 and 152–172 then reports `probe_unavailable`. The [scorer](lessons/experiments/score_selection.py) never sees this specific failure as a failed assertion. [Stage 5 · I1](zoom_out_report.md#L18)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Independent fixtures allow status and ordinary startup to remain measured when the link assertion fails. A changed instrument also needs a fresh check version and baseline.
* ***Proposed Edit:***
  * **Location:** [E29](#e29) (L249) · [E30](#e30) (L259) · [E32](#e32) (L251)
  * **Change:** Version the independent assertion · Separate a measured Finder failure from an unavailable test · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### P4 · A06 · Represent a measured link failure [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [249–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L249-L251), [259](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L259) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Represent a measured link failure
* **Rationale:** The [Finder fixture](Tree-Ring-Memory/scripts/repository_lessons/checks.py) lines 240–272 raises on unexpected link acceptance. [The runner](lessons/experiments/boundary.py) lines 144–172 can stop before the second repeat. [Scoring](lessons/experiments/score_selection.py) lines 16–22 expects a measured Boolean. Record confirmed acceptance twice as a failed assertion. A separate fixture with broken setup must remain unresolved. [Stage 9 · P4](implementation_readiness_report.md#L33)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A failed assertion and an unavailable test support different decisions. Require separate acceptance cases and retain each repeat.
* ***Proposed Edit:***
  * **Location:** [E29](#e29) (L249) · [E30](#e30) (L259) · [E32](#e32) (L251)
  * **Change:** Version the independent assertion · Separate a measured Finder failure from an unavailable test · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### Z2 · A06 · Finder link failure can disappear [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [248–251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248-L251), [257–260](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L260) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Finder link failure can disappear
* **Rationale:** The [menu](lessons/experiments/selection.py) offers a choice to check whether startup refuses a symbolic link. The [existing fixture](Tree-Ring-Memory/scripts/repository_lessons/checks.py) at lines 22–29 and 240–272 requires refusal before it returns. Every completed return names the refusal as successful. Unexpected acceptance raises an exception. The [boundary runner](lessons/experiments/boundary.py) at lines 116–124 and 152–172 then reports `probe_unavailable`. The [scorer](lessons/experiments/score_selection.py) never sees this specific failure as a failed assertion. [Stage 5 · Z2](zoom_out_report.md#L18)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The simulated unexpected acceptance and broken setup produced the same unavailable result. Measure link behavior before turning a product failure into an exception.
* ***Proposed Edit:***
  * **Location:** [E29](#e29) (L249) · [E30](#e30) (L259) · [E32](#e32) (L251)
  * **Change:** Version the independent assertion · Separate a measured Finder failure from an unavailable test · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

### K11 · A02 · Verify operator links and CLI help [`egm-codebase-details`] - Severity: Nit

* **Affected Scope:** [226](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L226), [270](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L270) (4. Keep the operating instructions consistent)
* **Discrepancy Description:** Verify operator links and CLI help
* **Rationale:** [Documentation instructions](Tree-Ring-Memory/docs/AGENTS.md) lines 35–39 call for checking links and CLI help. Include both in verification of the two new operator edits. [Stage 9 · K11](implementation_readiness_report.md#L65)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Checking the changed instructions against help and relative links is inexpensive and catches operational drift that the Rust tests cannot see.
* ***Proposed Edit:***
  * **Location:** [E09](#e09) (L226)
  * **Change:** Verify both operator edits. The referenced blocks below give the exact text.

### F9 · A04 · Identify evidence bytes and model calls [`egm-style`] - Severity: Nit

* **Affected Scope:** [121](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L121) (When the team interrupts routine work)
* **Discrepancy Description:** Identify evidence bytes and model calls
* **Rationale:** Name the destination. The [post-stop request](lessons/results/rehearsal.json) sent zero evidence bytes to the model and made zero model calls. [Stage 7 · F9](critic_report.md#L59)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The archived record supports a precise statement about evidence bytes sent to the model and calls. It does not measure all process traffic.
* ***Proposed Edit:***
  * **Location:** [E19](#e19) (L121)
  * **Change:** Name what the post-stop measurement counted. The referenced blocks below give the exact text.

### C4 · A05 · Map capture, search, controls and menu [`egm-comprehension`] - Severity: Nit

* **Affected Scope:** [108](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L108), [195–198](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L195-L198), [204](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L204), [234](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L234), [257–259](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257-L259) (How a teammate retrieves a small, dated answer)
* **Discrepancy Description:** Map capture, search, controls and menu
* **Rationale:** The document mentions eight capture checks, ten searchable descriptions, four extra exact-key controls and three test choices. It does not explain how those sets overlap or identify the three choices by check name. A short mapping would help a new operator distinguish what to capture, what can be found through search and what gets scored. [Stage 6 · C4](comprehension_report.md#L21)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The different counts represent different operations. The proposed table connects searchable records and exact-key controls to the three scored options in each family.
* ***Proposed Edit:***
  * **Location:** [E23](#e23) (L54–55) · [E24](#e24) (L71) · [E25](#e25) (L110) · [E28](#e28) (L253)
  * **Change:** Show the two ways to reach the same checked read · Name the second capture route and the reader’s host · Give a working exact-key lookup · Fix the evidence key, menu and plugin outcomes before teaching. The referenced blocks below give the exact text.

### C5 · A05 · Define Finder and Global receipt [`egm-comprehension`] - Severity: Nit

* **Affected Scope:** [20](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L20), [196–198](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L196-L198), [257](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L257), [272](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L272) (The Problem)
* **Discrepancy Description:** Define Finder and Global receipt
* **Rationale:** “Finder” and “Global recall receipt” appear without an explanation of their roles in normal Tree Ring operation. The host check explicitly distinguishes provider contact from producing a receipt, yet the verification example specifies only provider contact. Define what Finder does and what observable event the receipt confirms so a newcomer can interpret those checks. [Stage 6 · C5](comprehension_report.md#L24)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A newcomer needs to know which metadata file is being checked and what an activation receipt proves. An active layer is distinct from a provider reply or retrieval of a particular note.
* ***Proposed Edit:***
  * **Location:** [E26](#e26) (L198) · [E28](#e28) (L253)
  * **Change:** Distinguish the ordinary host probe from the experimental one · Fix the evidence key, menu and plugin outcomes before teaching. The referenced blocks below give the exact text.

### I3 · A05 · Keep older host as control [`egm-inventive-catalyst`] - Severity: Nit

* **Affected Scope:** [230–237](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230-L237), [248–258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248-L258) (5. Hand a checked observation to a fresh a0lite reader)
* **Discrepancy Description:** Keep older host as control
* **Rationale:** [The wrapper](lessons/live.py) at lines 62–83 and 177–198 passes the same host to recall and inference. [Recipient validation](lessons/experiments/recipient.py) at lines 130–137 requires that host to match the model pin and any recorded host. The [guide](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) limits `plugin_0101` to direct inspection. Synthetic validation admitted its matching direct read and rejected its model read. [Stage 5 · I3](zoom_out_report.md#L26)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The simpler experiment needs one supported reader host. Test the older host directly without introducing a second routing or validation layer.
* ***Proposed Edit:***
  * **Location:** [E27](#e27) (L230) · [E28](#e28) (L253) · [E32](#e32) (L251)
  * **Change:** Use one host setting without cross-host delivery · Fix the evidence key, menu and plugin outcomes before teaching · Add negative tests to the existing proposed test file. The referenced blocks below give the exact text.

## Exact replacement text

Each E-number records one replacement. Its two links identify the original lines and the corresponding applied lines. The content in every block below matches the updated design.

The [unified diff](tree-ring-blockers.patch) contains the same changes in document order. Existing links inside the applied text are relative to the design’s directory.

| Action | Review focus | Replacements |
|---|---|---|
| A01 | Confirm a durable stop and start a fresh measurement | [E01](#e01), [E02](#e02), [E03](#e03), [E04](#e04), [E07](#e07), [E05](#e05), [E06](#e06) |
| A02 | Verify the intended build | [E08](#e08), [E09](#e09), [E10](#e10), [E11](#e11), [E12](#e12) |
| A03 | Freeze a fair comparison before seeing the outcome | [E13](#e13), [E14](#e14), [E21](#e21), [E15](#e15), [E32](#e32), [E16](#e16), [E22](#e22), [E31](#e31), [E17](#e17) |
| A04 | Keep each lesson fixed and count actual exposure | [E18](#e18), [E19](#e19), [E20](#e20), [E21](#e21), [E32](#e32), [E22](#e22), [E17](#e17) |
| A05 | Match the three menus to the available hosts and checks | [E23](#e23), [E24](#e24), [E25](#e25), [E26](#e26), [E27](#e27), [E32](#e32), [E28](#e28) |
| A06 | Distinguish a failed Finder check from an invalid fixture | [E29](#e29), [E32](#e32), [E30](#e30) |

### E01

**A01** · Check the source of a historical comparison · Original lines [84](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L84) (What earns a ring) · [Applied lines 86](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L86)

~~~markdown
- **Historical comparison.** At approval the operator may select one earlier opposite result with `--contrast`. It must still be eligible by time, unsuspended, and from the same lesson and version of the check. It can predate the immediate predecessor. The reader may quote the earlier procedure or observation. Only the current finding supplies guidance. Check the original report and controls for both sources. Suspending the current finding stops delivery of the pair. It leaves an earlier, separately stored observation eligible for later selection if that observation still passes the rules. If the earlier source is in dispute, record its ID in the operator’s incident notes and omit it from subsequent approvals until the dispute is resolved. Use `withdraw` if the whole series must be removed.
~~~

### E02

**A01** · Separate write receipts from proof of containment · Original lines [98–100](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L98-L100) (When can a teammate use a lesson?) · [Applied lines 100–102](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L100-L102)

~~~markdown
| A contradiction or risk of harm | Pause delivery for that key. Suspend the expected head before investigating. | Issue a fresh `recall --lesson KEY`. Require the same ID, `suspended`, empty `context` and `used_bytes` of zero. Keep delivery disabled if any check fails. Empty context alone can mean the checkout changed. |
| A committed stop | The checkout returns to the original revision | Keep that lesson suspended. A simple checkout mismatch could have cleared on return. A committed stop survives restart and rollback. |
| The operator has confirmed the stop and discarded overlapping work | Start a new capture after confirmation. File the fresh result against the suspended ID. | Read the new ID on its tested checkout and host. A valid new entry must show `pending_review` and zero usable bytes. Review its proof, approve that exact ID and confirm `ready` on a new read before using it. |
~~~

### E03

**A01** · Put the stop before a risky investigation · Original lines [115](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L115) (When the team interrupts routine work) · [Applied lines 117](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L117)

~~~markdown
Between reviews, agents collect candidate findings while the deployed model, instructions and required checks stay fixed. Recheck ordinary changes when requested. Open a short [team investigation](../../lessons/team_round.md) when a contradiction, missed failure or disagreement could change the next action. If a lesson is suspect, first [confirm the stop](#when-can-a-teammate-use-a-lesson) and discard every capture already in progress. A test run alone cannot suspend advice.
~~~

### E04

**A01** · Specify the clock’s limit · Original lines [184](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L184) (2. Isolate the feature and define a valid attempt) · [Applied lines 186](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L186)

~~~markdown
- Store a stop and its cutoff together. Reject a new entry or approval measured at or before that cutoff. Never lower the cutoff when the clock moves backward. A failed stop requires disabling delivery until the operator confirms containment. [Capture](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) stamps the observation after the check. Suspension preserves the entry ID. The operator must discard a run that overlaps the stop even when its timestamp is later. The ledger cannot prove when the run began.
~~~

### E05

**A01** · Give the operator an ordered recovery procedure · Original lines [205–207](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L205-L207) (3. Connect a fixed test to one reviewed result) · [Applied lines 209–211](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L209-L211)

~~~markdown
2. **Inspect and record.** Recompute the SHA-256 of `report.json` against `proof.json`, inspect controls, binary and check identities, then verify the proof digest in `trial.json`. The CLI checks the proof bytes and declared fields against the trial and Git manifest. It does not reopen the report. Confirm that the test actually used the stated host. The probe digest covers selected scripts. Check for other changed dependencies before relying on it. `record --proof` accepts a trial on standard input from the current history, including an ancestor. The write returns its ID and a recording acknowledgement. For a new entry use a separate `recall --lesson KEY` to verify the returned ID and the hold.
3. **Compare and approve.** Use `investigate` to compare consecutive measurements. Treat changed paths as leads and test each proposed cause. A changed check name or digest starts a baseline. On the exact clean tested checkout, review the original proof, limits and proposed guidance. Use `approve --expected ID` for a conclusive finding, including a failure with a specific caution. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. Confirm `ready` and the approved ID on a fresh recall before delivery.
4. **Contain and recover.** Perform this step **before** any risky retest. Use the common checkout, store and host options above. Run `suspend --lesson KEY --expected ID --by ACTOR --reason REASON` with `safety`, `recheck`, `changed-check` or `failed-setup`. Confirm the stop by [fresh recall](#when-can-a-teammate-use-a-lesson), even on a dirty tree. On failure, leave delivery disabled and inspect the actual head. Cancel or discard work started before confirmation. Restart at step 1 with a new output directory and a measurement strictly later than the cutoff. A changed predecessor requires a fresh inspection. Never retry an old approval to recover.
~~~

### E06

**A01** · Exercise delayed, overlapping and disputed work · Original lines [273](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L273) (7. Verify and roll back) · [Applied lines 316](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L316)

~~~markdown
| Durable stop | Use separate disposable stores for the [historical interruption and delayed retry](../../lessons/results/cutoff.json) at `f8b4fb6` and `3ad0746`. Keep the former as a failure control. In format 2, confirm a stop on a dirty tree, restore the checkout and reopen. Discard an overlapping run. Reject pre-stop backfill even after a fresh approval and pruning. Preserve the newer head and an unrelated eligible key. If A is the disputed source paired with B, stop B and approve a new C without A. Verify A is absent from the delivered packet. |
~~~

### E07

**A01** · Make the exception visible at entry · Original lines [204](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L204) (3. Connect a fixed test to one reviewed result) · [Applied lines 206–208](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L206-L208)

~~~markdown
For a risky replay, start with step 4. For an ordinary new finding, use steps 1–3 and 5.

1. **Capture.** Start with `continuity`. The target note must cross workflows and the unrelated note must stay hidden. Repeat separately with `inferred_project`. Run the [full eight checks](../../lessons/operator.md#checks-for-this-repository) with the intended host. Use a new private output directory for each run. A nonzero exit can mean a measured failure, an inconclusive control or failed setup. Inspect the result before classifying it.
~~~

### E08

**A02** · Keep the offline exception out of live reads · Original lines [208](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L208) (3. Connect a fixed test to one reviewed result) · [Applied lines 212](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L212)

~~~markdown
5. **Read.** For live use, omit `--allow-unchanged` from both `scan` and `recall`. Reject `unchanged_inputs` at the reader. Limit `scan` to 256 series and operator `history` to 512 attempts per key. Reject an oversized listing in full. Continue to allow exact-key lookup. Before returning `recall`, recheck Git state and compare the ledger snapshot again. On a hold return empty `context` and zero `used_bytes`. On any command error discard the result and earlier copies.
~~~

### E09

**A02** · Verify both operator edits · Original lines [226](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L226) (4. Keep the operating instructions consistent) · [Applied lines 230](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L230)

~~~markdown
**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Include the report check and the instruction to disable delivery if a stop cannot be confirmed. Include the fresh read and discard rule from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.
~~~

### E10

**A02** · Separate the two verification paths · Original lines [266](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L266) (7. Verify and roll back) · [Applied lines 305–309](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L305-L309)

~~~markdown
**Historical reproduction.** Use the [reproduction guide](../../lessons/REPRODUCE.md) on `3ad0746` first. Only this run checks the original tree, archived protocol bytes and pinned test counts. [Delivery](../../lessons/experiments/delivery_probe.py), [timing](../../lessons/experiments/quote_timing.py), [writer coverage](../../lessons/experiments/coverage_trial.py) and [rehearsal](../../lessons/rehearse.py) pin or restore this commit. Keep their original files and outputs unchanged. A successful run of any of them cannot accept another revision.

**Amended acceptance.** Document this separate procedure in `lesson-transfer/README.md`. The operator supplies the intended full commit before testing. Resolve its tree independently with Git. Use a fresh, clean disposable checkout at that commit, a new locked build directory, new private evidence directories and a new ledger for each checkout. Repeat the build and compatibility checks below. Record the commit, tree, both executable digests, runner and check digests, and applicable host commits before each case and verify them again afterward. Reject an unexpected switch, dirty source, reused record or mismatched binary. Use the new build’s [companion](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and [Reader](../../lessons/experiments/capture.py) with explicit paths. Follow the identity checks in [the cutoff probe](../../lessons/experiments/cutoff_probe.py).

For planned changes use an additional disposable clone. Start at the intended amended commit. At each planned transition capture the child commit and tree after checking the exact expected diff and parent. Build and measure that revision. Keep the same worktree and ledger across transitions within a case. Label every result with its actual subject. Return to a clean copy of the intended amended commit for the final handoff. Reject a report from `3ad0746` offered as evidence for a different subject, even if every test in it passed.
~~~

### E11

**A02** · Test the missed dependency without weakening live checks · Original lines [272](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L272) (7. Verify and roll back) · [Applied lines 315](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L315)

~~~markdown
| Source and host changes | Test comments, dirty files, new paths, renames, divergent history and a changed check. Recreate the [old continuity watch list](../../lessons/experiments/stress.py) only in an isolated fixture. With only the omitted writer changed on a clean descendant, require strict `recheck_revision` with zero bytes. In this fixture alone compare the offline override’s `unchanged_inputs`. Repeat from the base with the current writer watch and require `changed_inputs`. The [historical host comparison](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) at [`65494a6`](../../lessons/results/replay.json) should reach the provider on 0.10.1 and fail before contact on 0.11.3. Test the amended plugin separately against the two study hosts. |
~~~

### E12

**A02** · Require fresh delivery and writer tests for the actual subject · Original lines [274–275](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L274-L275) (7. Verify and roll back) · [Applied lines 317–318](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L317-L318)

~~~markdown
| Evidence and delivery | On the pinned build run the [archive audit](../../lessons/experiments/audit.py), [Git proof check](../../lessons/experiments/proof_archive.py), [14 delivery cases](../../lessons/results/quote_delivery.json) and [timing checks](../../lessons/results/quote_inflight.json). For amended acceptance use new evidence and the [checked selector](../../lessons/experiments/quote_reader.py) to repeat the same ordered scenarios without the pinned drivers. Compare each expected status, disclosure and call count. Use the original event sequence as the expected behavior, substituting fresh IDs, hosts, byte counts and times from that fixture. Only the two approved reads may reach the provider. Run [recipient tests](../../lessons/experiments/test_recipient.py) separately. Check byte and token limits at exact fit and one unit over. Exercise the stop before dispatch and after receipt. |
| Operator handoff | Run the [archived writer rehearsal](../../lessons/REPRODUCE.md#9-rehearse-a-complete-learning-round) only on its pinned base. On the amended base capture and approve `writer_boundaries`. Exercise a documentation-only child, the [isolated explicit-name edit and restoration](../../lessons/experiments/coverage_trial.py), in order. Require a hold before each fresh review. Only the explicit name should fail on the edited build. Require both controls to pass throughout. Verify exact quotes, a new ID and approval for a stronger explanation, abstention handling and zero calls after a confirmed stop. Finish with fresh evidence on the amended commit. |
~~~

### E13

**A03** · Agree on a single rule before revealing predictions · Original lines [117–118](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L117-L118) (When the team interrupts routine work) · [Applied lines 119–120](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L119-L120)

~~~markdown
1. Use the same test menu for both conditions. The builder and challenger separately predict all test outcomes and name a result that would refute each claim. A solo agent takes both turns in sequence. Freeze the two predictions in each condition before revealing the results.
2. The operator tests a baseline, one minimal edit and a restoration. Apply the same rule to each pair of predictions. Save the observation and the check that exposed a failure. Record a cause only when a controlled change distinguishes the claims. Leave it unknown otherwise.
~~~

### E14

**A03** · Document inputs and ownership · Original lines [247](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L247) (6. Test whether the next agent chooses a better check) · [Applied lines 253](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L253)

~~~markdown
| `lesson-transfer/README.md` | Document the operator’s freeze sequence, private and blinded inputs, numerical budgets, identities, checks, study exclusion log and reproducible commands. Include separate historical and amended acceptance instructions. |
~~~

### E15

**A03** · Separate the scorer’s inputs from the reader’s · Original lines [250](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L250) (6. Test whether the next agent chooses a better check) · [Applied lines 256](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L256)

~~~markdown
| `lesson-transfer/score.py` | Recheck the operator’s frozen digests, reject contaminated or incomplete records, derive failing tests from raw repeats and report costs, holds and paired results by proposal. Reuse [the existing scoring logic](../../lessons/experiments/score_selection.py) only where it accepts the new inputs. |
~~~

### E16

**A03** · Remove discretion in claim selection and blind the future case · Original lines [255–257](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L255-L257) (6. Test whether the next agent chooses a better check) · [Applied lines 271–273](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L271-L273)

~~~markdown
1. **Freeze the teaching limits.** Before predictions, choose one family, key, menu and teaching edit. Require positive numerical caps for total input plus output tokens, test executions, elapsed seconds and operator minutes per condition, with identical allocations. Split the prediction budget equally between two passes. Charge both conditions equally for shared controls. Count failed attempts. Use separate fresh builder and challenger sessions. The solo agent sees its first response on pass two. Give both conditions the same problem, prompts by role and total limits. Keep the predictions hidden from the other condition. Close all four rows before testing.
2. **Produce one record per condition.** For each pass record the proposed explanation, the named test and its refuting outcome, and predicted pass or fail for every menu item on the base, isolated edit and restoration. Run every control twice on each. Require passing base and restoration and conclusive repeats. Use the same measured results for both conditions. For a hold, missing control or budget overrun, retain the attempt and stop before selecting a future case. Within each condition compare both complete prediction sets with the results. Only a sole match with a distinguishing failure and a verified controlled edit may supply an explanation, limited to that edit. If both or neither match, or the predictions are indistinguishable, use `basis=unknown` and omit the explanation. Keep equivalent lessons. Never choose an explanation by vote.
3. **Freeze before selecting a new proposal.** Return to the identical clean base. Measure anew, use the same lesson template, review each proposed finding against the controls in its own ledger and freeze both approved IDs. No approved pair means no comparison. Only then take the next eligible unfamiliar Tree Ring proposal in that family on the frozen base. Exclude teaching edits and known replays. Record exclusions before scoring. Commit privately to the target before choices. Give all conditions the same description and menu. Only the two evidence conditions receive reviewed fields. A base change ends the round and requires fresh measurements, approval and a new plan.
~~~

### E17

**A03 · A04** · Specify complete program handoffs and trusted digests · Original lines [262](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L262) (6. Test whether the next agent chooses a better check) · [Applied lines 286–301](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L286-L301)

~~~markdown
#### Round files and commands

These are proposed interfaces. The trusted operator creates a fresh owner-only directory for each run. The operator keeps the candidate, private records and an independent list of expected digests outside the decision process. Only the trusted controller can read the assigned stores. The model has no tools or access to the run files, checkouts or ledger. Use a trusted checkout of the base without the candidate. Use local configuration for approved paths to the base, host, model, executables, control code and per-condition stores. Do not supply a candidate path or outcome to `decide.py`.

Use schema version 1, nonempty string IDs, 40-character lowercase Git IDs, 64-character lowercase SHA-256 digests, UTC timestamps with microseconds and nonnegative integer counters. Use null for a counted quantity only if it is genuinely unknown or inapplicable. Save each JSON file once as UTF-8 with a final LF. JSONL has one object per line, including a final LF. Reject duplicate fields, malformed records and unexpected fields. Hash the exact closed file bytes, including separators and final LF. For an embedded context, hash its UTF-8 bytes without adding a newline. The operator retains each digest and closure time outside the files being checked. A file’s new self-reported hash cannot replace an expected digest.

| Stage | Required data and order |
|---|---|
| Before teaching | The operator closes `plan.json` with run ID, base commit and tree, family, key, check and probe identities, pinned hosts, model and script digests, ordered menu, interleaving, numerical limits, their allocation and the review rule. |
| Before testing and then before selecting a proposal | Close `predictions.jsonl` with plan digest, condition, pass number, timestamp, concise claim, test, refuting outcome, predictions and costs. Require two rows each for team and solo, with passes 1 and 2. After controls and review, close `lessons.json` with both prior digests, control report and proof digests, approved IDs, expected packet digests, keys, host bindings and actual preparation costs. Freeze that digest before naming the proposal. |
| Before a decision | The operator closes `input.json` with run and opaque proposal IDs, the plan and lessons digests, neutral description, key, menu and order. Keep `case.json` private. Bind the input digest, proposal ID, full base and candidate commits and trees, excluded proposal IDs with reasons, and freeze time. Never include target identity, code, expected results, teaching dialogue or commands in the blinded input. |
| Decisions | `decide.py --plan PLAN --lessons LESSONS --input INPUT --out DECISIONS` runs only after the operator verifies the three inputs against the held digests. Write `decisions.jsonl` in the planned order. Require one row per proposal, condition and rotation. The operator closes and independently records its digest and time after all nine rows, before any candidate build or measurement. |
| Measurements | `measure.py --case CASE --decisions DECISIONS --seal SEAL --base BASE --candidate TARGET --out MEASUREMENTS` takes the two checkout paths and the operator’s separate file of held digests and closure times. Resolve the other named files beside the private case. Verify the chain and all nine rows before building. Write `measurements.json` with case and log digests, start and finish times, subject and binary identities, instrument version, host IDs, per-test signals, costs and results for each subject and repeat. The operator adds this digest to the held list. |
| Scoring | `score.py --case CASE --seal SEAL --decisions DECISIONS --measurements MEASUREMENTS --out SCORE` independently verifies the chain, subject identities and chronology. Recompute outcomes from control signals. Write `score.json` with input digests, decision statuses, exclusions, per-proposal comparisons and preparation and use costs. Keep invalid rounds visible with a reason and no paired claim. |

The file arguments name the records above. Require a complete chain before each dependent step. Require all decisions to follow the private case freeze, the final decision to precede log closure, and log closure to precede measurement. Reject changes of target, digest, subject or order and missing, duplicate, late or mixed-condition rows. Never save full prompts, private dialogue or model reasoning. Keep these files separate from ledger approval and dispose of them under the operator’s research retention rules.
~~~

### E18

**A04** · Bound what a late stop can prevent · Original lines [111](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L111) (How a teammate retrieves a small, dated answer) · [Applied lines 113](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L113)

~~~markdown
4. **Keep model selection optional.** `ask` defaults to the current result. The full formatted prompt plus one selection token must fit 2,048 tokens. The model can choose a field or decline. The wrapper copies the selected text locally. It rechecks before dispatch and after the response. If the final check observes a stop, the wrapper discards the answer. A stop committed after that check may arrive too late to prevent release. No stop can [retrieve bytes already sent](../../lessons/results/quote_inflight.json).
~~~

### E19

**A04** · Name what the post-stop measurement counted · Original lines [121](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L121) (When the team interrupts routine work) · [Applied lines 123](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L123)

~~~markdown
In the [writer rehearsal](../../lessons/results/rehearsal.json), the restored writer passed twice. The last attempt repeated the success, while its chosen comparison still showed the missing explicit note. The model declined to select a reason. Direct lookup returned the controlled explanation. After suspension the next request sent zero evidence bytes to the model and made zero model calls. One controller ran this rehearsal with scripted approvals. It demonstrates the handoff, leaving the benefit of independent teammates unmeasured.
~~~

### E20

**A04** · Separate provider exposure from release of a choice · Original lines [239](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L239) (5. Hand a checked observation to a fresh a0lite reader) · [Applied lines 243–245](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L243-L245)

~~~markdown
A hold before dispatch sends zero evidence and makes zero model calls. A withheld or unsupported `show` or `ask` exits with code 2. Treat other errors as unavailable. Discard the response if the final validation fails or observes a change. A stop committed after that validation carries no suppression guarantee.

The existing selector can lose counts after an exception. For the proposed study, `decide.py` tracks dispatch, provider receipt, inference and release separately under the same decision ID. At the [local provider](../../lessons/experiments/isolated.py), record receipt and the exact UTF-8 length of the evidence excerpt as soon as the expected request body is verified, before inference. Count invocation at model entry. Adapt [the timing probe](../../lessons/experiments/quote_timing.py) without modifying the archive. A request header alone cannot establish which evidence arrived. Preserve confirmed counts through later errors. If delivery is uncertain, record `unknown` and a null count, never an inferred zero. Store no prompt or response text.
~~~

### E21

**A03 · A04** · Use a checked decision controller · Original lines [248](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L248) (6. Test whether the next agent chooses a better check) · [Applied lines 254](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L254)

~~~markdown
| `lesson-transfer/decide.py` | Adapt [option rotation](../../lessons/experiments/selection.py) and the [isolated provider](../../lessons/experiments/isolated.py) to the blinded input. Compare each checked record to the approved ID and packet fixed for its condition. Log exposure separately. A selection cannot run a check. |
~~~

### E22

**A03 · A04** · Pin the same evidence across all nine turns · Original lines [258](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L258) (6. Test whether the next agent chooses a better check) · [Applied lines 274–278](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L274-L278)

~~~markdown
4. **Collect decisions before outcomes.** Use fresh readers with team evidence, solo evidence and no record. Use three cyclic menu rotations. The plan cycles condition order from team, solo, none to solo, none, team to none, team, solo. In rotation 0, 1 or 2 shift the three test IDs left by that many places before assigning A, B and C. Count the formatted input and one selection token against 2,048 tokens. Give the model the same proposal description and menu for each matched rotation. Expose only the checked current observation, procedure and any labelled cause in the two evidence conditions. No-record turns make no ledger read. Never substitute a different lesson or condition.

   For each evidence turn, follow [the validation gate](../../lessons/experiments/handoff.py) at retrieval, immediately before dispatch and after the response. Require strict `ready`, a clean pinned base and reader host, the assigned store, key, check, applicable measured host, approved ID and SHA-256 of the exact validated `context` bytes for that condition. Verify the frozen proof and its check digest against the current trial’s receipt and the plan. Compare the whole validated row across reads within a turn. A new valid head between turns must fail the frozen-ID test even on the same base. Withhold before dispatch on any mismatch. Suppress after dispatch on mismatch, uncertainty or error. Keep confirmed exposure. If the base changes, end the round.

   Each row in `decisions.jsonl` records input digest, proposal ID, condition (`team`, `solo` or `none`), rotation (0–2), ordered test IDs, decision ID, completion time, expected and observed lesson IDs and packet digests, reason, decision status, selected test ID or null, dispatch, receipt, evidence bytes, calls, token counts, elapsed milliseconds and release. Dispatch and release are Boolean. Receipt is `confirmed`, `none` or `unknown`. Record the mapped test ID only on successful release. Use null for inapplicable evidence IDs. A withheld decision keeps its original slot. A replacement ID can be logged as a hold but cannot supply evidence for that slot. Reject any scored choice from the wrong record. A missing row invalidates the comparison.
~~~

### E23

**A05** · Show the two ways to reach the same checked read · Original lines [54–55](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L54-L55) (Technical Plan (Architecture)) · [Applied lines 54–56](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L54-L56)

~~~markdown
question ──▶ catalog ─┐              │
                      ├─▶ chosen key─┴──▶ checked recall ◀── live checkouts + clock
exact key ────────────┘                         │
~~~

### E24

**A05** · Name the second capture route and the reader’s host · Original lines [71](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L71) (Components and interfaces) · [Applied lines 72–73](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L72-L73)

~~~markdown
| [Research checks](../../lessons/experiments/boundary.py) | Prepare separate drafts for the writer, Finder and two plugin hosts. These four checks require their exact keys. |
| [Reader](../../lessons/live.py) and [field selector](../../lessons/experiments/quote_reader.py) | These run outside the repository in the research workspace. They validate the response and copy evidence. A fresh a0lite 0.19.0 session may select a field, including for local questions. Direct inspection of host-dependent evidence requires its measured host. It receives no tools, ledger access or review authority. |
~~~

### E25

**A05** · Give a working exact-key lookup · Original lines [110](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L110) (How a teammate retrieves a small, dated answer) · [Applied lines 112](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L112)

~~~markdown
3. **Quote the requested time.** `show KEY --time past --field observed` copies the earlier observation without a model call. `current` and `both` let the caller distinguish the present from a comparison. Each field quote identifies its trial, source, time, revision and applicable host. `why` is current-only and travels with the observation and evidence label. With the restored writer trial approved, use `show writer_boundaries --time current --field why`. This key bypasses the catalog and still requires checked recall.
~~~

### E26

**A05** · Distinguish the ordinary host probe from the experimental one · Original lines [198](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L198) (3. Connect a fixed test to one reviewed result) · [Applied lines 200](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L200)

~~~markdown
| Added | [`scripts/repository_lessons/host_turn.py`](../../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) | With a scripted provider, recognize the missing `readonly` field before contact or a completed turn with the Global layer active and a receipt. A reply without proof fails an assertion and ordinary capture treats it as inconclusive. Use the [research probe](../../lessons/experiments/intervention_host.py) below to distinguish partial success. |
~~~

### E27

**A05** · Use one host setting without cross-host delivery · Original lines [230](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L230) (5. Hand a checked observation to a fresh a0lite reader) · [Applied lines 234](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L234)

~~~markdown
Reuse the following research files unchanged. Point [live.py](../../lessons/live.py) explicitly at the test paths with `TRM_REPO`, `TRM_STORE` and `TRM_LEDGER`. For host or model work set `TRM_HOST` and the [pinned reader variables](../../lessons/REPRODUCE.md#7-replay-fresh-model-turns-without-a-live-ledger). The wrapper accepts one host checkout. Use the measured host for direct `show` on host evidence. Every model turn requires pinned 0.19.0. A host-dependent lesson must match that same checkout. Keep `plugin_0101` direct-only on 0.10.1. A request to send it to the model must make zero calls.
~~~

### E28

**A05** · Fix the evidence key, menu and plugin outcomes before teaching · Original lines [253](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L253) (6. Test whether the next agent chooses a better check) · [Applied lines 259–269](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L259-L269)

~~~markdown
**Fix one family before collecting predictions.** The [eight ordinary capture keys](../../lessons/operator.md#checks-for-this-repository) plus `guide_version` and `stop_cutoff` make up the ten searchable descriptions. The four [additional keys](../../lessons/experiments/boundary.py) below use exact lookup. Use the same evidence key in both teaching conditions. A no-record turn uses the same menu without evidence.

| Family | Model-facing key | Test IDs in initial menu order |
|---|---|---|
| Writer | `writer_boundaries` | `implicit` recalls a note written without a project name. `explicit` recalls the named project’s note. `decoy` keeps an unrelated project’s note hidden. |
| Finder | `finder_boundaries` | `status` stays active and `startup` succeeds beside a regular macOS Finder metadata file (`.DS_Store`). `link` requires startup to refuse a symbolic link at that name. |
| Plugin | `plugin_0190` on 0.19.0 | `reply` requires a completed scripted reply on both hosts. `old` requires Global activation and its receipt on 0.10.1. `new` requires both on 0.19.0. |

Measure `plugin_0101` and `plugin_0190` independently on their pinned hosts. Use the [research host probe](../../lessons/experiments/intervention_host.py) through the boundary runner. A Global receipt is an activation record. It cannot establish that a specific note was retrieved. For each host retain the completed reply, active layer and receipt signals. A reply without Global proof passes only that host’s reply component. A recognized pre-contact failure fails its reply and proof components. An unrecognized error or disagreement between the layer and receipt is unresolved.

**Run one paired round as follows.**
~~~

### E29

**A06** · Version the independent assertion · Original lines [249](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L249) (6. Test whether the next agent chooses a better check) · [Applied lines 255](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L255)

~~~markdown
| `lesson-transfer/measure.py` | Reuse the [fixed controls](../../lessons/experiments/boundary.py) and [repeat rules](../../lessons/experiments/selection_oracle.py) on trusted disposable subjects. Verify the frozen log before building. Measure the three Finder assertions independently as specified below. Include the new instrument and dependencies in its check digest. Re-establish the baseline on both teaching and decision fixtures when a check changes. |
~~~

### E30

**A06** · Separate a measured Finder failure from an unavailable test · Original lines [259](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L259) (6. Test whether the next agent chooses a better check) · [Applied lines 279–283](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L279-L283)

~~~markdown
5. **Measure independently.** Run each of the three checks twice on the base and twice on the candidate, regardless of the decisions. Require a stable passing base. Retain each assertion and repeat separately. A regression requires two confirmed candidate failures of the same assertion. A setup error or inconsistent repeat is unresolved. Finish the remaining safe controls even after a failure. If the run is unsafe to continue, stop it and report it as incomplete. Retain stable candidates with no detected regression and report them separately. Count abstentions, withheld decisions and invalid choices as misses on detectable regressions. Report each separately.

   The [original Finder fixture](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py) requires refusal before it returns. Never infer `link` from membership in its successful control list. Use a fresh disposable home and a verified active startup for each assertion. For `status` and `startup` use separate regular-file fixtures and verify unchanged metadata. For `link` confirm the expected link exists inside the disposable fixture before testing startup. Record the process result before classifying it. Exit 2 with the diagnostic `activation preflight storage unavailable` passes. Exit 0 with a valid active startup is a measured failure. Unrecognized output, setup error or missing precondition is unresolved. Two confirmed acceptances fail the safety check and credit a `link` choice even if the other assertions pass. They can never authorize release.

   Use this same measurement code for teaching, the reviewed baseline and the candidate. In `measure.py` produce the Finder draft through [the trial writer](../../lessons/experiments/capture.py) using the actual check digest and fixed `finder_boundaries` definition, with observation text derived from the recorded signals. [The archived draft helper](../../lessons/experiments/boundary.py) checks its original fingerprint. Leave it intact. Do not label the new test with its predecessor’s digest.
~~~

### E31

**A03** · Define the retest match, costs and delay · Original lines [260](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L260) (6. Test whether the next agent chooses a better check) · [Applied lines 284](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L284)

~~~markdown
6. **Compare by proposal.** Report how many detectable regressions each condition caught in all three positions, paired gains and losses and the individual choices. Count each proposal once. Identify each blocked request by proposal, condition and rotation. For each held request record the time from the hold to the first conclusive retest of the same key, check digest, base and applicable host. Use separate entries for unresolved and unmatched requests. For eligible matches, compare the retest with the original outcome. Count only matching repeat outcomes as stable results withheld. A repeat alone cannot establish the advice was useful. Measure detection delay from proposal freeze to the second confirming candidate failure. Report decision latency separately. Log stale evidence delivered, model tokens, tests, elapsed time and operator minutes. Separate preparation costs from use. Report any budget mismatch before interpreting gains. A tie, missing comparison or gain confined to a single answer order cannot support a change to team practice.
~~~

### E32

**A03 · A04 · A05 · A06** · Add negative tests to the existing proposed test file · Original lines [251](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md#L251) (6. Test whether the next agent chooses a better check) · [Applied lines 257](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L257)

~~~markdown
| `lesson-transfer/test_transfer.py` | Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test reply without proof, link-only failure in both repeats and a separate failed fixture. |
~~~

## Resolution checks

The patch changed one design file. All 32 replacements match their approved text, and all intervening lines are unchanged. The updated design retains every original heading and adds one subsection. Its 127 links resolve. The detailed implementation plan begins at [line 153](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L153).

| Version | SHA-256 |
|---|---|
| [Reviewed original](review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md) | `a92a711643f74061921d472789e558fce0dab609836c2e7bec5a9d109f7f4ba6` |
| [Accepted design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) | `8882532928a13fb4f9b59fb31ae2e710c935b8e41a473e5d834d9a9d71594c25` |
| [Applied patch](tree-ring-blockers.patch) | `fe1bc605896d4f007da73257d74fd426b20bb63cf177364a9553df9eb433150b` |

The [original review packet](tree-ring-consolidated-review.zip) retains the original design at its review path. The [original input list](review-evidence/inputs.sha256) belongs to that packet. Use the [updated checksums](review-evidence/resolved-inputs.sha256) for the accepted documents and their supporting files.
