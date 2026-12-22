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
question ──▶ catalog ──▶ chosen key ─┴──▶ checked recall ◀── live checkouts + clock
                                                │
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
| [Reader](../../lessons/live.py) and [field selector](../../lessons/experiments/quote_reader.py) | These run outside the repository in the research workspace. They validate the response and copy evidence. A fresh a0lite session may select a field. It receives no tools, ledger access or review authority. |

### What earns a ring

A ring is one dated attempt to answer a repeatable question. Keep scratch reasoning in the task. Save an informative failure as readily as a success when another teammate could reproduce it. Exclude conversations, credentials and private material.

The runner writes `report.json` with measurements and controls. `proof.json` links the report digest to the test version, source commit, watched files, applicable host, outcome and measurement time. `trial.json` references that proof and adds who tried what, the observation, source, proposed guidance and basis for any explanation. The operator checks the report against its digest and inspects the controls before approval. The CLI checks the proof against the trial. Local hashes cannot establish who ran a check or whether an explanation is true.

Keep an unknown cause explicit. Label a proposed cause as a hypothesis, a source report or a controlled test. A stronger explanation needs a new attempt and review even when the result repeats.

Two links serve different purposes.

- **Previous attempt.** `record --proof` takes the trial on standard input. Its predecessor must match the latest ID for that lesson. A competing writer must inspect the intervening attempt. A new entry immediately withholds older advice while review is pending. Retrying the identical current entry cannot extend its lifetime.
- **Historical comparison.** At approval the operator may select one earlier opposite result with `--contrast`. It must still be eligible by time, unsuspended, and from the same lesson and version of the check. It can predate the immediate predecessor. The reader may quote the earlier procedure or observation. Only the current finding supplies guidance.

The [owner-only store](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) holds one working tree’s evidence in `repository-lessons.sqlite` outside both checkouts. Each attempt records measurement and filing times separately. The pilot defaults to review after **30 days** and expiry after **90 days**, both measured from observation. Reads and late imports never restart the clock. These intervals are adjustable and have yet to be evaluated.

At review time the reader withholds the result. Expiry makes the text eligible for local removal with `prune --apply`. The operator can use `withdraw` to remove the series contents immediately. Retained IDs and stop times prevent stale retries. Reports, exports and prior sessions require separate deletion.

### When can a teammate use a lesson?

Only `ready` supplies evidence. The latest attempt itself must be approved and within its review window. The reader checks the clean commit, watched file contents and modes, recorded absences and the exact a0lite revision for a host-dependent trial. It checks for changes during recall. An error, malformed response or conflicting read leaves the teammate with no advice.

| Given | When | Then |
|---|---|---|
| A new commit with identical watched files | A teammate requests last week’s lesson | Return `recheck_revision` and no advice. Retest on demand. Changed paths help prioritize tests. Keep `--allow-unchanged` for offline comparisons only. |
| The same Tree Ring code on a different a0lite host | A teammate requests a plugin finding and a local writer finding | Withhold the plugin finding. The local check remains available if it passes its own checks. |
| A contradiction or risk of harm | The operator runs `suspend --expected ID` before investigating | Confirm `suspended` with empty context. If the stop cannot be confirmed, disable delivery. Running a test alone cannot commit a stop. |
| A committed stop | The checkout returns to the original revision | Keep that lesson suspended. A simple checkout mismatch could have cleared on return. A committed stop survives restart and rollback. |
| A measurement taken strictly after the latest stop | The operator records it against the latest ID | Return `pending_review`. Require `approve --expected ID` for the new attempt with its proof on the measured checkout and applicable host. Never retry the prior advice as a fallback. |

`investigate` compares consecutive attempts. A change of check name or implementation digest starts a new baseline. Opposite conclusive outcomes on the same check establish a reversal. A different measurement with the same outcome is recorded separately. A measured failure may support a caution. Inconclusive runs cannot support guidance. A setup failure may yield no usable trial.

The first build [accepted a pre-stop result after a fresh approval](../../lessons/results/cutoff.json). Format 2 keeps the latest stop time per lesson independently of expiring text. It checks measurement time on both record and approval. The replay then kept the fresh finding current. This protection assumes a trusted local clock, operator and ledger. Git checks cannot establish the state of every external dependency or service.

### How a teammate retrieves a small, dated answer

1. **Find a candidate.** `find` searches public test titles, terms and procedures. `--semantic` adds local MiniLM similarity and a combined ranking. Each method can abstain. In the [ten-lesson test](../../lessons/results/routing-ten.json), word matching suggested 29 of 40 intended lessons and MiniLM suggested 21. All three methods suggested the host check for an unrelated question. A match returns no private evidence and launches no check.
2. **Check the complete record.** Validate the current finding and any selected comparison before narrowing the answer. If either half is unavailable, or the complete context including provenance exceeds 6,000 UTF-8 bytes, withhold it all. Never truncate or fall back to an earlier success.
3. **Quote the requested time.** `show KEY --time past --field observed` copies the earlier observation without a model call. `current` and `both` let the caller distinguish the present from a comparison. Each field quote identifies its trial, source, time, revision and applicable host. `why` is current-only and travels with the observation and evidence label.
4. **Keep model selection optional.** `ask` defaults to the current result. The full formatted prompt plus one selection token must fit 2,048 tokens. The model can choose a field or decline. The wrapper copies the selected text locally. It rechecks before dispatch and after the response. A late stop suppresses the answer but [cannot retrieve bytes already sent](../../lessons/results/quote_inflight.json).

### When the team interrupts routine work

Between reviews, agents collect candidate findings while the deployed model, instructions and required checks stay fixed. Recheck ordinary changes when requested. Open a short [team investigation](../../lessons/team_round.md) when a contradiction, missed failure or disagreement could change the next action.

1. The builder and challenger separately predict a result and name a test that could disprove it. Reveal both predictions together. If they imply identical observations, leave the cause open.
2. The operator tests a baseline, a minimal edit and a restoration with unchanged controls. Save the failure and the check that exposed it. Review one claim at a time.
3. Remove the teacher. Give a fresh a0lite reader an unfamiliar task and compare its work with a solo attempt at equal cost. Score both with an independent acceptance test. Count missed failures, stale advice, useful evidence withheld and operator time. This transfer test remains open.

In the [writer rehearsal](../../lessons/results/rehearsal.json), the restored writer passed twice. The last attempt repeated the success, while its chosen comparison still showed the missing explicit note. The model declined to select a reason. Direct lookup returned the controlled explanation. After suspension the next request sent zero bytes. One controller ran this rehearsal with scripted approvals. It demonstrates the handoff, leaving the benefit of independent teammates unmeasured.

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
- Store a stop and its cutoff together. Reject a new entry or approval measured at or before that cutoff. Never lower the cutoff when the clock moves backward. A failed stop requires disabling delivery until the operator confirms containment.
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
| Added | [`scripts/repository_lessons/host_turn.py`](../../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) | Use the real a0lite turn with a scripted provider in a temporary home. Distinguish reaching the provider from producing a Global recall receipt. |
| Added | [`scripts/repository_lessons/capture.py`](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) | Build both locked binaries, include the writer in the continuity watch list and check input identities before and after measurement. Write drafts only so an unexpected result cannot release itself. |
| Added | [`crates/tree-ring-memory-cli/tests/repository_lessons.rs`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs) | Exercise actual processes, Git histories, file permissions, invalid proofs, conflicting hosts and stop recovery. These contracts cross crate boundaries. |

Follow one lesson through the [operator interface](../../Tree-Ring-Memory/docs/protocol/repository-lessons.md). Use `--repo` and `--store` before the command and supply `--a0lite` for host-dependent work. Give each worktree a separate ledger outside both checkouts.

1. **Capture.** Start with `continuity`. The target note must cross workflows and the unrelated note must stay hidden. Repeat separately with `inferred_project`. Run the [full eight checks](../../lessons/operator.md#checks-for-this-repository) with the intended host. Use a new private output directory for each run. A nonzero exit can mean a measured failure, an inconclusive control or failed setup. Inspect the result before classifying it.
2. **Inspect and record.** Recompute the SHA-256 of `report.json` against `proof.json`, inspect controls, binary and check identities, then verify the proof digest in `trial.json`. The CLI checks the proof bytes and declared fields against the trial and Git manifest. It does not reopen the report. Confirm that the test actually used the stated host. The probe digest covers selected scripts. Check for other changed dependencies before relying on it. `record --proof` accepts a trial on standard input from the current history, including an ancestor. Expect the new ID and zero usable context until review.
3. **Compare and approve.** Use `investigate` to compare consecutive measurements. Treat changed paths as leads and test each proposed cause. A changed check name or digest starts a baseline. On the exact clean tested checkout, review the original proof, limits and proposed guidance. Use `approve --expected ID` for a conclusive finding, including a failure with a specific caution. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only.
4. **Contain and recover.** Before a risky retest, use `suspend --expected ID` with an actor and one of `safety`, `recheck`, `changed-check` or `failed-setup`. Confirm zero evidence even on a dirty tree. After a stop, measure again, file against the latest ID and approve the new result explicitly. Never restore a prior approval by retrying it.
5. **Read.** Limit `scan` to 256 series and operator `history` to 512 attempts per key. Reject an oversized listing in full. Continue to allow exact-key lookup. Before returning `recall`, recheck Git state and compare the ledger snapshot again. On a hold return empty `context` and zero `used_bytes`. On any command error discard the result and earlier copies.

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

**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Include the report check and the instruction to disable delivery if a stop cannot be confirmed. Review the parent instructions for consistency. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.

### 5. Hand a checked observation to a fresh a0lite reader

Reuse the following research files unchanged. Point [live.py](../../lessons/live.py) explicitly at the test paths with `TRM_REPO`, `TRM_STORE` and `TRM_LEDGER`. For host or model work set `TRM_HOST` and the [pinned reader variables](../../lessons/REPRODUCE.md#7-replay-fresh-model-turns-without-a-live-ledger). Keep the host used to measure a plugin distinct from the host running the reader.

| Step | Existing implementation | Required behavior |
|---|---|---|
| Find | [route.py](../../lessons/experiments/route.py) and [search dependencies](../../lessons/requirements-search.txt) | Rank the ten public descriptions by words and, optionally, by the pinned MiniLM model and combined score. Apply the recorded minimum score and lead over the second result. Let the caller confirm the key. The four extra [control cases](../../lessons/experiments/boundary.py) require exact keys. |
| Validate | [handoff.py](../../lessons/experiments/handoff.py) and [recipient.py](../../lessons/experiments/recipient.py) | Accept only an exact `ready` result. Check the key, check name, ID, checkout, times, host, schema and actual byte count. Validate the entire pair within 6,000 UTF-8 bytes before selecting a field. Never forward the raw operator response. |
| Quote | [quote_reader.py](../../lessons/experiments/quote_reader.py) | Copy `observed` or `tried` for the specified time, or `why` with its basis for the present. Keep provenance. Require the requested historical source. Never substitute the current result for a missing past one. A direct quote needs zero model calls. |
| Ask | [isolated.py](../../lessons/experiments/isolated.py) and [reader dependencies](../../lessons/requirements-reader.txt) | Use pinned a0lite 0.19.0 and local Qwen2.5 1.5B with a fresh home, reset model state and tools disabled. Count the formatted input and one output token against 2,048. Accept a field choice or abstention only. Revalidate before dispatch and after return. Suppress any response if the evidence changed. |

Count retrieval, provider receipt and a useful selection separately. A request blocked before dispatch must send zero evidence and make zero calls. If a stop happens after dispatch, count the exposure, discard the response and require a fresh read. A withheld or unsupported `show` or `ask` exits with code 2. Treat other errors as unavailable.

### 6. Test whether the next agent chooses a better check

**Pending experiment.** The [six edited builds](../../lessons/results/selection_summary.json) are now familiar. Reusing them as unseen tasks would make the claim circular. Extend the [team round](../../lessons/team_round.md#how-to-run-the-next-round-with-a-team) and [first-test study](../../lessons/data/selection_plan.md) with the following local test files beside the frozen packet. These are proposed evaluation files, outside Tree Ring and the installed agent. They use the existing Python environment and a0lite harness.

| File to create | Responsibility and reason |
|---|---|
| `lesson-transfer/README.md` | Define who sees which inputs, how to freeze a round, when to stop it and how to reproduce scoring. Separate teaching cases from later proposals. |
| `lesson-transfer/decide.py` | Adapt the option rotation in [selection.py](../../lessons/experiments/selection.py) to fresh, validated baseline evidence. Use [the isolated provider](../../lessons/experiments/isolated.py) to collect choices before anyone runs the proposed change. Take no target build, outcome or execution command as input. |
| `lesson-transfer/measure.py` | Use the fixed [boundary checks](../../lessons/experiments/boundary.py) and [measurement rules](../../lessons/experiments/selection_oracle.py) on trusted, disposable base and candidate checkouts. Require the frozen decision digest. Run every control regardless of the choices. |
| `lesson-transfer/score.py` | Extend [paired scoring](../../lessons/experiments/score_selection.py) to new case IDs, costs, withheld reads and failures. Verify the frozen inputs and recompute outcomes from control measurements. Keep the scorer independent of the model. |
| `lesson-transfer/test_transfer.py` | Test a known catch, miss, abstention, stable change, unavailable evidence, invalid baseline, unstable repeat, altered digest, missing arm and a choice recorded after measurement. Reject contaminated comparisons. |

**Run one paired round as follows.**

1. **Prepare the lesson on a teaching case.** Set equal caps on tokens, checks, elapsed time and operator review. Using the same problem and test menu, ask a builder to predict what will work and a challenger to find a counterexample. Each identifies a test, a prediction and a result that would refute it. Collect these in separate sessions and reveal them together. For the solo comparison give one agent both prompts in sequence, with its first answer visible on the second pass. Count actual use, including failed attempts.
2. **Test and review the competing claims.** Run the unchanged control, one isolated edit and a restoration. Keep all required checks. If two explanations predict the same observations, record the cause as unresolved. Return to the same clean base for both conditions. Measure there and review the two claims in separate private ledgers. Use the same review criteria. Freeze the approved IDs before selecting a future task. Record equivalent lessons as a valid result, even if the team adds nothing.
3. **Freeze an unfamiliar decision.** Take the next eligible Tree Ring proposal against that base after both records are frozen. Use a change to writer, Finder or plugin behavior covered by the three choices in the existing study. Exclude teaching edits and known replays, and record exclusions before scoring. Use the same task description, key and three options in all conditions. The operator commits to the candidate revision before collecting choices. Give the reader only the proposal description, evidence allowed in its condition and the test menu. Withhold the target code, expected outcome and prior sessions. If the base changes, withhold, remeasure and review before starting a new round.
4. **Collect decisions before outcomes.** Compare fresh readers with team evidence, solo evidence and a no-record reference. Use the same checked fields in both evidence conditions, including the current observation, procedure and any labelled cause. In the two evidence conditions, recheck before and after each call. If blocked before dispatch, log a withheld decision with no call. If the result changes in flight, discard the choice and record any exposure. Never replace it with a solo result. Interleave conditions and rotate each option through all three positions. Use the pinned model, 2,048 total tokens and one selection token per turn. Freeze all nine decision records per proposal. A selection identifies a test for scoring only. It never executes a command.
5. **Measure independently.** Run all three checks twice on the base and twice on the candidate. Require stable passing base controls. A check catches a regression when it fails on both candidate runs. Separate setup failures and unstable measurements as unresolved. Retain candidates with no detected regression and report them separately. Count abstentions, withheld decisions and invalid choices as misses on detectable regressions. Report each separately.
6. **Compare by proposal.** Report how many detectable regressions each condition caught in all three positions, paired gains and losses and the individual choices. Count each proposal once. Record blocked requests and how many repeated the old outcome on retest. Count those as stable results withheld, since a repeat alone cannot establish the advice was useful. Log detection delay, stale evidence delivered, model tokens, tests, elapsed time and operator minutes. Separate preparation costs from use. Report any budget mismatch before interpreting gains. A tie, missing comparison or gain confined to a single answer order cannot support a change to team practice.

For each run use a fresh owner-only directory. Create `plan.json` for the scope, identities, menu, limits and order, `predictions.jsonl` for testable predictions and `case.json` for the later proposal, base and target IDs and frozen lesson IDs. Write `decisions.jsonl` for selections and delivery metadata, `measurements.json` for both repeats and `score.json` for results and costs. Link each stage to its inputs by digest. Never save prompts, private dialogue or model reasoning. Keep these files separate from ledger approval and dispose of them under the operator’s research retention rules.

### 7. Verify and roll back

Run the [reproduction guide](../../lessons/REPRODUCE.md) on the pinned checkout first. Separate historical checks from acceptance of a later build. The counts below apply to the pinned build. For the amended checkout rerun the same checks with new evidence. Never edit a historical ID to make a replay succeed.

| Check | Evidence required to pass |
|---|---|
| Build and compatibility | Run `cargo fmt --all -- --check`, `git diff --check`, `cargo test --workspace --locked` with and without `--features repository-lessons`, feature-enabled Clippy for all targets and the [plugin validator](../../Tree-Ring-Memory/scripts/validate-plugin-packages.py). Match the [pinned test names](../../lessons/results/builds.json) on the baseline. The 649 feature tests include 627 defaults plus 5 core, 7 SQLite and 10 CLI tests. Distinguish [existing warnings](../../lessons/verification.md#source-transfer-and-tests) from new diagnostics. |
| Storage and time | Test fresh initialization, wrong checkout, private path aliases, concurrent successors, exact retry, review deadline, expiry, missing comparison, withdrawal and clock rollback. In every hold assert zero usable bytes. Keep an unrelated eligible lesson available. |
| Source and host changes | Try a changed comment, unwatched writer edit, dirty file, absent path becoming present, renamed file, divergent branch and changed check. Repeat the [host comparison](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) with [plugin revision `65494a6`](../../lessons/results/replay.json). Expect provider contact on 0.10.1 and failure before contact on 0.11.3. Require fresh testing and review on affected checkouts. |
| Durable stop | Repeat the [interruption and delayed retry](../../lessons/results/cutoff.json) on disposable ledgers. Use [separate stores](../../lessons/REPRODUCE.md#5-rebuild-the-historical-evidence) for `f8b4fb6` and `3ad0746`. The former is a failure control. Format 2 must reject a pre-stop measurement after restart, rollback, a fresh approval and pruning. Check the newer head survives the rejected write. |
| Evidence and delivery | Run the [archive audit](../../lessons/experiments/audit.py), [Git proof check](../../lessons/experiments/proof_archive.py) and [recipient tests](../../lessons/experiments/test_recipient.py). Reproduce the [14 delivery cases](../../lessons/results/quote_delivery.json) and [timing checks](../../lessons/results/quote_inflight.json). Only two delivery cases should reach the provider. Test exact fit and one unit over for bytes and model tokens separately. |
| Operator handoff | Repeat the [writer rehearsal](../../lessons/REPRODUCE.md#9-rehearse-a-complete-learning-round). Verify the explicit-name failure, preserved controls, restoration, new review for the stronger explanation, exact quotes, model abstention handling and zero calls after the stop. |
| Future decisions | Run `lesson-transfer/test_transfer.py` before using new proposals. Require complete paired records and independently recomputed scores. Report adverse and null outcomes. Passing the software tests establishes no learning benefit. |

**Decision after testing.** A stale answer, a forbidden disclosure or a successful replay of stopped advice fails the local safety test. Disable the affected delivery path, preserve the failing case and repeat it after repair. If the safety checks pass but the team gains no advantage on new proposals, keep the verified lookup and report the learning hypothesis as unconfirmed. Even a gain warrants a separate review before changing a shared procedure.

**Upgrade.** Close older clients first. Use `upgrade-v1` only for a matching prototype ledger with all bodies present and no recorded suspensions, withdrawals or pruning. Perform the conversion in one exclusive transaction. If the prior stop history is ambiguous, leave that ledger offline and initialize a separate format 2 ledger with fresh measurements. Do not migrate ordinary Tree Ring data.

**Rollback.** Stop reader delivery, end affected sessions and stop using the companion. Use the default build. Retain stop records while the ledger exists and never open it with an earlier writer. If an eligible result cannot be established, leave the lesson unavailable. Handle separate artifacts and copies under their own retention rules. Neither a passing experiment nor approval of this plan enables a shared deployment.

---

*Drafted with EGM*
