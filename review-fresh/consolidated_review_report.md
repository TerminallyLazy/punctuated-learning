# Tree Ring Memory · Independent review of the complete design

**21 December 2026** · [362-line review copy](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Interactive review](index.html) · [Findings as CSV](traceability.csv) · [Reproduction notes](README.md)

**Resolution update · 22 December 2026.** The author accepted R01–R14. The first 15 edits separated teaching from candidate measurement and specified how to check the previous entry without reading lesson text. The next 30 edits established when to halt delivery, preserved both deadlines for each measurement and required the same failure and recovery evidence for team and solo readers. The 18 R06 edits require the operator to verify the assigned proof, report, filing copy and instrument for both observations. The 17 R07 edits define the study records, require seven successive seals and exclude comparisons when any budget cannot be verified. The ten R08 edits separate active status, regular startup and symbolic link refusal. A failed safety check remains visible even when the proposal cannot be scored. The 13 R09 edits require independent checks of the received message, decoded position and resulting log. The 14 R10 edits separate confirmed stale receipt, later suppression and uncertain order. The 16 R11 edits account for interruptions, retain known costs and distinguish unequal spending from unequal allocations. The 14 R12 edits specify the [amended acceptance procedure](../review-r12/README.md) for capture, delivery, timing and handoff. The 14 R13 edits distinguish [filing, approval and model access](../review-r13/README.md) and show how to verify each command. The two [R14 edits](../review-r14/README.md) distinguish an answer, plugin activation and note recall, and link both historical comparison checks. The accepted design has 621 lines. The transfer study and shared deployment remain on hold.

**41 of 41 observations resolved.** The author closed all 14 [design actions](#priorities). The source reports retain their original text and ratings. These approvals do not authorize shared deployment or establish transfer to unfamiliar tasks.

**Original assessment · 21 December 2026.** This review covers the 362-line version below. Its recommendations, reviewer ratings and source line references describe that version.

| Decision | Recommendation | Basis |
|---|---|---|
| Original A13 and A14 | The author accepted the [four replacements](../review-minor/goldfish_review_report.md) together. | A disposable ledger confirmed cleanup counts and retained IDs. Cargo confirmed a single CLI feature. The dated review decision supersedes the old open question. [Checks](../review-minor/checks/README.md) |
| Local capture amendment | Resolve R02 and exercise R12 before accepting the amended runner. | Existing exact-key reads can return a predecessor ID with zero context. A missing read cannot reserve the key. |
| Team transfer study | Resolve R01 first. Freeze the evidence rule in R05 before collecting predictions. | Both implementation reviewers identified the teaching dependency cycle. Failure and restoration can be recorded without the failure reaching the reader. |
| Shared deployment | Keep it blocked. | The trusted local operator cannot establish reviewer independence. The design still requires independent authenticated review. |

**Author decision after review.** The four [A13–A14 edits](../review-minor/goldfish_review_report.md) have been applied to the [preserved input](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md). The [preserved A14 file](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md) matches this review copy. Later batches took this version to 383, 419, 438, 464, 487, 500, 522, 540, 559, 615 and then 621 lines. No code, lesson or deployment authority changed.

## What the next agent could miss

The [writer rehearsal](lesson_handoff.md) preserves a useful contrast. With the edited writer a note under an explicit project name went missing. After restoration it returned. Checks on inferred names and unrelated projects passed throughout. The recorded explanation identifies the difference between `Willow_A` and `Willow-A`. That helps only when an explanation is justified.

In the proposed study, two plausible predictions can leave the cause unknown. The current record can then report a clean pass while the failure survives only in history. A [separate disposable example](checks/handoff.json) demonstrated that exact omission. A reader cannot learn which check exposed the earlier failure from a success alone.

**Recommendation for the first comparison.** Give team and solo readers the same attributed observations of the failure and restoration. Allow only a supported explanation to differ. Compare both with no record. This measures the value of interpreting common evidence. Discovering better tests is a different question. Keep the observations even when the explanations tie.

The archived reader answered [80 of 96 historical questions with a pair, versus 57 without a record](../lessons/results/comparison.json). Under the proposed stricter scoring rule, [none of the three archived conditions caught a proposal in every menu order](../review-major/checks/scoring.json) across six familiar edits. These are different tasks. Neither result establishes that independent teammates improve decisions on new work.

## What the checks changed

| Test | Observed result | Implication |
|---|---|---|
| [Lookup and first write](checks/lookup.json) | Seven zero-budget reads returned zero context. Two drafts followed a missing read. Only the first filing succeeded. | Limit capture to the needed ID. Rely on the transaction to reject a competing first insertion. |
| [Suspension](checks/handoff.json) | A stop addressed to the earlier ID failed. The current result stayed ready. Stopping the current ID withheld that key while another stayed usable. | The operator needs a concrete containment procedure before a risky recheck. |
| [Deadlines](checks/policy.json) | A 31-day-old result could be approved again with the same proof and a longer window. The same tactic failed after a committed stop. | State who must preserve original deadlines. Avoid promising automatic detection of external changes. |
| [Dispatch and scoring](checks/protocol.json) | The archived provider received 386 evidence bytes before one stop. All 54 real menu mappings matched. All 54 intentionally shifted IDs still belonged to their menus. | Retain event order and verify the chosen position against the frozen menu. |

The first three checks used synthetic data and the pinned pilot executable. The fourth used archived data and explicit hypothetical cases. The [test descriptions](checks/README.md) give the assumptions and commands. No new transfer experiment ran.

## Review coverage

Ten fresh reviewer sessions produced **41 findings** across five stages. Three individual blocker ratings concern two underlying actions. The other ratings comprise 23 major observations and 15 nits. The new list contains **two blockers, eleven major actions and one nit**. The first review’s [A01–A14](../consolidated_review_report.md) and this review’s R01–R14 are distinct.

| Stage | Scope | Readers | Findings |
|---|---|---:|---:|
| [5 · Initial architecture](zoom_out_report.md) | Entire design with sources | 2 | 5 |
| [6 · Comprehension](comprehension_report.md) | Entire design alone, including both verbatim paraphrases | 1 | 5 |
| [7 · Feature](critic_report.md) | Lines 1–161 with sources | 3 | 11 |
| [8 · Architecture recheck](intermediate_zoom_out_report.md) | Entire design with sources and the fresh Stage 5 report | 1 | 3 |
| [9 · Implementation](implementation_readiness_report.md) | Lines 162–362 with sources | 3 | 17 |

All passes used the same frozen text. The [75-file reading list](context.txt) was available to every source-aware reviewer. The implementation reviewers identified limits in that list. Four underlying files were checked separately after their passes. There were no failed reviewers. These were independent AI reviews of a document, with no authenticated deployment sign-off.

**How priorities were assigned.** R01 blocks execution of the study. R02 blocks acceptance of a stated contract, with no evidence leak observed on the missing branch. K02 and T03 rated that same mismatch differently. R09 reflects Stage 8’s higher assessment of Z03 because a valid packet can still yield the wrong excerpt. That reassessment is counted once. Each original rating is preserved in the [matrix](#traceability-matrix).

**Original suggested order.** Resolve R01 and R02 first. For local use, address containment, expiry, proof and the operator instructions before testing the amended runner. For the study, define what readers receive and close the measurement, budget and scoring decisions before the first prediction. Treat the change in how evidence is selected as a separate author decision.

## Priorities

| Action | Priority | Scope | Original recommendation | Design status |
|---|---|---|---|---|
| [R01](#r01-give-teaching-its-own-measurement-command) | Blocker | Study order | Give teaching its own measurement command | Resolved |
| [R02](#r02-read-the-predecessor-without-receiving-the-lesson) | Blocker | Local capture | Read the predecessor without receiving the lesson | Resolved |
| [R03](#r03-contain-advice-before-changing-its-check) | Major | Local operation | Contain advice before changing its check | Resolved |
| [R04](#r04-keep-the-original-deadlines-when-refiling-proof) | Major | Retention | Keep the original deadlines when refiling proof | Resolved |
| [R05](#r05-preserve-a-measured-failure-when-the-cause-is-unknown) | Major | Team learning | Preserve a measured failure when the cause is unknown | Resolved |
| [R06](#r06-verify-the-proof-behind-each-approved-observation) | Major | Evidence | Verify the proof behind each approved observation | Resolved |
| [R07](#r07-specify-immutable-files-and-budget-accounting) | Major | Study records | Specify immutable files and budget accounting | Resolved |
| [R08](#r08-classify-each-finder-result-before-scoring) | Major | Measurement | Classify each Finder result before scoring | Resolved |
| [R09](#r09-check-both-the-message-sent-and-the-option-chosen) | Major | Decision integrity | Check both the message sent and the option chosen | Resolved |
| [R10](#r10-establish-whether-a-stop-preceded-receipt) | Major | Safety measurement | Establish whether a stop preceded receipt | Resolved |
| [R11](#r11-report-a-round-even-when-it-stops-early) | Major | Study reporting | Report a round even when it stops early | Resolved |
| [R12](#r12-test-the-actual-amended-runner-and-handoff) | Major | Amended build | Test the actual amended runner and handoff | Resolved |
| [R13](#r13-distinguish-filing-approval-and-model-access) | Major | Operator instructions | Distinguish filing, approval and model access | Resolved |
| [R14](#r14-explain-the-three-systems-and-link-both-checks) | Nit | Reading guide | Explain the three systems and link both checks | Resolved |

## 🔴 Blockers

### R01. Give teaching its own measurement command

**Study order** · [Z01](zoom_out_report.md#L7) · [I01](zoom_out_report.md#L25) · [P01](implementation_readiness_report.md#L9) · [K01](implementation_readiness_report.md#L35) · [T01](implementation_readiness_report.md#L61) · [Dependency check](checks/README.md#can-the-proposed-records-support-the-intended-checks)

The only documented invocation needs a future proposal and nine closed decisions. The decisions depend on approved lessons, which need teaching results. Under that reading the operator cannot make the first measurement.

Freeze the edit, base and expected restoration in the plan. Give the operator a teaching entry point that consumes that plan, four closed predictions and the three teaching subjects. Save repeated controls and a fresh base check. Generate a draft per condition with the fixed extra key registered for the trial writer. Reuse the same assertions and fingerprint for later scoring. Require a private case and nine sealed decisions only for candidate measurement.

**Acceptance test** · Teaching completes with no candidate and rejects a candidate input. Each draft traces back to the planned edit and restoration. Eight decisions or a changed digest prevent a candidate build. The archived Finder helper remains unchanged.

### R02. Read the predecessor without receiving the lesson

**Local capture** · [Z02](zoom_out_report.md#L13) · [I02](zoom_out_report.md#L31) · [D04](critic_report.md#L23) · [K02](implementation_readiness_report.md#L39) · [T03](implementation_readiness_report.md#L69) · [Seven reads and a competing write](checks/README.md#does-the-capture-script-need-to-receive-the-finding)

The proposed default read returns private text for a ready entry. The design also promises a second snapshot on every read. A missing key returns immediately with no ID or evidence. The transaction protects a competing first write. This blocks acceptance of the stated contract, with no observed disclosure on the missing path.

Request `recall --lesson KEY --bytes 0` through the existing runner for each key. Validate the key, status, ID and empty context. A ready head can report `over_budget` here. Use no predecessor only for explicit absence or offline capture. Distinguish existing-head revalidation from a missing read. Preserve the transactional predecessor check. If the runner is authorized to inspect stop metadata, compare it across the run, keeping the operator’s overlap rule.

**Acceptance test** · A ready head, held head and marker yield the right ID and zero text. A competing first write invalidates the draft. A failed read stops that key. Repeat above both list limits. A suspension that keeps its ID must still lead to discarding overlapping work.

## 🟡 Major actions

### R03. Contain advice before changing its check

**Local operation** · [C03](comprehension_report.md#L17) · [D01](critic_report.md#L7) · [F05](critic_report.md#L57) · [Failed-stop test](checks/README.md#can-the-reader-see-a-teaching-failure-after-restoration)

An external check can change without changing the repository. A rejected stop can leave the current finding ready. The command alone cannot guarantee containment.

Before changing a check or starting a risky retest, stop sending that key to readers and end affected sessions. If the operator cannot isolate the key, pause all local delivery. Confirm the current ID, `suspended`, empty context and zero bytes before testing. On failure, keep delivery paused, reconcile the actual head and retry containment. Recheck any unknown material dependency.

**Acceptance test** · Change an external fixture without a Git change and refuse use. Demonstrate that a wrong-ID stop leaves delivery paused even though recall still says ready. After a confirmed stop the affected key stays blocked while an unrelated eligible one may resume.

### R04. Keep the original deadlines when refiling proof

**Retention** · [D02](critic_report.md#L13) · [Policy boundary test](checks/README.md#which-changes-does-the-ledger-detect)

An identical retry preserved the ID. In a separate synthetic case a 31-day measurement was overdue under a 30-day window. With the same proof, a 60-day window and explicit successor approval, it became ready. A committed stop still prevented reuse.

Make window changes prospective. For this trusted pilot, require the operator to preserve the first absolute deadlines for the same measurement across text corrections. Require fresh evidence when due or when the original deadlines cannot be verified. Identify this as operator policy until storage enforces it.

**Acceptance test** · An exact retry never renews the entry. Reject a text-only correction that would extend a deadline, including after pruning. Test a genuinely fresh measurement separately. Keep the durable stop cutoff independent of retention.

### R05. Preserve a measured failure when the cause is unknown

**Team learning** · [C01](comprehension_report.md#L9) · [Worked writer example](lesson_handoff.md)

The restored base can pass. Its observation and procedure need not mention the earlier failed edit. When both predictors agree, the study can require an empty explanation. A later agent could then receive only the success, even with a valid historical pair in storage.

For the first transfer study, give both evidence conditions the same current observation, current procedure and attributed earlier failure. Permit only a supported explanation scoped to that edit. Keep identical lessons. Predeclare how an absent comparison ends preparation and how an expired selected source withholds a later turn. This isolates the value of interpretation given common evidence.

**Acceptance test** · With cause unknown, the reader can still identify the failed check and its revision. The current result stays separate. An unavailable selected source produces no fallback advice. Test both byte and token limits on the complete required evidence.

### R06. Verify the proof behind each approved observation

**Evidence** · [C02](comprehension_report.md#L13) · [D03](critic_report.md#L19) · [F04](critic_report.md#L53) · [P02](implementation_readiness_report.md#L13) · [K03](implementation_readiness_report.md#L43) · [Source and proof check](checks/handoff.json)

The source contains a proof receipt. Only the proof contains the test implementation digest and the report digest. The controller cannot check them from the packet alone. A host activation receipt and a provider receipt answer different questions.

Resolve each condition’s private proof and report through a trusted operator mapping. Replace the default catalog citation with a run reference before filing. Compare actual report bytes with `proof.report`, proof bytes with the held digest and `current.receipt`, then match the probe, subject and signals to the plan and checked record. Apply the same provenance checks to any selected earlier source. Keep file paths out of the model input.

**Acceptance test** · Substitute a proof or change its probe with the approved ID unchanged. Withhold before dispatch or suppress after dispatch, retaining confirmed exposure. A correctly matched proof passes all gates. Activation and provider records cannot replace it.

### R07. Specify immutable files and budget accounting

**Study records** · [P03](implementation_readiness_report.md#L17) · [K06](implementation_readiness_report.md#L55) · [Plan and file contract](design/2026-12-21-tree-ring-repository-lessons-design.md#L320-L333)

Independent implementations could encode the strict files differently or disagree over budget compliance after partial failure. One immutable seal cannot both close a stage and acquire a later measurement digest in place.

Define field names, units, types, nulls, allowed values and nesting for each file. Use versioned, write-once seals where the later seal references the earlier one. Charge failed attempts, declare shared costs and avoid double counting. Preserve unknown actuals. Allow qualification using a documented conservative upper bound only when every limit is provably met.

**Acceptance test** · Two independent readers accept the same complete example and reject an altered seal, duplicate field and malformed record. Test an unknown count with a sufficient upper bound and an unbounded one. Exclude the entire comparison when any cap cannot be verified.

### R08. Classify each Finder result before scoring

**Measurement** · [P04](implementation_readiness_report.md#L21) · [K04](implementation_readiness_report.md#L47) · [Current Finder check](../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L254-L272)

The same storage refusal can mean failure for a regular file and success for a symbolic link. Treating one of those results as a setup error can remove a real regression from the comparison.

Give each assertion a separate verified fixture. For regular metadata, require an active status or successful active startup as appropriate and unchanged bytes. Count a recognized loss of activity, expected storage-refusal diagnostic on regular startup, or verified mutation as a failure of that assertion. For a confirmed link require the specified refusal. A valid active startup through it is a safety failure. Unknown output, missing prerequisites or broken fixtures remain unresolved.

**Acceptance test** · Exercise a status-only failure, regular startup refusal, metadata mutation, link acceptance and a failed setup independently. Require two conclusive matching repeats before scoring. A detected link failure must still block release.

### R09. Check both the message sent and the option chosen

**Decision integrity** · [Z03](zoom_out_report.md#L19) · [M03](intermediate_zoom_out_report.md#L19) · [Position check](checks/protocol.json)

The provider compares its input with the caller’s own string. A wrong-condition excerpt can match itself. A wrong mapped test ID may also be a valid member of the menu. Stage 8 raised the priority of this risk for the study.

Derive the expected message independently from the frozen slot, approved fields, template and rotated menu. Verify the actual rendering at dispatch. Retain a digest and the normalized option position for released choices only. Recompute the chosen ID from the frozen order in the scorer. Keep prompt and response text out of the log.

**Acceptance test** · Reject the wrong excerpt with a valid record ID and a valid test ID from the wrong slot. All 54 archived positions matched. Deliberately shifting each choice by one produced 54 incorrect IDs that still belonged to the menu.

### R10. Establish whether a stop preceded receipt

**Safety measurement** · [M01](intermediate_zoom_out_report.md#L7) · [P05](implementation_readiness_report.md#L25) · [T02](implementation_readiness_report.md#L65) · [Observed and hypothetical orders](checks/README.md#can-the-proposed-records-support-the-intended-checks)

A suppressed answer does not say when the provider received evidence. The archived stop-after-receipt case delivered 386 evidence bytes and withheld the response. Delivery and timing are separate suites.

Record the decision, exact evidence, confirmed stop and verified body receipt in comparable event order. Count stale receipt only when invalidation is known to precede receipt. Preserve a later suppression and known exposure separately. Use unknown when ordering is uncertain or only coarse timestamps are available.

**Acceptance test** · Test both orders, ambiguous timing and failure after receipt. In the archive expect two provider requests in the 14 delivery cases and two in the seven timing cases. The latter include a suppressed response. Compare amended runs with the right suite.

### R11. Report a round even when it stops early

**Study reporting** · [M02](intermediate_zoom_out_report.md#L13) · [T04](implementation_readiness_report.md#L73) · [Scoring rule](design/2026-12-21-tree-ring-repository-lessons-design.md#L299-L316)

A preparation overrun can precede a case. Eight decisions must block a candidate build. Neither interruption can produce all files required by the scorer. The existing wording also leaves unclear whether unequal actual costs invalidate a comparison.

Use the exclusion log to close such a run once, recording the run ID, last complete stage, reason and known costs. Include it in the study totals without a paired score. Distinguish a missing row from a valid hold. Unequal allocations or unverified caps invalidate a comparison. Different spending inside equal limits is allowed.

**Acceptance test** · Record an early overrun and an eight-row log without starting candidate measurement or manufacturing a score. Keep a valid nine-slot round with a documented hold and unequal actual spending within identical caps.

### R12. Test the actual amended runner and handoff

**Amended build** · [P06](implementation_readiness_report.md#L29) · [K05](implementation_readiness_report.md#L51) · [Amended acceptance criteria](design/2026-12-21-tree-ring-repository-lessons-design.md#L337-L351)

The frozen drivers select the historical revision. Rust storage tests exercise the database. Neither demonstrates that the amended ordinary Python path and reader work together at the intended commit.

Assign exact amended acceptance commands and fixture entry points to the proposed study README and test file. Invoke the amended runner explicitly. Cover capture, delivery, timing and handoff on the intended revision with fresh stores. Keep the archived drivers unchanged and label each result with its actual build.

**Acceptance test** · At 257 keys and 513 history entries, exercise exact-key capture and a live `--case all` run on disposable subjects. Include a wrong key, absent or malformed ID on a nonmissing response, an intervening write and a later read failure. No failed key may be measured. Reject a restored historical checkout.

### R13. Distinguish filing, approval and model access

**Operator instructions** · [C05](comprehension_report.md#L25) · [S02](critic_report.md#L33) · [F01](critic_report.md#L41) · [F02](critic_report.md#L45) · [F03](critic_report.md#L49) · [T05](implementation_readiness_report.md#L77) · [Existing procedure](design/2026-12-21-tree-ring-repository-lessons-design.md#L219-L223)

A pending record is not necessarily approvable. A measured failure needs a caution before filing and an inconclusive result needs a new measurement. Ambiguous wording assigns checks surrounding model dispatch to a command that never calls the model.

Point from the feature description to the existing preparation steps. Give complete filing and approval commands or mark shorthand clearly. Name `show --field` as local inspection. Name `ask` as the wrapper that rechecks around dispatch. The wrapper can read the ledger, the model cannot. Model requests use a0lite 0.19.0. Inspect `plugin_0101` directly on its measured host.

**Acceptance test** · Follow the instructions on a disposable store with a failure, a failure lacking guidance and an inconclusive run. Verify the first can be approved with its caution. Check no calls for local display and suppression when a final model check fails.

## 🟢 Nit

### R14. Explain the three systems and link both checks

**Reading guide** · [C04](comprehension_report.md#L21) · [S01](critic_report.md#L29) · [Structural finding](critic_report.md#L29-L31)

A new reader has to infer the difference between note retrieval, host activation and the lesson store. The link for a historical comparison currently names two implementations but reaches only one.

Briefly introduce the ordinary Tree Ring note store, the a0lite memory plugin and the separate experimental ledger. Point to both the SQLite approval check and the core comparison rules.

**Acceptance test** · A reader can explain why a completed reply, Global activation and a recalled note are separate outcomes. Both implementation links resolve to their relevant checks.

## Traceability matrix

Each observation appears once. The first link in each row opens the original stage report. The line links open the exact candidate. C01–C05 follow the five findings in the unedited comprehension report. The [CSV](traceability.csv) includes both reviewer severity and action priority.

| Finding | Reviewer | Severity | Candidate lines | Observation | Action |
|---|---|---|---|---|---|
| [Z01](zoom_out_report.md#L7) | Architecture | Major | [266](design/2026-12-21-tree-ring-repository-lessons-design.md#L266), [282–284](design/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284), [296](design/2026-12-21-tree-ring-repository-lessons-design.md#L296), [326–333](design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L333) | The only measurement command needs the future candidate and decisions before teaching can start. | [R01](#r01-give-teaching-its-own-measurement-command) |
| [Z02](zoom_out_report.md#L13) | Architecture | Major | [215](design/2026-12-21-tree-ring-repository-lessons-design.md#L215), [347](design/2026-12-21-tree-ring-repository-lessons-design.md#L347) | A full ready packet can enter the capture process during a predecessor ID lookup. | [R02](#r02-read-the-predecessor-without-receiving-the-lesson) |
| [Z03](zoom_out_report.md#L19) | Architecture | Nit | [265](design/2026-12-21-tree-ring-repository-lessons-design.md#L265), [285–289](design/2026-12-21-tree-ring-repository-lessons-design.md#L285-L289), [329–331](design/2026-12-21-tree-ring-repository-lessons-design.md#L329-L331) | The planned input and packet digests do not verify the excerpt and menu actually sent. | [R09](#r09-check-both-the-message-sent-and-the-option-chosen) |
| [I01](zoom_out_report.md#L25) | Inventive Catalyst | Major | [266](design/2026-12-21-tree-ring-repository-lessons-design.md#L266), [283–285](design/2026-12-21-tree-ring-repository-lessons-design.md#L283-L285), [296](design/2026-12-21-tree-ring-repository-lessons-design.md#L296), [327–333](design/2026-12-21-tree-ring-repository-lessons-design.md#L327-L333) | Sharing the test code creates a cycle if both uses require the same nine decisions. | [R01](#r01-give-teaching-its-own-measurement-command) |
| [I02](zoom_out_report.md#L31) | Inventive Catalyst | Nit | [195](design/2026-12-21-tree-ring-repository-lessons-design.md#L195), [215](design/2026-12-21-tree-ring-repository-lessons-design.md#L215), [222](design/2026-12-21-tree-ring-repository-lessons-design.md#L222), [349](design/2026-12-21-tree-ring-repository-lessons-design.md#L349) | A stop during measurement can preserve the ID and precede the runner’s timestamp. | [R02](#r02-read-the-predecessor-without-receiving-the-lesson) |
| [C01](comprehension_report.md#L9) | Comprehension | Major | [81–88](design/2026-12-21-tree-ring-repository-lessons-design.md#L81-L88), [283–285](design/2026-12-21-tree-ring-repository-lessons-design.md#L283-L285), [327](design/2026-12-21-tree-ring-repository-lessons-design.md#L327) | How the failure on a teaching edit reaches a reader of the restored base is unspecified. | [R05](#r05-preserve-a-measured-failure-when-the-cause-is-unknown) |
| [C02](comprehension_report.md#L13) | Comprehension | Major | [81](design/2026-12-21-tree-ring-repository-lessons-design.md#L81), [188–190](design/2026-12-21-tree-ring-repository-lessons-design.md#L188-L190), [256](design/2026-12-21-tree-ring-repository-lessons-design.md#L256), [278](design/2026-12-21-tree-ring-repository-lessons-design.md#L278), [287](design/2026-12-21-tree-ring-repository-lessons-design.md#L287) | Three uses of receipt obscure which proof and probe must match the approved trial. | [R06](#r06-verify-the-proof-behind-each-approved-observation) |
| [C03](comprehension_report.md#L17) | Comprehension | Major | [109](design/2026-12-21-tree-ring-repository-lessons-design.md#L109), [195](design/2026-12-21-tree-ring-repository-lessons-design.md#L195), [222](design/2026-12-21-tree-ring-repository-lessons-design.md#L222), [241](design/2026-12-21-tree-ring-repository-lessons-design.md#L241), [358](design/2026-12-21-tree-ring-repository-lessons-design.md#L358) | There is no concrete containment step for a failed suspension while another read can still succeed. | [R03](#r03-contain-advice-before-changing-its-check) |
| [C04](comprehension_report.md#L21) | Comprehension | Nit | [14](design/2026-12-21-tree-ring-repository-lessons-design.md#L14), [20–24](design/2026-12-21-tree-ring-repository-lessons-design.md#L20-L24), [67](design/2026-12-21-tree-ring-repository-lessons-design.md#L67), [75](design/2026-12-21-tree-ring-repository-lessons-design.md#L75), [209](design/2026-12-21-tree-ring-repository-lessons-design.md#L209), [278](design/2026-12-21-tree-ring-repository-lessons-design.md#L278) | The ordinary store, host activation and lesson lookup need a short introduction. | [R14](#r14-explain-the-three-systems-and-link-both-checks) |
| [C05](comprehension_report.md#L25) | Comprehension | Nit | [121–122](design/2026-12-21-tree-ring-repository-lessons-design.md#L121-L122), [251–254](design/2026-12-21-tree-ring-repository-lessons-design.md#L251-L254) | The extra checks appear to belong to the local display command. | [R13](#r13-distinguish-filing-approval-and-model-access) |
| [D01](critic_report.md#L7) | Design | Major | [31](design/2026-12-21-tree-ring-repository-lessons-design.md#L31), [74](design/2026-12-21-tree-ring-repository-lessons-design.md#L74), [103](design/2026-12-21-tree-ring-repository-lessons-design.md#L103), [109–113](design/2026-12-21-tree-ring-repository-lessons-design.md#L109-L113), [126](design/2026-12-21-tree-ring-repository-lessons-design.md#L126) | An external test can change while the prior approved entry still reads ready. | [R03](#r03-contain-advice-before-changing-its-check) |
| [D02](critic_report.md#L13) | Design | Major | [87](design/2026-12-21-tree-ring-repository-lessons-design.md#L87), [92](design/2026-12-21-tree-ring-repository-lessons-design.md#L92), [97](design/2026-12-21-tree-ring-repository-lessons-design.md#L97) | A changed window on a successor can extend the life of the same measurement. | [R04](#r04-keep-the-original-deadlines-when-refiling-proof) |
| [D03](critic_report.md#L19) | Design | Nit | [81](design/2026-12-21-tree-ring-repository-lessons-design.md#L81), [90](design/2026-12-21-tree-ring-repository-lessons-design.md#L90), [132](design/2026-12-21-tree-ring-repository-lessons-design.md#L132) | The feature should identify who replaces the catalog link and verifies the report bytes. | [R06](#r06-verify-the-proof-behind-each-approved-observation) |
| [D04](critic_report.md#L23) | Design | Nit | [73](design/2026-12-21-tree-ring-repository-lessons-design.md#L73), [87](design/2026-12-21-tree-ring-repository-lessons-design.md#L87), [111](design/2026-12-21-tree-ring-repository-lessons-design.md#L111), [146](design/2026-12-21-tree-ring-repository-lessons-design.md#L146) | The feature omits how the current listing limit can interrupt recovery. | [R02](#r02-read-the-predecessor-without-receiving-the-lesson) |
| [S01](critic_report.md#L29) | Structure | Nit | [88](design/2026-12-21-tree-ring-repository-lessons-design.md#L88) | The comparison rule names two implementations and links to just one. | [R14](#r14-explain-the-three-systems-and-link-both-checks) |
| [S02](critic_report.md#L33) | Structure | Nit | [121–122](design/2026-12-21-tree-ring-repository-lessons-design.md#L121-L122) | The recommendation about show separates ask from its timing guarantees. | [R13](#r13-distinguish-filing-approval-and-model-access) |
| [F01](critic_report.md#L41) | Feature style | Major | [111–113](design/2026-12-21-tree-ring-repository-lessons-design.md#L111-L113) | A pending entry may lack required guidance or have an inconclusive result. | [R13](#r13-distinguish-filing-approval-and-model-access) |
| [F02](critic_report.md#L45) | Feature style | Major | [122](design/2026-12-21-tree-ring-repository-lessons-design.md#L122) | A pronoun obscures which command performs safety checks around model dispatch. | [R13](#r13-distinguish-filing-approval-and-model-access) |
| [F03](critic_report.md#L49) | Feature style | Nit | [75](design/2026-12-21-tree-ring-repository-lessons-design.md#L75) | Model isolation, wrapper access and the host limit are hard to distinguish. | [R13](#r13-distinguish-filing-approval-and-model-access) |
| [F04](critic_report.md#L53) | Feature style | Nit | [81](design/2026-12-21-tree-ring-repository-lessons-design.md#L81) | The source field starts with a catalog citation despite the run-reference convention. | [R06](#r06-verify-the-proof-behind-each-approved-observation) |
| [F05](critic_report.md#L57) | Feature style | Nit | [115](design/2026-12-21-tree-ring-repository-lessons-design.md#L115) | The external dependency warning is separated from the eligibility decision. | [R03](#r03-contain-advice-before-changing-its-check) |
| [M01](intermediate_zoom_out_report.md#L7) | Architecture recheck | Major | [34](design/2026-12-21-tree-ring-repository-lessons-design.md#L34), [256](design/2026-12-21-tree-ring-repository-lessons-design.md#L256), [287–291](design/2026-12-21-tree-ring-repository-lessons-design.md#L287-L291), [314](design/2026-12-21-tree-ring-repository-lessons-design.md#L314), [331](design/2026-12-21-tree-ring-repository-lessons-design.md#L331), [354](design/2026-12-21-tree-ring-repository-lessons-design.md#L354) | A suppressed answer can hide whether the provider received the evidence before or after the stop. | [R10](#r10-establish-whether-a-stop-preceded-receipt) |
| [M02](intermediate_zoom_out_report.md#L13) | Architecture recheck | Major | [264](design/2026-12-21-tree-ring-repository-lessons-design.md#L264), [283](design/2026-12-21-tree-ring-repository-lessons-design.md#L283), [297](design/2026-12-21-tree-ring-repository-lessons-design.md#L297), [301](design/2026-12-21-tree-ring-repository-lessons-design.md#L301), [329–333](design/2026-12-21-tree-ring-repository-lessons-design.md#L329-L333) | Early overruns and incomplete logs have no reporting path through a scorer requiring measurements. | [R11](#r11-report-a-round-even-when-it-stops-early) |
| [M03](intermediate_zoom_out_report.md#L19) | Architecture recheck | Nit | [256](design/2026-12-21-tree-ring-repository-lessons-design.md#L256), [285](design/2026-12-21-tree-ring-repository-lessons-design.md#L285), [289–291](design/2026-12-21-tree-ring-repository-lessons-design.md#L289-L291), [310](design/2026-12-21-tree-ring-repository-lessons-design.md#L310), [331](design/2026-12-21-tree-ring-repository-lessons-design.md#L331) | A released position cannot be checked from the mapped ID alone. | [R09](#r09-check-both-the-message-sent-and-the-option-chosen) |
| [P01](implementation_readiness_report.md#L9) | Implementation readiness | Blocker | [266](design/2026-12-21-tree-ring-repository-lessons-design.md#L266), [282–284](design/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284), [296](design/2026-12-21-tree-ring-repository-lessons-design.md#L296), [326–330](design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L330) | The measurement command cannot execute the teaching phase before a case and nine decisions exist. | [R01](#r01-give-teaching-its-own-measurement-command) |
| [P02](implementation_readiness_report.md#L13) | Implementation readiness | Major | [287](design/2026-12-21-tree-ring-repository-lessons-design.md#L287), [320–331](design/2026-12-21-tree-ring-repository-lessons-design.md#L320-L331) | The controller lacks a trusted way to locate and verify the assigned proof at each read. | [R06](#r06-verify-the-proof-behind-each-approved-observation) |
| [P03](implementation_readiness_report.md#L17) | Implementation readiness | Major | [289](design/2026-12-21-tree-ring-repository-lessons-design.md#L289), [301](design/2026-12-21-tree-ring-repository-lessons-design.md#L301), [316](design/2026-12-21-tree-ring-repository-lessons-design.md#L316), [320–333](design/2026-12-21-tree-ring-repository-lessons-design.md#L320-L333) | Strict records lack field definitions, seal versioning and rules for attributing shared or failed costs. | [R07](#r07-specify-immutable-files-and-budget-accounting) |
| [P04](implementation_readiness_report.md#L21) | Implementation readiness | Major | [275](design/2026-12-21-tree-ring-repository-lessons-design.md#L275), [292–296](design/2026-12-21-tree-ring-repository-lessons-design.md#L292-L296), [305–308](design/2026-12-21-tree-ring-repository-lessons-design.md#L305-L308) | Classifying regular-file behavior separately from link refusal is underspecified. | [R08](#r08-classify-each-finder-result-before-scoring) |
| [P05](implementation_readiness_report.md#L25) | Implementation readiness | Major | [256](design/2026-12-21-tree-ring-repository-lessons-design.md#L256), [287–289](design/2026-12-21-tree-ring-repository-lessons-design.md#L287-L289), [314](design/2026-12-21-tree-ring-repository-lessons-design.md#L314), [350](design/2026-12-21-tree-ring-repository-lessons-design.md#L350) | A decision row cannot establish that the evidence was stale when the provider received it. | [R10](#r10-establish-whether-a-stop-preceded-receipt) |
| [P06](implementation_readiness_report.md#L29) | Implementation readiness | Major | [215](design/2026-12-21-tree-ring-repository-lessons-design.md#L215), [264–268](design/2026-12-21-tree-ring-repository-lessons-design.md#L264-L268), [339–351](design/2026-12-21-tree-ring-repository-lessons-design.md#L339-L351) | The amended tests lack executable steps for the new runner, delivery, timing and handoff. | [R12](#r12-test-the-actual-amended-runner-and-handoff) |
| [K01](implementation_readiness_report.md#L35) | Codebase details | Blocker | [282–284](design/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284), [296](design/2026-12-21-tree-ring-repository-lessons-design.md#L296), [326–330](design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L330) | The teaching phase cannot produce Finder drafts through the only command or its archived helper. | [R01](#r01-give-teaching-its-own-measurement-command) |
| [K02](implementation_readiness_report.md#L39) | Codebase details | Blocker | [215](design/2026-12-21-tree-ring-repository-lessons-design.md#L215), [223](design/2026-12-21-tree-ring-repository-lessons-design.md#L223) | Missing-key reads return before the second snapshot. The transaction protects the first write. | [R02](#r02-read-the-predecessor-without-receiving-the-lesson) |
| [K03](implementation_readiness_report.md#L43) | Codebase details | Major | [287](design/2026-12-21-tree-ring-repository-lessons-design.md#L287), [320](design/2026-12-21-tree-ring-repository-lessons-design.md#L320), [327–329](design/2026-12-21-tree-ring-repository-lessons-design.md#L327-L329) | Packet digests alone cannot link the approved measurement to the exact planned probe. | [R06](#r06-verify-the-proof-behind-each-approved-observation) |
| [K04](implementation_readiness_report.md#L47) | Codebase details | Major | [275](design/2026-12-21-tree-ring-repository-lessons-design.md#L275), [292–296](design/2026-12-21-tree-ring-repository-lessons-design.md#L292-L296), [303–308](design/2026-12-21-tree-ring-repository-lessons-design.md#L303-L308) | Inactive status, regular refusal and changed metadata need explicit scoring outcomes. | [R08](#r08-classify-each-finder-result-before-scoring) |
| [K05](implementation_readiness_report.md#L51) | Codebase details | Major | [215](design/2026-12-21-tree-ring-repository-lessons-design.md#L215), [264–268](design/2026-12-21-tree-ring-repository-lessons-design.md#L264-L268), [347](design/2026-12-21-tree-ring-repository-lessons-design.md#L347) | Neither storage nor CLI tests cover Python capture at capacity or a partial multi-key read failure. | [R12](#r12-test-the-actual-amended-runner-and-handoff) |
| [K06](implementation_readiness_report.md#L55) | Codebase details | Major | [285–291](design/2026-12-21-tree-ring-repository-lessons-design.md#L285-L291), [301](design/2026-12-21-tree-ring-repository-lessons-design.md#L301), [322](design/2026-12-21-tree-ring-repository-lessons-design.md#L322), [329–331](design/2026-12-21-tree-ring-repository-lessons-design.md#L329-L331) | Uncertain usage needs a single rule for proving budget compliance or excluding a proposal. | [R07](#r07-specify-immutable-files-and-budget-accounting) |
| [T01](implementation_readiness_report.md#L61) | Plan style | Major | [282–284](design/2026-12-21-tree-ring-repository-lessons-design.md#L282-L284), [326–328](design/2026-12-21-tree-ring-repository-lessons-design.md#L326-L328) | The plan omits the identity of the teaching edit to which both conditions commit their predictions. | [R01](#r01-give-teaching-its-own-measurement-command) |
| [T02](implementation_readiness_report.md#L65) | Plan style | Major | [350](design/2026-12-21-tree-ring-repository-lessons-design.md#L350) | Two delivery requests are mentioned without separately accounting for two timing requests. | [R10](#r10-establish-whether-a-stop-preceded-receipt) |
| [T03](implementation_readiness_report.md#L69) | Plan style | Nit | [223](design/2026-12-21-tree-ring-repository-lessons-design.md#L223) | The current recall path returns missing immediately without a second snapshot check. | [R02](#r02-read-the-predecessor-without-receiving-the-lesson) |
| [T04](implementation_readiness_report.md#L73) | Plan style | Nit | [301](design/2026-12-21-tree-ring-repository-lessons-design.md#L301) | The exclusion instruction can be read as excluding unequal spending within equal caps. | [R11](#r11-report-a-round-even-when-it-stops-early) |
| [T05](implementation_readiness_report.md#L77) | Plan style | Nit | [220–221](design/2026-12-21-tree-ring-repository-lessons-design.md#L220-L221) | Two command fragments omit required filing and approval arguments. | [R13](#r13-distinguish-filing-approval-and-model-access) |
