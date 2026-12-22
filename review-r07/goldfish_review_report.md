Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–464 after application)

**R07 resolved on 22 December 2026** · All 17 edits accepted and applied

[Compare the edits](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r07.patch) · [Evidence and reproduction](checks/README.md) · [Change index](changes.csv)

## Can a lost usage report change the result?

**Yes.** Suppose two measured team calls consumed 70 tokens. One other call lost its usage report. If the operator had already enforced one entry, at most 34 input tokens and one output token, the three calls can cost at most 105. The actual stays unknown. Solo used 104 tokens and no record used 81. Neither peer exceeds either limit. The table assumes that all other checks pass and that there are no shared tokens.

| Per-condition limit | Evidence | Decision for this proposal |
|---|---|---|
| 105 tokens | The bound is verified. | Count the round. The suppression prevents a team catch. |
| 104 tokens | The same maximum may exceed the limit. | Exclude all three conditions. |
| 105 tokens | No independent bound. | Exclude all three conditions. |

**What was tested.** A [real local a0lite probe](checks/provider.json) made four diagnostic calls. One lost its counts, and one failed after metering and kept them. Separately, two software readers agreed on [130 fictional Writer cases](checks/results.json). They accepted 12, excluded 22 for budget reasons and rejected 96 inconsistent or malformed cases. Both implementations were written for this review. They do not establish independent human approval or a learning benefit.

**Decision.** The author approved all 17 edits together with the referenced [field definitions](checks/records.schema.json) and [rules](checks/contract.md). Seven write-once seals link successive phases. An uncertain charge requires an independently enforced upper bound before the result can qualify.

**Disposition.** The author accepted both **PROPOSE FIX** recommendations, P03 and K06, each Major. All 17 edits, E136–E152, were applied in a single batch. Zero contested, escalated, declined or unresolved in R07. The original ratings stand. Each entry maps the [362-line review input](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md) to the [438-line design after R06](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md).

## Prioritized Findings & AI Suggestions

### P03 · R07 · The strict file formats and cost rules need a common definition [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [290](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L290) (5. Hand a checked observation to a fresh a0lite reader) · [303](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L303) (6. Test whether the next agent chooses a better check) · [319](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L319) (6. Test whether the next agent chooses a better check) · [332](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L332) (6. Test whether the next agent chooses a better check) · [368](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L368) (How to score a proposal) · [383](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L383) (How to score a proposal) · [387–405](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L387-L405) (Round files and commands)
* **Reviewed version:** [289](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L289) · [301](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L301) · [316](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L316) · [320–333](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L320-L333)
* **Discrepancy Description:** Strict records lack field definitions, seal versioning and rules for attributing shared or failed costs.
* **Rationale:** [Stage 9 · P03](../review-fresh/implementation_readiness_report.md#L17)

  > Lines 289, 301, 316 and 320–333 require exact validation but describe only groups of fields. Define names, types, nesting, null values and versioning for the separate seal, budgets, predictions, assertion signals and condition costs. Resolve the tension between saving each file once and adding the measurement digest later. Define shared and failed costs under each cap. Supply one valid complete example and malformed variants so independent implementations agree.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [candidate step](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L402) takes a held history and adds a digest to it. The [file rule](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L391) requires write-once bytes. Reusing the same file can lose the exact evidence available before candidate work. Each step needs a new seal, a separately retained anchor and precise field rules. The [Python](checks/read.py) and [Node](checks/read.mjs) readers independently reconstruct the chain, count the costs and recompute the outcome. They agree on [130 cases](checks/results.json), including changed seals and malformed content with fresh outer hashes. The shared contract is explicit so other implementers can test their own readers.
* ***Proposed Edit:***
  * **Location:** [E136](#e136) · [E137](#e137) · [E138](#e138) · [E139](#e139) · [E140](#e140) · [E141](#e141) · [E142](#e142) · [E143](#e143) · [E144](#e144) · [E145](#e145) · [E146](#e146) · [E147](#e147) · [E148](#e148) · [E149](#e149) · [E150](#e150) · [E151](#e151) · [E152](#e152)
  * **Change:** Use one versioned contract, keep each stage immutable, separate held records from study inputs, give shared work one owner and verify the same record set in two readers. The linked blocks contain the exact replacement text.

### K06 · R07 · Unknown token use can prevent a budget verdict [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [290](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L290) (5. Hand a checked observation to a fresh a0lite reader) · [303](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L303) (6. Test whether the next agent chooses a better check) · [319](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L319) (6. Test whether the next agent chooses a better check) · [322–334](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L322-L334) (6. Test whether the next agent chooses a better check) · [368](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L368) (How to score a proposal) · [383](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L383) (How to score a proposal) · [391](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L391) (Round files and commands) · [395–403](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L395-L403) (Round files and commands)
* **Reviewed version:** [285–291](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L285-L291) · [301](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L301) · [322](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L322) · [329–331](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L329-L331)
* **Discrepancy Description:** Uncertain usage needs a single rule for proving budget compliance or excluding a proposal.
* **Rationale:** [Stage 9 · K06](../review-fresh/implementation_readiness_report.md#L55)

  > Lines 285–291, 301, 322 and 329–331 permit unknown costs while requiring verified compliance. [Model entry](../lessons/experiments/isolated.py#L79-L93) precedes usage accounting, and [a later error](../lessons/experiments/isolated.py#L139-L156) can suppress a result. Require a justified upper bound for every uncertain cost if it is to qualify under the cap. Exclude the whole comparison when compliance cannot be established. Test both outcomes, leaving unknown actuals unknown.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [logging loop](../lessons/experiments/selection.py#L142-L157) obtains a result before saving usage. In the [local replay](checks/provider.json), one verified request entered the model and then lost both token counts. A different failure after metering retained them. Dropping either attempt would favor conditions that fail often. An independently enforced maximum can prove compliance while the actual stays null. A later guess cannot. The [boundary tests](checks/README.md) exclude all three conditions if the maximum no longer fits or cannot be verified.
* ***Proposed Edit:***
  * **Location:** [E136](#e136) · [E137](#e137) · [E138](#e138) · [E139](#e139) · [E140](#e140) · [E141](#e141) · [E143](#e143) · [E144](#e144) · [E146](#e146) · [E147](#e147) · [E148](#e148) · [E149](#e149) · [E150](#e150) · [E151](#e151)
  * **Change:** Preserve known exposure, require pre-existing evidence for each unknown maximum and test every allocation. Withhold the entire comparison if spending cannot be proved within limits. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Shared blocks appear once. The approved design matches the reviewed proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [Approved input](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md) | `7e211a86d807df813b1c26383ed589aae6a83a88282c4b59f9b600e86b9494e6` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `95e5d5570a3d949316ede38691c4d9b3bd89c8eb1c9b4fea4149ac88f9b380d8` |
| [Field definitions](checks/records.schema.json) | `52895ad34f699054d22756f746a2e059b310d6af6e3526597fcd5d353696b5ea` |
| [Rules](checks/contract.md) | `c4e4884b3c7b84c9109cbc402496bd24b2c7df73f73d0d96d921b3597c64b1e2` |
| [Patch](r07.patch) | `2b2439386bff97ef807a3727f35c7c61c78072e2cf8ec3b441aabec6c109127f` |

### E136

**R07 · Keep confirmed exposure when the usage report is missing**

Before [290](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L290) · Applied [290](design/2026-12-21-tree-ring-repository-lessons-design.md#L290) · Findings P03 · K06

~~~markdown
The [selector](../../lessons/experiments/selection.py#L142-L157) can lose usage after an exception. In the proposed study, `decide.py` tracks dispatch, provider receipt, inference and release under one decision ID. At the [local provider](../../lessons/experiments/isolated.py#L54-L93), record receipt and the exact UTF-8 length of the evidence excerpt when the expected request body is verified, before inference. Count a call at model entry. Adapt [the timing probe](../../lessons/experiments/quote_timing.py) without modifying the archive. A header alone cannot establish receipt. Preserve every confirmed value through later errors. For uncertain delivery use `receipt=unknown` and null evidence bytes. Keep a missing usage count null even if a [verified ceiling](#when-a-count-is-missing) exists. Store no prompt or response text.
~~~

### E137

**R07 · Require independent agreement on the records and the cost decision**

Before [303](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L303) · Applied [303–304](design/2026-12-21-tree-ring-repository-lessons-design.md#L303-L304) · Findings P03 · K06

~~~markdown
| `lesson-transfer/test_transfer.py` | Run teaching with four predictions and no proposal. Verify the fourth measurement, historical draft, both current drafts and cleanup after success and failure. Test no eligible edit failure, filing from the wrong revision, a missing, swapped or overdue comparison, unequal observations, an unknown cause and a complete pair beyond each size limit. Before the first build in each phase, reject a mixed command, changed plan, wrong edit or restoration, missing prediction, altered digest, unsealed log or eight decisions. Require the same probe in both phases. Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test reply without proof, link-only failure in both repeats and a separate failed fixture. |
| `lesson-transfer/test_records.py` | Run [both readers](../../review-r07/checks/README.md) against the same complete Writer example. Require identical costs, failures and scores. Reject an altered seal, duplicate decoded key, malformed row, wrong predecessor and repeated charge. Test a lost meter with and without an independently enforced limit, a failure after known usage, a fractional shared cost, a cap met exactly and the same cap lowered by one. Require all three conditions to leave the comparison together when compliance cannot be proved. Repeat these checks against the implemented study tools. |
~~~

### E138

**R07 · Freeze two equal cap sets and a limit for each prediction pass**

Before [319](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L319) · Applied [320](design/2026-12-21-tree-ring-repository-lessons-design.md#L320) · Findings P03 · K06

~~~markdown
1. **Freeze the teaching plan.** Choose a family, key and ordered menu. Pin a clean base B and a single reviewed teaching edit E whose sole parent is B. Record both commits and trees. Verify that the trees differ by exactly the intended change. Restoration means checking out B itself, including its original tree. Give both conditions the same problem, edit, menu, role prompts and total limits. Set equal positive caps for team and solo during preparation and for team, solo and no record during use. Cap input plus output tokens, test executions, elapsed seconds and operator minutes separately. Record both time limits in whole milliseconds. Within preparation reserve the same prediction pool for each arm and split it equally between passes. Predictions execute no tests. Charge shared work and failures under the [cost rule](#how-to-count-the-work). Use separate fresh builder and challenger sessions. The solo agent sees its first response on pass two. Keep the conditions blind to each other. For each pass save a claim, a test and refuting outcome, and a pass or fail prediction for every assertion on B, E and restored B. Close all four rows before testing.
~~~

### E139

**R07 · Keep a decision and its cost under the same unique ID**

Before [332](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L332) · Applied [333–335](design/2026-12-21-tree-ring-repository-lessons-design.md#L333-L335) · Findings P03 · K06

~~~markdown
   Each `decisions.jsonl` row binds the input digest and proposal to a condition (`team`, `solo` or `none`), rotation (0–2) and ordered test IDs. Its nested `cost.id` is the decision ID, for example `team-r0`. Record start, finish, calls, tokens, tests, elapsed time, operator time and the permit digest or null in `cost`. Keep the expected and observed B and E IDs and packet digests. Both sets are null for no record. A missing observation cannot authorize delivery.

   Record status, reason, mapped test or null, Boolean dispatch and release, provider receipt (`confirmed`, `none` or `unknown`) and evidence bytes. Only a released selection carries a test ID. Keep a withheld or suppressed turn in its original slot. A replacement ID may explain a hold but cannot supply evidence for that slot. Reject any scored choice from the wrong record. A missing row invalidates the comparison.
~~~

### E140

**R07 · Exclude all conditions if any cap cannot be verified**

Before [368](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L368) · Applied [371](design/2026-12-21-tree-ring-repository-lessons-design.md#L371) · Findings P03 · K06

~~~markdown
First verify the frozen inputs, equal allocations and nine distinct decision slots. A missing, duplicate, late or contaminated row invalidates the comparison. Check every cap using measured amounts and the [upper limit for each unknown](#when-a-count-is-missing). Actual spending may differ. If any allocation differs, any limit is exceeded or compliance cannot be proved, record the reason and exclude the **whole proposal** from paired results. Keep all recorded attempts and costs. A documented hold in its assigned slot is valid. Never drop just the condition that missed.
~~~

### E141

**R07 · Allocate shared work once and prove the maximum possible spend**

Before [383](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L383) · Applied [386–405](design/2026-12-21-tree-ring-repository-lessons-design.md#L386-L405) · Findings P03 · K06

~~~markdown
#### How to count the work

Report decision duration, proposal freeze to the earliest second confirming failure, and the full measurement interval separately. Leave absent times null. Running all checks cannot demonstrate time saved by the first choice.

Give every operation one charge ID. Count failed, withheld and suppressed attempts, including work before a block. Track input and output tokens, calls, assertion executions, elapsed milliseconds and operator milliseconds separately. A completed failing test still costs one execution. Charge operator attention within its own limit. Keep personal and shared totals separate.

| Phase | Charge to the condition | Share equally, reporting the physical cost once |
|---|---|---|
| Preparation, two conditions | Both prediction passes and that store’s filing | Setup, 24 teaching executions and common review |
| Use, three conditions | That condition’s three assigned decisions | Case setup, measurement setup and 12 test executions |

For each cap, let `n` be the number of conditions. Compare `n × private + shared ≤ n × cap` using exact integers. Combine input and output for the token limit. Charge 12 teaching executions per preparation condition and four measurement executions per use condition. Check `2 × pass ≤ prediction pool` for each pass and each resource as well. Count each pass once in preparation. No rounding down, transfers or free retries.

#### When a count is missing

Report the known subtotal, actual total and upper total separately. If a required actual is unknown, its total stays null. For the upper total add each missing charge’s proven maximum to the known subtotal. Use a maximum only if the operator held a [permit](../../review-r07/checks/contract.md#when-an-actual-is-unknown) **before the attempt**. Match the run, attempt ID, preceding seal, controller and planned enforcement policy. Verify that the named guard actually limited this operation, including any possible retries. A declared budget or a similar call is insufficient.

Use `exact` for known costs within limits and `bounded` when every worst case fits. A missing proof gives `unbounded`. A measured amount or proven maximum above the remaining allocation gives `over`. The last two exclude all conditions. Stop before the next phase if already known. Keep the reason and all available evidence.

For example, two decisions used 70 tokens in total. A third lost its usage report after model entry. A verified limit of one call, at most 34 input tokens and one output token gives a maximum of 105 for the three. With no shared token cost and all other checks satisfied, a cap of 105 qualifies. A cap of 104 or a missing guard excludes the comparison. The actual total remains unknown. Suppression still costs the condition its catch. See the [worked example and local probe](../../review-r07/checks/README.md).
~~~

### E142

**R07 · Define one wire format and a chain of seven write-once seals**

Before [391](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L391) · Applied [413–417](design/2026-12-21-tree-ring-repository-lessons-design.md#L413-L417) · Findings P03

~~~markdown
Use the [version 1 field definitions](../../review-r07/checks/records.schema.json) and [record rules](../../review-r07/checks/contract.md) together. Pin these definitions before collection. The schema fixes the names, types, nesting, units by field, allowed values and null positions. Require `v=1`, the assigned kind and the same run ID. Reject missing or extra fields, duplicate decoded keys at any depth and malformed records. Check these before a parser discards duplicate names. Keep the ledger’s existing file formats unchanged.

Save each file once in UTF-8 without BOM or CR and with one final LF. JSONL has one object per line. Hash exact closed bytes with SHA-256 including line separators and final LF. For an embedded context hash the validated string’s UTF-8 bytes without adding a newline. Use full lowercase Git IDs and digests, UTC instants with six fractional digits, integer counters and explicit nulls for allowed unknown or inapplicable fields.

Close the seven stages below in order. The operator creates `NN-name.seal.json` once per stage. List only that stage’s new files, in order, with their original digests and closure times. Record the seal’s own closure time and the preceding seal file’s digest in `previous`, null only at `01-plan`. Keep each expected seal digest and time in a separate operator-held `NN-name.json` anchor before dependent work. Recheck the entire prefix against these originals. Never revise a seal to add a later result. A file’s new self-reported hash cannot replace an expected digest.
~~~

### E143

**R07 · Close the plan before any prediction**

Before [395](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L395) · Applied [421](design/2026-12-21-tree-ring-repository-lessons-design.md#L421) · Findings P03 · K06

~~~markdown
| `01-plan` · Before predictions | Close `plan.json` with run ID, base, edit and expected restoration (full commits and trees), family, key, check, probe and dependency identities, pinned hosts, model, script, controller and enforcement digests, ordered menu, interleaving, `prepare` and `use` caps, `prediction_pool` and review rule. Declare which two observations and procedure to include, the attribution format, cause rule, size limits and missing-pair exclusions before prediction. Keep the plan digest and closure time independently before the first prediction. Include a retention schedule for reports, drafts, proofs, filings, lookup, cases, logs, independent pins and permits, seals, results, exports and copies. For each class specify owner, private location, permitted readers, UTC deletion date and disposal method. Stop before collection if any entry is missing. |
~~~

### E144

**R07 · Close four predictions before any test**

Before [396](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L396) · Applied [422](design/2026-12-21-tree-ring-repository-lessons-design.md#L422) · Findings P03 · K06

~~~markdown
| `02-teach` · Before teaching tests | Close `predictions.jsonl` with the plan digest, condition, pass number, timestamp, claim, test, refuting outcome, nine ordered forecasts and a charge per row. Require team passes 1 and 2 then solo passes 1 and 2. Each timestamp equals the charge finish, strictly after the plan seal and before prediction closure. Verify both pass allocations. The operator supplies `02-teach.seal.json` independently with its anchor and the previous seal. |
~~~

### E145

**R07 · Give the teaching command the sealed prediction history**

Before [397](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L397) · Applied [423](design/2026-12-21-tree-ring-repository-lessons-design.md#L423) · Findings P03

~~~markdown
| Teaching measurement | `measure.py teach --plan PLAN --predictions PREDICTIONS --seal 02-teach.seal.json --repo REPO --out TEACH` uses a clean disposable checkout at B with E locally available. Verify both seals, their anchors, all four rows, identities, parent and trees before building. Ensure the planned base and restoration are identical. Reject candidate, case and decision arguments or data. Use trusted local tools outside the switching checkout. Build for each stage on the exact clean commit and tree. Verify both, the binary, applicable hosts and probe before and after each repeat. A mismatch stops the run. |
~~~

### E146

**R07 · Keep each teaching result and setup cost in the control record**

Before [398](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L398) · Applied [424](design/2026-12-21-tree-ring-repository-lessons-design.md#L424) · Findings P03 · K06

~~~markdown
| Teaching outputs | While on E, stage `TEACH/contrast/{report,proof,trial}.json` from E’s verified repeats. Bind the plan and predictions to that report. Write `TEACH/controls.json` with both input digests, the historical file digests, key, menu, check, probe, expected and observed commits and trees, binary and host identities. Charge common setup once. For each of base, edit, restored and approval, record both repeats of each test in menu order. Bind the planned and observed subject, binary, hosts, probe, family-specific raw signals, verdict and one timed charge per repeat. Preserve incomplete attempts with the reason and confirmed costs. Only a completed run may supply `report.json`, `proof.json` and `trial.json` in each of `TEACH/team/` and `TEACH/solo/`. Drafts carry no authority. |
~~~

### E147

**R07 · Bind the completed teaching pair and the independent source lookup**

Before [399](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L399) · Applied [425](design/2026-12-21-tree-ring-repository-lessons-design.md#L425) · Findings P03 · K06

~~~markdown
| `03-lessons` · Before choosing a proposal | After both B approvals close the operator’s `sources.json` lookup, then `lessons.json`. Bind plan, predictions, controls and lookup. For each ledger bind both source IDs, report, proof, draft and filing digests, original deadlines, source references, check, probe, host, revision, conclusive outcome and its derivation. Include the expected packet digest per condition, a shared digest over the identical formatted facts before any explanation, a separate filing charge per condition and common review charges. Verify the exact pair in each store using the [source check](#verify-the-assigned-evidence). Check preparation limits. Seal `controls.json`, `sources.json` and `lessons.json` in that order. Keep `SOURCES` private. Exclude physical paths from the reader’s packet. Freeze the digest before naming a proposal. |
~~~

### E148

**R07 · Close the blinded input and the private case in order**

Before [400](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L400) · Applied [426](design/2026-12-21-tree-ring-repository-lessons-design.md#L426) · Findings P03 · K06

~~~markdown
| `04-case` · Before a decision | The operator closes `input.json` with run and opaque proposal IDs, the plan and lessons digests, neutral description, key, menu and order. Keep `case.json` private. Bind the input digest, proposal ID, full base and candidate commits and trees, excluded proposal IDs with reasons, freeze time and shared case setup. Freeze after input closure. Seal input then case without giving the private seal to the decider. Never include target identity, code, expected results, teaching dialogue or commands in the blinded input. |
~~~

### E149

**R07 · Bind all nine slots before candidate work**

Before [401](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L401) · Applied [427](design/2026-12-21-tree-ring-repository-lessons-design.md#L427) · Findings P03 · K06

~~~markdown
| `05-decisions` · After all nine turns | `decide.py --plan PLAN --lessons LESSONS --input INPUT --out DECISIONS` runs only after the operator verifies the three inputs against the held digests. The controller loads the assigned `SOURCES` configuration independently of the blinded input and checks it afresh for each evidence read. Write `decisions.jsonl` in the planned order. Require one row per proposal, condition and rotation. Preserve every hold and failure with its own charge. Before any candidate build or measurement the operator checks spending so far, closes the nine rows and seals the log. |
~~~

### E150

**R07 · Read the decision seal and create a distinct measurement seal**

Before [402](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L402) · Applied [428](design/2026-12-21-tree-ring-repository-lessons-design.md#L428) · Findings P03 · K06

~~~markdown
| `06-measured` · Candidate measurement | `measure.py candidate --case CASE --decisions DECISIONS --seal 05-decisions.seal.json --base BASE --candidate TARGET --out MEASUREMENTS` takes the two checkout paths and the operator’s decision seal. Resolve run files beside the private case and operator-held records through the separate private configuration. Verify the chain including the teaching outputs, both subjects and all nine sealed rows before any build in this phase. Reject teaching options. Write no drafts. Write `measurements.json` with case and log digests, start and finish times, subject and binary identities, key, check, instrument digest, host IDs, per-test signals, start and finish times, costs and outcomes for each subject and repeat. For a base retest retain the same outcome definition used at approval. Never substitute a candidate result for the base. Charge shared setup once and each execution once. The operator closes the file and creates `06-measured.seal.json` linked to the unmodified decision seal. |
~~~

### E151

**R07 · Recompute the score from raw repeats and individual charges**

Before [403](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L403) · Applied [429](design/2026-12-21-tree-ring-repository-lessons-design.md#L429) · Findings P03 · K06

~~~markdown
| `07-score` · Scoring | `score.py --case CASE --seal 06-measured.seal.json --decisions DECISIONS --measurements MEASUREMENTS --out SCORE` independently verifies the chain, subjects and chronology. Recompute outcomes from raw repeats and costs from unique charges. Write `score.json` with `prior` set to the measurement seal digest. Bind case, decisions and measurements. Include the nine statuses, exclusions, confirmed failures, proposal status, catches, comparisons, timing, costs and budget decision. On exclusion keep the reason and null paired results. The operator closes the score, creates `07-score.seal.json` and verifies the final chain before reporting. |
~~~

### E152

**R07 · Check the held history before each dependent action**

Before [405](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md#L405) · Applied [431](design/2026-12-21-tree-ring-repository-lessons-design.md#L431) · Findings P03

~~~markdown
The file arguments name the records above. Use the private run directory as `TEACH`. Resolve seals, anchors, permits and `SOURCES` through the operator’s separate configuration. Only the trusted verifier may open the complete history. Require the exact ordered prefix of seals and anchors before each dependent step. A newly supplied file cannot replace an original. Start teaching tests strictly after prediction closure. Complete teaching and freeze the approved pair before choosing a proposal. Require all nine decisions to follow the private case freeze, the final decision to precede log closure, and log closure to precede all candidate-phase builds and tests. Reject changes of target, digest, subject or order and missing, duplicate, late or mixed-condition rows. Never save full prompts, private dialogue or model reasoning. Keep study files separate from ledger approval. At closeout reconcile every copy to the plan, verify disposal when due and record exceptions with the owner. Test that an incomplete schedule blocks collection and that changing an external dependency with the same Git ID blocks approval until rechecked. These are operator duties in the local pilot.
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) now has 22 of 41 findings resolved. Seven actions remain open, covering 19 findings. [R08](../review-fresh/consolidated_review_report.md#r08-classify-each-finder-result-before-scoring) concerns the classification of individual Finder tests. Record checks and a local failure probe cannot establish a transfer benefit. No new lesson was approved, no unfamiliar proposal was scored and shared deployment still requires independent authenticated review.
