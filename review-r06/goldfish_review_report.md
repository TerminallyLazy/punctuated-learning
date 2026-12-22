Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–438 after application)

**R06 resolved on 22 December 2026** · All 18 edits accepted and applied

[Compare the edits](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r06.patch) · [Evidence and reproduction](checks/README.md) · [Change index](changes.csv)

## The decision

**Require proof of the assigned observation at the moment of use.** The operator replaces a background citation in the filing copy and records the store, measured run, test and original bytes. The controller reopens both assigned sources before freezing the lesson, at retrieval, immediately before dispatch and after the answer. A missing or inconsistent source blocks the whole pair.

| What the rehearsal showed | Consequence |
|---|---|
| The two ledgers approved matching trial IDs. | An ID alone cannot identify which store was assigned. |
| All 156 changed-file or changed-assignment cases returned identical `ready` rows. | Check the originals on every gate. The separate check withheld 104 simulated sends and suppressed 52 simulated answers. |
| Five new trials with matching hashes and inconsistent evidence reached `ready` after deliberate local approval. | The verifier also needs the planned test, raw signals and subject. It cannot treat syntactic integrity as proof of truth. |

These are local controls on a familiar writer change. The CLI and ledger operations were real. Dispatch accounting used a stand-in, with zero provider calls and zero scored proposals. The generic Python policy pilot ships separately. It does not establish that the entire proposed Tree Ring transfer controller exists.

**Disposition.** The author accepted all five **PROPOSE FIX** recommendations, three Major and two Nit. All 18 shared edits, E118–E135, were applied in one batch. Zero contested, escalated, declined or unresolved in R06. Reviewer ratings are unchanged. The scope links refer to the [419-line input through R05](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md). The [reviewers’ original](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md) has 362 lines.

## Prioritized Findings & AI Suggestions

### C02 · R06 · Which receipt establishes trial identity [`egm-comprehension`] - Severity: Major

* **Affected Scope:** [81](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L81) (What earns a ring) · [194–195](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L194-L195) (2. Isolate the feature and define a valid attempt) · [285](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L285) (5. Hand a checked observation to a fresh a0lite reader) · [307](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L307) (6. Test whether the next agent chooses a better check) · [322–326](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L322-L326) (6. Test whether the next agent chooses a better check)
* **Reviewed version:** [81](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L81) · [188–190](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L188-L190) · [256](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L256) · [278](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L278) · [287](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L287)
* **Discrepancy Description:** Three uses of receipt obscure which proof and probe must match the approved trial.
* **Rationale:** [Stage 6 · C02](../review-fresh/comprehension_report.md#L13)

  > The decision gate requires matching the frozen proof and check digest against “the current trial’s receipt.” The trial specifies a proof digest and the observation adds a check implementation digest. Neither record defines a receipt. Elsewhere, receipt means either a plugin activation record or confirmation that the model provider received a request. Neither is available as a general pre-dispatch check for all three families. Identify the exact record and fields the controller must compare, including how it obtains them.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [proof check](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L177) already uses `trial.receipt`. Its name alone hides the comparison. A Global activation describes a host event and a provider acknowledgement describes exposure. Neither can establish measurement identity. In the [archive check](checks/archive.json), all 64 reconstructed proof digests matched. Re-encoding the same objects in compact JSON changed every digest. In all 64 cases the measured code also differed from the observation prose.
* ***Proposed Edit:***
  * **Location:** [E118](#e118) · [E121](#e121) · [E122](#e122) · [E125](#e125) · [E126](#e126) · [E129](#e129) · [E131](#e131) · [E133](#e133) · [E135](#e135)
  * **Change:** Define the proof and report hashes, result code and distinct receipt meanings. Require the exact validated bytes. The linked blocks contain the exact replacement text.

### P02 · R06 · The controller cannot locate the proof to verify it [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [107](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L107) (When can a teammate use a lesson?) · [279](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L279) (5. Hand a checked observation to a fresh a0lite reader) · [294](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L294) (6. Test whether the next agent chooses a better check) · [322–324](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L322-L324) (6. Test whether the next agent chooses a better check) · [342–348](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L342-L348) (Filing the teaching pair) · [371–383](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L371-L383) (Round files and commands)
* **Reviewed version:** [287](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L287) · [320–331](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L320-L331)
* **Discrepancy Description:** The controller lacks a trusted way to locate and verify the assigned proof at each read.
* **Rationale:** [Stage 9 · P02](../review-fresh/implementation_readiness_report.md#L13)

  > Lines 287 and 320–331 omit the trusted path for each condition. The [validated source](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L383-L391) exposes `receipt` and `measurement`. The [proof](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L176) contains the probe and report digests. Specify exact comparisons against the frozen files at each gate. Test missing and substituted proofs with unchanged approved IDs. Withhold before dispatch or suppress after it, preserving any exposure.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [paired replay](checks/writer.json) returned the same base IDs and the same historical IDs in two distinct ledgers. The assignment must bind the store and role as well as the ID. The ordinary checked packet remained identical during all 156 perturbations. Verifying the external files from the trusted assignment stopped 104 simulated sends before dispatch and suppressed 52 simulated results after dispatch. One separate uncertain-delivery exercise retained nulls.
* ***Proposed Edit:***
  * **Location:** [E120](#e120) · [E121](#e121) · [E124](#e124) · [E125](#e125) · [E127](#e127) · [E128](#e128) · [E130](#e130) · [E131](#e131) · [E132](#e132) · [E133](#e133) · [E134](#e134) · [E135](#e135)
  * **Change:** Bind a separately held lookup to each approved assignment. Verify both roles before freezing and at all three delivery gates. Reject misplaced files and preserve exposure. The linked blocks contain the exact replacement text.

### K03 · R06 · Verify actual proof bytes, including the planned instrument [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [194–195](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L194-L195) (2. Isolate the feature and define a valid attempt) · [241–244](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L241-L244) (3. Connect a fixed test to one reviewed result) · [322–324](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L322-L324) (6. Test whether the next agent chooses a better check) · [335–339](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L335-L339) (6. Test whether the next agent chooses a better check) · [380–381](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L380-L381) (Round files and commands)
* **Reviewed version:** [287](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L287) · [320](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L320) · [327–329](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L327-L329)
* **Discrepancy Description:** Packet digests alone cannot link the approved measurement to the exact planned probe.
* **Rationale:** [Stage 9 · K03](../review-fresh/implementation_readiness_report.md#L43)

  > Lines 287, 320 and 327–329 do not supply a proof representation or trusted path. The [source](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L384-L391) and [recipient](../lessons/experiments/recipient.py#L42-L47) omit the probe field. Verify the exact [proof](../lessons/experiments/capture.py#L162-L176) against the independently held digest and the current receipt. Compare its contents with the plan and source. Test swapped proofs and a mismatched probe.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [packet fields](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L383-L391) omit the probe, report digest and input manifest. The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L177) verifies the trial and proof, including the observed input identities. An independently measured probe and raw signals still matter. In [five separate new trials](checks/README.md#when-all-hashes-match), local review accepted a consistently rehashed chain despite a deliberate mismatch. Comparing with the planned check and the signals rejected every control. These five trials each used a new ID.
* ***Proposed Edit:***
  * **Location:** [E119](#e119) · [E121](#e121) · [E122](#e122) · [E123](#e123) · [E124](#e124) · [E127](#e127) · [E128](#e128) · [E130](#e130) · [E131](#e131) · [E132](#e132) · [E133](#e133) · [E135](#e135)
  * **Change:** Check the actual proof, report, closed controls and planned instrument, then derive and compare the result and source fields. The linked blocks contain the exact replacement text.

### D03 · R06 · Replace the default source before recording [`egm-design`] - Severity: Nit

* **Affected Scope:** [81](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L81) (What earns a ring) · [90](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L90) (What earns a ring) · [133](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L133) (When the team interrupts routine work) · [241–244](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L241-L244) (3. Connect a fixed test to one reviewed result) · [339](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L339) (6. Test whether the next agent chooses a better check)
* **Reviewed version:** [81](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L81) · [90](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L90) · [132](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L132)
* **Discrepancy Description:** The feature should identify who replaces the catalog link and verifies the report bytes.
* **Rationale:** [Stage 7 · D03](../review-fresh/critic_report.md#L19)

  > Lines 81, 90 and 132 require a retrievable run reference. The [draft writer](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L177) starts with a [catalog link](../Tree-Ring-Memory/scripts/repository_lessons/catalog.py#L161-L164). The [CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L177) checks the format of the report digest without reading the report. Point to the step where the operator replaces the citation with the run reference and verifies both reports against the proofs. Preserve the archived example.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** A catalog link points to engineering background. [Fifty-six historical citations](checks/archive.json) refer to just eight pull requests. A recipient needs a particular report with the actual results of that run. The existing [operator procedure](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L241-L244) mentions replacing the link. The feature must specify the responsible person, the filing copy and verification of both originals.
* ***Proposed Edit:***
  * **Location:** [E118](#e118) · [E119](#e119) · [E120](#e120) · [E123](#e123) · [E124](#e124) · [E130](#e130) · [E131](#e131) · [E135](#e135)
  * **Change:** Preserve original captures and use private operator filing copies with traceable references. Verify both sources before selecting either. The linked blocks contain the exact replacement text.

### F04 · R06 · State who changes the source field [`egm-style`] - Severity: Nit

* **Affected Scope:** [81](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L81) (What earns a ring) · [241](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L241) (3. Connect a fixed test to one reviewed result)
* **Reviewed version:** [81](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L81)
* **Discrepancy Description:** The source field starts with a catalog citation despite the run-reference convention.
* **Rationale:** [Stage 7 · F04](../review-fresh/critic_report.md#L53)

  > Line 81 describes a convention as if the [draft](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L177) already follows it. Name the operator who replaces the catalog link before filing. Overlaps D03.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [writer](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L177) supplies a catalog link before review. In this [known writer check](checks/check_writer.py) the original drafts still refer to pull request 74. Moving the operator’s instruction beside the source definition prevents a teammate from assuming the draft is already sufficient. The same wording handles D03.
* ***Proposed Edit:***
  * **Location:** [E118](#e118) · [E123](#e123) · [E135](#e135)
  * **Change:** Name the trusted operator and the deadline for replacing the citation. Test that the original draft stays unchanged. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Each shared replacement appears once. The approved design equals the reviewed proposal byte for byte. [Verify the evidence and both patch directions](verify_packet.py) in a disposable copy.

| Artifact | SHA-256 |
|---|---|
| [Approved input](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md) | `33f8587c3102cb25fa0b6cfe1b7ef4ab6e307cb7f5eb4009cdb5a59d78bf9bdf` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `7e211a86d807df813b1c26383ed589aae6a83a88282c4b59f9b600e86b9494e6` |
| [Patch](r06.patch) | `15d8df705b098e9ed485e7bcc85e2b2d457a06fa179fc083dfdfb412b6899ce0` |

### E118

**R06 · Name the operator who replaces the draft citation**

Before [81](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L81) · Applied [81–83](design/2026-12-21-tree-ring-repository-lessons-design.md#L81-L83) · Findings C02 · D03 · F04

~~~markdown
The runner writes the measurements and controls to `report.json`. Its `proof.json` binds the report digest to a test version, subject, watched files, applicable host, result and time. The `trial.json` draft cites the proof and adds the contributor, procedure, observation, proposed guidance and basis for any explanation.

**Before recording, the trusted operator makes a filing copy.** The [draft writer](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L177) initially fills `source` from the [pull request catalog](../../Tree-Ring-Memory/scripts/repository_lessons/catalog.py#L161-L164). In the filing copy replace that citation with a stable, condition-neutral run reference within 200 UTF-8 bytes, such as `run-017/writer/report.json`. Keep the catalog link as background. Preserve the original draft and archived examples. The operator resolves the reference through a private record. A reader must never open a path from the citation.
~~~

### E119

**R06 · Check both original measurements before accepting a comparison**

Before [90](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L90) · Applied [92](design/2026-12-21-tree-ring-repository-lessons-design.md#L92) · Findings D03 · K03

~~~markdown
Before approval, the operator checks each original report against its proof, recomputes the verdict from the controls and checks the proof against the filed trial. Repeat this for the selected comparison even when only a current field is requested. A matching digest cannot establish who ran a check or whether the explanation is true. Suspending the current finding stops delivery of the pair. It leaves an earlier, separately stored observation eligible for later selection if that observation still passes the rules. If the earlier source is in dispute, record its ID in the operator’s incident notes and omit it from subsequent approvals until the dispute is resolved. Use `withdraw` if the whole series must be removed.
~~~

### E120

**R06 · Retire the private lookup with its dependent copies**

Before [100](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L100) · Applied [102](design/2026-12-21-tree-ring-repository-lessons-design.md#L102) · Findings P02 · D03

~~~markdown
| Reports, proofs, drafts, filing copies and private lookup | The operator keeps each run in its own private directory outside both checkouts. Include its lookup entries and independent digests in the copy inventory. Record the owner, access and deletion date for each. | Before deleting a required source, stop dependent delivery and exclude unverifiable history from new approvals. Retire its lookup entries with the scheduled copies. |
~~~

### E121

**R06 · Separate the existing reader check from external verification**

Before [107](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L107) · Applied [109](design/2026-12-21-tree-ring-repository-lessons-design.md#L109) · Findings C02 · P02 · K03

~~~markdown
The ledger checks the latest attempt’s approval, deadlines and selected history in one snapshot. It tests **the head** against the clean live commit, watched files, modes, absences and applicable host. The [recipient](../../lessons/experiments/recipient.py) checks the returned fields, IDs, ordering, live identity and byte count. It relies on the ledger for the earlier record’s probe identity, stop and stored deadlines. Errors, malformed responses and conflicting reads withhold the answer. The [returned source](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L383-L391) carries `receipt` and `measurement`. It omits the probe, report digest and path manifest. For a live handoff the operator must check the originals separately. The proposed [controller check](#verify-the-assigned-evidence) makes that duty explicit for study turns.
~~~

### E122

**R06 · Define the trial receipt, report digest and measured code**

Before [194](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L194) · Applied [196–197](design/2026-12-21-tree-ring-repository-lessons-design.md#L196-L197) · Findings C02 · K03

~~~markdown
| Trial | Lesson key, previous ID or null for the first, contributor, full commit, optional host commit, UTC observation time, watched paths, check name, `receipt` (SHA-256 of the exact proof bytes), source, procedure, observed text, outcome, explanation and basis, optional guidance, review and retention days. Use `unknown` exactly when the explanation is absent. |
| [Proof](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L130-L177) | `report` is SHA-256 of the original report bytes. `probe` identifies the check implementation and material dependencies. `measurement` is the measured result code. The CLI compares the proof bytes to `trial.receipt` and checks trial fields and Git inputs. It checks digest syntax for `report` and `probe`. It never opens the report or establishes the planned instrument. |
~~~

### E123

**R06 · Preserve the draft and close the actual filing body**

Before [241](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L241) · Applied [244](design/2026-12-21-tree-ring-repository-lessons-design.md#L244) · Findings D03 · F04 · K03

~~~markdown
2. **Inspect, prepare and record.** The operator checks both original byte digests, the controls, binary, independent probe identity, tested revision, watched inputs, actual host and original dates. In a [filing copy](#what-earns-a-ring), replace the catalog citation with the measured run reference and label the cause. For a failure intended for approval add a specific caution, such as keeping the explicit-name check when only inferred names pass. Leave inconclusive trials without guidance. Save the finished filing bytes and their digest, then supply those same bytes on standard input to `record --proof` with the original proof. The measured revision must belong to the current history and can be an ancestor. Bind the returned ID to this store, filing and run. Read it back with `recall --lesson KEY` and confirm the expected hold.
~~~

### E124

**R06 · Check the historical files even though approval accepts one proof**

Before [244](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L244) · Applied [247](design/2026-12-21-tree-ring-repository-lessons-design.md#L247) · Findings D03 · P02 · K03

~~~markdown
3. **Compare and approve.** Use `investigate` for consecutive measurements. Test each proposed cause. A new check name or digest starts a baseline. On the exact tested clean checkout, verify the relevant external dependency versions, configuration and service state against the run record. If a material dependency is unknown or changed, withhold approval and follow step 4 before remeasurement. Review the proof, limits and caution. A filed failure without guidance needs a successor naming its ID before it can supply advice. For a text-only correction preserve the proof, observation time and both original day counts. Recheck the original deadlines at approval. Use `approve --expected ID` for a conclusive finding, including a failure with a specific caution. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. The [approval command](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L348-L378) receives only the head proof. The operator must independently resolve and check the comparison before approving the pair. Confirm `ready` and the approved ID on a fresh recall before delivery.
~~~

### E125

**R06 · Retain the packet gate and add the study check**

Before [279](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L279) · Applied [282](design/2026-12-21-tree-ring-repository-lessons-design.md#L282) · Findings C02 · P02

~~~markdown
| Validate | [handoff.py](../../lessons/experiments/handoff.py) and [recipient.py](../../lessons/experiments/recipient.py) | Accept only an exact `ready` result. Check the key, check name, ID, checkout, times, host, schema and actual byte count. Validate the entire pair within 6,000 UTF-8 bytes before selecting a field. The existing functions validate the packet. The study controller must also [reopen the assigned evidence](#verify-the-assigned-evidence) before selecting either field. Never forward the raw operator response. |
~~~

### E126

**R06 · Distinguish proof, host activation and provider receipt**

Before [285](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L285) · Applied [288–290](design/2026-12-21-tree-ring-repository-lessons-design.md#L288-L290) · Findings C02

~~~markdown
**Which receipt?** A trial’s `receipt` identifies proof bytes. A Global activation receipt describes plugin activation. A decision’s provider receipt records whether a particular request reached the provider. Neither of the latter two can validate a trial. A confirmed request can still have a suppressed answer.

The existing selector can lose counts after an exception. For the proposed study, `decide.py` tracks dispatch, provider receipt, inference and release separately under the same decision ID. At the [local provider](../../lessons/experiments/isolated.py), record receipt and the exact UTF-8 length of the evidence excerpt as soon as the expected request body is verified, before inference. Count invocation at model entry. Adapt [the timing probe](../../lessons/experiments/quote_timing.py) without modifying the archive. A request header alone cannot establish which evidence arrived. Preserve confirmed counts through later errors. If delivery is uncertain, record `unknown` and a null count, never an inferred zero. Store no prompt or response text.
~~~

### E127

**R06 · Assign one evidence check to the trusted study controller**

Before [294](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L294) · Applied [299–300](design/2026-12-21-tree-ring-repository-lessons-design.md#L299-L300) · Findings P02 · K03

~~~markdown
| `lesson-transfer/provenance.py` | New controller helper. [Verify the assigned evidence](#verify-the-assigned-evidence) before freezing lessons and on every evidence read. Return the checked fields or a hold. Reuse the byte and signal checks when the evaluator audits the frozen chain. Keep private locations and source files outside the reader process. |
| `lesson-transfer/decide.py` | Adapt [option rotation](../../lessons/experiments/selection.py) and the [isolated provider](../../lessons/experiments/isolated.py) to the blinded input. Invoke `provenance.py` for both sources and the frozen packet of the assigned condition. Verify the common observations before selecting fields. Log exposure separately. A selection cannot run a check. |
~~~

### E128

**R06 · Repeat the full chain check at all three gates**

Before [322](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L322) · Applied [328](design/2026-12-21-tree-ring-repository-lessons-design.md#L328) · Findings P02 · K03

~~~markdown
   For each evidence turn call [the packet gate](../../lessons/experiments/handoff.py) and [the assigned evidence check](#verify-the-assigned-evidence) at retrieval, immediately before dispatch and after the response. Each time require strict `ready`, a clean pinned base and reader host, the assigned store, key, check, applicable measured host, approved B ID, selected E ID, both revisions and both original deadlines. Compare the entire validated row across the three reads. A replacement on the same base fails the frozen-ID check even between turns. If the base changes, end the round. No-record turns access neither ledger nor source files.
~~~

### E129

**R06 · Label the decision field as a provider acknowledgement**

Before [326](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L326) · Applied [332](design/2026-12-21-tree-ring-repository-lessons-design.md#L332) · Findings C02

~~~markdown
   Each row in `decisions.jsonl` records input digest, proposal ID, condition (`team`, `solo` or `none`), rotation (0–2), ordered test IDs, decision ID, start and completion times, expected and observed lesson IDs and packet digests, reason, decision status, selected test ID or null, dispatch, receipt, evidence bytes, calls, token counts, elapsed milliseconds and release. Dispatch and release are Boolean. Here `receipt` is the provider acknowledgement for this decision, with value `confirmed`, `none` or `unknown`. Record the mapped test ID only for a released choice. Use null for inapplicable evidence IDs. A withheld decision keeps its original slot. A replacement ID can be logged as a hold but cannot supply evidence for that slot. Reject any scored choice from the wrong record. A missing row invalidates the comparison.
~~~

### E130

**R06 · Close the private inputs before any lesson is filed**

Before [339](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L339) · Applied [345](design/2026-12-21-tree-ring-repository-lessons-design.md#L345) · Findings P02 · D03 · K03

~~~markdown
   The operator verifies all three report → proof → draft chains and retains each original file digest independently at closure. Check E against its own completed repeats. Bind those closed historical files in the later controls. Only the fresh B reports refer to the completed controls digest. Each draft starts with `basis=unknown` and no cause. Keep closed drafts and proofs intact. Only the operator may prepare the filing copies and add a supported cause to a B copy under step 2. The measurement commands cannot file or approve advice.
~~~

### E131

**R06 · Specify who locates a source and exactly what must match**

Before [348](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L348) · Applied [354–364](design/2026-12-21-tree-ring-repository-lessons-design.md#L354-L364) · Findings C02 · P02 · K03 · D03

~~~markdown
- **Read by purpose.** Give the pair to the test selector, which may release only a test ID or abstain. A test choice recommends what to run. It cannot establish that the test failed on B. For a factual request about one revision, validate the whole packet first and then use the [direct field selector](../../lessons/experiments/quote_reader.py#L25-L90) for that period only. Return the exact attributed observation, or both labelled observations for an explicit comparison. If the time reference is unclear, ask which revision is meant. Do not let the selector write a new finding.

#### Verify the assigned evidence

The trusted operator checks each run before filing and each selected source before approval. The proposed controller repeats the applicable checks when freezing the two approved packets and at all three evidence gates. Use the following order.

1. **Start from the assignment.** The operator pins a private root, store identity and expected digests separately from the files under test. Before filing, use the run, condition, store, key and role. Attach the exact returned ID and neutral reference to that entry when recording. A single measurement can support multiple filings. Two stores can produce the same IDs. Require exactly one entry for the complete assignment. An ID or a reference alone is insufficient.
2. **Open only operator-selected files.** Verify the private lookup against its independently held digest. Resolve its relative members beneath the assigned owner-only root. Reject absolute paths, traversal, links, aliases, absent files and unstable reads. A declared shared E file may be referenced by both assignments. Never derive locations from packet text, candidates, agents or model output. Expose only the neutral reference to the reader.
3. **Check bytes before interpreting them.** For each role, reopen and hash the report, proof, draft, filing and required controls from stable file handles. Parse the exact bytes just hashed. Compare each SHA-256 with the operator’s original. Require the report hash to equal `proof.report` and the proof hash to equal `draft.receipt`, the filing’s `receipt` and, once available, that role’s returned `receipt`. Hash the validated `context` string as UTF-8 with no added newline. At freeze retain this digest per condition. At delivery require that frozen value. Never substitute reconstructed JSON or a replacement file’s own digest.
4. **Check identity and meaning.** Require the original plan and implementation digests, including dependencies. Match both `proof.probe` and `report.probe` to the planned probe. Compare key (`report.case`), check, full revision, tree, binary, applicable host or null and UTC observation instant across the records that carry them. Compare `proof.inputs` to the watched manifest measured at that source’s revision. Check the earlier tree through its pinned Git objects without switching away from B during delivery. For each stage, verify the closed controls and recompute the outcome from the required raw repeats. Match the derived result code to `report.observed`, `proof.measurement` and the returned `measurement`. Check `report.ok` and the filed outcome against that verdict. The returned `observed` is prose. Match it, the procedure, reference, explanation and attribution to the reviewed filing. Confirm the allowed draft edits and the observation ID. Neither matching bytes nor agreement between agents establishes cause.
5. **Fail closed.** Before freeze, any missing or inconsistent source stops preparation without selecting a proposal. For a frozen pair, check B and E even when quoting just one period. Before dispatch withhold evidence and make zero calls. After dispatch suppress the result and release no choice. Preserve the decision slot, reason and confirmed exposure. If delivery is uncertain retain `unknown` and null counts. Apply the [operator stop procedure](#3-connect-a-fixed-test-to-one-reviewed-result) to suspect evidence. A later successful read cannot release a discarded turn.
~~~

### E132

**R06 · Pass a private, condition-scoped source record**

Before [371](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L371) · Applied [387–389](design/2026-12-21-tree-ring-repository-lessons-design.md#L387-L389) · Findings P02 · K03

~~~markdown
These are proposed interfaces. The trusted operator creates a fresh owner-only directory for each run. The operator keeps the candidate, private records and an independent list of expected digests outside the decision process. Only the trusted controller can read the assigned stores. The model has no tools or access to the run files, checkouts or ledger. Use a trusted checkout of the base without the candidate. Use local configuration for approved paths to the base, host, model, executables, control code and per-condition stores. Do not supply a candidate path or outcome to `decide.py`.

The operator supplies `SOURCES` through that same read-only configuration. For each run, condition, store, key, role, trial ID and neutral reference, identify the assigned relative report, proof, draft, filing, stage and control members, their original digests, the measured input manifest and both deadlines. Pin the lookup digest and root outside it. Give the controller only the relevant teaching records and expected digests. Exclude proposal targets and future results. Keep this configuration and the model’s inputs separate.
~~~

### E133

**R06 · Bind the frozen lessons to the operator’s independent lookup**

Before [381](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L381) · Applied [399](design/2026-12-21-tree-ring-repository-lessons-design.md#L399) · Findings P02 · K03 · C02

~~~markdown
| Before choosing a proposal | Close `lessons.json` after both B approvals. Bind plan, predictions and controls. For each ledger bind both source IDs, report, proof, draft and filing digests, original deadlines, source references, check, probe, host, revision, conclusive outcome and its derivation. Include the expected packet digest per condition, a shared digest over the identical formatted facts before any explanation, and actual preparation costs. Verify the exact pair in each store using the [source check](#verify-the-assigned-evidence). Bind the independently held `SOURCES` digest. Exclude physical paths from the reader’s packet. Freeze the digest before naming a proposal. |
~~~

### E134

**R06 · Recheck assignments without exposing the private case**

Before [383](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L383) · Applied [401](design/2026-12-21-tree-ring-repository-lessons-design.md#L401) · Findings P02

~~~markdown
| Decisions | `decide.py --plan PLAN --lessons LESSONS --input INPUT --out DECISIONS` runs only after the operator verifies the three inputs against the held digests. The controller loads the assigned `SOURCES` configuration independently of the blinded input and checks it afresh for each evidence read. Write `decisions.jsonl` in the planned order. Require one row per proposal, condition and rotation. The operator closes and independently records its digest and time after all nine rows, before any candidate build or measurement. |
~~~

### E135

**R06 · Make substitutions, same-ID stores and retained exposure acceptance cases**

Before [408](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md#L408) · Applied [426–427](design/2026-12-21-tree-ring-repository-lessons-design.md#L426-L427) · Findings C02 · P02 · K03 · D03 · F04

~~~markdown
| Teaching pair | Reproduce the known writer edit in disposable ledgers with agreeing predictions. Require `basis=unknown` and no `why`. Verify the same failed `explicit` assertion and revision E, passing B result and B procedure in both conditions. Check both exact period quotes independently. A test choice must never be returned as a current observation. Reject filing E from B. Test a missing failure before proposal selection, loss of the comparison between turns and after dispatch, mismatched common text, 6,000 versus 6,001 packet bytes and 2,047 versus 2,048 formatted input tokens plus a reply token. Preserve the assigned slot and actual exposure. Require zero ledger reads in the no-record arm. |
| Proof verification | Before filing, demonstrate that the archived catalog link remains in the draft and only the operator’s copy cites the measured run. At freeze and each gate check a valid pair, then change each role in turn while leaving the approved IDs fixed. Remove or swap proofs and reports, change a probe, reformat a report, supply an activation or provider receipt, select the other store despite equal IDs, or replace a path with a link. Require the correct hold or suppression and preserved exposure. In separate new trials with consistent digests, reject a mismatched planned probe, result code, raw signal, tree or host. Run the unchanged case again. |
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) now has 20 of 41 observations resolved. Eight actions remain open, covering 21 observations. [R07](../review-fresh/consolidated_review_report.md#r07-specify-immutable-files-and-budget-accounting) concerns immutable records and budget accounting. This decision approves a design change only. It grants no deployment authority, establishes no transfer benefit and changes no production code.
