Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–540 after application)

**R11 resolved on 22 December 2026** · All 16 edits accepted and applied

[Replay the stops](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r11.patch) · [Change index](changes.csv) · [Reporting rules](checks/contract.md) · [Evidence and reproduction](checks/README.md)

## What did the missing decision cost?

The first worker stopped before its ninth turn. The second stopped after the provider returned, before the worker saved its choice. **Both left eight decisions. The second spent 408 more tokens and delivered 828 more evidence bytes.** A third worker wrote the choice and stopped before writing its timing record. Only the fourth worker left nine complete pairs.

| Where the worker stopped | Choices | Timing rows | Calls | Decision tokens | Evidence bytes | Candidate work |
|---|---:|---:|---:|---:|---:|---|
| Before turn nine | 8 | 8 | 7 | 2,112 | 3,718 | Blocked |
| After usage, before writing | 8 | 8 | 8 | 2,520 | 4,546 | Blocked |
| Between the two writes | 9 | 8 | 8 | 2,520 | 4,546 | Blocked |
| Completed all nine turns | 9 | 9 | 8 | 2,520 | 4,546 | Two builds, 12 checks |

Each worker used a0lite with a local model and one deliberate hold. [Usage records](checks/observed/live.json) survived the exits. The [build trace](checks/observed/measured.json) shows that only the complete control entered the build path. Its base passed all six executions. The known Writer edit lost the explicit project name twice. No condition chose the failing test in all three orders. The result is zero catches for each condition. Each interrupted round has **no score**.

## Which rounds belong in the report?

A separate [preparation control](checks/exercise.py#L112-L142) charged 51 simulated tokens against a 50-token prediction allowance. It stopped before any case or proposal existed. The [five control records](checks/results.json) therefore give four interruptions and one verified comparison in the diagnostic. Reporting just the complete row would hide four attempts. Counting the missing outcomes as misses would turn a one-proposal comparison into a fictitious five-proposal comparison.

The 31 local model calls, two builds and 12 Writer checks were executed. Preparation, the assignments, register inputs and study anchors were simulated. This is one familiar public edit. These checks provide no estimate of whether teams learn better on unfamiliar work.

## Decision

The author accepted **16 edits, E190–E205**, together with the [operator rules](checks/contract.md) and [interruption schema](checks/interruption.schema.json). Keep candidate measurement and scoring strict. Close interrupted work separately against an independently held roster. Count known exposure and cost even when no score can be reported.

The [R11 action](../review-fresh/consolidated_review_report.md#L182-L190) is Major. The original findings retain their ratings of one Major and one Nit. The author accepted both **PROPOSE FIX** recommendations in one batch. Zero contested, escalated, declined or unresolved in R11. The original locations refer to the [362-line review copy](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). Replacement locations refer to the preserved [522-line R10 input](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md).

## Prioritized Findings & AI Suggestions

### M02 · R11 · Interrupted rounds need a way to appear in the report [`egm-zoom-out`] - Severity: Major

* **Affected Scope:** [136](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L136) (When the team interrupts routine work) · [300–306](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L300-L306) (6. Test whether the next agent chooses a better check) · [322–325](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L322-L325) (6. Test whether the next agent chooses a better check) · [335–340](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L335-L340) (6. Test whether the next agent chooses a better check) · [351](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L351) (6. Test whether the next agent chooses a better check) · [422](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L422) (How to score a proposal) · [441–456](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L441-L456) (How to count the work) · [460–484](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L460-L484) (Round files and commands) · [512](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L512) (7. Verify and roll back)
* **Reviewed version:** [264](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L264) · [283](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L283) · [297](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L297) · [301](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L301) · [329–333](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L329-L333)
* **Discrepancy Description:** Early overruns and incomplete logs have no reporting path through a scorer requiring measurements.
* **Rationale:** [Stage 8 · M02](../review-fresh/intermediate_zoom_out_report.md#L13)

  > Lines 264, 283, 297, 301 and 329–333 require both strict checks and disclosure of incomplete rounds. Eight decisions cannot open the measurement gate. A preparation overrun can stop the round before a case exists. Neither path can supply the complete inputs that the proposed scorer and [archived](../lessons/experiments/selection_oracle.py#L164-L170) [functions](../lessons/experiments/score_selection.py#L40-L56) require.
  >
  > Use the exclusion log to close an interrupted round. Record the run ID, last completed stage, reason and known costs. Include it once in the overall report and exclude it from paired scores. Test early overrun and an eight-row log. Neither should create a measurement or trigger a candidate build.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [fifth stage](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L480-L482) requires nine verified pairs, and the scorer requires candidate measurements. The [older reader](../review-r07/checks/read.py#L160-L190) opens a complete chain. The [delivery reader](../review-r10/checks/ordering.py#L179-L200) also requires nine rows in each file. Those checks should stay strict. Two [abrupt exits](checks/README.md#what-the-workers-left-behind) left eight pairs but different measured costs. One additional call consumed 408 tokens and delivered 828 evidence bytes. A third exit left a ninth decision without its timing record. Counting choices alone would both lose costs and authorize a premature build. A register with independent receipts preserves the missing work and lets the operator reconcile every enrolled plan before reporting.
* ***Proposed Edit:***
  * **Location:** [E190](#e190) · [E191](#e191) · [E192](#e192) · [E193](#e193) · [E194](#e194) · [E195](#e195) · [E196](#e196) · [E197](#e197) · [E198](#e198) · [E199](#e199) · [E200](#e200) · [E201](#e201) · [E202](#e202) · [E203](#e203) · [E204](#e204) · [E205](#e205)
  * **Change:** Enroll at plan closure. Preserve usage independently of completed decisions. Record one interruption or one verified score reference per run. Reconcile the roster before estimating any paired result. The linked blocks contain the exact replacement text.

### T04 · R11 · Do not exclude unequal spending within caps [`egm-style`] - Severity: Nit

* **Affected Scope:** [306](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L306) (6. Test whether the next agent chooses a better check) · [351](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L351) (6. Test whether the next agent chooses a better check) · [422–433](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L422-L433) (How to score a proposal) · [443–456](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L443-L456) (How to count the work) · [512](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L512) (7. Verify and roll back)
* **Reviewed version:** [301](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L301)
* **Discrepancy Description:** The exclusion instruction can be read as excluding unequal spending within equal caps.
* **Rationale:** [Stage 9 · T04](../review-fresh/implementation_readiness_report.md#L73)

  > Line 301 places an exclusion instruction next to the permission to spend different amounts. Attach the instruction to invalid rows or unequal allocations. Retain valid comparisons where actual costs differ within identical caps.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [original sentence](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L301) left the referent of “omit it” unclear. [R07 edit E140](../review-r07/goldfish_review_report.md#e140) already repaired that wording. The [current rule](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L422) allows different spending. Preserve it when introducing the interruption path. In the [complete control](checks/README.md#equal-limits-and-unequal-spending), team spent 888 tokens, solo 1,224 and no record 408. The hold would rule out a team catch even if its other two choices were correct. All arms remained eligible under a common 1,224-token limit. At 1,223 the solo cost alone exceeded the cap, so the entire comparison was excluded. A worked example and regression tests make the distinction checkable without changing the rule.
* ***Proposed Edit:***
  * **Location:** [E193](#e193) · [E196](#e196) · [E197](#e197) · [E199](#e199) · [E200](#e200) · [E205](#e205)
  * **Change:** Keep distinct actual costs when the same limits apply and compliance is verified. Add a worked boundary, a valid hold and tests for unequal allocations, a one-token excess and unproved compliance. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Shared blocks appear once. The approved design matches the proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and tries both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [R10 input](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md) | `768e2df8515a74dd05d325e7ffa5b36c0f538ea13861d8cd28aae2af1304578e` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `fad51036c4ff3347f80305fc339130c1fa065016a932682eab48c15e1544bdb7` |
| [Local a0lite observations](checks/observed/live.json) | `1dfdb17091995550ce03bf6a351f1491053156c524edfaa4ad4a780014564da1` |
| [Recomputed outcomes](checks/results.json) | `05a917e79f4a4d6be896f2eb2810b2277ffe6fa801db76942a78628aa988da12` |
| [Reporting contract](checks/contract.md) | `ab9293f97d976d3fa5747fff8dcc42a5adae64facfc7506618e5ebdc48697377` |
| [Interruption schema](checks/interruption.schema.json) | `dec6370e4d1aadaa2db8e5d5cdcbd7e5e90c1a27a87dfc7e934843e207522050` |
| [Writer measurements](checks/observed/measured.json) | `8064213af7f06764ad22ba0855413203e9bde4e6210d8394e3f0b31ea9da5125` |
| [Interruption examples](checks/example-interruptions.jsonl) | `7062fd49c334ea04804c78dab78c136a640384e3dcf73ff6fec827944b46b0f4` |
| [Patch](r11.patch) | `ad1ebf21fa58ec9f97a82b634dc10d25eab9d3143b1352a4eb35bd39f1193076` |

### E190

**R11 · Show the work that stopped before a comparison**

Before [136](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L136) · Applied [136](design/2026-12-21-tree-ring-repository-lessons-design.md#L136) · Findings M02

~~~markdown
3. Remove the teacher. Give fresh a0lite readers the same unfamiliar proposal with a team lesson, a solo lesson or no record. Both lessons show the same results and procedure. Only an explanation supported for that edit may differ. Compare first choices against independent measurements, [one proposal at a time](#how-to-score-a-proposal). Account for [every enrolled round](#how-to-report-an-interrupted-round), including attempts that ended before a proposal existed. Report holds, stale disclosures, time and costs separately. The transfer test remains open.
~~~

### E191

**R11 · Explain how to enroll and reconcile the study**

Before [300](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L300) · Applied [300](design/2026-12-21-tree-ring-repository-lessons-design.md#L300) · Findings M02

~~~markdown
| `lesson-transfer/README.md` | Document the operator’s freeze sequence, private and blinded inputs, numerical budgets, identities, checks, study register and reproducible commands. Show how to close an interruption, recover a lost acknowledgement and reconcile the exclusion log against every registered run. Include separate historical and amended acceptance instructions. |
~~~

### E192

**R11 · Keep the complete scorer separate from interruption reporting**

Before [304](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L304) · Applied [304–305](design/2026-12-21-tree-ring-repository-lessons-design.md#L304-L305) · Findings M02

~~~markdown
| `lesson-transfer/score.py` | Recheck the operator’s frozen digests, reject contaminated or incomplete records, reconstruct the sent bytes and mapped test for each released choice, derive failing tests from raw repeats and report costs, holds and paired results by proposal. Derive delivery order independently of the outcomes. Run only with the required measured inputs. Keep every confirmed exposure visible, including on exclusion. Reuse [the existing scoring logic](../../lessons/experiments/score_selection.py) only where it accepts the new inputs. |
| `lesson-transfer/report.py` | New operator command. Register each run at plan closure, retain charges and receipts as work proceeds and [record its outcome once](#how-to-report-an-interrupted-round). Reconcile all registered plans against independently verified scores and interruptions. The interruption path needs no future files and cannot build, measure or score. |
~~~

### E193

**R11 · Require missing work, valid holds and budget boundaries in the record tests**

Before [306](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L306) · Applied [307](design/2026-12-21-tree-ring-repository-lessons-design.md#L307) · Findings M02 · T04

~~~markdown
| `lesson-transfer/test_records.py` | Run [both readers](../../review-r07/checks/README.md) against the same complete Writer example. Require identical costs, failures and scores. Reject an altered seal, duplicate decoded key, malformed row, wrong predecessor and repeated charge. Test a lost meter with and without an independently enforced limit, a failure after known usage, a fractional shared cost, a cap met exactly and the same cap lowered by one. Require all three conditions to leave the comparison together when compliance cannot be proved. Keep the version 1 example intact. Also run the [decision checks](../../review-r09/checks/README.md) and repeat both suites against the implemented study tools with their respective versions. Exercise the [interruption controls](../../review-r11/checks/README.md#what-the-workers-left-behind) with the operator commands. Distinguish a missing decision from a recorded hold. Retain unequal actual spending under identical caps. Test conflicting closures and missing runs. |
~~~

### E194

**R11 · Close a failed preparation even if no proposal exists**

Before [324](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L324) · Applied [325](design/2026-12-21-tree-ring-repository-lessons-design.md#L325) · Findings M02

~~~markdown
3. **Approve two comparisons.** While still on B, `teach` runs every assertion twice more for approval. Require two fresh passes per assertion. Use that measurement for both current drafts. Keep E’s failure and identity separate. For a hold during preparation, missing control, failed setup, overrun or unproved compliance, [close the interruption](#how-to-report-an-interrupted-round) with the incurred costs. Leave the proposal ID null before case closure. The operator follows the [filing sequence](#filing-the-teaching-pair) below for both conditions. Require two approved B heads, each with its designated E comparison. Freeze both packets and verify the common facts. Without both pairs, stop before naming a proposal. Only then select the next eligible unfamiliar Tree Ring proposal in that family on B. Exclude teaching edits and known replays. Record exclusions before scoring. Commit privately to the target before choices. Give all conditions the same description and menu. Only the two evidence conditions receive reviewed fields. A change to the planned base ends the round and requires fresh measurements, approval and a new plan.
~~~

### E195

**R11 · Check both files and the open run before a candidate build**

Before [340](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L340) · Applied [341](design/2026-12-21-tree-ring-repository-lessons-design.md#L341) · Findings M02

~~~markdown
5. **Measure independently.** Run `measure.py candidate` only while the registered round remains open and the operator has verified and sealed all nine matching decision and delivery rows. A missing member or row stops the round before any candidate build. Run each menu test twice on the base and twice on the candidate, regardless of the selections. Keep both results, finish times and evidence per assertion. Finish remaining safe controls after a failure. Stop if unsafe. Keep every confirmed failure visible for safety review even if another control is unresolved. Classify the proposal under [the scoring rule](#how-to-score-a-proposal) below.
~~~

### E196

**R11 · Keep interrupted rounds outside the comparison denominator**

Before [351](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L351) · Applied [352](design/2026-12-21-tree-ring-repository-lessons-design.md#L352) · Findings M02 · T04

~~~markdown
6. **Compare by proposal.** Compare team with solo first. Show each against no record on the same proposals. Reconcile every enrolled round first. Report interruptions and costs even if there is no paired result. Compare only eligible detectable proposals, using the same denominator for all three pairs. Report every status, exclusion, null and adverse result under the study’s access rules. Keep equivalent lessons. Both conditions receive the same observations. This tests the incremental value of their interpretations and leaves discovery of better evidence untested. A gain confined to one menu order cannot justify changing practice.
~~~

### E197

**R11 · Compare allocations and limits without requiring identical spending**

Before [422](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L422) · Applied [423](design/2026-12-21-tree-ring-repository-lessons-design.md#L423) · Findings M02 · T04

~~~markdown
First verify the frozen inputs, equal allocations and nine distinct decision slots. A missing, duplicate, late or contaminated row invalidates the comparison. Block candidate builds and paired scoring for a wrong or unverifiable rendering after dispatch, an altered log or a choice that fails reconstruction. Preserve the reason and cost. A refusal before sending has no exposure. Check every cap using measured amounts and the [upper limit for each unknown](#when-a-count-is-missing). Keep a valid comparison when actual costs differ within identical allocations. For example, 888, 1,224 and 408 tokens all fit a common 1,224-token cap. A common cap of 1,223 excludes all three on the same evidence. If assigned limits differ, a limit is exceeded or compliance cannot be proved, record the reason and exclude the **whole proposal** from paired results. Keep all recorded attempts and costs. A documented hold in its assigned slot is valid. Never drop just the condition that missed.
~~~

### E198

**R11 · Preserve an operation whose worker never wrote a decision**

Before [443](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L443) · Applied [444](design/2026-12-21-tree-ring-repository-lessons-design.md#L444) · Findings M02

~~~markdown
Before each operation reserve its unique charge ID under the registered run. Keep independent receipts for the work, including dispatch, exposure and model entry as they occur. Match later file entries to the same charge. Count it once even after a crash. Keep unknowns explicit. Never infer a free operation from a missing decision. Count failed, withheld and suppressed attempts, including work before a block. Track input and output tokens, calls, assertion executions, elapsed milliseconds and operator milliseconds separately. A completed failing test still costs one execution. Charge operator attention within its own limit. Keep personal and shared totals separate.
~~~

### E199

**R11 · Allocate only the shared work actually incurred**

Before [450](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L450) · Applied [451](design/2026-12-21-tree-ring-repository-lessons-design.md#L451) · Findings M02 · T04

~~~markdown
For each cap, let `n` be the number of conditions. Compare `n × private + shared ≤ n × cap` using exact integers. Combine input and output for the token limit. A full round charges 12 teaching executions per preparation condition and four measurement executions per use condition. If a round stops, allocate only the shared work incurred. Keep the original two or three participants in the calculation. Check `2 × pass ≤ prediction pool` for each pass and each resource as well. Count each pass once in preparation. No rounding down, transfers or free retries.
~~~

### E200

**R11 · Route an excluded round to exactly one outcome**

Before [456](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L456) · Applied [457](design/2026-12-21-tree-ring-repository-lessons-design.md#L457) · Findings M02 · T04

~~~markdown
Use `exact` for known costs within limits and `bounded` when every worst case fits. A missing proof gives `unbounded`. A measured amount or proven maximum above the remaining allocation gives `over`. The last two exclude all conditions. Stop before the next phase if already known. Keep the reason and all available evidence. An interruption before a verified final score goes in the exclusion log. A completed score with a null comparison remains one scored round. Never count both.
~~~

### E201

**R11 · Define an interruption record and reconcile the two reporting paths**

Before [460](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L460) · Applied [461–476](design/2026-12-21-tree-ring-repository-lessons-design.md#L461-L476) · Findings M02

~~~markdown
#### How to report an interrupted round

The operator registers each run at plan closure, before the first prediction. Retain the run ID and plan digest independently. Before each action check that the run is still open. A run can stop before there is a proposal, and a paid call can outlive the worker writing its decision.

Use the [operator rules](../../review-r11/checks/contract.md) and [interruption schema](../../review-r11/checks/interruption.schema.json). Keep one private entry per run in the study register. Use `report.py` through the trusted operator configuration. `STUDY` identifies the register and independent roster. `RUN` is the registered ID. The commands below have no authority to deliver advice.

| Operator action | Required result |
|---|---|
| `report.py enroll --study STUDY --run RUN` | Match the independent `01-plan` anchor, original plan digest and registered limits. Refuse reuse. Resolve a missing registration before predictions. |
| `report.py interrupt --study STUDY --run RUN --reason CODE` | Close admission to further work. Settle any in-flight work and verify the longest complete seal sequence against the operator’s anchors. Record one exclusion with the run, last completed step and seal, reason, recovery evidence digest, verified slots, exposure, charges and costs. Use a null proposal before `04-case`. Require no later file. Never call the scorer or invent a score. |
| `report.py complete --study STUDY --run RUN` | Verify `07-score` and its predecessors. Record a reference to that seal and score. A complete but excluded result retains its original reason and null comparisons. |
| `report.py summary --study STUDY --out REPORT` | Reconcile the independent roster against the two kinds of terminal entry. Reject missing, duplicate, altered or conflicting records. Report interruptions by stage and reason, charged work, exposures, safety findings and verified results. With no eligible proposal, report no estimate. |

Commit one outcome atomically. An identical retry returns the original receipt. A conflicting retry stops reporting. Count **enrolled rounds = interrupted rounds + verified scores**. Keep incomplete work and unresolved incidents visible. A recorded hold occupies one verified slot. A missing row never does. Neither a late decision nor recovery of a partial log may reopen a closed run.

#### Round files and commands
~~~

### E202

**R11 · Keep the register outside the seven study seals**

Before [470](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L470) · Applied [486](design/2026-12-21-tree-ring-repository-lessons-design.md#L486) · Findings M02

~~~markdown
Close the seven stages below in order. The operator’s register references those seals. It grants no permission to skip a stage. Pin the reporter and interruption schema with the plan’s dependencies. Include the register, roster, charge and safety receipts, recovery evidence and copies in the private retention schedule. The operator creates `NN-name.seal.json` once per stage. List only that stage’s new files, in order, with their original digests and closure times. Record the seal’s own closure time and the preceding seal file’s digest in `previous`, null only at `01-plan`. Keep each expected seal digest and time in a separate operator-held `NN-name.json` anchor before dependent work. Recheck the entire prefix against these originals. Never revise a seal to add a later result. A file’s new self-reported hash cannot replace an expected digest.
~~~

### E203

**R11 · Separate skipped candidates from interrupted runs**

Before [479](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L479) · Applied [495](design/2026-12-21-tree-ring-repository-lessons-design.md#L495) · Findings M02

~~~markdown
| `04-case` · Before a decision | The operator closes `input.json` with run and opaque proposal IDs, the plan and lessons digests, neutral description, key, menu and order. Keep `case.json` private. Bind the input digest, proposal ID, full base and candidate commits and trees, excluded proposal IDs with reasons, freeze time and shared case setup. Keep reasons for skipped candidates even if no case closes. A skipped ID copied to a case or result never counts as a separate run. Freeze after input closure. Seal input then case without giving the private seal to the decider. Never include target identity, code, expected results, teaching dialogue or commands in the blinded input. |
~~~

### E204

**R11 · Record a completed score without creating a second exclusion**

Before [482](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L482) · Applied [498](design/2026-12-21-tree-ring-repository-lessons-design.md#L498) · Findings M02

~~~markdown
| `07-score` · Scoring | `score.py --case CASE --seal 06-measured.seal.json --decisions DECISIONS --measurements MEASUREMENTS --out SCORE` independently verifies the chain, subjects and chronology. Independently verify both decision seal members. Recompute outcomes from raw repeats and costs from unique charges. Derive the delivery table directly from both logs for the report. Keep `score.json` timing fields for measurement durations. Write `score.json` with `prior` set to the measurement seal digest. Bind case, decisions and measurements. Include the nine statuses, exclusions, confirmed failures, proposal status, catches, comparisons, timing, costs and budget decision. On exclusion keep the reason and null paired results. The operator closes the score, creates `07-score.seal.json`, verifies the final chain and records the [score reference](#how-to-report-an-interrupted-round). A valid final score precludes an interruption entry for this run. |
~~~

### E205

**R11 · Verify the missing ninth turn, a torn pair and a valid unequal-cost result**

Before [512](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md#L512) · Applied [528–530](design/2026-12-21-tree-ring-repository-lessons-design.md#L528-L530) · Findings M02 · T04

~~~markdown
| Interrupted rounds | Repeat the [reporting controls](../../review-r11/checks/README.md) with the study tools. Exceed a prediction limit before a case exists. Stop after eight decisions, after the ninth call but before its decision, and between that decision and its timing row. Require four exclusions with their actual costs, no candidate builds and no score files. Preserve the extra receipt only where established. Retry closure after a lost acknowledgement. Reject a different outcome for the same run. |
| Valid hold and unequal costs | Complete all nine pairs with one recorded hold. Require an otherwise eligible comparison to remain in the report under equal caps despite different actual costs. The hold earns no catch for that condition. Repeat with a one-token overrun, unequal allocations and a lost count without a proven ceiling. Each must exclude all conditions. With only interruptions report no estimate. |
| Future decisions | Run `lesson-transfer/test_transfer.py` first. Add multiple detectors, a one-order improvement, D, malformed output, suppression, matched and unmatched holds, and a known failure beside an unresolved check. Recompute [the archived selections](../../lessons/results/selection_summary.json) under their original labels as a separate scoring check. Revised versus absent evidence gained two and lost two catches by rotation. All three conditions caught 0/6 proposals across every order, giving zero proposal gains and losses. These fixtures cannot establish a learning benefit. |
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) has 31 of 41 findings resolved. Ten remain across R12–R14. [R12](../review-fresh/consolidated_review_report.md#r12-test-the-actual-amended-runner-and-handoff) concerns the amended runner and handoff. These controls support the reporting design. The test of learning on unfamiliar work remains open. Shared deployment requires independent authenticated review.
