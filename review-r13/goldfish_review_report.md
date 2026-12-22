Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–615 after application)

**R13 resolved on 22 December 2026** · All 14 edits accepted and applied

[Compare the traces](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r13.patch) · [Change index](changes.csv) · [Run the checks](checks/README.md)

## When can another agent use the result?

**Filing preserves what happened. Approval decides which guidance is eligible. A fresh read decides whether it still applies.** In seven disposable Tree Ring stores we filed ten attempts, approved eight and verified six refusals. Both a failure without a caution and an inconclusive run produced `pending_review` with zero usable bytes. Neither could be approved as filed.

| If the operator sees | Next action | Evidence required before reuse |
|---|---|---|
| A measured failure | Write a specific caution in the filing copy before recording it. | Verify the proof, approve that ID and confirm the guidance on a new strict read. |
| A filed failure missing the caution | Leave it on hold. File a corrected successor against the pending ID while the evidence remains valid. | Preserve the original measurement, proof and deadlines. Review and approve only the new ID. |
| An inconclusive run | Keep `guidance` at JSON `null`. Restore the test controls and take a new measurement. | A conclusive successor needs its own receipt and review. A wording change cannot supply missing evidence. |

[Follow the three cases](checks/README.md#three-filing-decisions) · [Inspect the recorded attempts](checks/observed/operator.json)

## Did the model see the evidence?

A failed command can leave that question unanswered. In two runs the wrapper returned `reader_error` and an unknown call count. On a0lite 0.10.1 the request stopped before dispatch. In the other run the model selected the correct field before the final read failed. The separate trace is what distinguishes them.

| Test | Observed calls | Quote released |
|---|---:|---|
| Local `show --field` on a ready record | 0 | Yes |
| Ordinary instrumented Finder `ask` | 1 | Yes |
| Stop confirmed before the dispatch check | 0 | No |
| Stop confirmed after the model returned | 1 | No |
| Final check unavailable after the model returned | 1 | No |
| `ask` on the direct-only 0.10.1 host | 0 | No |

Across [all reader cases](checks/README.md#when-did-the-model-receive-evidence), ten local displays made zero calls. Ten instrumented questions produced four model entries. One additional question without instrumentation returned the same quotation as the instrumented control. These synthetic tests establish behavior on known examples. They do not establish learning on new work, authenticate a shared reviewer or demonstrate a deployment.

## Decision

The author accepted **14 edits, E220–E233**, covering all six [R13 findings](../review-fresh/consolidated_review_report.md#r13-distinguish-filing-approval-and-model-access). Two Major and four Nit ratings are preserved. All six recommendations were **PROPOSE FIX**. Zero contested, escalated, declined or unresolved in R13. Shared replacements appear once. The reviewers read the [362-line snapshot](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). The before ranges refer to the [559-line R12 input](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md).

## Prioritized Findings & AI Suggestions

### F01 · R13 · Calibrate the promise of recovery [`egm-style`] - Severity: Major

* **Affected Scope:** [83](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L83) (What earns a ring) · [117](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L117) (When can a teammate use a lesson?) · [119](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L119) (When can a teammate use a lesson?) · [244](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L244) (3. Connect a fixed test to one reviewed result) · [247](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L247) (3. Connect a fixed test to one reviewed result) · [255](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L255) (3. Connect a fixed test to one reviewed result) · [541](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L541) (How to test an amended build)
* **Reviewed version:** [111–113](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L111-L113)
* **Discrepancy Description:** A pending entry may lack required guidance or have an inconclusive result.
* **Rationale:** [Stage 7 · F01](../review-fresh/critic_report.md#L41)

  > Lines 111–113 imply that a pending record can proceed to approval. [Failure drafts lack guidance](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L183-L185). Core [forbids guidance on inconclusive trials](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L145-L149) and [requires guidance for approval](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L314-L324). Specify when to add a caution before filing a measured failure. Require fresh measurement for an inconclusive result.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The later procedure already mentions cautions. The earlier recovery table still directs a reader from pending status straight to approval. The [two core rules](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L145-L149) and [review validation](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L314-L324) explain the two observed refusals. In the [recovery tests](checks/README.md#three-filing-decisions), a failure could be corrected with its existing, eligible evidence. The inconclusive run needed a new test. An operator needs that distinction at the decision point.
* ***Proposed Edit:***
  * **Location:** [E221](#e221) · [E223](#e223) · [E224](#e224) · [E228](#e228) · [E229](#e229) · [E230](#e230) · [E233](#e233)
  * **Change:** Connect recovery to preparation. Keep the lesson closed until a conclusive, guided successor has passed review and fresh strict recall. Test both correction and remeasurement. The linked blocks contain the exact replacement text.

### F02 · R13 · Name the command that checks at dispatch [`egm-style`] - Severity: Major

* **Affected Scope:** [127](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L127) (How a teammate retrieves a small, dated answer) · [128](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L128) (How a teammate retrieves a small, dated answer) · [277](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L277) (5. Hand a checked observation to a fresh a0lite reader) · [283–286](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L283-L286) (5. Hand a checked observation to a fresh a0lite reader) · [541](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L541) (How to test an amended build)
* **Reviewed version:** [122](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L122)
* **Discrepancy Description:** A pronoun obscures which command performs safety checks around model dispatch.
* **Rationale:** [Stage 7 · F02](../review-fresh/critic_report.md#L45)

  > Line 122 assigns a safety-sensitive action to “It” immediately after naming `show --field`. Specify that [the ask wrapper](../lessons/experiments/quote_reader.py#L122-L144) rechecks before dispatch and after the response. Keep the timing limits beside it. The local display makes no model call. This overlaps S02 at a different severity.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [dispatch check](../lessons/experiments/quote_reader.py#L121-L143) belongs to `ask`. In the [Finder traces](checks/observed/operator.json), a stop at the second check prevented the request. In a separate run, a stop after the model returned suppressed the quote. A failed final read also suppressed it. Claiming that any suppression means zero disclosure would misstate those results.
* ***Proposed Edit:***
  * **Location:** [E225](#e225) · [E226](#e226) · [E231](#e231) · [E232](#e232) · [E233](#e233)
  * **Change:** Name `ask` beside the checks before dispatch and after the response. Explain suppression, prior disclosure and the limit of the final check. The linked blocks contain the exact replacement text.

### C05 · R13 · Which command rechecks around dispatch [`egm-comprehension`] - Severity: Nit

* **Affected Scope:** [127](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L127) (How a teammate retrieves a small, dated answer) · [128](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L128) (How a teammate retrieves a small, dated answer) · [277](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L277) (5. Hand a checked observation to a fresh a0lite reader) · [283–286](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L283-L286) (5. Hand a checked observation to a fresh a0lite reader) · [541](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L541) (How to test an amended build)
* **Reviewed version:** [121–122](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L121-L122) · [251–254](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L251-L254)
* **Discrepancy Description:** The extra checks appear to belong to the local display command.
* **Rationale:** [Stage 6 · C05](../review-fresh/comprehension_report.md#L25)

  > “It rechecks before dispatch and after the response” immediately follows the recommendation to use `show --field`, which the preceding step says makes zero model calls. The later implementation table assigns these checks to `ask`. Name `ask` or its wrapper directly in the earlier passage.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The later table identifies the wrapper, but the feature description leaves the subject of the timing guarantee ambiguous. A teammate can follow the earlier steps without ever reaching the implementation table. The [local branch](../lessons/live.py#L89-L126) performs one checked read. The [model path](../lessons/live.py#L162-L199) starts the selector. Both sections should use the same names.
* ***Proposed Edit:***
  * **Location:** [E225](#e225) · [E226](#e226) · [E231](#e231) · [E232](#e232) · [E233](#e233)
  * **Change:** Align the feature steps and the implementation table. Show which command reads locally and which can make a model request. The linked blocks contain the exact replacement text.

### S02 · R13 · Keep the extra checks with the command that makes them [`egm-structural`] - Severity: Nit

* **Affected Scope:** [127](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L127) (How a teammate retrieves a small, dated answer) · [128](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L128) (How a teammate retrieves a small, dated answer) · [283–286](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L283-L286) (5. Hand a checked observation to a fresh a0lite reader)
* **Reviewed version:** [121–122](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L121-L122)
* **Discrepancy Description:** The recommendation about show separates ask from its timing guarantees.
* **Rationale:** [Stage 7 · S02](../review-fresh/critic_report.md#L33)

  > Lines 121–122 place a sentence about rechecking after the advice to use `show --field`. [Show](../lessons/live.py#L89-L126) makes a local checked read. The [ask wrapper](../lessons/experiments/quote_reader.py#L122-L143) makes the extra checks. Move the recommendation to step 3 or name `ask` in step 4.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The preference for direct display is useful when the desired field is already known. Keeping that preference with [local inspection](../lessons/live.py#L89-L126) lets a reader follow the order of the model checks without switching subjects. The same two replacements address the wording and paragraph structure.
* ***Proposed Edit:***
  * **Location:** [E225](#e225) · [E226](#e226) · [E232](#e232)
  * **Change:** Move the direct-display preference into step 3. Keep the dispatch sequence together in step 4. The linked blocks contain the exact replacement text.

### F03 · R13 · Clarify which component has access [`egm-style`] - Severity: Nit

* **Affected Scope:** [75](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L75) (Components and interfaces) · [128](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L128) (How a teammate retrieves a small, dated answer) · [277](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L277) (5. Hand a checked observation to a fresh a0lite reader) · [283–286](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L283-L286) (5. Hand a checked observation to a fresh a0lite reader) · [541](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L541) (How to test an amended build)
* **Reviewed version:** [75](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L75)
* **Discrepancy Description:** Model isolation, wrapper access and the host limit are hard to distinguish.
* **Rationale:** [Stage 7 · F03](../review-fresh/critic_report.md#L49)

  > Line 75 leaves the reader unsure who can read the ledger. The wrapper checks the record. The model session has no tools or ledger access. [Model questions use a0lite 0.19.0](../lessons/REPRODUCE.md#L129). The [host check](../lessons/experiments/recipient.py#L130-L137) leaves `plugin_0101` available for direct inspection on its matching host.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The local wrapper needs read access. The [provider](../lessons/experiments/isolated.py#L52-L88) validates the two messages and rejects tools. The [host validator](../lessons/experiments/recipient.py#L130-L137) also distinguishes measurement from model eligibility. We displayed `plugin_0101` on 0.10.1, then verified that neither host substitution nor a model request on the measured host delivered it. This is a property of the trusted local interface, with no claim of process isolation from a hostile operator.
* ***Proposed Edit:***
  * **Location:** [E220](#e220) · [E226](#e226) · [E231](#e231) · [E232](#e232) · [E233](#e233)
  * **Change:** Separate the wrapper’s access from the model’s inputs. Apply the measured-host and pinned-reader checks independently, including direct-only 0.10.1 evidence. The linked blocks contain the exact replacement text.

### T05 · R13 · Distinguish shorthand from runnable commands [`egm-style`] - Severity: Nit

* **Affected Scope:** [89](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L89) (What earns a ring) · [223](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L223) (3. Connect a fixed test to one reviewed result) · [244](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L244) (3. Connect a fixed test to one reviewed result) · [247](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L247) (3. Connect a fixed test to one reviewed result) · [255](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L255) (3. Connect a fixed test to one reviewed result) · [277](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L277) (5. Hand a checked observation to a fresh a0lite reader) · [541](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L541) (How to test an amended build)
* **Reviewed version:** [220–221](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L220-L221)
* **Discrepancy Description:** Two command fragments omit required filing and approval arguments.
* **Rationale:** [Stage 9 · T05](../review-fresh/implementation_readiness_report.md#L77)

  > Lines 220–221 omit arguments required by [record and approve](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L62-L77). Show the proof path and trial input for filing. Include the key, actor, proof and expected ID for approval, or clearly mark both passages as references to individual options.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [companion](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L328-L376) reads the filing on standard input and checks the original proof at both writes. Fragments obscure which ID is being approved. The [tested Bash examples](checks/commands.py) bind review to the returned ID. In separate controls, a stale ID, a wrong ID and one extra byte in the proof each prevented approval. Keeping approval apart from filing gives the operator a real decision point.
* ***Proposed Edit:***
  * **Location:** [E222](#e222) · [E227](#e227) · [E228](#e228) · [E229](#e229) · [E230](#e230) · [E231](#e231) · [E233](#e233)
  * **Change:** Label shorthand. Give complete Bash commands with explicit store, checkout, applicable host, input, proof, key, reviewer and exact ID. Keep approval separate. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. The approved design matches the proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [R12 input](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md) | `d080f72fe21cd5d6864cd6edbf3eec48b8abd9ee2f095f29ff4944ee2a488ffa` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `81aa1d41b55df74f3da71525172157e3c0896f2d186af6b94474610ccceffa7d` |
| [Run guide](checks/README.md) | `d53f28179a45c82a47adff7f8c1f33288f7c2532de2380faaba18c44014aa8f3` |
| [Bash examples](checks/commands.py) | `4350922ec8237c0a386c219efccdefa7ce771d528457748cfbbf0789baddb3ab` |
| [Seven stores](checks/exercise.py) | `d0e463890b28e2bc1a0dfce89f742bf1b7971ec07d28caf4e18a80e7fc8bb531` |
| [Reader instrumentation](checks/meter.py) | `d3d6b8f50f797e43ba4f81d2b6dd77da889ed8a57307356eb0e087ab85a8e8fc` |
| [Saved observations](checks/observed/operator.json) | `d394ebde72065195ea41a6daebaf147eda44a769bf50e056e0f7001795c70919` |
| [Offline verifier](checks/verify.py) | `024e80fa773d093703f77a4b9bebab3e23894c6ef325807021bcacd3c405aab1` |
| [Patch](r13.patch) | `663c0f806961b9e811480d0a45caa351b2e92ef4725d86f4286014ceaf32834e` |

### E220

**R13 · Name who reads the ledger and what the model receives**

Before [75](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L75) · Applied [75](design/2026-12-21-tree-ring-repository-lessons-design.md#L75) · Findings F03

~~~markdown
| [Local wrapper](../../lessons/live.py) and [field selector](../../lessons/experiments/quote_reader.py) | The trusted wrapper runs outside the repository. It reads the ledger, checks the evidence and copies quotations locally. When `ask` dispatches a request, a fresh, tool-free a0lite 0.19.0 session receives the selection instructions, eligible fields and question. The model has no ledger interface or review authority. Direct inspection of host evidence requires its measured host. Inspect `plugin_0101` with `show` on 0.10.1 only. |
~~~

### E221

**R13 · Prepare a measured failure or keep the result on hold**

Before [83](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L83) · Applied [83–85](design/2026-12-21-tree-ring-repository-lessons-design.md#L83-L85) · Findings F01

~~~markdown
**Before recording, the trusted operator makes a filing copy.** The [draft writer](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L177) initially fills `source` from the [pull request catalog](../../Tree-Ring-Memory/scripts/repository_lessons/catalog.py#L161-L164). In the filing copy replace that citation with a stable, condition-neutral run reference within 200 UTF-8 bytes, such as `run-017/writer/report.json`. Keep the catalog link as background. Preserve the original draft and archived examples. The operator resolves the reference through a private record. A reader must never open a path from the citation.

**Decide what the result supports.** A [failure draft](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L179-L187) has no guidance. To offer advice, add a specific caution to the filing copy before recording. For example, “Keep the explicit-name check. This build did not return the note when Willow-A was supplied explicitly. Recheck before relying on it.” For an inconclusive observation, keep the draft’s `guidance` value at JSON `null`. The ledger [rejects guidance on that outcome](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L145-L149) and [requires guidance for approval](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L314-L324). Only a new conclusive measurement can support advice. Follow the [filing and review steps](#3-connect-a-fixed-test-to-one-reviewed-result).
~~~

### E222

**R13 · Point to the complete command and its two inputs**

Before [89](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L89) · Applied [91](design/2026-12-21-tree-ring-repository-lessons-design.md#L91) · Findings T05

~~~markdown
- **Previous attempt.** The [record command](#file-and-approve-one-observation) reads the filing copy on standard input and takes the original proof file separately. Its predecessor must match the latest ID for that lesson. A competing writer must inspect the intervening attempt. A new entry immediately withholds older advice while review is pending. An exact retry of the retained current entry preserves its ID and deadlines. Rewording a trial or changing its windows can create a new ID even with identical proof. The operator must enforce the first measurement’s deadlines.
~~~

### E223

**R13 · Make recovery conditional on the evidence behind the pending ID**

Before [117](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L117) · Applied [119](design/2026-12-21-tree-ring-repository-lessons-design.md#L119) · Findings F01

~~~markdown
| The operator has confirmed the stop and discarded overlapping work | Start a new capture after confirmation. For the first filing, name the suspended ID as predecessor. [Prepare the filing copy](#what-earns-a-ring) for the measured outcome. | On the tested checkout and applicable host, confirm the new ID, `pending_review` and zero usable bytes. Keep delivery paused. Only a conclusive result with guidance can proceed to [review and approval](#file-and-approve-one-observation). Require `ready` for that exact approved ID on a fresh read before use. |
~~~

### E224

**R13 · Explain how a pending result can become usable**

Before [119](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L119) · Applied [121–123](design/2026-12-21-tree-ring-repository-lessons-design.md#L121-L123) · Findings F01

~~~markdown
**If approval is blocked, keep the lesson closed.** For a measured failure already filed without a caution, prepare a corrected successor against the current ID. Preserve the still-valid proof, measurement time and original deadlines. For an inconclusive result, repeat the check and file new evidence against the latest ID. A failed setup may leave nothing to file. Never restore previous advice on that basis.

`investigate` compares consecutive attempts. A change of check name or implementation digest starts a new baseline. Opposite conclusive outcomes on the same check establish a reversal. A different measurement with the same outcome is recorded separately.
~~~

### E225

**R13 · Put local field selection and its zero-call guarantee together**

Before [127](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L127) · Applied [131](design/2026-12-21-tree-ring-repository-lessons-design.md#L131) · Findings S02 · C05 · F02

~~~markdown
3. **Choose a field and time locally.** Prefer [`show --field`](../../lessons/live.py#L89-L126) when the fact you need is known. The examples here name subcommands of the [reader](#5-hand-a-checked-observation-to-a-fresh-a0lite-reader). For a teammate comparison use `show writer_boundaries --time both --field observed`. Require both IDs and preserve each quote’s own source, time, revision and applicable host. Use `observed` or `tried` for any period. Use `show writer_boundaries --time current --field why` for a reason with its observation and basis. These exact-key reads still require validation and make zero model calls. Unfiltered `show KEY --time both` is an operator summary. It can succeed with just the present.
~~~

### E226

**R13 · Keep both dispatch checks and their timing limits beside ask**

Before [128](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L128) · Applied [132](design/2026-12-21-tree-ring-repository-lessons-design.md#L132) · Findings F02 · S02 · C05 · F03

~~~markdown
4. **Use `ask` only for optional field selection.** The [`ask` wrapper](../../lessons/experiments/quote_reader.py#L93-L150) validates the requested evidence, defaulting to the current result. The formatted prompt plus one selection token must fit 2,048 tokens. The wrapper rechecks the evidence immediately before dispatch. On a hold, change or error there, it sends nothing to the model. The model can select a field or decline. After the response, `ask` checks again before copying any selected text locally. A changed or failed final check suppresses the answer. No check can [take back evidence already sent](../../lessons/results/quote_inflight.json). A stop committed after the final check may arrive too late to prevent release. On [36 supported requests](../../lessons/results/quotation_summary.json), the reader copied the requested field 22 times, copied another field three times and declined 11 times.
~~~

### E227

**R13 · Identify command fragments and the complete Bash examples**

Before [223](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L223) · Applied [227](design/2026-12-21-tree-ring-repository-lessons-design.md#L227) · Findings T05

~~~markdown
Follow one lesson through the [operator interface](../../Tree-Ring-Memory/docs/protocol/repository-lessons.md). Use `--repo` and `--store` before the command and supply `--a0lite` for host-dependent work. Give each worktree a separate ledger outside both checkouts. Inline subcommands and options are shorthand. The [complete filing and approval examples](#file-and-approve-one-observation) use Bash.
~~~

### E228

**R13 · Bind the filing bytes and the original receipt to the returned ID**

Before [244](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L244) · Applied [248](design/2026-12-21-tree-ring-repository-lessons-design.md#L248) · Findings F01 · T05

~~~markdown
2. **Inspect, prepare and record.** The operator checks both original byte digests, the controls, binary, independent probe identity, tested revision, watched inputs, actual host and original dates. In a [filing copy](#what-earns-a-ring), replace the catalog citation with the measured run reference and label the cause. For a failure intended for approval add a specific caution, such as keeping the explicit-name check when only inferred names pass. Leave inconclusive trials without guidance. Save the finished filing bytes and their digest, then [record those bytes](#file-and-approve-one-observation) with the original proof. The measured revision must belong to the current history and can be an ancestor. Bind the returned ID to this store, filing and run. Read it back with `recall --lesson KEY` and confirm the expected hold.
~~~

### E229

**R13 · Require a conclusive result, guidance and an exact review**

Before [247](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L247) · Applied [251](design/2026-12-21-tree-ring-repository-lessons-design.md#L251) · Findings F01 · T05

~~~markdown
3. **Compare and approve.** Use `investigate` for consecutive measurements. Test each proposed cause. A new check name or digest starts a baseline. On the exact tested clean checkout, verify the relevant external dependency versions, configuration and service state against the run record. If a material dependency is unknown or changed, withhold approval and follow step 4 before remeasurement. Review the proof, limits and caution. A filed failure without guidance needs a successor naming its ID before it can supply advice. For a text-only correction preserve the proof, observation time and both original day counts. Recheck the original deadlines at approval. An inconclusive result needs a fresh measurement. Use the [full approval command](#file-and-approve-one-observation) only for a conclusive finding with guidance. Supply the exact ID of the filing you inspected. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. The [approval command](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L348-L378) receives only the head proof. The operator must independently resolve and check the comparison before approving the pair. Confirm `ready` and the approved ID on a fresh recall before delivery.
~~~

### E230

**R13 · Show the complete record, read, investigate and approve commands**

Before [255](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L255) · Applied [259–298](design/2026-12-21-tree-ring-repository-lessons-design.md#L259-L298) · Findings T05 · F01

~~~markdown
5. **Read.** For live use, omit `--allow-unchanged` from both `scan` and `recall`. Reject `unchanged_inputs` at the reader. Limit `scan` to 256 series and operator `history` to 512 attempts per key. Reject an oversized listing in full. Continue to allow exact-key lookup. For an existing head, [`recall`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L408) rechecks Git state and compares a second ledger snapshot before returning. With no head the first snapshot returns `missing` immediately, without an ID, a final Git check or a second snapshot. The write transaction rejects a different first filing that lost the race. On a hold return empty `context` and zero `used_bytes`. On any command error discard the result and earlier copies.

#### File and approve one observation

Run one block at a time as the trusted local operator. Stop on any error or unexpected result. These examples assume an initialized private store. Set `TRM_LEDGER` to the companion executable, `TRM_REPO` to the tested checkout and `TRM_STORE` to its store. Use absolute paths. For host evidence set `TRM_HOST` to the measured a0lite checkout. Otherwise leave it unset for this filing. Rebuild the array if any path changes.

```bash
lesson=("$TRM_LEDGER" --repo "$TRM_REPO" --store "$TRM_STORE")
if [[ -n "${TRM_HOST:-}" ]]; then
  lesson+=(--a0lite "$TRM_HOST")
fi
```

Set `KEY` to the exact lesson key, `FILING` to the inspected filing copy and `PROOF` to its original `proof.json`. Use trusted absolute file paths. Verify the report and proof digests and both deadlines as in step 2. For a new attempt, this command withholds the older advice immediately.

```bash
"${lesson[@]}" record --proof "$PROOF" < "$FILING"
```

Save the full 64-character `id` from this filing as `ID`. For a new attempt on its tested checkout and host, check that the key and ID match and that `pending_review` returns empty `context` and zero `used_bytes`. Inspect the comparison. A pending entry can still be ineligible for approval.

```bash
"${lesson[@]}" recall --lesson "$KEY"
"${lesson[@]}" investigate --lesson "$KEY"
```

**Pause here for human review.** Apply step 3. Approve only a conclusive result with guidance. Keep any other entry on hold. For a corrected or newly measured successor, repeat filing and review with the new ID. Never substitute an intervening writer’s ID.

After a positive decision, set `REVIEWER` to the operator who performed the review. This example selects no historical comparison. Approve only the inspected ID with the original proof.

```bash
"${lesson[@]}" approve --lesson "$KEY" --expected "$ID" \
  --by "$REVIEWER" --proof "$PROOF"
```

Check the approval response for that ID, then read again. Require the same key and ID, `ready` and the reviewed guidance before handoff. A failed check keeps delivery closed.

```bash
"${lesson[@]}" recall --lesson "$KEY"
```
~~~

### E231

**R13 · Give display and model selection their own host rules and examples**

Before [277](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L277) · Applied [320–332](design/2026-12-21-tree-ring-repository-lessons-design.md#L320-L332) · Findings F03 · C05 · F02 · T05

~~~markdown
Keep the research packet byte-for-byte intact. For amended acceptance, verify the [manifest](../../lessons/MANIFEST.sha256) and prepare a private [reader copy](../../review-r12/lesson-transfer/test_amended.py). Use the candidate’s capture helpers there and apply the neutral operator message below. Verify the copy’s digest around every case. Point [live.py](../../lessons/live.py) explicitly at the test paths with `TRM_REPO`, `TRM_STORE` and `TRM_LEDGER`.

Export those three variables so the wrapper can read them. Use `Q` for the [pinned Python interpreter](../../lessons/REPRODUCE.md#7-replay-fresh-model-turns-without-a-live-ledger) and `LIVE` for the verified copy of `live.py`. Set `KEY` to the checked lesson. The local wrapper has read access. It accepts one host checkout. For host-dependent evidence, export `TRM_HOST` as the exact checkout used for measurement. Inspect `plugin_0101` directly on 0.10.1.

```bash
"$Q" -I -B "$LIVE" show "$KEY" --time current --field observed
```

For an optional model request, export `TRM_READER_PYTHON` as the pinned interpreter, `TRM_GGUF` as the local model path and `TRM_HOST` as the verified 0.19.0 checkout. Set `QUESTION` to a short, single-line question. Host evidence must also have been measured on that same checkout. Never send `plugin_0101` to the model. Changing the reader host cannot make that evidence eligible.

```bash
printf '%s\n' "$QUESTION" | "$Q" -I -B "$LIVE" ask "$KEY" --time current
```
~~~

### E232

**R13 · Assign the checks to the wrapper and distinguish an unknown call count**

Before [283–286](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L283-L286) · Applied [338–341](design/2026-12-21-tree-ring-repository-lessons-design.md#L338-L341) · Findings F02 · S02 · C05 · F03

~~~markdown
| Quote | [quote_reader.py](../../lessons/experiments/quote_reader.py) and [live.py](../../lessons/live.py) | Test a current-only record, a valid pair across revisions and hosts, and a selected source reaching review first. Check all three time modes. Require zero model calls for local `show --field`. Exercise `ask` separately. An absent selection blocks historical requests. A lost selection blocks every mode before model dispatch. Check unfiltered operator display separately. Earlier evidence supplies only observations or procedures to the teammate. |
| Ask | [isolated.py](../../lessons/experiments/isolated.py) and [reader dependencies](../../lessons/requirements-reader.txt) | Use pinned a0lite 0.19.0 and local Qwen2.5 1.5B with a fresh home, reset model state and tools disabled. Count the formatted input and one output token against 2,048. Accept a field choice or abstention only. The `ask` wrapper checks on entry, compares the entire read again before dispatch and checks again after return. Release only a locally copied quotation from the final validated evidence. |

A hold before dispatch sends zero evidence and makes zero model calls. A withheld or unsupported `show` or `ask` exits with code 2. Treat other errors as unavailable. If the last read changes or fails, `ask` discards the response. A stop committed after that validation carries no suppression guarantee. On [`reader_error`](../../lessons/experiments/quote_reader.py#L176-L193), the call and byte counts are unknown. Use an independent trace to distinguish a blocked request from one whose answer was withheld after delivery.
~~~

### E233

**R13 · Test recovery, both host versions and suppression through the public commands**

Before [541](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md#L541) · Applied [596–597](design/2026-12-21-tree-ring-repository-lessons-design.md#L596-L597) · Findings F01 · F02 · F03 · C05 · T05

~~~markdown
| Operator handoff | Run the [archived writer rehearsal](../../lessons/REPRODUCE.md#9-rehearse-a-complete-learning-round) only on its pinned base. On the amended base capture and approve `writer_boundaries`. Exercise a documentation-only child, the [isolated explicit-name edit and restoration](../../lessons/experiments/coverage_trial.py), in order. Require a hold before each fresh review. Only the explicit name should fail on the edited build. Require both controls to pass throughout. Verify exact quotes, a new ID and approval for a stronger explanation, abstention handling and zero calls after a confirmed stop. Follow the failed trial’s citation back to its controls and verify both digests. On a separate fixture, file a failure without guidance and require approval to fail. File a corrected successor with a specific caution and the same eligible proof. Verify a new ID and fresh approval. After a confirmed stop, file an inconclusive result without guidance. Require a pending hold, refused approval and rejection of an attempted caution. Remeasure and approve a conclusive successor before reuse. On the restoration child check current, historical and paired quotations against their cited trials. An abstention returns no text. Finish on the intended commit with a new ledger, measurement, filing and approval. Verify the exact current observation without a model, the absence of a historical comparison and the result of a fresh local question. Report quotations and abstentions separately. |
| Operator commands | Run the [disposable examples](../../review-r13/checks/README.md) with the proposed command text. Verify each filing ID, predecessor, original proof and both deadlines. Reject a stale ID and a changed proof. Trace local display, the direct-only 0.10.1 case and a valid 0.19.0 question. Require zero model entries for local display, an ineligible host or a stop observed before dispatch. In two separate runs after the model returns, suspend the ID in one and simulate an unavailable final read in the other. Verify one model entry and no quotation in each case. |
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) has 39 of 41 findings resolved. Only [R14](../review-fresh/consolidated_review_report.md#r14-explain-the-three-systems-and-link-both-checks) remains, with two Nit findings about orientation and source links. One trusted operator controls the local pilot. Shared deployment requires independent authenticated review.
