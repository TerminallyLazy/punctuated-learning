# Tree Ring Memory | Which team lessons still apply?

**Author** Chadwick Jones  
**Status** Author-approved design for the local pilot  
**Date** 2026-12-21  
**Basis** [Approved concepts brief](../../lessons/concepts_brief.md) · [Local pilot at `3ad0746`](../../lessons/verification.md)

## Overview

A teammate inherits a failing test and a piece of advice that worked last week. Before acting, they need to know what the team tried, what happened, why the team thinks it happened, and whether the finding still applies to this build.

Tree Ring Memory is the first project the agents will learn from. During routine work, the team can save a useful attempt, including a failure, without changing how other agents work. When a finding breaks down, the team can pause its use, compare competing explanations and test a correction. A fresh a0lite agent should be able to check the evidence without the original author present.

**Review authority approved on 21 December 2026.** One trusted operator may record, suspend, review and reinstate a lesson in the local pilot. Reinstatement after a stop requires a new measurement taken after that stop and explicit approval of that exact result. **Shared deployment requires independent, authenticated review.** The local pilot cannot verify reviewer independence. Approving a local lesson grants no authority to deploy it or change team policy.

## The Problem

In a [controlled change to Tree Ring’s writer](../../lessons/team_round.md), a note disappeared between workflows. The writer saved an explicit project name as `Willow_A`. The next workflow looked for `Willow-A`. The checks for inferred names and unrelated projects both passed. Restoring the writer brought the missing note back. A teammate who heard only “project recall works” could repeat the mistake and drop the one check that exposed it.

Even unchanged code can behave differently. The same [plugin revision](../../lessons/results/replay.json) completed a turn on a0lite 0.10.1 and failed before the first provider call on 0.11.3. A team that trusts every old conclusion risks giving bad advice. A team that repeats everything pays for many unchanged results. Only nine of 120 historical comparisons showed a different outcome.

Better recall did little for test selection. Across [32 questions presented in three orders](../../lessons/results/comparison.json), the reader picked the right answer 57 times out of 96 without a record and 80 times with a current and an earlier result. In a [separate test on six edits](../../lessons/results/selection_summary.json), it chose a check that caught the regression in 5 of 18 attempts. The score was the same with revised explanations and without a record. The test a team keeps can matter more than the explanation it remembers.

## Goals

| What a teammate needs | How the pilot demonstrates it |
|---|---|
| Reconstruct a decision | For each reviewed finding, identify the attempt, outcome, time, source, tested revision and relevant host. Distinguish a measured result from a reported cause, a hypothesis or an unknown. |
| Know when advice no longer applies | Withhold guidance on an untested revision or mismatched host. A changed file calls for a recheck. Only an opposite result from the same version of the check establishes a reversal. A changed check starts a new baseline. A setup error supplies no result. |
| Recover safely after a stop | Restart, roll back the checkout and try to resubmit old evidence after a fresh approval. The stopped advice must remain unavailable in every case. An unrelated eligible lesson must remain usable. |
| Retrieve the right point in time | A fresh reader can request the current finding, an earlier observation or a reviewed comparison. Quotes must match their sources. Earlier advice stays out. Withhold an incomplete, expired or oversized comparison in full. |
| Learn from a failed approach | Preserve the counterexample and the check that exposes it. Test proposed changes on unfamiliar work with the teacher absent. Compare regressions caught, useful advice withheld, stale advice delivered, delay and review effort at equal budgets. |

## Non-Goals

- Deploy a shared service, authenticate separate reviewers in the local pilot, or activate personal memory hooks.
- Retain entire conversations or promise to erase evidence that a recipient has already received.
- Let a model approve lessons, remove required checks, change its own permissions, rewrite deployed instructions or train itself.
- Choose a permanent review schedule from this pilot. In the [historical replay](../../lessons/results/cadence.json), three schedules each found five of eight changed results with 20 checks. The team still needs evidence that a different cadence improves work on future changes.

## Technical Plan (Architecture)

**The dangerous case is a convincing answer from the wrong build.** A search can find the right lesson even when the evidence behind it has gone stale. The pilot separates three decisions. Search proposes a lesson. The operator decides what the evidence supports. The reader checks whether that decision applies here, each time someone asks.

```text
Tree Ring checkout + relevant a0lite checkout
             │
       fixed check ──▶ report + proof + proposed trial
                                     │
                         operator records an attempt
                                     ▼
                        private SQLite ledger ◀── operator approves or stops
                                     │
question ──▶ catalog ─┐              │
                      ├─▶ chosen key─┴──▶ checked recall ◀── live checkouts + clock
exact key ────────────┘                         │
                             ┌──────────────────┴──────────────────┐
                       withheld + reason                 eligible evidence
                                                                   │
                                              choose time and field, then quote
```

### Components and interfaces

The design follows the [local pilot](../../lessons/verification.md) at `3ad0746`. The [CLI](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml), [core](../../Tree-Ring-Memory/crates/tree-ring-memory-core/Cargo.toml) and [SQLite](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/Cargo.toml) manifests enable the optional Unix command `tree-ring-lessons` through the `repository-lessons` feature. The normal CLI, personal memory database, activation hooks and installed agents stay unchanged.

| Component | Responsibility and boundary |
|---|---|
| [Capture runner](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) and [checks](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py) | Run a named check in temporary homes. Write a draft outside the checkouts. Recalled text can never supply a command. |
| [Core rules](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) and [SQLite store](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) | The two crates expose optional `lessons` modules. Core compares observations and builds the evidence packet. SQLite serializes changes and retains each lesson’s latest stop time. |
| [Companion CLI](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and [checkout checks](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) | Accept `--repo`, `--store` and, for host-dependent work, `--a0lite`. `scan` returns status. `history` and `investigate` are for the operator. `recall` returns JSON with status, context and byte count. |
| [Research checks](../../lessons/experiments/boundary.py) | Prepare separate drafts for the writer, Finder and two plugin hosts. These four checks require their exact keys. |
| [Reader](../../lessons/live.py) and [field selector](../../lessons/experiments/quote_reader.py) | These run outside the repository in the research workspace. They validate the response and copy evidence. A fresh a0lite 0.19.0 session may select a field, including for local questions. Direct inspection of host-dependent evidence requires its measured host. It receives no tools, ledger access or review authority. |

### What earns a ring

A ring is one dated attempt to answer a repeatable question. Keep scratch reasoning in the task. Save an informative failure as readily as a success when another teammate could reproduce it. Exclude conversations, credentials and private material.

The runner writes `report.json` with measurements and controls. `proof.json` links the report digest to the test version, source commit, watched files, applicable host, outcome and measurement time. `trial.json` references that proof and adds who tried what, the observation, source, proposed guidance and basis for any explanation. The operator checks the report against its digest and inspects the controls before approval. The CLI checks the proof against the trial. Local hashes cannot establish who ran a check or whether an explanation is true.

Keep an unknown cause explicit. Label a proposed cause as a hypothesis, a source report or a controlled test. A stronger explanation needs a new attempt and review even when the result repeats.

Two links serve different purposes.

- **Previous attempt.** `record --proof` takes the trial on standard input. Its predecessor must match the latest ID for that lesson. A competing writer must inspect the intervening attempt. A new entry immediately withholds older advice while review is pending. Retrying the identical current entry cannot extend its lifetime.
- **Historical comparison.** At approval the operator may select one earlier opposite result with `--contrast`. It must still be eligible by time, unsuspended, and from the same lesson and version of the check. It can predate the immediate predecessor. The reader may quote the earlier procedure or observation. Only the current finding supplies guidance. Check the original report and controls for both sources. Suspending the current finding stops delivery of the pair. It leaves an earlier, separately stored observation eligible for later selection if that observation still passes the rules. If the earlier source is in dispute, record its ID in the operator’s incident notes and omit it from subsequent approvals until the dispute is resolved. Use `withdraw` if the whole series must be removed.

The [owner-only store](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) holds one working tree’s evidence in `repository-lessons.sqlite` outside both checkouts. Each attempt records measurement and filing times separately. The pilot defaults to review after **30 days** and expiry after **90 days**, both measured from observation. Reads and late imports never restart the clock. These intervals are adjustable and have yet to be evaluated.

At review time the reader withholds the result. Expiry makes the text eligible for local removal with `prune --apply`. The operator can use `withdraw` to remove the series contents immediately. Retained IDs and stop times prevent stale retries. Reports, exports and prior sessions require separate deletion.

### When can a teammate use a lesson?

Only `ready` supplies evidence. The latest attempt itself must be approved and within its review window. The reader checks the clean commit, watched file contents and modes, recorded absences and the exact a0lite revision for a host-dependent trial. It checks for changes during recall. An error, malformed response or conflicting read leaves the teammate with no advice.

| Given | When | Then |
|---|---|---|
| A new commit with identical watched files | A teammate requests last week’s lesson | Return `recheck_revision` and no advice. Retest on demand. Changed paths help prioritize tests. Keep `--allow-unchanged` for offline comparisons only. |
| The same Tree Ring code on a different a0lite host | A teammate requests a plugin finding and a local writer finding | Withhold the plugin finding. The local check remains available if it passes its own checks. |
| A contradiction or risk of harm | Pause delivery for that key. Suspend the expected head before investigating. | Issue a fresh `recall --lesson KEY`. Require the same ID, `suspended`, empty `context` and `used_bytes` of zero. Keep delivery disabled if any check fails. Empty context alone can mean the checkout changed. |
| A committed stop | The checkout returns to the original revision | Keep that lesson suspended. A simple checkout mismatch could have cleared on return. A committed stop survives restart and rollback. |
| The operator has confirmed the stop and discarded overlapping work | Start a new capture after confirmation. File the fresh result against the suspended ID. | Read the new ID on its tested checkout and host. A valid new entry must show `pending_review` and zero usable bytes. Review its proof, approve that exact ID and confirm `ready` on a new read before using it. |

`investigate` compares consecutive attempts. A change of check name or implementation digest starts a new baseline. Opposite conclusive outcomes on the same check establish a reversal. A different measurement with the same outcome is recorded separately. A measured failure may support a caution. Inconclusive runs cannot support guidance. A setup failure may yield no usable trial.

The first build [accepted a pre-stop result after a fresh approval](../../lessons/results/cutoff.json). Format 2 keeps the latest stop time per lesson independently of expiring text. It checks measurement time on both record and approval. The replay then kept the fresh finding current. This protection assumes a trusted local clock, operator and ledger. Git checks cannot establish the state of every external dependency or service.

### How a teammate retrieves a small, dated answer

1. **Find a candidate.** `find` searches public test titles, terms and procedures. `--semantic` adds local MiniLM similarity and a combined ranking. Each method can abstain. In the [ten-lesson test](../../lessons/results/routing-ten.json), word matching suggested 29 of 40 intended lessons and MiniLM suggested 21. All three methods suggested the host check for an unrelated question. A match returns no private evidence and launches no check.
2. **Check the complete record.** Validate the current finding and any selected comparison before narrowing the answer. If either half is unavailable, or the complete context including provenance exceeds 6,000 UTF-8 bytes, withhold it all. Never truncate or fall back to an earlier success.
3. **Quote the requested time.** `show KEY --time past --field observed` copies the earlier observation without a model call. `current` and `both` let the caller distinguish the present from a comparison. Each field quote identifies its trial, source, time, revision and applicable host. `why` is current-only and travels with the observation and evidence label. With the restored writer trial approved, use `show writer_boundaries --time current --field why`. This key bypasses the catalog and still requires checked recall.
4. **Keep model selection optional.** `ask` defaults to the current result. The full formatted prompt plus one selection token must fit 2,048 tokens. The model can choose a field or decline. The wrapper copies the selected text locally. It rechecks before dispatch and after the response. If the final check observes a stop, the wrapper discards the answer. A stop committed after that check may arrive too late to prevent release. No stop can [retrieve bytes already sent](../../lessons/results/quote_inflight.json).

### When the team interrupts routine work

Between reviews, agents collect candidate findings while the deployed model, instructions and required checks stay fixed. Recheck ordinary changes when requested. Open a short [team investigation](../../lessons/team_round.md) when a contradiction, missed failure or disagreement could change the next action. If a lesson is suspect, first [confirm the stop](#when-can-a-teammate-use-a-lesson) and discard every capture already in progress. A test run alone cannot suspend advice.

1. Use the same test menu for both conditions. The builder and challenger separately predict all test outcomes and name a result that would refute each claim. A solo agent takes both turns in sequence. Freeze the two predictions in each condition before revealing the results.
2. The operator tests a baseline, one minimal edit and a restoration. Apply the same rule to each pair of predictions. Save the observation and the check that exposed a failure. Record a cause only when a controlled change distinguishes the claims. Leave it unknown otherwise.
3. Remove the teacher. Give a fresh a0lite reader an unfamiliar task and compare its work with a solo attempt at equal cost. Score both with an independent acceptance test. Count missed failures, stale advice, useful evidence withheld and operator time. This transfer test remains open.

In the [writer rehearsal](../../lessons/results/rehearsal.json), the restored writer passed twice. The last attempt repeated the success, while its chosen comparison still showed the missing explicit note. The model declined to select a reason. Direct lookup returned the controlled explanation. After suspension the next request sent zero evidence bytes to the model and made zero model calls. One controller ran this rehearsal with scripted approvals. It demonstrates the handoff, leaving the benefit of independent teammates unmeasured.

**A local review releases one finding.** Changing a required check or shared procedure takes separate evidence on future work and a rollback plan. Local reviewer names provide attribution only. Shared deployment remains blocked until independent, authenticated review is enforceable.

## Alternatives Considered

Requiring a fresh test can leave a teammate waiting for useful advice. In the [historical replay](../../lessons/results/replay.json), checking the exact revision and host would have withheld all nine changed outcomes and all 111 that stayed the same. Of the [seven alternatives in the brief](../../lessons/concepts_brief.md#alternatives-weighed), five were rejected for the pilot, one depends on who can use the system and one remains a benchmark.

### Rejected by author for the local pilot

**Reuse advice when watched files and the host match.** This shortcut would have reused 67 stable results and caught all nine changes in the replay. Then a [controlled edit to the writer](../../lessons/results/stress.json) broke recall while every watched file still matched. The operator added the missing writer path. Another dependency could still be missing. Use the watch list to choose what to investigate and reserve automatic reuse for offline comparisons.

**Permanently invalidate a lesson whenever a watched file changes.** This simple rule would prevent reuse across an edit. In the [same experiment](../../lessons/experiments/stress.py), adding a comment to `preflight.rs` triggered `changed_inputs`. Repeating the check reproduced the prior result. Keep the dated evidence, pause advice on the new revision and let a fresh test and review determine what still applies.

**Send the entire history with every question.** A longer history can expose exceptions that a short answer omits. Even two results confused the reader on [one question about the first stop implementation](../../lessons/results/incident_focus_summary.json). It answered incorrectly in all three answer orders and succeeded in all three when shown the requested period alone. This follow-up supplied the time label. It tested neither automatic date inference nor an entire archive. Keep full retained history available to the operator and let the caller request a specific observation or a reviewed comparison.

**Keep only checks that detected recent failures.** A smaller set covered six known edits. It dropped the explicit project-name check. A [seventh edit designed to test that omission](../../lessons/results/coverage.json) passed the reduced checks while the explicit check caught the missing note. A teammate can suggest which test to run first. Dropping a distinct control needs separate evidence.

**Let the model approve its own recollection.** This could reduce operator work. In a [free-response test](../../lessons/results/free_response.json), the reader credited written guidance for a stop that the [database enforced](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs). A matching digest can establish that text stayed unchanged while its explanation remains wrong. Keep approval with the operator who can inspect the measurement and challenge the explanation.

### Review authority depends on deployment

**Require two authenticated people for every correction.** A second person can challenge the author’s interpretation. The [local ledger](../../lessons/operator.md#data-contract-and-limits) accepts names supplied by one operator, so two names would provide no assurance of independence. The author approved one trusted operator for the local pilot and requires independent, authenticated review before shared deployment. The pilot cannot authorize that deployment.

### Retained as a benchmark

**Repeat every check on every commit.** The [schedule replay](../../lessons/results/cadence.json) excluded eight comparisons between hosts because their upgrade order was unknown. Exhaustive testing used 112 rechecks and detected all eight remaining outcome changes on the revision where they occurred. It gives the team a way to measure what on-demand review might miss or discover late.

At an equal budget of 20 rechecks, triggered batches detected an average of **3.86 changes on the affected revision**, compared with 2.42 for immediate spending and 1.78 for periodic review. All three eventually found the same five changes. The averages reflect [256 ways of breaking ties](../../lessons/data/cadence_plan.md) on one history. The case for a burst is earlier detection. Whether it improves a teammate’s next decision still needs a test on new work.

## Detailed Implementation Plan

### 1. Establish the baseline

**The branch already contains the local companion.** Reproduce it before changing anything. The remaining work is to [clarify two operator instructions](#4-keep-the-operating-instructions-consistent), [verify the handoff](#5-hand-a-checked-observation-to-a-fresh-a0lite-reader) after those edits and [test whether a lesson improves a future decision](#6-test-whether-the-next-agent-chooses-a-better-check). The historical tests cannot settle that last question.

Use [the recovery guide](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) and [Git bundle](../../lessons/repository-lessons.bundle) to recover `research/repository-lessons` from public base `ce54b04`. Verify the full commit `3ad0746213952b8d98fb5f0e093b47f9cb843025` and [tree ID](../../lessons/results/builds.json). A source ZIP lacks the history needed for this test. Use a trusted, idle Unix checkout, locked Cargo dependencies, Python 3.11 or newer with assertions enabled, and separate private directories for builds, ledgers and evidence.

The tables below cover every repository change from `c51ec74`, the parent with the optional timeline, through `3ad0746`. **14 files were added, 13 modified and none deleted.** The earlier timeline is outside this change. Use these files as the implementation reference. Do not apply the patch again to an existing pilot. The frozen [research packet](../../lessons/MANIFEST.sha256) remains read-only.

### 2. Isolate the feature and define a valid attempt

| Pilot change | Tree Ring path | Implementation and reason |
|---|---|---|
| Modified | [`crates/tree-ring-memory-core/Cargo.toml`](../../Tree-Ring-Memory/crates/tree-ring-memory-core/Cargo.toml) | Declare the empty `repository-lessons` feature so ordinary builds keep their current behavior. |
| Modified | [`crates/tree-ring-memory-core/src/lib.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lib.rs) | Expose the `lessons` module only with that feature. |
| Added | [`crates/tree-ring-memory-core/src/lessons.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) | Define `Trial`, `Observation`, `Entry`, `Review` and `Suspension`. Keep validation, time rules, comparisons and complete evidence packets testable without Git or SQLite. |
| Modified | [`crates/tree-ring-memory-sqlite/Cargo.toml`](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/Cargo.toml) | Forward the feature to core so both crates use the same types. |
| Modified | [`crates/tree-ring-memory-sqlite/src/lib.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lib.rs) | Expose the ledger only with the feature. Keep ordinary memory initialization separate. |
| Added | [`crates/tree-ring-memory-sqlite/src/lessons.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) | Commit each review, stop or withdrawal atomically with its associated state so interrupted writes cannot leave a partial decision. |
| Modified | [`crates/tree-ring-memory-cli/Cargo.toml`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml) | Forward both features and require them for `tree-ring-lessons`. Retain `tree-ring` as the default executable. |

Validate a trial and its separate proof before recording an attempt. Each input is limited to 16 KiB. Reject unknown fields, unsafe paths, control characters and sensitive text. Keep only public engineering evidence after operator inspection. A filter can miss secrets.

| Record | Required information and rule |
|---|---|
| Trial | Lesson key, previous ID or null for the first, contributor, full commit, optional host commit, UTC observation time, watched paths, check name, proof digest, source, procedure, observed text, outcome, explanation and basis, optional guidance, review and retention days. Use `unknown` exactly when the explanation is absent. |
| Observation | Add the ordered path manifest, check implementation digest and measured result code. Require 1–32 distinct paths with at least one tracked regular file. Record each Git mode and blob ID or explicit absence. For the ID, hash the ordered JSON pair of `repository-lesson-v1` and the observation using SHA-256. Preserve the core serializer’s field order. |
| Ledger entry | Add the ID, filing time, optional review with actor, time and contrast ID, and optional stop with actor, time and reason. Refuse a future observation. Edits to a claim require a successor. Review and stop metadata preserve the observation ID. |

**Storage and ordering.** In format 2, `binding` holds the version and digest of the canonical checkout path. `trials` holds a serial number, lesson key, unique ID, state, expiry and body. Index by key and descending serial, and separately by expiry. `cutoffs` holds the latest stop per lesson, independent of its text. Use the serial number to find the latest submission and the measurement time for age and stop decisions.

- Serialize each write in a transaction. Check the expected predecessor or current ID before committing. A repeat of the same retained head returns its ID without renewing it or clearing a stop. Reject a competing successor and require a fresh read.
- Store a stop and its cutoff together. Reject a new entry or approval measured at or before that cutoff. Never lower the cutoff when the clock moves backward. A failed stop requires disabling delivery until the operator confirms containment. [Capture](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) stamps the observation after the check. Suspension preserves the entry ID. The operator must discard a run that overlaps the stop even when its timestamp is later. The ledger cannot prove when the run began.
- Read the head, immediate predecessor and selected comparison in one snapshot. Never search backward for a deliverable answer. Apply review and expiry at the exact deadline, including for the selected comparison. Allow review in 1–90 days and later expiry within 365 days. Start the pilot at 30 and 90 days.
- Preview expired bodies with `prune`. Only `prune --apply` clears them and leaves ID markers. `withdraw` replaces the entire series with a new marker and cutoff. Any later authorized attempt must name that marker and postdate the cutoff. No background cleanup is assumed.

### 3. Connect a fixed test to one reviewed result

| Pilot change | Tree Ring path | Implementation and reason |
|---|---|---|
| Added | [`crates/tree-ring-memory-cli/src/lessons/private.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) | Create an owner-only directory and file with modes `0700` and `0600` on explicit `init`. Check ownership, links and SQLite side files on reopen to prevent aliasing. |
| Added | [`crates/tree-ring-memory-cli/src/lessons/checkout.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) | Open the Git root, confirm ancestry, resolve literal paths and compare live bytes, modes and absence. Check the host separately so a plugin failure cannot disqualify unrelated local work. |
| Added | [`crates/tree-ring-memory-cli/src/lessons/main.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) | Separate recording, approval, stop, inspection and recall commands. Verify inputs, recheck the checkout and return structured JSON so callers can distinguish a hold from an error. |
| Added | [`scripts/repository_lessons/catalog.py`](../../Tree-Ring-Memory/scripts/repository_lessons/catalog.py) | Give each check a stable key, source, terms, initial watched paths and narrow description. Treat suggested explanations as unreviewed. |
| Added | [`scripts/repository_lessons/checks.py`](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py) | Run fixed cases in disposable homes. Check cross-workflow recall, path equivalence, owner edits, same-name roots, absent stores, Finder metadata and host behavior with their controls. |
| Added | [`scripts/repository_lessons/identity.py`](../../Tree-Ring-Memory/scripts/repository_lessons/identity.py) | Add `inferred_project`. Test omitted labels across three directory names and preserve the unrelated-project control. A mixed outcome stays inconclusive. |
| Added | [`scripts/repository_lessons/host_turn.py`](../../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) | With a scripted provider, recognize the missing `readonly` field before contact or a completed turn with the Global layer active and a receipt. A reply without proof fails an assertion and ordinary capture treats it as inconclusive. Use the [research probe](../../lessons/experiments/intervention_host.py) below to distinguish partial success. |
| Added | [`scripts/repository_lessons/capture.py`](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) | Build both locked binaries, include the writer in the continuity watch list and check input identities before and after measurement. Write drafts only so an unexpected result cannot release itself. |
| Added | [`crates/tree-ring-memory-cli/tests/repository_lessons.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs) | Exercise actual processes, Git histories, file permissions, invalid proofs, conflicting hosts and stop recovery. These contracts cross crate boundaries. |

Follow one lesson through the [operator interface](../../Tree-Ring-Memory/docs/protocol/repository-lessons.md). Use `--repo` and `--store` before the command and supply `--a0lite` for host-dependent work. Give each worktree a separate ledger outside both checkouts.

For a risky replay, start with step 4. For an ordinary new finding, use steps 1–3 and 5.

1. **Capture.** Start with `continuity`. The target note must cross workflows and the unrelated note must stay hidden. Repeat separately with `inferred_project`. Run the [full eight checks](../../lessons/operator.md#checks-for-this-repository) with the intended host. Use a new private output directory for each run. A nonzero exit can mean a measured failure, an inconclusive control or failed setup. Inspect the result before classifying it.
2. **Inspect and record.** Recompute the SHA-256 of `report.json` against `proof.json`, inspect controls, binary and check identities, then verify the proof digest in `trial.json`. The CLI checks the proof bytes and declared fields against the trial and Git manifest. It does not reopen the report. Confirm that the test actually used the stated host. The probe digest covers selected scripts. Check for other changed dependencies before relying on it. `record --proof` accepts a trial on standard input from the current history, including an ancestor. The write returns its ID and a recording acknowledgement. For a new entry use a separate `recall --lesson KEY` to verify the returned ID and the hold.
3. **Compare and approve.** Use `investigate` to compare consecutive measurements. Treat changed paths as leads and test each proposed cause. A changed check name or digest starts a baseline. On the exact clean tested checkout, review the original proof, limits and proposed guidance. Use `approve --expected ID` for a conclusive finding, including a failure with a specific caution. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. Confirm `ready` and the approved ID on a fresh recall before delivery.
4. **Contain and recover.** Perform this step **before** any risky retest. Use the common checkout, store and host options above. Run `suspend --lesson KEY --expected ID --by ACTOR --reason REASON` with `safety`, `recheck`, `changed-check` or `failed-setup`. Confirm the stop by [fresh recall](#when-can-a-teammate-use-a-lesson), even on a dirty tree. On failure, leave delivery disabled and inspect the actual head. Cancel or discard work started before confirmation. Restart at step 1 with a new output directory and a measurement strictly later than the cutoff. A changed predecessor requires a fresh inspection. Never retry an old approval to recover.
5. **Read.** For live use, omit `--allow-unchanged` from both `scan` and `recall`. Reject `unchanged_inputs` at the reader. Limit `scan` to 256 series and operator `history` to 512 attempts per key. Reject an oversized listing in full. Continue to allow exact-key lookup. Before returning `recall`, recheck Git state and compare the ledger snapshot again. On a hold return empty `context` and zero `used_bytes`. On any command error discard the result and earlier copies.

### 4. Keep the operating instructions consistent

| Pilot change | Tree Ring path | Responsibility |
|---|---|---|
| Modified | [`README.md`](../../Tree-Ring-Memory/README.md) | Point contributors to the experimental command and clarify where its guarantees end. |
| Added | [`docs/protocol/repository-lessons.md`](../../Tree-Ring-Memory/docs/protocol/repository-lessons.md) | Specify arguments, evidence, stop recovery, migration and deletion so an operator can recover without guessing. |
| Modified | [`AGENTS.md`](../../Tree-Ring-Memory/AGENTS.md) | Set the repository-wide rule for isolated storage, explicit stops and both test configurations. |
| Modified | [`crates/AGENTS.md`](../../Tree-Ring-Memory/crates/AGENTS.md) | Keep operator work separate from ordinary memory and timeline paths across all three crates. |
| Modified | [`crates/tree-ring-memory-core/AGENTS.md`](../../Tree-Ring-Memory/crates/tree-ring-memory-core/AGENTS.md) | Assign review limits, evidence labels and reversal semantics to core. |
| Modified | [`crates/tree-ring-memory-sqlite/AGENTS.md`](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/AGENTS.md) | Specify serialized writes, snapshot reads, surviving cutoffs and the format boundary. |
| Modified | [`crates/tree-ring-memory-cli/AGENTS.md`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/AGENTS.md) | Separate operator commands from agent context and index the companion instructions. |
| Added | [`crates/tree-ring-memory-cli/src/lessons/AGENTS.md`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/AGENTS.md) | Document strict recall, dirty-tree stops, proof checks and the command acceptance test. |
| Modified | [`docs/AGENTS.md`](../../Tree-Ring-Memory/docs/AGENTS.md) | Distinguish a mismatch, a durable stop and withdrawal in the protocol index. |
| Modified | [`scripts/AGENTS.md`](../../Tree-Ring-Memory/scripts/AGENTS.md) | Index the capture scripts separately from release and certification tools. |
| Added | [`scripts/repository_lessons/AGENTS.md`](../../Tree-Ring-Memory/scripts/repository_lessons/AGENTS.md) | Require disposable fixtures and fixed commands. Keep transcripts and approvals out of capture. |

**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Include the report check and the instruction to disable delivery if a stop cannot be confirmed. Include the fresh read and discard rule from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.

### 5. Hand a checked observation to a fresh a0lite reader

Reuse the following research files unchanged. Point [live.py](../../lessons/live.py) explicitly at the test paths with `TRM_REPO`, `TRM_STORE` and `TRM_LEDGER`. For host or model work set `TRM_HOST` and the [pinned reader variables](../../lessons/REPRODUCE.md#7-replay-fresh-model-turns-without-a-live-ledger). The wrapper accepts one host checkout. Use the measured host for direct `show` on host evidence. Every model turn requires pinned 0.19.0. A host-dependent lesson must match that same checkout. Keep `plugin_0101` direct-only on 0.10.1. A request to send it to the model must make zero calls.

| Step | Existing implementation | Required behavior |
|---|---|---|
| Find | [route.py](../../lessons/experiments/route.py) and [search dependencies](../../lessons/requirements-search.txt) | Rank the ten public descriptions by words and, optionally, by the pinned MiniLM model and combined score. Apply the recorded minimum score and lead over the second result. Let the caller confirm the key. The four extra [control cases](../../lessons/experiments/boundary.py) require exact keys. |
| Validate | [handoff.py](../../lessons/experiments/handoff.py) and [recipient.py](../../lessons/experiments/recipient.py) | Accept only an exact `ready` result. Check the key, check name, ID, checkout, times, host, schema and actual byte count. Validate the entire pair within 6,000 UTF-8 bytes before selecting a field. Never forward the raw operator response. |
| Quote | [quote_reader.py](../../lessons/experiments/quote_reader.py) | Copy `observed` or `tried` for the specified time, or `why` with its basis for the present. Keep provenance. Require the requested historical source. Never substitute the current result for a missing past one. A direct quote needs zero model calls. |
| Ask | [isolated.py](../../lessons/experiments/isolated.py) and [reader dependencies](../../lessons/requirements-reader.txt) | Use pinned a0lite 0.19.0 and local Qwen2.5 1.5B with a fresh home, reset model state and tools disabled. Count the formatted input and one output token against 2,048. Accept a field choice or abstention only. Revalidate before dispatch and after return. Suppress any response if the evidence changed. |

A hold before dispatch sends zero evidence and makes zero model calls. A withheld or unsupported `show` or `ask` exits with code 2. Treat other errors as unavailable. Discard the response if the final validation fails or observes a change. A stop committed after that validation carries no suppression guarantee.

The existing selector can lose counts after an exception. For the proposed study, `decide.py` tracks dispatch, provider receipt, inference and release separately under the same decision ID. At the [local provider](../../lessons/experiments/isolated.py), record receipt and the exact UTF-8 length of the evidence excerpt as soon as the expected request body is verified, before inference. Count invocation at model entry. Adapt [the timing probe](../../lessons/experiments/quote_timing.py) without modifying the archive. A request header alone cannot establish which evidence arrived. Preserve confirmed counts through later errors. If delivery is uncertain, record `unknown` and a null count, never an inferred zero. Store no prompt or response text.

### 6. Test whether the next agent chooses a better check

**Pending experiment.** The [six edited builds](../../lessons/results/selection_summary.json) are now familiar. Reusing them as unseen tasks would make the claim circular. Extend the [team round](../../lessons/team_round.md#how-to-run-the-next-round-with-a-team) and [first-test study](../../lessons/data/selection_plan.md) with the following local test files beside the frozen packet. These are proposed evaluation files, outside Tree Ring and the installed agent. They use the existing Python environment and a0lite harness.

| File to create | Responsibility and reason |
|---|---|
| `lesson-transfer/README.md` | Document the operator’s freeze sequence, private and blinded inputs, numerical budgets, identities, checks, study exclusion log and reproducible commands. Include separate historical and amended acceptance instructions. |
| `lesson-transfer/decide.py` | Adapt [option rotation](../../lessons/experiments/selection.py) and the [isolated provider](../../lessons/experiments/isolated.py) to the blinded input. Compare each checked record to the approved ID and packet fixed for its condition. Log exposure separately. A selection cannot run a check. |
| `lesson-transfer/measure.py` | Reuse the [fixed controls](../../lessons/experiments/boundary.py) and [repeat rules](../../lessons/experiments/selection_oracle.py) on trusted disposable subjects. Verify the frozen log before building. Measure the three Finder assertions independently as specified below. Include the new instrument and dependencies in its check digest. Re-establish the baseline on both teaching and decision fixtures when a check changes. |
| `lesson-transfer/score.py` | Recheck the operator’s frozen digests, reject contaminated or incomplete records, derive failing tests from raw repeats and report costs, holds and paired results by proposal. Reuse [the existing scoring logic](../../lessons/experiments/score_selection.py) only where it accepts the new inputs. |
| `lesson-transfer/test_transfer.py` | Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test reply without proof, link-only failure in both repeats and a separate failed fixture. |

**Fix one family before collecting predictions.** The [eight ordinary capture keys](../../lessons/operator.md#checks-for-this-repository) plus `guide_version` and `stop_cutoff` make up the ten searchable descriptions. The four [additional keys](../../lessons/experiments/boundary.py) below use exact lookup. Use the same evidence key in both teaching conditions. A no-record turn uses the same menu without evidence.

| Family | Model-facing key | Test IDs in initial menu order |
|---|---|---|
| Writer | `writer_boundaries` | `implicit` recalls a note written without a project name. `explicit` recalls the named project’s note. `decoy` keeps an unrelated project’s note hidden. |
| Finder | `finder_boundaries` | `status` stays active and `startup` succeeds beside a regular macOS Finder metadata file (`.DS_Store`). `link` requires startup to refuse a symbolic link at that name. |
| Plugin | `plugin_0190` on 0.19.0 | `reply` requires a completed scripted reply on both hosts. `old` requires Global activation and its receipt on 0.10.1. `new` requires both on 0.19.0. |

Measure `plugin_0101` and `plugin_0190` independently on their pinned hosts. Use the [research host probe](../../lessons/experiments/intervention_host.py) through the boundary runner. A Global receipt is an activation record. It cannot establish that a specific note was retrieved. For each host retain the completed reply, active layer and receipt signals. A reply without Global proof passes only that host’s reply component. A recognized pre-contact failure fails its reply and proof components. An unrecognized error or disagreement between the layer and receipt is unresolved.

**Run one paired round as follows.**

1. **Freeze the teaching limits.** Before predictions, choose one family, key, menu and teaching edit. Require positive numerical caps for total input plus output tokens, test executions, elapsed seconds and operator minutes per condition, with identical allocations. Split the prediction budget equally between two passes. Charge both conditions equally for shared controls. Count failed attempts. Use separate fresh builder and challenger sessions. The solo agent sees its first response on pass two. Give both conditions the same problem, prompts by role and total limits. Keep the predictions hidden from the other condition. Close all four rows before testing.
2. **Produce one record per condition.** For each pass record the proposed explanation, the named test and its refuting outcome, and predicted pass or fail for every menu item on the base, isolated edit and restoration. Run every control twice on each. Require passing base and restoration and conclusive repeats. Use the same measured results for both conditions. For a hold, missing control or budget overrun, retain the attempt and stop before selecting a future case. Within each condition compare both complete prediction sets with the results. Only a sole match with a distinguishing failure and a verified controlled edit may supply an explanation, limited to that edit. If both or neither match, or the predictions are indistinguishable, use `basis=unknown` and omit the explanation. Keep equivalent lessons. Never choose an explanation by vote.
3. **Freeze before selecting a new proposal.** Return to the identical clean base. Measure anew, use the same lesson template, review each proposed finding against the controls in its own ledger and freeze both approved IDs. No approved pair means no comparison. Only then take the next eligible unfamiliar Tree Ring proposal in that family on the frozen base. Exclude teaching edits and known replays. Record exclusions before scoring. Commit privately to the target before choices. Give all conditions the same description and menu. Only the two evidence conditions receive reviewed fields. A base change ends the round and requires fresh measurements, approval and a new plan.
4. **Collect decisions before outcomes.** Use fresh readers with team evidence, solo evidence and no record. Use three cyclic menu rotations. The plan cycles condition order from team, solo, none to solo, none, team to none, team, solo. In rotation 0, 1 or 2 shift the three test IDs left by that many places before assigning A, B and C. Count the formatted input and one selection token against 2,048 tokens. Give the model the same proposal description and menu for each matched rotation. Expose only the checked current observation, procedure and any labelled cause in the two evidence conditions. No-record turns make no ledger read. Never substitute a different lesson or condition.

   For each evidence turn, follow [the validation gate](../../lessons/experiments/handoff.py) at retrieval, immediately before dispatch and after the response. Require strict `ready`, a clean pinned base and reader host, the assigned store, key, check, applicable measured host, approved ID and SHA-256 of the exact validated `context` bytes for that condition. Verify the frozen proof and its check digest against the current trial’s receipt and the plan. Compare the whole validated row across reads within a turn. A new valid head between turns must fail the frozen-ID test even on the same base. Withhold before dispatch on any mismatch. Suppress after dispatch on mismatch, uncertainty or error. Keep confirmed exposure. If the base changes, end the round.

   Each row in `decisions.jsonl` records input digest, proposal ID, condition (`team`, `solo` or `none`), rotation (0–2), ordered test IDs, decision ID, completion time, expected and observed lesson IDs and packet digests, reason, decision status, selected test ID or null, dispatch, receipt, evidence bytes, calls, token counts, elapsed milliseconds and release. Dispatch and release are Boolean. Receipt is `confirmed`, `none` or `unknown`. Record the mapped test ID only on successful release. Use null for inapplicable evidence IDs. A withheld decision keeps its original slot. A replacement ID can be logged as a hold but cannot supply evidence for that slot. Reject any scored choice from the wrong record. A missing row invalidates the comparison.
5. **Measure independently.** Run each of the three checks twice on the base and twice on the candidate, regardless of the decisions. Require a stable passing base. Retain each assertion and repeat separately. A regression requires two confirmed candidate failures of the same assertion. A setup error or inconsistent repeat is unresolved. Finish the remaining safe controls even after a failure. If the run is unsafe to continue, stop it and report it as incomplete. Retain stable candidates with no detected regression and report them separately. Count abstentions, withheld decisions and invalid choices as misses on detectable regressions. Report each separately.

   The [original Finder fixture](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py) requires refusal before it returns. Never infer `link` from membership in its successful control list. Use a fresh disposable home and a verified active startup for each assertion. For `status` and `startup` use separate regular-file fixtures and verify unchanged metadata. For `link` confirm the expected link exists inside the disposable fixture before testing startup. Record the process result before classifying it. Exit 2 with the diagnostic `activation preflight storage unavailable` passes. Exit 0 with a valid active startup is a measured failure. Unrecognized output, setup error or missing precondition is unresolved. Two confirmed acceptances fail the safety check and credit a `link` choice even if the other assertions pass. They can never authorize release.

   Use this same measurement code for teaching, the reviewed baseline and the candidate. In `measure.py` produce the Finder draft through [the trial writer](../../lessons/experiments/capture.py) using the actual check digest and fixed `finder_boundaries` definition, with observation text derived from the recorded signals. [The archived draft helper](../../lessons/experiments/boundary.py) checks its original fingerprint. Leave it intact. Do not label the new test with its predecessor’s digest.
6. **Compare by proposal.** Report how many detectable regressions each condition caught in all three positions, paired gains and losses and the individual choices. Count each proposal once. Identify each blocked request by proposal, condition and rotation. For each held request record the time from the hold to the first conclusive retest of the same key, check digest, base and applicable host. Use separate entries for unresolved and unmatched requests. For eligible matches, compare the retest with the original outcome. Count only matching repeat outcomes as stable results withheld. A repeat alone cannot establish the advice was useful. Measure detection delay from proposal freeze to the second confirming candidate failure. Report decision latency separately. Log stale evidence delivered, model tokens, tests, elapsed time and operator minutes. Separate preparation costs from use. Report any budget mismatch before interpreting gains. A tie, missing comparison or gain confined to a single answer order cannot support a change to team practice.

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

### 7. Verify and roll back

**Historical reproduction.** Use the [reproduction guide](../../lessons/REPRODUCE.md) on `3ad0746` first. Only this run checks the original tree, archived protocol bytes and pinned test counts. [Delivery](../../lessons/experiments/delivery_probe.py), [timing](../../lessons/experiments/quote_timing.py), [writer coverage](../../lessons/experiments/coverage_trial.py) and [rehearsal](../../lessons/rehearse.py) pin or restore this commit. Keep their original files and outputs unchanged. A successful run of any of them cannot accept another revision.

**Amended acceptance.** Document this separate procedure in `lesson-transfer/README.md`. The operator supplies the intended full commit before testing. Resolve its tree independently with Git. Use a fresh, clean disposable checkout at that commit, a new locked build directory, new private evidence directories and a new ledger for each checkout. Repeat the build and compatibility checks below. Record the commit, tree, both executable digests, runner and check digests, and applicable host commits before each case and verify them again afterward. Reject an unexpected switch, dirty source, reused record or mismatched binary. Use the new build’s [companion](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and [Reader](../../lessons/experiments/capture.py) with explicit paths. Follow the identity checks in [the cutoff probe](../../lessons/experiments/cutoff_probe.py).

For planned changes use an additional disposable clone. Start at the intended amended commit. At each planned transition capture the child commit and tree after checking the exact expected diff and parent. Build and measure that revision. Keep the same worktree and ledger across transitions within a case. Label every result with its actual subject. Return to a clean copy of the intended amended commit for the final handoff. Reject a report from `3ad0746` offered as evidence for a different subject, even if every test in it passed.

| Check | Evidence required to pass |
|---|---|
| Build and compatibility | Run `cargo fmt --all -- --check`, `git diff --check`, `cargo test --workspace --locked` with and without `--features repository-lessons`, feature-enabled Clippy for all targets and the [plugin validator](../../Tree-Ring-Memory/scripts/validate-plugin-packages.py). Match the [pinned test names](../../lessons/results/builds.json) on the baseline. The 649 feature tests include 627 defaults plus 5 core, 7 SQLite and 10 CLI tests. Distinguish [existing warnings](../../lessons/verification.md#source-transfer-and-tests) from new diagnostics. |
| Storage and time | Test fresh initialization, wrong checkout, private path aliases, concurrent successors, exact retry, review deadline, expiry, missing comparison, withdrawal and clock rollback. In every hold assert zero usable bytes. Keep an unrelated eligible lesson available. |
| Source and host changes | Test comments, dirty files, new paths, renames, divergent history and a changed check. Recreate the [old continuity watch list](../../lessons/experiments/stress.py) only in an isolated fixture. With only the omitted writer changed on a clean descendant, require strict `recheck_revision` with zero bytes. In this fixture alone compare the offline override’s `unchanged_inputs`. Repeat from the base with the current writer watch and require `changed_inputs`. The [historical host comparison](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) at [`65494a6`](../../lessons/results/replay.json) should reach the provider on 0.10.1 and fail before contact on 0.11.3. Test the amended plugin separately against the two study hosts. |
| Durable stop | Use separate disposable stores for the [historical interruption and delayed retry](../../lessons/results/cutoff.json) at `f8b4fb6` and `3ad0746`. Keep the former as a failure control. In format 2, confirm a stop on a dirty tree, restore the checkout and reopen. Discard an overlapping run. Reject pre-stop backfill even after a fresh approval and pruning. Preserve the newer head and an unrelated eligible key. If A is the disputed source paired with B, stop B and approve a new C without A. Verify A is absent from the delivered packet. |
| Evidence and delivery | On the pinned build run the [archive audit](../../lessons/experiments/audit.py), [Git proof check](../../lessons/experiments/proof_archive.py), [14 delivery cases](../../lessons/results/quote_delivery.json) and [timing checks](../../lessons/results/quote_inflight.json). For amended acceptance use new evidence and the [checked selector](../../lessons/experiments/quote_reader.py) to repeat the same ordered scenarios without the pinned drivers. Compare each expected status, disclosure and call count. Use the original event sequence as the expected behavior, substituting fresh IDs, hosts, byte counts and times from that fixture. Only the two approved reads may reach the provider. Run [recipient tests](../../lessons/experiments/test_recipient.py) separately. Check byte and token limits at exact fit and one unit over. Exercise the stop before dispatch and after receipt. |
| Operator handoff | Run the [archived writer rehearsal](../../lessons/REPRODUCE.md#9-rehearse-a-complete-learning-round) only on its pinned base. On the amended base capture and approve `writer_boundaries`. Exercise a documentation-only child, the [isolated explicit-name edit and restoration](../../lessons/experiments/coverage_trial.py), in order. Require a hold before each fresh review. Only the explicit name should fail on the edited build. Require both controls to pass throughout. Verify exact quotes, a new ID and approval for a stronger explanation, abstention handling and zero calls after a confirmed stop. Finish with fresh evidence on the amended commit. |
| Future decisions | Run `lesson-transfer/test_transfer.py` before using new proposals. Require complete paired records and independently recomputed scores. Report adverse and null outcomes. Passing the software tests establishes no learning benefit. |

**Decision after testing.** A stale answer, a forbidden disclosure or a successful replay of stopped advice fails the local safety test. Disable the affected delivery path, preserve the failing case and repeat it after repair. If the safety checks pass but the team gains no advantage on new proposals, keep the verified lookup and report the learning hypothesis as unconfirmed. Even a gain warrants a separate review before changing a shared procedure.

**Upgrade.** Close older clients first. Use `upgrade-v1` only for a matching prototype ledger with all bodies present and no recorded suspensions, withdrawals or pruning. Perform the conversion in one exclusive transaction. If the prior stop history is ambiguous, leave that ledger offline and initialize a separate format 2 ledger with fresh measurements. Do not migrate ordinary Tree Ring data.

**Rollback.** Stop reader delivery, end affected sessions and stop using the companion. Use the default build. Retain stop records while the ledger exists and never open it with an earlier writer. If an eligible result cannot be established, leave the lesson unavailable. Handle separate artifacts and copies under their own retention rules. Neither a passing experiment nor approval of this plan enables a shared deployment.

---

*Drafted with EGM*
