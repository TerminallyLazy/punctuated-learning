Status: resolved

# Goldfish Annotated Review Report

**A07–A12 applied on 21 December 2026** · [Accepted design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · [Interactive comparison](compare.html) · [Applied patch](tree-ring-major.patch) · [Reproduce the checks](checks/README.md)

The author accepted all **six major actions**. The 24 findings led to 36 distinct replacements. None were contested, escalated, declined or left open in this batch. The resulting design matches the reviewed patch byte for byte.

**What changed.** The [scoring rule](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#how-to-score-a-proposal) gives each eligible proposal one vote. [Historical recall](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#how-a-teammate-retrieves-a-small-dated-answer) distinguishes a missing comparison from one that lost eligibility. The design also specifies how to cite a run, retain its proof and recover one lesson beyond the listing limits.

**What remains.** The [consolidated review](../consolidated_review_report.md#traceability-matrix) now has 12 of 14 actions addressed at the design level, covering 56 of 62 findings. A13 concerns the prune count. A14 concerns review authority and the CLI feature flag. Each has three findings. K10 retains its original Blocker rating within A13.

No repository code, live records or archived results changed. The [ordinary runner amendment](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#3-connect-a-fixed-test-to-one-reviewed-result) and the prospective study remain pending. The pilot retains one trusted operator. Shared deployment requires independent, authenticated review.

## Decisions at a glance

| Action | Accepted rule | Check that distinguishes the alternatives |
|---|---|---|
| **A07** · Scoring | Score one result per condition and proposal. Every rotation must pick a failing test. | Two detectors can both earn credit. Improving from one successful rotation to two leaves the proposal score at zero. |
| **A08** · Temporal recall | Validate the current head against live code and the selected historical observation against its own evidence and dates. | Without a selected source the current result may stand alone. If a selected source becomes ineligible, withhold the whole packet. |
| **A09** · Capture | Cite the measured run, label the cause and prepare a caution before filing an actionable failure. | Refuse approval of a failed trial without guidance. A corrected successor gets a new ID and needs a fresh review. |
| **A10** · Operations | Review code and dependencies before use. Assign storage, owners and disposal dates before collection. | A temporary test home cannot protect the ledger from other code under the operator’s account. Ledger expiry leaves exported files intact. |
| **A11** · Long histories | Read each requested predecessor by exact key. Keep the existing whole-list limits. | At 257 keys and 513 rows, both listings fail in full. An exact lookup still supports a successor. Exercise the amended runner before accepting it. |
| **A12** · Existing evidence | Separate key suggestions, correct answers, first-test choices and measured reversals. | Of 53 holds under the file-and-host rule, only nine involved a changed outcome. The test determines which ones. |

## What the checks established

**Scoring.** I [replayed the 54 archived choices](checks/scoring.json) against the recorded controls. Revised evidence changed six selected test IDs compared with no record. Four changes affected detection, with two gains and two losses. The three conditions each caught **0 of 6** proposals in all three menu orders. These were prior, revised and absent records. The archive cannot answer whether independent teammates outperform a solo agent.

For the approved scoring rule I checked all **2,401 synthetic combinations** of three slots with seven possible statuses or test IDs and seven nonempty sets of failing tests. The classification also covers absent or conflicting controls, missing rows, stable candidates and abstention. The accepted rule excludes a proposal with a partly unresolved test menu from the paired score while keeping every confirmed safety failure visible. An actual hold remains in its assigned slot. Unequal limits or an overrun invalidate the comparison. Unequal spending within identical limits is a measured cost.

**Recall and filing.** On [disposable ledgers](checks/recall.json), an earlier observation retained its own code and host revisions. A pair was available before the earlier review deadline. Once it passed, neither source was delivered in any time mode. A direct field request distinguished a missing historical observation from an operator summary. A filed failure without guidance could be corrected by a successor with unchanged eligible proof. No live records were used.

**Compression.** The [pinned companion](checks/limits.json) returned 6,000 bytes at the exact limit and zero at 6,001. The pinned tokenizer encoded A, B, C and D as one token each. A formatted input of 2,047 tokens leaves space for one reply token. These checks measured size and tokenization. No model generated a new decision.

**Recovery.** The [listing test](checks/listings.json) removed 768 expired bodies on a temporary ledger. Their markers still counted toward both limits. The existing CLI supported a new reviewed result by key and rejected a stale predecessor. The ordinary runner still requests a full scan. Its proposed amendment, the retention procedure and the prospective matched study remain untested.

## Prioritized Findings & AI Suggestions

The author accepted the recommendations for all **24 findings** in this batch. The reviewers rated 15 Major and nine Nit. No finding was contested, escalated or declined. The six consolidated Major actions have **36 distinct replacements**. Shared edits appear once. A13 and A14, containing six findings, remain outside this decision.

Descriptions come from the [finding matrix](../review-evidence/traceability.csv). Each rationale quotes its stage report. Line numbers inside those quotations refer to the [original review copy](../review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md). The affected scopes refer to the [329-line version reviewed for this batch](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md). Each E-number links to the original and applied lines. The recommendations below preserve the review record.

### C2 · A07 · Goal exceeds withheld-result measure [`egm-comprehension`] - Severity: Major

* **Affected Scope:** [32](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L32), [121](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L121), [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284), [295](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L295), [298](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L298) (Goals)
* **Discrepancy Description:** Goal exceeds withheld-result measure
* **Rationale:** The goals promise to count useful advice withheld. The scoring plan counts stable results withheld and explicitly explains why that count cannot establish usefulness. A reader cannot tell whether the pilot will measure the promised outcome another way or defer it. Align the goal with the measure or describe how usefulness will be assessed. [Stage 6 · C2](../comprehension_report.md#L15)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The first batch already defines stable outcomes withheld in the scoring paragraph. The goal and the team procedure still promise usefulness. Aligning all three removes that conflict and gives each hold an auditable retest.
* ***Proposed Edit:***
  * **Location:** [E33](#e33) · [E34](#e34) · [E37](#e37) · [E38](#e38) · [E39](#e39)
  * **Change:** Measure what happened after a hold · Carry the same measures into the teaching round · Define one paired comparison per proposal · Record the original outcome needed to match a retest · Make timing and matched retests auditable. The linked replacements give the exact text.

### K6 · A07 · Identify abstention and pair by proposal [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [278](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L278), [279](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L279), [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284), [319](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L319) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Identify abstention and pair by proposal
* **Rationale:** The [old choices](../lessons/experiments/selection.py) support A/B/C only. Explicitly represent abstention, invalid and withheld decisions. Replace [rotation-level pairing](../lessons/experiments/score_selection.py) with the all-three proposal score, tested on mixed rotations. [Stage 9 · K6](../implementation_readiness_report.md#L60)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The historical decoder collapses non-selections. An explicit code for abstention and a release rule make the result reproducible. A documented hold fills its slot, whereas a missing slot invalidates the comparison.
* ***Proposed Edit:***
  * **Location:** [E35](#e35) · [E36](#e36) · [E37](#e37) · [E40](#e40)
  * **Change:** Separate test selection, abstention and delivery failures · Classify incomplete controls before scoring a regression · Define one paired comparison per proposal · Require proposal totals and the six-edit regression check. The linked replacements give the exact text.

### P5 · A07 · Separate abstention and define paired scores [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [278](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L278), [279](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L279), [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284), [319](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L319) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Separate abstention and define paired scores
* **Rationale:** **Lines 248–251, 258–260 and 276.** The [selector](../lessons/experiments/selection.py) lines 20–25 and 144–150 maps everything outside A/B/C to `None`. Reserve an explicit abstention token and retain invalid, withheld and suppressed outcomes separately. The [old scorer](../lessons/experiments/score_selection.py) lines 75–103 can count three gains per proposal. Require all three choices in the condition to land in the measured failing set. Pair those yes/no results by proposal. Include multiple detectors, a gain confined to one order, an abstention, invalid output and a hold in the test cases. [Stage 9 · P5](../implementation_readiness_report.md#L37)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The earlier edits retained missing slots and costs but left the output alphabet and paired rule open. D is a single token with the pinned model. A failed dispatch, an abstention, and an unusable token have different meanings even when all score zero.
* ***Proposed Edit:***
  * **Location:** [E35](#e35) · [E36](#e36) · [E37](#e37) · [E40](#e40)
  * **Change:** Separate test selection, abstention and delivery failures · Classify incomplete controls before scoring a regression · Define one paired comparison per proposal · Require proposal totals and the six-edit regression check. The linked replacements give the exact text.

### T4 · A07 · Pair by proposal, retain rotation diagnostics [`egm-style`] - Severity: Major

* **Affected Scope:** [279](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L279), [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284), [319](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L319) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Pair by proposal, retain rotation diagnostics
* **Rationale:** The [six historical edits](../lessons/results/selection_summary.json) show gains by individual position and zero catches across all positions. A proposal gain means one condition catches it in all three positions and its comparator does not. Reverse those roles for a loss. [Stage 9 · T4](../implementation_readiness_report.md#L74)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** One proposal can expose multiple defects. Three released choices can all catch the proposal without naming the same test. Scoring set membership, then pairing one binary result per condition, handles both possibilities.
* ***Proposed Edit:***
  * **Location:** [E36](#e36) · [E37](#e37) · [E40](#e40)
  * **Change:** Classify incomplete controls before scoring a regression · Define one paired comparison per proposal · Require proposal totals and the six-edit regression check. The linked replacements give the exact text.

### C1 · A08 · Verify current and historical sources differently [`egm-comprehension`] - Severity: Major

* **Affected Scope:** [31](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L31), [86](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L86), [94](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L94), [111](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L111), [240](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L240), [317](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L317) (Goals)
* **Discrepancy Description:** Verify current and historical sources differently
* **Rationale:** The reader must validate both halves of a comparison, but the document never says which checkout and host checks apply to the historical half. The writer rehearsal appears to pair a restored build with an earlier broken build. A reader applying the exact live revision rule to both would reject that example. Explain what establishes the earlier result’s validity when its revision or host differs from the live one. [Stage 6 · C1](../comprehension_report.md#L12)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A working pair crossed both a revision and a host change. Once the earlier result reached its own deadline, the still-current head returned zero bytes. Keeping the head’s live checks separate from the ledger’s historical checks explains both outcomes.
* ***Proposed Edit:***
  * **Location:** [E41](#e41) · [E42](#e42) · [E43](#e43) · [E45](#e45) · [E48](#e48) · [E49](#e49)
  * **Change:** Distinguish a requested comparison from a summary · Specify exactly what a selected historical observation must satisfy · Distinguish the authority of the ledger from recipient validation · Check the full packet before selecting the requested time · Set explicit pass criteria for time selection and size limits · Test complete evidence and formatted token budgets independently. The linked replacements give the exact text.

### Z3 · A08 · Missing past can yield only the present [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [31](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L31), [111](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L111), [112](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L112), [240](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L240) (Goals)
* **Discrepancy Description:** Missing past can yield only the present
* **Rationale:** **Design lines 31, 109–111 and 230–239.** For a current record with no selected contrast, [field selection](../lessons/experiments/quote_reader.py) at lines 25–35 rejects `both`. [Unfiltered display](../lessons/live.py) at lines 101–161 instead prints the current observation and guidance and succeeds. With the same synthetic record, the review lead observed exit 2 for `show finder --time both --field observed` and exit 0 for `show finder --time both`. A previously selected contrast that later expires is a separate case already checked in Rust. [Stage 5 · Z3](../zoom_out_report.md#L32)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The real wrapper returned exit 0 for an unfiltered summary and exit 2 for a field-specific comparison on the same current-only synthetic record. A teammate needs a complete answer for the requested period. Explicit field selection already supplies this behavior.
* ***Proposed Edit:***
  * **Location:** [E41](#e41) · [E45](#e45) · [E46](#e46) · [E48](#e48)
  * **Change:** Distinguish a requested comparison from a summary · Check the full packet before selecting the requested time · Use explicit field requests for consequential comparisons · Set explicit pass criteria for time selection and size limits. The linked replacements give the exact text.

### D4 · A09 · Cite the experiment behind the failure [`egm-design`] - Severity: Major

* **Affected Scope:** [79](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L79), [81](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L81), [123](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L123), [209–210](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L209-L210), [318](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L318), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (What earns a ring)
* **Discrepancy Description:** Cite the experiment behind the failure
* **Rationale:** Lines 28, 77, 84, 110 and 121. The [rehearsal](../lessons/results/rehearsal.json) lines 23–31 cites PR 74 for the controlled `Willow_A` failure, while lines 53–63 cite the actual experiment for the restored result. The [boundary runner](../lessons/experiments/boundary.py) lines 29–38 and 206–212 and [trial writer](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 171–180 can default to a catalog reference. Require the operator to identify the measured run and its report. Keep background PRs separate. Annotate this example in the new document and leave the archive intact. [Stage 7 · D4](../critic_report.md#L27)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The saved historical source names a pull request. It cannot identify the exact controlled edit, executed checks or their controls. The trial already has a short source field. A run-specific reference and the two existing digest checks are sufficient when the files are retained.
* ***Proposed Edit:***
  * **Location:** [E50](#e50) · [E51](#e51) · [E52](#e52) · [E53](#e53) · [E54](#e54) · [E68](#e68)
  * **Change:** Require a citation that leads to the actual run · Use the actual evidence labels · Qualify the preserved writer example · Prepare the draft before recording and check the run before approval · Verify failure approval, replacement and citation integrity · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### K8 · A09 · Test filing and amending a caution [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [209–210](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L209-L210), [318](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L318) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Test filing and amending a caution
* **Rationale:** [Capture](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 170–189 supplies no caution on failure. [Approval](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) requires one. Add a failed-draft case and a successor test because guidance affects the ID. [Stage 9 · K8](../implementation_readiness_report.md#L62)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A disposable failure without guidance was recorded and refused approval. A successor with a caution and the unchanged eligible proof received a different ID and was approved. This preserves the measurement date and the original claim.
* ***Proposed Edit:***
  * **Location:** [E53](#e53) · [E54](#e54)
  * **Change:** Prepare the draft before recording and check the run before approval · Verify failure approval, replacement and citation integrity. The linked replacements give the exact text.

### P7 · A09 · Add a caution before filing a measured failure [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [209–210](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L209-L210), [318](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L318), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Add a caution before filing a measured failure
* **Rationale:** **Lines 205–206 and 226.** [Draft creation](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 183–186 leaves `guidance` empty when a test fails. [Core](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) lines 145–149 and 314–325 rejects approval without guidance and forbids guidance on an inconclusive result. For a conclusive failure intended for approval, add a specific reviewed caution to the draft before filing. Verify the ID of the resulting entry. A previously filed claim needs a successor for any change. [Stage 9 · P7](../implementation_readiness_report.md#L45)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The ordinary runner leaves failure guidance empty. Adding the caution while preparing the draft avoids a preventable approval failure. A filed failure can remain an observation without ever becoming advice.
* ***Proposed Edit:***
  * **Location:** [E53](#e53) · [E54](#e54) · [E68](#e68)
  * **Change:** Prepare the draft before recording and check the run before approval · Verify failure approval, replacement and citation integrity · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### T3 · A09 · Move failure guidance before record [`egm-style`] - Severity: Major

* **Affected Scope:** [81](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L81), [209–210](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L209-L210), [318](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L318), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (What earns a ring)
* **Discrepancy Description:** Move failure guidance before record
* **Rationale:** Move the caution for an actionable failed trial into step 2, before the [draft](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) becomes immutable. Leave inconclusive trials without guidance. [Stage 9 · T3](../implementation_readiness_report.md#L73)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The operator must decide whether the measured failure justifies a caution before filing. The ledger rejected an inconclusive trial with guidance. An inconclusive result without guidance could be filed but could not be approved.
* ***Proposed Edit:***
  * **Location:** [E51](#e51) · [E53](#e53) · [E54](#e54) · [E68](#e68)
  * **Change:** Use the actual evidence labels · Prepare the draft before recording and check the run before approval · Verify failure approval, replacement and citation integrity · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### D2 · A10 · Make execution trust explicit [`egm-design`] - Severity: Major

* **Affected Scope:** [69](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L69), [88–90](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L88-L90), [301](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L301), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (Components and interfaces)
* **Discrepancy Description:** Make execution trust explicit
* **Rationale:** Lines 64–71, 86, 92 and 104. [Capture](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 193–224 builds and runs checked-out code. [Host tests](../Tree-Ring-Memory/scripts/repository_lessons/checks.py) lines 274–301 load plugins under the operator’s account. [Store permissions](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) cannot isolate other software running under the same account. Specify reviewed, idle code and tools on a private account as required by the [recovery guide](../lessons/REPRODUCE.md). Exclude untrusted revisions or use a separate disposable environment without live ledger access. [Stage 7 · D2](../critic_report.md#L19)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The capture process builds and runs checkout code under the operator’s account. A temporary home changes where a test writes its own data. It gives no protection against same-account access to a live store. The trust decision belongs before execution.
* ***Proposed Edit:***
  * **Location:** [E55](#e55) · [E56](#e56) · [E58](#e58) · [E68](#e68)
  * **Change:** Set the trust boundary before executing code · Define where each record goes and when use stops · Close the loop on copies and external dependencies · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### D3 · A11 · Global scan obstructs local recapture [`egm-design`] - Severity: Major

* **Affected Scope:** [71](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L71), [157](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L157), [204](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L204), [314](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L314), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (Components and interfaces)
* **Discrepancy Description:** Global scan obstructs local recapture
* **Rationale:** Lines 68–70, 83–88 and 135. The [listing limits](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) at lines 67–69 and 433–474 count retained markers even after pruning. [Capture](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 266–280 calls `scan` before a single requested check. At 257 series this can prevent unrelated rechecks. At 513 entries one lesson’s history becomes unavailable. Use the [existing per-key lookup](../lessons/experiments/boundary.py) at lines 242–248 for the predecessor and qualify history availability. Adding pagination would require rules for a changing ledger. [Stage 7 · D3](../critic_report.md#L23)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** After 768 expired bodies were pruned, both oversized listings still failed. The exact-key path could record and approve a successor, and a stale predecessor was refused. This demonstrates the primitive on the current CLI. The proposed runner change still needs an integration test.
* ***Proposed Edit:***
  * **Location:** [E59](#e59) · [E61](#e61) · [E62](#e62) · [E63](#e63) · [E68](#e68)
  * **Change:** Put listing limits next to the interface · Identify the runner change separately from the existing pilot · Replace the global predecessor scan for new captures · Exercise exact lookup at both listing boundaries · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### S2 · A11 · Locate size limits at point of use [`egm-structural`] - Severity: Major

* **Affected Scope:** [71](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L71), [137](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L137), [314](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L314) (Components and interfaces)
* **Discrepancy Description:** Locate size limits at point of use
* **Rationale:** The full-history promise exceeds the [documented limits](../lessons/operator.md#data-contract-and-limits). Put 256 series, 512 entries per key, whole-list rejection and continued exact-key recall beside the interface. [Stage 7 · S2](../critic_report.md#L42)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The limits appear in the implementation plan, yet the earlier interface description suggests complete access to any history. State both limits at the point of use, including that requests fail in full.
* ***Proposed Edit:***
  * **Location:** [E59](#e59) · [E60](#e60) · [E63](#e63)
  * **Change:** Put listing limits next to the interface · Limit the full-history promise to retained, readable records · Exercise exact lookup at both listing boundaries. The linked replacements give the exact text.

### F2 · A12 · Alerts versus measured reversals [`egm-style`] - Severity: Major

* **Affected Scope:** [133](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L133), [151](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L151) (Rejected by author for the local pilot)
* **Discrepancy Description:** Alerts versus measured reversals
* **Rationale:** The [replay](../lessons/results/replay.json) withheld nine changed and 44 stable outcomes for recheck, allowing 67 stable results. Only measurement establishes an outcome change. [Stage 7 · F2](../critic_report.md#L52)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** File and host matching raised 53 holds. Tests resolved those into nine reversals and 44 stable outcomes. The deliberate writer edit also showed that a watch list can miss a relevant dependency. Review triggers remain a timing hypothesis.
* ***Proposed Edit:***
  * **Location:** [E66](#e66) · [E67](#e67)
  * **Change:** Report stable and changed holds separately · Bound the timing claim to one observed history. The linked replacements give the exact text.

### F3 · A12 · Separate answer accuracy and choice study [`egm-style`] - Severity: Major

* **Affected Scope:** [22](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L22) (The Problem)
* **Discrepancy Description:** Separate answer accuracy and choice study
* **Rationale:** Separate [answer accuracy](../lessons/results/comparison.json) from [first-test choices](../lessons/data/selection_plan.md). The second study supplied a key and varied current records. It never tested whether the pair’s benefit transferred. Revised and absent records each gave [5 catches in 18 choices](../lessons/results/selection_summary.json). [Stage 7 · F3](../critic_report.md#L53)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The question task varied the available history. The first-test task supplied the case and varied records for six edits. They measure different decisions, and neither establishes a causal advantage for independent teammates.
* ***Proposed Edit:***
  * **Location:** [E64](#e64)
  * **Change:** Separate finding an answer from picking a useful test. The linked replacements give the exact text.

### M3 · A07 · Count paired gains by proposal [`egm-zoom-out`] - Severity: Nit

* **Affected Scope:** [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284), [319](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L319) (6. Test whether the next agent chooses a better check)
* **Discrepancy Description:** Count paired gains by proposal
* **Rationale:** **Lines 250–251 and 258–260.** The [old scorer](../lessons/experiments/score_selection.py) lines 75–103 flattens the three option orders for paired gains and losses. [The six edits](../lessons/results/selection_summary.json) have two gains and two losses from no record to revised record at that level. All three conditions caught zero edits in all positions. [Stage 8 · M3](../intermediate_zoom_out_report.md#L29)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Replaying the 54 recorded choices reproduced two gains and two losses by rotation for revised versus absent evidence. Neither condition caught any proposal in all three positions. Keeping both measures prevents a rotation from silently becoming the unit of inference.
* ***Proposed Edit:***
  * **Location:** [E37](#e37) · [E40](#e40)
  * **Change:** Define one paired comparison per proposal · Require proposal totals and the six-edit regression check. The linked replacements give the exact text.

### Z4 · A07 · Separate stability, utility and time savings [`egm-zoom-out`] - Severity: Nit

* **Affected Scope:** [32](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L32), [121](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L121), [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284), [295](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L295), [298](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L298) (Goals)
* **Discrepancy Description:** Separate stability, utility and time savings
* **Rationale:** **Design lines 32, 119 and 260.** Repeating a withheld result measures stability. Measuring usefulness requires observing a decision with and without the evidence. Call the former “stable results withheld.” Running all controls also prevents an inference about time saved by the first choice. Define a timing comparison or restrict the claim to first-choice accuracy. [Stage 5 · Z4](../zoom_out_report.md#L50)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A stable repeat describes what the check found. Demonstrating that withholding it changed a decision needs a separate comparison. Logging all checks supports a latency measurement, while the time saved by a hypothetical early stop remains unknown.
* ***Proposed Edit:***
  * **Location:** [E33](#e33) · [E34](#e34) · [E37](#e37) · [E38](#e38) · [E39](#e39)
  * **Change:** Measure what happened after a hold · Carry the same measures into the teaching round · Define one paired comparison per proposal · Record the original outcome needed to match a retest · Make timing and matched retests auditable. The linked replacements give the exact text.

### D6 · A08 · Verified text can be the wrong field [`egm-design`] - Severity: Nit

* **Affected Scope:** [31](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L31), [112](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L112), [113](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L113), [240](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L240) (Goals)
* **Discrepancy Description:** Verified text can be the wrong field
* **Rationale:** Lines 31, 110–111 and 121. On [36 supported requests](../lessons/results/quotation_summary.json) the selector chose the requested field 22 times, another field three times and declined 11 times. Explain this risk and prefer `show --field` for a decision that requires a particular fact. [Stage 7 · D6](../critic_report.md#L35)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The selector copied the wrong field on three supported questions. A verbatim quotation preserves the source, but field choice can still be wrong. Naming the field directly removes that selection step.
* ***Proposed Edit:***
  * **Location:** [E41](#e41) · [E46](#e46) · [E47](#e47) · [E48](#e48)
  * **Change:** Distinguish a requested comparison from a summary · Use explicit field requests for consequential comparisons · Quantify the risk of a correct quotation from the wrong field · Set explicit pass criteria for time selection and size limits. The linked replacements give the exact text.

### F6 · A08 · Distinguish live, offline and divergent code [`egm-style`] - Severity: Nit

* **Affected Scope:** [94](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L94), [98](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L98) (When can a teammate use a lesson?)
* **Discrepancy Description:** Distinguish live, offline and divergent code
* **Rationale:** The [live reader](../lessons/experiments/recipient.py) requires `ready`. The offline override admits `unchanged_inputs` in the companion. Specify a clean descendant and matching host in the [revision example](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) at lines 188–218. [Stage 7 · F6](../critic_report.md#L56)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** On the same clean descendant, the strict command withheld the lesson and the offline override returned unchanged_inputs. An unrelated root returned different_history. The example needs to state the ancestry and host assumptions.
* ***Proposed Edit:***
  * **Location:** [E43](#e43) · [E44](#e44)
  * **Change:** Distinguish the authority of the ledger from recipient validation · Separate a descendant from unrelated history. The linked replacements give the exact text.

### C6 · A10 · Assign research retention before collection [`egm-comprehension`] - Severity: Nit

* **Affected Scope:** [88–90](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L88-L90), [294](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L294), [301](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L301), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (What earns a ring)
* **Discrepancy Description:** Assign research retention before collection
* **Rationale:** The experiment directs operators to dispose of research files under separate retention rules without identifying those rules or where to find them. The ledger’s 30- and 90-day intervals are explained elsewhere, so a newcomer could mistakenly apply them to these files. Name or link the applicable policy, or say who sets the retention period before a round begins. [Stage 6 · C6](../comprehension_report.md#L27)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The review and expiry intervals belong to the ledger. Research files, independent digests and copies have different purposes and locations. The operator should decide their owners, access and disposal before creating them.
* ***Proposed Edit:***
  * **Location:** [E56](#e56) · [E57](#e57) · [E58](#e58) · [E68](#e68)
  * **Change:** Define where each record goes and when use stops · Require a retention decision before collecting data · Close the loop on copies and external dependencies · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### F7 · A10 · Check external dependencies before approval [`egm-style`] - Severity: Nit

* **Affected Scope:** [209–210](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L209-L210), [69](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L69), [301](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L301), [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (3. Connect a fixed test to one reviewed result)
* **Discrepancy Description:** Check external dependencies before approval
* **Rationale:** Move the [external dependency check](../lessons/operator.md#data-contract-and-limits) into approval. Verify relevant service state and dependency versions separately. [Stage 7 · F7](../critic_report.md#L57)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The first batch calls for checking external dependencies during inspection. Moving the decision into approval specifies what happens when a relevant version or service state cannot be verified. Enforcement stays with the operator.
* ***Proposed Edit:***
  * **Location:** [E53](#e53) · [E55](#e55) · [E58](#e58) · [E68](#e68)
  * **Change:** Prepare the draft before recording and check the run before approval · Set the trust boundary before executing code · Close the loop on copies and external dependencies · Put filing, review and single-key capture into the operator guide. The linked replacements give the exact text.

### F10 · A11 · Qualify operator history promise [`egm-style`] - Severity: Nit

* **Affected Scope:** [71](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L71), [137](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L137), [314](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L314) (Components and interfaces)
* **Discrepancy Description:** Qualify operator history promise
* **Rationale:** [History](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) at lines 459–473 is operator-only and rejects requests over 512 entries. Remove the unbounded promise. [Stage 7 · F10](../critic_report.md#L60)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** History retained for the operator can contain markers without bodies. It can also exceed the 512-row limit. The revised comparison promises only the records the interface can return.
* ***Proposed Edit:***
  * **Location:** [E59](#e59) · [E60](#e60) · [E63](#e63)
  * **Change:** Put listing limits next to the interface · Limit the full-history promise to retained, readable records · Exercise exact lookup at both listing boundaries. The linked replacements give the exact text.

### I4 · A11 · Exact-key recovery past listing caps [`egm-inventive-catalyst`] - Severity: Nit

* **Affected Scope:** [71](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L71), [137](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L137), [157](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L157), [204](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L204), [314](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L314) (Components and interfaces)
* **Discrepancy Description:** Exact-key recovery past listing caps
* **Rationale:** **Design lines 135, 181–186 and 202–208.** [Storage](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) at lines 433–473 and 501–518 rejects a scan beyond 256 keys and history beyond 512 rows. Expired markers count. [Capture](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) at lines 266–271 scans even for one requested key. The [boundary runner](../lessons/experiments/boundary.py) at lines 242–245 already reads the exact predecessor. Reuse that approach. Document the history limit or provide operator-only bounded reads anchored to the head. Test 257 keys and 513 rows after pruning. Paging adds restart rules on update or withdrawal. [Stage 5 · I4](../zoom_out_report.md#L46)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A global listing failure currently blocks a one-key draft. The companion already returns the latest ID even on an expired marker. The ordinary runner can use its own exact reader, preserving both the size limits and the predecessor guard.
* ***Proposed Edit:***
  * **Location:** [E59](#e59) · [E60](#e60) · [E61](#e61) · [E62](#e62) · [E63](#e63)
  * **Change:** Put listing limits next to the interface · Limit the full-history promise to retained, readable records · Identify the runner change separately from the existing pilot · Replace the global predecessor scan for new captures · Exercise exact lookup at both listing boundaries. The linked replacements give the exact text.

### F8 · A12 · Report routing by question [`egm-style`] - Severity: Nit

* **Affected Scope:** [110](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L110) (How a teammate retrieves a small, dated answer)
* **Discrepancy Description:** Report routing by question
* **Rationale:** The [routing denominator](../lessons/results/routing-ten.json) is 40 questions across ten lessons. Words suggested the intended lesson 29 times, MiniLM 21 and combined ranking 27. [Stage 7 · F8](../critic_report.md#L58)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The denominator is 40 in-scope questions over ten keys. Counting only the intended keys actually suggested gives 29, 21 and 27. A rank by itself says nothing about present eligibility.
* ***Proposed Edit:***
  * **Location:** [E65](#e65)
  * **Change:** Count suggested keys by question and require confirmation. The linked replacements give the exact text.

## Exact replacement text

The 36 blocks below match the accepted design. Shared entries E53 and E68 were each applied once. The paths inside the examples below resolve from the design’s directory.

| Action | Focus | Edits |
|---|---|---|
| A07 | Score the proposal once | [E33](#e33), [E34](#e34), [E35](#e35), [E36](#e36), [E37](#e37), [E38](#e38), [E39](#e39), [E40](#e40) |
| A08 | Check the right point in time | [E41](#e41), [E42](#e42), [E43](#e43), [E44](#e44), [E45](#e45), [E46](#e46), [E47](#e47), [E48](#e48), [E49](#e49) |
| A09 | Cite the run behind the lesson | [E50](#e50), [E51](#e51), [E52](#e52), [E53](#e53), [E54](#e54), [E68](#e68) |
| A10 | Assign access and deletion duties | [E53](#e53), [E55](#e55), [E56](#e56), [E57](#e57), [E58](#e58), [E68](#e68) |
| A11 | Recover one lesson at a time | [E59](#e59), [E60](#e60), [E61](#e61), [E62](#e62), [E63](#e63), [E68](#e68) |
| A12 | State what each study measured | [E64](#e64), [E65](#e65), [E66](#e66), [E67](#e67) |

### E33

**A07** · Measure what happened after a hold · Original lines [32](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L32) (Goals) · [Applied lines 32](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L32)

~~~markdown
| Learn from a failed approach | Keep the counterexample and the test that exposed it. On unfamiliar work at equal preparation limits, compare proposals caught, stable results withheld, stale evidence delivered, delay and review effort. A repeated result alone cannot tell us whether seeing it would have helped. |
~~~

### E34

**A07** · Carry the same measures into the teaching round · Original lines [121](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L121) (When the team interrupts routine work) · [Applied lines 128](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L128)

~~~markdown
3. Remove the teacher. Give fresh a0lite readers the same unfamiliar proposal with a team lesson, a solo lesson or no record. Compare first choices against independent measurements, [one proposal at a time](#how-to-score-a-proposal). Report holds, stale disclosures, time and costs separately. The transfer test remains open.
~~~

### E35

**A07** · Separate test selection, abstention and delivery failures · Original lines [278](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L278) (6. Test whether the next agent chooses a better check) · [Applied lines 287–289](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L287-L289)

~~~markdown
   Each row in `decisions.jsonl` records input digest, proposal ID, condition (`team`, `solo` or `none`), rotation (0–2), ordered test IDs, decision ID, start and completion times, expected and observed lesson IDs and packet digests, reason, decision status, selected test ID or null, dispatch, receipt, evidence bytes, calls, token counts, elapsed milliseconds and release. Dispatch and release are Boolean. Receipt is `confirmed`, `none` or `unknown`. Record the mapped test ID only for a released choice. Use null for inapplicable evidence IDs. A withheld decision keeps its original slot. A replacement ID can be logged as a hold but cannot supply evidence for that slot. Reject any scored choice from the wrong record. A missing row invalidates the comparison.

   **Decode one token.** Before collecting decisions, confirm that each bare letter A–D fits one output token on the pinned model. Rotate only A–C. Offer D for abstention in every order. After a successful final check, require exactly one generated token. Trim surrounding whitespace and accept one uppercase letter. A–C give `selected` and the test ID in that slot. D gives `abstain`. Empty, malformed or multi-token output gives `invalid`. Use `withheld` for a block before dispatch and `suppressed` for a post-dispatch failure, uncertainty or failed final check. These take precedence over decoded text. Release a test ID only for `selected`. For all other statuses write null and retain the reason and any exposure counts.
~~~

### E36

**A07** · Classify incomplete controls before scoring a regression · Original lines [279](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L279) (6. Test whether the next agent chooses a better check) · [Applied lines 290](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L290)

~~~markdown
5. **Measure independently.** Run each menu test twice on the base and twice on the candidate, regardless of the selections. Keep both results, finish times and evidence per assertion. Finish remaining safe controls after a failure. Stop if unsafe. Keep every confirmed failure visible for safety review even if another control is unresolved. Classify the proposal under [the scoring rule](#how-to-score-a-proposal) below.
~~~

### E37

**A07** · Define one paired comparison per proposal · Original lines [284](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L284) (6. Test whether the next agent chooses a better check) · [Applied lines 295–314](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L295-L314)

~~~markdown
6. **Compare by proposal.** Compare team with solo first. Show each against no record on the same proposals. Publish every status, exclusion and cost, including null and adverse results. Keep equivalent lessons. A gain confined to one menu order cannot justify changing practice.

#### How to score a proposal

First verify the frozen inputs, equal assigned budgets, compliance with the limits, and the nine distinct decision slots. A missing, duplicate, late or contaminated row invalidates the comparison, as does an unequal allocation or an overrun. Actual spending can differ within the caps. Record why and omit it from paired results. A documented hold in its assigned slot is a valid row. Never drop just the condition that missed.

| Independent measurements | Treatment |
|---|---|
| Any base assertion lacks two passes | Invalid baseline. Report separately. |
| Base passes but any candidate assertion has a setup error, missing signal or mixed repeats | Unresolved proposal. Keep confirmed failures visible, with no paired score. |
| Every assertion passes twice on both subjects | Stable under this menu. Report separately. |
| All repeats conclusive and consistent, with at least one candidate failure | Detectable regression. Form the set of test IDs that failed twice. |

For each detectable regression a condition scores **one** if all three released test IDs belong to that set. They may differ. A wrong choice, abstention, invalid output, hold or suppression in any rotation gives **zero**. A gain is 1 versus 0 for the first condition in a pair, a loss is 0 versus 1, and equal scores tie. Report catches, gains, losses and ties over the same number of eligible proposals. With none, report no estimate. Show counts by rotation and by status separately.

For example, if `implicit` and `explicit` both fail, choosing `implicit, explicit, implicit` catches that proposal. A single `decoy` choice loses the catch. Improving from one correct position to two leaves the proposal score at zero.

**What a hold costs.** For each withheld evidence request, match its run, proposal, condition, rotation and frozen lesson ID to its original conclusive result. Find the first subsequent conclusive retest of that same key, check, probe digest, base commit and applicable host in the round. Require two consistent repeats. Count a stable result withheld only if the outcome repeats. Report reversals, unresolved retests and unmatched holds separately. Measure the delay from the withheld row’s completion to the confirming repeat. One retest can explain several requests, so report distinct retests as well. Count post-dispatch suppressions and known stale deliveries separately and preserve unknown exposure. A claim of lost usefulness requires measuring decisions with and without that evidence.

**Timing and cost.** Report each decision’s start-to-completion time, proposal freeze to the earliest second confirming failure, and the duration of the full measurement run separately. Leave absent times null. Running every check cannot demonstrate time saved by the first choice. Split preparation and use costs by condition, including tokens, calls, test executions, elapsed time and operator minutes. Show shared measurement costs once.
~~~

### E38

**A07** · Record the original outcome needed to match a retest · Original lines [295](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L295) (Round files and commands) · [Applied lines 325](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L325)

~~~markdown
| Before testing and then before selecting a proposal | Close `predictions.jsonl` with plan digest, condition, pass number, timestamp, concise claim, test, refuting outcome, predictions and costs. Require two rows each for team and solo, with passes 1 and 2. After controls and review, close `lessons.json` with both prior digests, control report and proof digests, approved IDs, conclusive outcomes and their derivation from the controls, expected packet digests, keys, check and probe identities, host bindings and actual preparation costs. Freeze that digest before naming the proposal. |
~~~

### E39

**A07** · Make timing and matched retests auditable · Original lines [298](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L298) (Round files and commands) · [Applied lines 328](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L328)

~~~markdown
| Measurements | `measure.py --case CASE --decisions DECISIONS --seal SEAL --base BASE --candidate TARGET --out MEASUREMENTS` takes the two checkout paths and the operator’s separate file of held digests and closure times. Resolve the other named files beside the private case. Verify the chain and all nine rows before building. Write `measurements.json` with case and log digests, start and finish times, subject and binary identities, key, check, instrument digest, host IDs, per-test signals, start and finish times, costs and outcomes for each subject and repeat. For a base retest retain the same outcome definition used at approval. Never substitute a candidate result for the base. The operator adds this digest to the held list. |
~~~

### E40

**A07** · Require proposal totals and the six-edit regression check · Original lines [319](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L319) (7. Verify and roll back) · [Applied lines 350](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L350)

~~~markdown
| Future decisions | Run `lesson-transfer/test_transfer.py` first. Add multiple detectors, a one-order improvement, D, malformed output, suppression, matched and unmatched holds, and a known failure beside an unresolved check. Recompute [the archived selections](../../lessons/results/selection_summary.json) under their original labels as a separate scoring check. Revised versus absent evidence gained two and lost two catches by rotation. All three conditions caught 0/6 proposals across every order, giving zero proposal gains and losses. These fixtures cannot establish a learning benefit. |
~~~

### E41

**A08** · Distinguish a requested comparison from a summary · Original lines [31](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L31) (Goals) · [Applied lines 31](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L31)

~~~markdown
| Retrieve the right point in time | Ask for a field from the current finding, the selected historical observation or both. A comparison requires two attributed quotes. Withhold incomplete, expired or oversized evidence. Only the current finding supplies guidance. |
~~~

### E42

**A08** · Specify exactly what a selected historical observation must satisfy · Original lines [86](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L86) (What earns a ring) · [Applied lines 86–88](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L86-L88)

~~~markdown
- **Historical comparison.** At approval, `--contrast` names one retained observation by its distinct ID. It may predate the immediate predecessor. The [ledger and core](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) require the same lesson, check name and probe digest with opposite conclusive outcomes. The earlier observation and filing times must each be no later than their counterparts on the head. The earlier entry must pass its own clock, suspension, review and expiry checks. The head’s approval authorizes this historical use. The earlier observation does not require a separate approval as live advice. Preserve its own revision and host even when they differ from today’s. Only the head supplies guidance.

Check the original report and controls for both sources. Suspending the current finding stops delivery of the pair. It leaves an earlier, separately stored observation eligible for later selection if that observation still passes the rules. If the earlier source is in dispute, record its ID in the operator’s incident notes and omit it from subsequent approvals until the dispute is resolved. Use `withdraw` if the whole series must be removed.
~~~

### E43

**A08** · Distinguish the authority of the ledger from recipient validation · Original lines [94](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L94) (When can a teammate use a lesson?) · [Applied lines 101](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L101)

~~~markdown
Only `ready` supplies live evidence. The ledger checks the latest attempt’s approval and time window and rechecks any selected history in the same snapshot. It tests **the head** against the clean live commit, watched files, modes, absences and applicable host. The [recipient](../../lessons/experiments/recipient.py) checks the returned fields, IDs, ordering, live identity and byte count. It relies on the ledger for the earlier record’s probe identity, stop and deadlines. Errors, malformed responses and conflicting reads withhold the answer.
~~~

### E44

**A08** · Separate a descendant from unrelated history · Original lines [98](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L98) (When can a teammate use a lesson?) · [Applied lines 105](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L105)

~~~markdown
| A clean descendant with identical watched inputs and a matching host where required | A teammate requests last week’s lesson | Strict recall returns `recheck_revision` and zero evidence. The offline `--allow-unchanged` comparison may return `unchanged_inputs`. The live reader rejects it. A commit outside the tested revision’s line of descent gives `different_history` even with identical files. |
~~~

### E45

**A08** · Check the full packet before selecting the requested time · Original lines [111](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L111) (How a teammate retrieves a small, dated answer) · [Applied lines 118](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L118)

~~~markdown
2. **Check the complete record.** If the approved head names an earlier observation and that source is no longer eligible, withhold the entire packet, even for `current`. If no earlier source was selected, the current result can stand alone. A field request for `past` or `both` then returns no quotes. Enforce the 6,000-byte UTF-8 limit on the whole serialized context, including provenance, before choosing fields. Never truncate or substitute a prior success.
~~~

### E46

**A08** · Use explicit field requests for consequential comparisons · Original lines [112](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L112) (How a teammate retrieves a small, dated answer) · [Applied lines 119](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L119)

~~~markdown
3. **Name the field and time.** For a teammate comparison use `show writer_boundaries --time both --field observed`. Require both IDs and preserve each quote’s own source, time, revision and applicable host. Use `observed` or `tried` for any period. Use `show writer_boundaries --time current --field why` for a reason with its observation and basis. These exact-key reads still require validation and make zero model calls. Unfiltered `show KEY --time both` is an operator summary. It can succeed with just the present.
~~~

### E47

**A08** · Quantify the risk of a correct quotation from the wrong field · Original lines [113](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L113) (How a teammate retrieves a small, dated answer) · [Applied lines 120](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L120)

~~~markdown
4. **Keep model selection optional.** `ask` defaults to the current result. The full formatted prompt plus one selection token must fit 2,048 tokens. The model can choose a field or decline. The wrapper copies the selected text locally. On [36 supported requests](../../lessons/results/quotation_summary.json), it copied the requested field 22 times, another field three times and declined 11 times. Prefer `show --field` when a specific fact matters. It rechecks before dispatch and after the response. If the final check observes a stop, the wrapper discards the answer. A stop committed after that check may arrive too late to prevent release. No stop can [retrieve bytes already sent](../../lessons/results/quote_inflight.json).
~~~

### E48

**A08** · Set explicit pass criteria for time selection and size limits · Original lines [240](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L240) (5. Hand a checked observation to a fresh a0lite reader) · [Applied lines 249](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L249)

~~~markdown
| Quote | [quote_reader.py](../../lessons/experiments/quote_reader.py) and [live.py](../../lessons/live.py) | Test a current-only record, a valid pair across revisions and hosts, and a selected source reaching review first. For `show --field` and `ask` check all three time modes. An absent selection blocks historical requests. A lost selection blocks every mode before model dispatch. Check unfiltered operator display separately. Earlier evidence supplies only observations or procedures to the teammate. |
~~~

### E49

**A08** · Test complete evidence and formatted token budgets independently · Original lines [317](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L317) (7. Verify and roll back) · [Applied lines 348](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L348)

~~~markdown
| Evidence and delivery | On the pinned build run the [archive audit](../../lessons/experiments/audit.py), [Git proof check](../../lessons/experiments/proof_archive.py), [14 delivery cases](../../lessons/results/quote_delivery.json) and [timing checks](../../lessons/results/quote_inflight.json). For amended acceptance use new evidence and the [checked selector](../../lessons/experiments/quote_reader.py) to repeat the same ordered scenarios without the pinned drivers. Compare each expected status, disclosure and call count. Use the original event sequence as the expected behavior, substituting fresh IDs, hosts, byte counts and times from that fixture. Only the two approved reads may reach the provider. Run [recipient tests](../../lessons/experiments/test_recipient.py) separately. Separately test a valid multibyte packet at 6,000 bytes and a 6,001-byte version that must yield zero. Count the pinned model’s full formatted input including the assistant prefix. With one reply token reserved, 2,047 input tokens fit and 2,048 must stop before dispatch. Exercise the stop before dispatch and after receipt. |
~~~

### E50

**A09** · Require a citation that leads to the actual run · Original lines [79](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L79) (What earns a ring) · [Applied lines 79](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L79)

~~~markdown
The runner writes `report.json` with measurements and controls. `proof.json` links the report digest to the test version, source commit, watched files, applicable host, outcome and measurement time. `trial.json` references that proof and adds who tried what, the observation, source, proposed guidance and basis for any explanation. Use the trial’s `source` field for a stable, operator-resolvable run ID and relative report path, for example `run-017/writer/report.json`, within 200 UTF-8 bytes. Keep the matching proof and trial together. A teammate with access should be able to locate the measured subject, test version, result and controls from that reference. Keep background pull requests separate. The CLI checks the proof against the trial. Local hashes cannot establish who ran a check or whether an explanation is true.
~~~

### E51

**A09** · Use the actual evidence labels · Original lines [81](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L81) (What earns a ring) · [Applied lines 81](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L81)

~~~markdown
Set `basis=unknown` and leave `why` absent when the cause is unknown. Use `hypothesis` for a prediction, `source_report` for an attributed account and `controlled_test` only for an explanation distinguished by a controlled comparison. Keep the refuting result with its run. Strengthening an explanation requires a successor and review even when the outcome repeats.
~~~

### E52

**A09** · Qualify the preserved writer example · Original lines [123](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L123) (When the team interrupts routine work) · [Applied lines 130](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L130)

~~~markdown
In the [writer rehearsal](../../lessons/results/rehearsal.json), the restored writer passed twice. The last attempt repeated the success, while its chosen comparison still showed the missing explicit note. The archived failure cites [PR 74](../../lessons/results/rehearsal.json#L23-L31) as background. The [controlled edit and its checks](../../lessons/team_round.md) are the evidence for the missing `Willow_A` note. Preserve the original citation as recorded. The model declined to select a reason. Direct lookup returned the controlled explanation. After suspension the next request sent zero evidence bytes to the model and made zero model calls. One controller ran this rehearsal with scripted approvals. It demonstrates the handoff, leaving the benefit of independent teammates unmeasured.
~~~

### E53

**A09 · A10** · Prepare the draft before recording and check the run before approval · Original lines [209–210](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L209-L210) (3. Connect a fixed test to one reviewed result) · [Applied lines 218–219](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L218-L219)

~~~markdown
2. **Inspect, prepare and record.** Verify the report digest against `proof.json` and the proof digest against `trial.json`. Check controls, binary, probe, tested commit and actual host. The CLI checks the proof against the trial and Git manifest. It never reopens the report. Replace any catalog citation with the [measured run](#what-earns-a-ring) and label the cause. For a failure intended for approval add a specific caution to the draft **before** `record --proof`. For example, keep the explicit-name check when only inferred names pass. Leave inconclusive trials without guidance. Record the finished trial on standard input. The measured revision must belong to the current history and can be an ancestor. Read back the returned ID with `recall --lesson KEY` and confirm the expected hold.
3. **Compare and approve.** Use `investigate` for consecutive measurements. Test each proposed cause. A new check name or digest starts a baseline. On the exact tested clean checkout, verify the relevant external dependency versions, configuration and service state against the run record. If a material dependency is unknown or changed, withhold approval and remeasure. Review the proof, limits and caution. A filed failure without guidance needs a successor naming its ID before it can supply advice. Preserve the original time and proof for a text-only correction. A stop, elapsed review window or changed input requires a fresh measurement. Use `approve --expected ID` for a conclusive finding, including a failure with a specific caution. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. Confirm `ready` and the approved ID on a fresh recall before delivery.
~~~

### E54

**A09** · Verify failure approval, replacement and citation integrity · Original lines [318](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L318) (7. Verify and roll back) · [Applied lines 349](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L349)

~~~markdown
| Operator handoff | Run the [archived writer rehearsal](../../lessons/REPRODUCE.md#9-rehearse-a-complete-learning-round) only on its pinned base. On the amended base capture and approve `writer_boundaries`. Exercise a documentation-only child, the [isolated explicit-name edit and restoration](../../lessons/experiments/coverage_trial.py), in order. Require a hold before each fresh review. Only the explicit name should fail on the edited build. Require both controls to pass throughout. Verify exact quotes, a new ID and approval for a stronger explanation, abstention handling and zero calls after a confirmed stop. Follow the failed trial’s citation back to its controls and verify both digests. On a separate fixture, file a failure without guidance and require approval to fail. File a corrected successor with a specific caution and the same eligible proof. Verify a new ID and fresh approval. Reject guidance on an inconclusive filing. Finish with fresh evidence on the amended commit. |
~~~

### E55

**A10** · Set the trust boundary before executing code · Original lines [69](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L69) (Components and interfaces) · [Applied lines 69](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L69)

~~~markdown
| [Capture runner](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) and [checks](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py) | Build and run only reviewed code, tools and plugins on a trusted, idle checkout under a private account. Temporary homes separate test state. A process running as the operator can still read the ledger. Exclude untrusted proposals or isolate them from live data and credentials before execution. Write drafts outside the checkouts. Recalled text can never supply a command. |
~~~

### E56

**A10** · Define where each record goes and when use stops · Original lines [88–90](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L88-L90) (What earns a ring) · [Applied lines 90–97](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L90-L97)

~~~markdown
**Storage and retention.** Write only material a teammate can verify. A read, late import or repeated submission cannot renew an observation. The 30-day review and 90-day expiry windows are adjustable pilot defaults. Their effect on work has yet to be measured.

| Material | Location and owner | End of use |
|---|---|---|
| Working notes and model turns | Keep them in the task. Do not copy conversations, prompts, private reasoning or secrets into research files or the ledger. | Discard transient state at the end of the task under the operator’s controls. |
| Trial body and review | The operator’s [owner-only store](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) binds `repository-lessons.sqlite` to one worktree outside both checkouts. Keep measurement and filing times distinct. | At review due, withhold evidence. At expiry, the body can be removed with `prune --apply`. Both dates run from observation. `withdraw` removes series contents sooner. Preserve minimal identifiers and stop cutoffs while the ledger exists. |
| Reports, proofs and trial drafts | The operator keeps each run in its own private directory outside both checkouts. Record a responsible owner and deletion date for originals and copies. | Before deleting required proof, stop dependent delivery and exclude disputed or unverifiable history from new approvals. |
| Experiment inputs, seals, results and exports | Store in private study directories under the named owners in the round plan. Keep operator-held digests outside the decision process. | Set a deletion date and method for each class and its copies before collection. Record completion. Ledger expiry cannot delete these files or retract delivered evidence. |
~~~

### E57

**A10** · Require a retention decision before collecting data · Original lines [294](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L294) (Round files and commands) · [Applied lines 324](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L324)

~~~markdown
| Before teaching | The operator closes `plan.json` with run ID, base commit and tree, family, key, check and probe identities, pinned hosts, model and script digests, ordered menu, interleaving, numerical limits, their allocation and the review rule. Include a retention schedule for reports, drafts, proofs, cases, logs, independent digests, results, exports and copies. For each class specify owner, private location, permitted readers, UTC deletion date and disposal method. Stop before collection if any entry is missing. |
~~~

### E58

**A10** · Close the loop on copies and external dependencies · Original lines [301](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L301) (Round files and commands) · [Applied lines 331](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L331)

~~~markdown
The file arguments name the records above. Require a complete chain before each dependent step. Require all decisions to follow the private case freeze, the final decision to precede log closure, and log closure to precede measurement. Reject changes of target, digest, subject or order and missing, duplicate, late or mixed-condition rows. Never save full prompts, private dialogue or model reasoning. Keep study files separate from ledger approval. At closeout reconcile every copy to the plan, verify disposal when due and record exceptions with the owner. Test that an incomplete schedule blocks collection and that changing an external dependency with the same Git ID blocks approval until rechecked. These are operator duties in the local pilot.
~~~

### E59

**A11** · Put listing limits next to the interface · Original lines [71](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L71) (Components and interfaces) · [Applied lines 71](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L71)

~~~markdown
| [Companion CLI](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and [checkout checks](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) | Accept `--repo`, `--store` and, for host-dependent work, `--a0lite`. `scan` lists at most 256 series. Operator `history` lists at most 512 rows for one key. Retained markers count. An oversized request fails in full. Exact-key lookup remains available. Reserve `investigate` for the operator. `recall` returns JSON with status, context and byte count. |
~~~

### E60

**A11** · Limit the full-history promise to retained, readable records · Original lines [137](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L137) (Rejected by author for the local pilot) · [Applied lines 144](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L144)

~~~markdown
**Send the entire history with every question.** A longer history can expose exceptions that a short answer omits. Even two results confused the reader on [one question about the first stop implementation](../../lessons/results/incident_focus_summary.json). It answered incorrectly in all three answer orders and succeeded in all three when shown the requested period alone. This follow-up supplied the time label. It tested neither automatic date inference nor an entire archive. Within the [listing limits](#components-and-interfaces), the operator can inspect retained history, including markers without text. Above the limit, request a key’s current status and any eligible reviewed comparison. Historical paging is deferred.
~~~

### E61

**A11** · Identify the runner change separately from the existing pilot · Original lines [157](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L157) (1. Establish the baseline) · [Applied lines 164](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L164)

~~~markdown
**The branch already contains the local companion.** Reproduce it before changing anything. The next revision must [read each requested predecessor by key](#3-connect-a-fixed-test-to-one-reviewed-result), [update the operator instructions](#4-keep-the-operating-instructions-consistent), [verify the handoff](#5-hand-a-checked-observation-to-a-fresh-a0lite-reader) after those edits and [test whether a lesson improves a future decision](#6-test-whether-the-next-agent-chooses-a-better-check). The historical tests cannot settle that last question.
~~~

### E62

**A11** · Replace the global predecessor scan for new captures · Original lines [204](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L204) (3. Connect a fixed test to one reviewed result) · [Applied lines 211–213](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L211-L213)

~~~markdown
Follow one lesson through the [operator interface](../../Tree-Ring-Memory/docs/protocol/repository-lessons.md). Use `--repo` and `--store` before the command and supply `--a0lite` for host-dependent work. Give each worktree a separate ledger outside both checkouts.

**Pending runner change.** The current [ordinary capture runner](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) calls `scan` even for one key with a store. At 257 series it can fail before measurement. In `capture()` use the [boundary runner’s exact lookup](../../lessons/experiments/boundary.py#L242-L248) for each requested key before measuring it, including for `--case all`. Read `Reader.read(key)` without the offline override. Pass only the matching head ID to `write_trial`, including for a withheld head or a retained marker. Use null only without a store or on an explicit `missing` result. Stop on a read error, wrong key or malformed ID. Discard returned context. Keep the transaction’s predecessor check. A competing write requires a fresh read and inspection. A stop requires the recovery sequence below. Keep the listing limits and the archived research runner unchanged.
~~~

### E63

**A11** · Exercise exact lookup at both listing boundaries · Original lines [314](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L314) (7. Verify and roll back) · [Applied lines 344–345](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L344-L345)

~~~markdown
| Storage and time | Test fresh initialization, wrong checkout, private path aliases, concurrent successors, exact retry, review deadline, expiry, missing comparison, withdrawal and clock rollback. In every hold assert zero usable bytes. Keep an unrelated eligible lesson available. |
| Large histories | With pruned markers present, verify `scan` succeeds for 256 distinct keys and rejects 257. For one key, `history` succeeds at 512 rows and rejects 513. Require no partial list. On the amended build exercise the actual ordinary runner at both overflows. Read the exact predecessor, capture a new trial and verify a fresh approval. Test a missing key, a retained marker, an intervening write and a failed read. |
~~~

### E64

**A12** · Separate finding an answer from picking a useful test · Original lines [22](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L22) (The Problem) · [Applied lines 22](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L22)

~~~markdown
The reader answered [32 questions in three orders](../../lessons/results/comparison.json). Out of 96 answers per condition it got 57 right without a record, 76 with the current result and 80 with a current and earlier result. In a [separate study](../../lessons/data/selection_plan.md), the reader was given the case and chose a first test for six edited builds. The [18 choices per condition](../../lessons/results/selection_summary.json) caught a regression five times without a record, four with a prior record and five with a revised one. No condition caught any edit in all three menu orders. The second study never tested the paired history or independent teammates.
~~~

### E65

**A12** · Count suggested keys by question and require confirmation · Original lines [110](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L110) (How a teammate retrieves a small, dated answer) · [Applied lines 117](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L117)

~~~markdown
1. **Find a candidate.** `find` searches public test titles, terms and procedures. `--semantic` adds local MiniLM and a combined ranking. In [40 in-scope questions about ten lessons](../../lessons/results/routing-ten.json), words suggested the intended key 29 times, MiniLM 21 and the combined ranking 27. Each method can abstain. All three suggested the host check for one unrelated question. Ask the caller to confirm the key, then validate it afresh. A suggestion returns no private evidence and launches no check.
~~~

### E66

**A12** · Report stable and changed holds separately · Original lines [133](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L133) (Rejected by author for the local pilot) · [Applied lines 140](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L140)

~~~markdown
**Reuse advice when watched files and the host match.** In [120 historical comparisons](../../lessons/results/replay.json), this rule would have reused 67 stable results and withheld 53 for rechecking. Tests showed that nine of those 53 had changed and 44 were stable. An alert alone cannot establish a reversal. A [controlled edit to the writer](../../lessons/results/stress.json) then broke recall while every watched input still matched. The operator added the missing writer path. Another dependency could still be missing. Use watched files to prioritize investigations. Keep this reuse rule offline.
~~~

### E67

**A12** · Bound the timing claim to one observed history · Original lines [151](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L151) (Retained as a benchmark) · [Applied lines 158](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L158)

~~~markdown
At an equal budget of 20 rechecks, triggered batches detected an average of **3.86 changes on the affected revision**, compared with 2.42 for immediate spending and 1.78 for periodic review. All three eventually found the same five of eight changes. The averages reflect [256 ways of breaking ties](../../lessons/data/cadence_plan.md) on one history. Earlier detection on this one history motivates a new test of focused reviews after consequential disagreements, contradictions or missed failures. It establishes neither a general advantage nor a reason to change deployed policy automatically.
~~~

### E68

**A09 · A10 · A11** · Put filing, review and single-key capture into the operator guide · Original lines [230](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md#L230) (4. Keep the operating instructions consistent) · [Applied lines 239](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#L239)

~~~markdown
**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Document how to locate the run report and check the proof, add a caution before filing, and verify external dependencies. Identify the trusted account, retention schedule and duties for copies. Show single-key recapture when a full listing fails. Require disabling delivery if a stop cannot be confirmed. Include the fresh read and discard rule from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.
~~~

## Resolution checks

All 36 applied ranges match the approved replacements. Every intervening line was preserved. The 360-line design retains all original headings and adds the scoring subsection. Its 143 links resolve.

| Version | SHA-256 |
|---|---|
| [Reviewed design after A01–A06](../review-evidence/after-blockers/2026-12-21-tree-ring-repository-lessons-design.md) | `8882532928a13fb4f9b59fb31ae2e710c935b8e41a473e5d834d9a9d71594c25` |
| [Applied A07–A12 patch](tree-ring-major.patch) | `f01a8519f381fde8cd77fb4c6f5f0877373d7dc35e1ff4960aa273c16b53d76d` |
| [Accepted design after A01–A12](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) | `90a97767c784eee02a22a21fc98074d7a01d5e574f591b697fed64e8c4bf9dfe` |

The [proposal archive](../tree-ring-major-review.zip) retains the original review, comparison, manifests and the preceding resolution report with its matching line references. Verify the accepted packet with the [resolution checksums](resolved-inputs.sha256).
