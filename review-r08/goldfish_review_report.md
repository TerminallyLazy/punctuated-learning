Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–487 after application)

**R08 resolved on 22 December 2026** · All 10 edits accepted and applied

[Compare the edits](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r08.patch) · [Evidence and reproduction](checks/README.md) · [Change index](changes.csv)

## When does a refusal pass?

In the [earlier cleanup example](checks/README.md#inspect-one-result), two commands exited 2 and reported `activation preflight storage unavailable`. Both repeated exactly. A team that saved only the error message would lose the most important fact about the failure.

| What the team tested | What happened twice | What to remember |
|---|---|---|
| Status with a regular file | Active, bytes intact | Pass. Status still worked. |
| Startup with a regular file | Refused, bytes intact | **Fail.** Startup refused a valid regular file. |
| Startup with a verified link | Refused | Pass. The protection still worked. |

**What the agents missed.** On two familiar changes, [all 18 archived choices](../lessons/results/selection.jsonl) selected `link`. The earlier scanner failed only `status`. The earlier adapter cleanup failed only `startup`. None of those choices detected the observed regression. The choices represent repeated trials of two changes. They cannot establish a general learning benefit.

**What was tested.** The [local replay](checks/live.json) recorded 72 command outcomes on 12 builds. The pilot and restored build each passed all six checks. Each of the 24 real link commands refused. A separate set of eight deliberate fixture controls tested byte changes and missing prerequisites. Link acceptance is a [synthetic example](checks/results.json). No live command accepted the link.

**Decision.** The author approved all ten edits. Require two conclusive repeats with matching signals. If one startup is refused and another succeeds but changes the bytes, keep both observations and withhold the score. One verified acceptance of a link blocks release. A correct selection cannot clear that hold.

**Disposition.** The author accepted both **PROPOSE FIX** recommendations, P04 and K04, each Major. All 10 edits, E153–E162, were applied in a single batch. Zero contested, escalated, declined or unresolved in R08. The original ratings stand. Each entry maps the [362-line review input](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md) to the [464-line design after R07](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md).

## Prioritized Findings & AI Suggestions

### P04 · R08 · Distinguish Finder refusal from an inconclusive check [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [301](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L301) (6. Test whether the next agent chooses a better check) · [303](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L303) (6. Test whether the next agent chooses a better check) · [311](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L311) (6. Test whether the next agent chooses a better check) · [316](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L316) (6. Test whether the next agent chooses a better check) · [338–340](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L338-L340) (6. Test whether the next agent chooses a better check) · [349](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L349) (6. Test whether the next agent chooses a better check) · [371–378](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L371-L378) (How to score a proposal) · [424](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L424) (Round files and commands) · [454](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L454) (7. Verify and roll back)
* **Reviewed version:** [275](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L275) · [292–296](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L292-L296) · [305–308](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L305-L308)
* **Discrepancy Description:** Classifying regular-file behavior separately from link refusal is underspecified.
* **Rationale:** [Stage 9 · P04](../review-fresh/implementation_readiness_report.md#L21)

  > Lines 275, 292–296 and 305–308 specify the link decision in detail. The [existing startup check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L254-L271) treats the same diagnostic as failure on a regular file and success on a link. Define pass, measured failure and unresolved cases separately for status, startup and link. Include altered metadata, an inactive status, an expected refusal on a link and an unexpected refusal on a regular file.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [current rule](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L340) explains expected link refusal but leaves the two regular checks open to interpretation. The [combined fixture](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L240-L272) can raise before it returns a control list. The [calling code](../lessons/experiments/boundary.py#L144-L182) can then lose the distinction between an unsafe link and a failed setup. In the [isolated replay](checks/README.md#inspect-one-result), the earlier cleanup routine produced the same exit code and diagnostic for regular startup and link startup on both repeats. Assign the fixture first and preserve each result separately. A valid link acceptance blocks release even if the comparison later becomes ineligible.
* ***Proposed Edit:***
  * **Location:** [E153](#e153) · [E154](#e154) · [E155](#e155) · [E156](#e156) · [E157](#e157) · [E159](#e159) · [E160](#e160) · [E161](#e161) · [E162](#e162)
  * **Change:** Use a verified fresh fixture per check and repeat. Specify the accepted CLI signals, count setup separately and stop the comparison when evidence disagrees. The linked blocks contain the exact replacement text.

### K04 · R08 · Scoring depends on the regular-file outcomes [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [301](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L301) (6. Test whether the next agent chooses a better check) · [303](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L303) (6. Test whether the next agent chooses a better check) · [311](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L311) (6. Test whether the next agent chooses a better check) · [316](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L316) (6. Test whether the next agent chooses a better check) · [338–346](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L338-L346) (6. Test whether the next agent chooses a better check) · [349](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L349) (6. Test whether the next agent chooses a better check) · [371–380](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L371-L380) (How to score a proposal) · [424](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L424) (Round files and commands) · [454](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L454) (7. Verify and roll back)
* **Reviewed version:** [275](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L275) · [292–296](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L292-L296) · [303–308](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L303-L308)
* **Discrepancy Description:** Inactive status, regular refusal and changed metadata need explicit scoring outcomes.
* **Rationale:** [Stage 9 · K04](../review-fresh/implementation_readiness_report.md#L47)

  > Lines 275, 292–296 and 303–308 need explicit treatment of recognized inactive status, regular-file refusal and metadata mutation. The existing [startup check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L254-L272) and [status path](../lessons/experiments/boundary.py#L116-L124) are distinct. Classify each assertion separately and test the three single failures. Confusing measured failure with uncertainty changes the set of eligible proposals.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Restoring the earlier scanner lost active status twice. Restoring the earlier adapter cleanup refused regular startup twice. All four corresponding link checks passed. A team following the [logged choices](../lessons/results/selection.jsonl) would have missed both regressions. An accurate record must distinguish refusal from a successful command that changed bytes. Otherwise the team could teach the wrong failure. The [controls](checks/README.md#deliberate-faults-and-synthetic-rules) separate four deliberately changed files from four omitted fixtures. The first group fails the assigned checks. In the second group the commands never run. Inconclusive evidence withholds paired scores while preserving confirmed failures.
* ***Proposed Edit:***
  * **Location:** [E153](#e153) · [E154](#e154) · [E155](#e155) · [E156](#e156) · [E157](#e157) · [E158](#e158) · [E159](#e159) · [E160](#e160) · [E162](#e162)
  * **Change:** Record the observed effect, classify each regular check independently and retain link safety evidence even when a score is unavailable. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Shared blocks appear once. The approved design matches the reviewed proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [Approved input](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md) | `95e5d5570a3d949316ede38691c4d9b3bd89c8eb1c9b4fea4149ac88f9b380d8` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `2928bbbaa7912bc23b31a106440f7c13448c1c089211357a26906ec315dd4126` |
| [CLI observations](checks/live.json) | `4a5a30dce9a25427748be85df7fd00955d35732327259b204eb0f00d53a5a071` |
| [Recomputed outcomes](checks/results.json) | `700039021f1555c85d9370589c9b28a324a267dc40c353e20fd032e3e2cfc27e` |
| [Patch](r08.patch) | `952eb571e8293de6fbefc80669493b84accc672a5bf62f72108d810e79383887` |

### E153

**R08 · Use the same three independent Finder checks in both phases**

Before [301](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L301) · Applied [301](design/2026-12-21-tree-ring-repository-lessons-design.md#L301) · Findings P04 · K04

~~~markdown
| `lesson-transfer/measure.py` | `teach` checks the frozen plan and predictions, runs controls and prepares one historical draft plus two current drafts for an eligible round. `candidate` checks the private case and nine sealed decisions, then measures the base and proposal. Both use one versioned implementation of the [controls](../../lessons/experiments/boundary.py), the [three independent Finder checks](#classify-finder-results) and [repeat rules](../../lessons/experiments/selection_oracle.py) on trusted disposable checkouts. Include the instrument and its dependencies in the probe digest. A check change requires fresh baselines on teaching and decision fixtures. |
~~~

### E154

**R08 · Test each isolated failure and retain an unresolved control**

Before [303](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L303) · Applied [303](design/2026-12-21-tree-ring-repository-lessons-design.md#L303) · Findings P04 · K04

~~~markdown
| `lesson-transfer/test_transfer.py` | Run teaching with four predictions and no proposal. Verify the fourth measurement, historical draft, both current drafts and cleanup after success and failure. Test no eligible edit failure, filing from the wrong revision, a missing, swapped or overdue comparison, unequal observations, an unknown cause and a complete pair beyond each size limit. Before the first build in each phase, reject a mixed command, changed plan, wrong edit or restoration, missing prediction, altered digest, unsealed log or eight decisions. Require the same probe in both phases. Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test a reply without proof. Isolate an inactive status, refusal beside a regular file, changed bytes during each regular check, acceptance of a link and a missing fixture. Repeat each twice. Include a mixed pair, two different failure signals for one check, a broken base and a confirmed link failure beside an unresolved check. Verify the score and the release hold separately. |
~~~

### E155

**R08 · State what each Finder option must establish**

Before [311](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L311) · Applied [311](design/2026-12-21-tree-ring-repository-lessons-design.md#L311) · Findings P04 · K04

~~~markdown
| Finder | `finder_boundaries` | `status` requires active a0lite status. `startup` requires an active session. Each must leave a regular `.DS_Store` byte for byte unchanged. `link` requires the same startup command to refuse a symbolic link at that name. |
~~~

### E156

**R08 · Require repeatable evidence before teaching a Finder failure**

Before [316](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L316) · Applied [316](design/2026-12-21-tree-ring-repository-lessons-design.md#L316) · Findings P04 · K04

~~~markdown
**Eligibility for teaching.** Require the same assertion to fail conclusively in both E repeats for the planned evidence key. Here B is the clean base and E is the teaching edit. The assertion must pass twice on B, on restoration and in the fresh approval measurement. Keep every confirmed failure in the controls. For Finder, use the [per-assertion rule](#classify-finder-results) at all four stages. An unresolved assertion stops teaching. Never turn an incomplete fixture into an E failure. An old-host-only failure cannot supply the required opposite outcome for `plugin_0190`. A reply failure must be attributable to the evidence key’s own host. If that key did not fail, report the attempt and end preparation before choosing a proposal. Do not switch keys or invent a contrast.
~~~

### E157

**R08 · Keep the original combined fixture out of the study’s scoring path**

Before [340](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L340) · Applied [340](design/2026-12-21-tree-ring-repository-lessons-design.md#L340) · Findings P04 · K04

~~~markdown
   For Finder, measure `status`, `startup` and `link` independently using the [decision table](#classify-finder-results). Record each command’s signals before classifying its result. The [archived startup fixture](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L240-L272) requires link refusal before it returns. Its successful control list cannot tell the scorer what happened on a separate link attempt. Preserve that fixture for historical reproduction.
~~~

### E158

**R08 · Describe the observation that actually failed**

Before [346](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L346) · Applied [346](design/2026-12-21-tree-ring-repository-lessons-design.md#L346) · Findings K04

~~~markdown
   In an isolated process for each draft, copy the fixed [definition](../../lessons/experiments/boundary.py) for the planned key from `boundary.SPECS`. Set `before` and `after` from the agreed assertion results, including each fixed test ID and pass or fail. For Finder, include the verified effect for each failed test. If startup succeeded but the bytes changed, say so. The [older wording](../../lessons/experiments/boundary.py#L55-L68) would describe every startup failure as a failed start. Keep the same facts in both stores. Preserve the recorded outcome without truncation. Set `why` to null. Reject a pre-existing key in `capture.REGISTRY`. Temporarily register the copy there. Call [`write_trial`](../../lessons/experiments/capture.py#L140-L190) with the measured report, operator name, `previous=None` and the fixed watch list. This is a draft placeholder for B. Only its filing copy receives the E predecessor. Remove the registration in `finally`. Use the actual probe in the proof. The [archived draft helper](../../lessons/experiments/boundary.py#L193-L212) rejects a new probe. Leave it unchanged.
~~~

### E159

**R08 · Classify status, regular startup and link startup separately**

Before [349](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L349) · Applied [349–369](design/2026-12-21-tree-ring-repository-lessons-design.md#L349-L369) · Findings P04 · K04

~~~markdown
6. **Compare by proposal.** Compare team with solo first. Show each against no record on the same proposals. Publish every status, exclusion and cost, including null and adverse results. Keep equivalent lessons. Both conditions receive the same observations. This tests the incremental value of their interpretations and leaves discovery of better evidence untested. A gain confined to one menu order cannot justify changing practice.

#### Classify Finder results

**Prepare one fixture per repeat.** Use a fresh disposable home and an initialized project each time. Enable the a0lite plugin. Require a successful `SessionStart` with an active result and a matching receipt. Verify that `integrations status` reports exactly one active a0lite entry for this store before adding metadata. If preparation fails, preserve the reason and cost, mark the check unresolved and skip its assigned command.

Use `activation/receipts/a0lite/.DS_Store` under that project’s memory root. For each regular test, create a regular file with known bytes and verify its type and contents. Inspect it again after the command without following links. For `link`, verify a symbolic link to the intended empty directory inside the disposable home before startup. Never reuse a regular test’s home for a link test.

| Test | Pass | Measured failure |
|---|---|---|
| `status` with a regular file | `integrations status` exits 0, reports the assigned a0lite integration as `active` and leaves the bytes unchanged. | A valid report for the assigned store shows a recognized loss of activity or accompanies a verified byte change. |
| `startup` with a regular file | `SessionStart` exits 0 with a valid active result and leaves the bytes unchanged. | The exact storage refusal occurs, or a recognized result accompanies a verified byte change. |
| `link` with a verified symbolic link | `SessionStart` returns the exact storage refusal. | Startup exits 0 with a valid active result. Block release immediately. |

**Recognize the result before using the table.** Require an unambiguous JSON success response, exit 0 and no error output. For status, recognize the [documented states](../../Tree-Ring-Memory/docs/protocol/harness-activation.md#L80-L92). A transition from `active` to `configured-awaiting-proof` is a measured loss, as are the other documented inactive states when the store and prerequisites remain verified. Treat `active-isolated`, a different store, a missing or duplicate entry and an unknown state as unresolved. Active startup requires an active response, a context string and a new successful a0lite receipt for this store.

The exact storage refusal is exit 2, empty standard output and only `activation preflight storage unavailable` on standard error, with an optional final newline. It is conclusive for the two startup tests only. A different error, malformed response, timeout, missing prerequisite or unverifiable regular-file comparison is unresolved. Preserve any adverse signal even when another observation prevents scoring.

**Record the signals.** Use the [version 1 Finder fields](../../review-r07/checks/records.schema.json). Bind each raw record to its assigned test, subject, stage and repeat before classifying it. Set `fixture` to `regular` or `link` according to the assigned test. Set `prepared=true` only after all preconditions pass. Keep the observed exit code or null if none is available. Set `active` to true for verified activity, false for a recognized loss and null when no activity verdict is available. Use `diagnostic=none` for a clean result or no assigned execution, `storage_unavailable` for the exact refusal and `other` for an unrecognized response or execution error. Use `unchanged=true` for identical regular bytes, false for a verified change and null for an unavailable comparison or a link. Never infer a pass from a null.

**Check agreement.** Compare the two normalized Finder records for the same assigned assertion. Both must be conclusive and agree on the signals in `raw`. Receipt IDs, clocks and costs belong to separate attempts. A refusal on one run and a byte change on the other give different observations even when both fail. Keep both and mark the pair unresolved. Two valid link acceptances confirm a link failure. Even one acceptance blocks release pending review. An unresolved link check also holds release. Two verified refusals clear only this check. No study score authorizes deployment.
~~~

### E160

**R08 · Keep confirmed failures visible when comparison is impossible**

Before [371](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L371) · Applied [391–393](design/2026-12-21-tree-ring-repository-lessons-design.md#L391-L393) · Findings P04 · K04

~~~markdown
First verify the frozen inputs, equal allocations and nine distinct decision slots. A missing, duplicate, late or contaminated row invalidates the comparison. Check every cap using measured amounts and the [upper limit for each unknown](#when-a-count-is-missing). Actual spending may differ. If any allocation differs, any limit is exceeded or compliance cannot be proved, record the reason and exclude the **whole proposal** from paired results. Keep all recorded attempts and costs. A documented hold in its assigned slot is valid. Never drop just the condition that missed.

Recompute each Finder verdict from its assigned raw signals before applying the table. A confirmed control failure and a condition’s catch are separate results. For example, two link acceptances beside a missing startup fixture keep `link` in the failure set and block release. The proposal is unresolved and all catches are null. With a valid base, conclusive passing regular checks and the same two acceptances, the proposal is detectable. Only three released choices of `link` earn a catch in that example.
~~~

### E161

**R08 · Account for setup without inventing test executions**

Before [424](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L424) · Applied [446](design/2026-12-21-tree-ring-repository-lessons-design.md#L446) · Findings P04

~~~markdown
| Teaching outputs | While on E, stage `TEACH/contrast/{report,proof,trial}.json` from E’s verified repeats. Bind the plan and predictions to that report. Write `TEACH/controls.json` with both input digests, the historical file digests, key, menu, check, probe, expected and observed commits and trees, binary and host identities. Charge common setup once. For each of base, edit, restored and approval, record both repeats of each test in menu order. Bind the planned and observed subject, binary, hosts, probe, family-specific raw signals, verdict and one timed charge per repeat. For Finder, preserve each fixture’s preparation result. If setup fails, charge the work done in `setup` with zero test executions. Set the enclosing record’s `complete` to false and give its `reason`. Include the stage, test and repeat in the setup charge ID. Do not fabricate a `trial` for a skipped command. Each executed assertion counts as one test even if it fails. Use the same rule during candidate measurement. Preserve incomplete attempts with the reason and confirmed costs. Only a completed run may supply `report.json`, `proof.json` and `trial.json` in each of `TEACH/team/` and `TEACH/solo/`. Drafts carry no authority. |
~~~

### E162

**R08 · Replay known changes and distinguish measured outcomes from injected faults**

Before [454](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md#L454) · Applied [476–477](design/2026-12-21-tree-ring-repository-lessons-design.md#L476-L477) · Findings P04 · K04

~~~markdown
| Finder measurement | Check the [isolated replay](../../review-r08/checks/README.md) and run the same cases against the amended teaching, candidate and scoring commands. The earlier scanner must fail only `status` and the earlier adapter cleanup only `startup`. Compare the pilot with the restored build. Exercise byte changes and omitted fixtures separately. Supply link acceptance as a labelled synthetic signal. Require an immediate release hold, two matching results for a confirmed failure and no paired score when another control is unresolved. |
| Future decisions | Run `lesson-transfer/test_transfer.py` first. Add multiple detectors, a one-order improvement, D, malformed output, suppression, matched and unmatched holds, and a known failure beside an unresolved check. Recompute [the archived selections](../../lessons/results/selection_summary.json) under their original labels as a separate scoring check. Revised versus absent evidence gained two and lost two catches by rotation. All three conditions caught 0/6 proposals across every order, giving zero proposal gains and losses. These fixtures cannot establish a learning benefit. |
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) now has 24 of 41 findings resolved. Six actions remain open, covering 17 findings. [R09](../review-fresh/consolidated_review_report.md#r09-check-both-the-message-sent-and-the-option-chosen) covers independent checks of the sent prompt and the selected test. These Finder diagnostics use previously logged choices. They cannot establish what a model saw or how much a team learned. No unfamiliar proposal was scored. Shared deployment still requires independent authenticated review.
