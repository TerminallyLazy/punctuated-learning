Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–419 after application)

**R03, R04 and R05 resolved on 22 December 2026** · All 30 edits accepted and applied

[Compare the changes](index.html) · [Intermediate copy](after-r04/2026-12-21-tree-ring-repository-lessons-design.md) · [Accepted copy](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Evidence and reproduction](checks/README.md)

## Two decisions applied in one batch

| Order | Accepted design choice | Verified change |
|---|---|---|
| 1 · R03 and R04 | Pause delivery before changing a check or attempting suspension. Keep the first measurement’s two deadlines through every rewording. Both are duties of the trusted local operator. | [15 edits, E88–E102](r03-r04.patch) produce the 398-line intermediate version. |
| 2 · R05 | Hold the two measured results constant. Allow only supported explanations to differ. The test selector may recommend a test. A factual read returns the requested period’s verified quotation. | [15 further edits, E103–E117](r05-after-r04.patch) produce the final 419 lines from that version. |

**Why R05 separates factual recall from test selection.** With the historical failure included, a local a0lite reader identified the failed `explicit` assertion in three of three menu orders. It also wrongly reported that assertion as failed on the restored base in all three. In a follow-up, it still missed “none failed” in all three orders when it saw only the restored result. The earlier failure alone cannot explain this error. The two [direct period quotations](checks/README.md#what-the-direct-reader-returned) were correct. This was one familiar example. The revised experiment asks whether a team produces a more useful interpretation of the same evidence. It does not test whether a team discovers better evidence. No unfamiliar proposal was scored here.

**Disposition.** The author accepted all five **PROPOSE FIX** recommendations, covering four Major findings and one Nit. No finding was contested, escalated, declined or left unresolved in this batch. The [30 replacements](changes.csv) comprise nine for R03 (E88–E96), six for R04 (E97–E102) and fifteen for R05 (E103–E117). The [combined patch](r03-r05.patch) was applied once to the [383-line input](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md). The result is byte-identical to the reviewed copy and to the two stages applied in order. All 346 lines outside the 37 replaced source lines remain unchanged. The decision covers the design only. Tree Ring, a0lite, installed lessons and deployment authority are unchanged.

The reviewers read the [362-line snapshot](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). R01 and R02 were [applied first](../review-r/goldfish_review_report.md). Each finding below gives the corresponding scope in the preserved 383-line input and the original source lines. Descriptions reproduce the review matrix. Rationale quotations reproduce the source reports. Shared changes are written once under their edit numbers.

## Prioritized Findings & AI Suggestions

### C03 · R03 · How to contain a failed suspension [`egm-comprehension`] - Severity: Major

* **Affected Scope:** [109](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L109) (When can a teammate use a lesson?) · [195](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L195) (2. Isolate the feature and define a valid attempt) · [236](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L236) (3. Connect a fixed test to one reviewed result) · [255](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L255) (4. Keep the operating instructions consistent) · [379](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L379) (7. Verify and roll back)
* **Reviewed version:** [109](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L109) · [195](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L195) · [222](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L222) · [241](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L241) · [358](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L358)
* **Discrepancy Description:** There is no concrete containment step for a failed suspension while another read can still succeed.
* **Rationale:** [Stage 6 · C03](../review-fresh/comprehension_report.md#L17)

  > The operator must pause delivery for one key before suspension and keep it disabled if suspension fails. I could follow the successful `suspend` and `recall` sequence, but I could not identify what blocks another read while the ledger might still return `ready`. The rollback section describes ending sessions and stopping the whole companion. Specify whether that is also the fallback here or whether a separate operator procedure or control pauses the affected key. This distinction matters because an unrelated eligible lesson is supposed to remain usable.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [stop transaction](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L375) requires the expected current ID. In the [disposable run](checks/containment.json), the failed stop left the live read at `ready`. The fixture’s separate pause blocked release. It denied delivery on restart, rejected nine invalid confirmations and resumed only a separately checked key. The operator has to control every path that can send a lesson. Where isolation is uncertain, closing all delivery is the only defensible fallback for this pilot. A local process with the same account can bypass that procedure.
* ***Accepted Edit:***
  * **Location:** [E88](#e88) · [E90](#e90) · [E92](#e92) · [E93](#e93) · [E94](#e94) · [E95](#e95) · [E96](#e96)
  * **Change:** Pause affected readers and forwarding before attempting suspension. Require the exact stop response. Document global fallback, startup, stale work, independent reopening and the acceptance tests. The linked blocks give the exact text.

### D01 · R03 · Changing an external check need not invalidate a ready record [`egm-design`] - Severity: Major

* **Affected Scope:** [31](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L31) (Goals) · [74](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L74) (Components and interfaces) · [103](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L103) (When can a teammate use a lesson?) · [109–113](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L109-L113) (When can a teammate use a lesson?) · [126](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L126) (When the team interrupts routine work)
* **Reviewed version:** [31](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L31) · [74](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L74) · [103](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L103) · [109–113](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L109-L113) · [126](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L126)
* **Discrepancy Description:** An external test can change while the prior approved entry still reads ready.
* **Rationale:** [Stage 7 · D01](../review-fresh/critic_report.md#L7)

  > Lines 31, 74, 103, 109–113 and 126 describe a new baseline when a check changes. [Recall checks the checkout](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L181-L219). The [external check implementation](../lessons/experiments/boundary.py#L92-L101) can change independently. Comparing stored probe digests only works once a new observation exists. Until then the original may remain live, including after a failed retest.
  >
  > Bring the [operator’s stop triggers](../lessons/operator.md#L61-L73) into the feature description. Pause and confirm suspension **before** changing the test or starting a risky retest. State what happens when an external dependency changes or cannot be verified.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The stored fingerprint describes a past run. The [checkout check](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L181-L219) cannot verify an external fixture. Changing the fixture left Git and the full ready response unchanged in the [rehearsal](checks/containment.json). The independent delivery check also refused an unavailable fixture. After suspension a later measurement with a new probe produced `different_check`. That distinction matters for the team’s history because the new result starts a baseline.
* ***Accepted Edit:***
  * **Location:** [E88](#e88) · [E89](#e89) · [E90](#e90) · [E91](#e91) · [E92](#e92) · [E93](#e93) · [E94](#e94) · [E95](#e95) · [E96](#e96)
  * **Change:** Check external versions and service state before use. Treat changes or unknowns as reasons to withhold. Require confirmation before a planned change or risky retest. The linked blocks give the exact text.

### D02 · R04 · A longer window can reopen an old measurement [`egm-design`] - Severity: Major

* **Affected Scope:** [87](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L87) (What earns a ring) · [92](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L92) (What earns a ring) · [97](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L97) (What earns a ring)
* **Reviewed version:** [87](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L87) · [92](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L92) · [97](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L97)
* **Discrepancy Description:** A changed window on a successor can extend the life of the same measurement.
* **Rationale:** [Stage 7 · D02](../review-fresh/critic_report.md#L13)

  > Lines 87, 92 and 97 conflate an exact retry with a successor using the same proof. The [proof fields](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L130-L177) omit the windows. [Trial identity](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L175-L204) includes the trial. The [record](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L291-L336) and [approval](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L389-L416) checks protect a committed cutoff, but an elapsed review date alone does not impose the original window on a different entry.
  >
  > Make policy changes prospective. Keep a measurement’s original absolute deadlines across rewording or refiling. Require a new measurement after a deadline. Say explicitly whether this is an operator duty or a storage invariant. Test both an exact retry and a changed successor.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** [Deadline calculations](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L279-L284) use each trial’s day counts. The [real companion](checks/deadlines.json) preserved the exact retry and eligible wording correction. Deliberately bypassing the proposed operator rule made the same proof eligible again on a 31-day-old measurement and, separately, after pruning an expired body. Both required new approvals. A committed cutoff still blocked a different successor using old evidence. Preserving the first dates outside the editable filing copy closes the procedural gap for one trusted operator. Enforcement by the storage engine remains unimplemented.
* ***Accepted Edit:***
  * **Location:** [E97](#e97) · [E98](#e98) · [E99](#e99) · [E100](#e100) · [E101](#e101) · [E102](#e102)
  * **Change:** Preserve the first absolute deadlines and proof across every filing of the same measurement. Apply new defaults prospectively. Require a fresh run when the dates cannot be verified or a deadline has passed. The linked blocks give the exact text.

### C01 · R05 · How the teaching result reaches the next reader [`egm-comprehension`] - Severity: Major

* **Affected Scope:** [81–88](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L81-L88) (What earns a ring) · [297–301](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L297-L301) (6. Test whether the next agent chooses a better check) · [310–315](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L310-L315) (6. Test whether the next agent chooses a better check) · [347–348](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L347-L348) (Round files and commands)
* **Reviewed version:** [81–88](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L81-L88) · [283–285](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L283-L285) · [327](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L327)
* **Discrepancy Description:** How the failure on a teaching edit reaches a reader of the restored base is unspecified.
* **Rationale:** [Stage 6 · C01](../review-fresh/comprehension_report.md#L9)

  > The controlled explanation applies only to the teaching edit. The operator then returns to the clean base, measures again and approves a finding whose current fields are the only ones the next reader sees. The document does not explain how to carry the edit-specific finding into that successful base record or whether to file the teaching failure as a comparison. For example, if the explicit-name check fails only on the edit, I cannot tell what the team reader would learn about that failure from the restored base’s `observed`, `tried` and `why` fields. Two operators could deliver materially different evidence while following the procedure.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [known writer replay](checks/pair.json) rejected a filing for the child E on its parent B. Staging on E, filing on E, then approving the B head with `--contrast` produced a validated pair in both ledgers. The first-run clocks still apply. The paired reader identified the earlier failure and the unknown cause in every rotation but also misattributed the failure to B in every rotation. The [follow-up](checks/scope.json) separates model answers from period-specific verbatim quotes. In a [separate rehearsal](checks/release.json) a newly approved head lacking the selected comparison still read `ready`. The fixture blocked the replacement and suppressed an in-flight choice without erasing the receipt. For the transfer study I recommend holding the facts constant and varying only supported interpretation. This narrows the claim to the value of interpretation given the same evidence. The no-record arm remains available. The author approved this evidence rule for the first transfer study.
* ***Accepted Edit:***
  * **Location:** [E103](#e103) · [E104](#e104) · [E105](#e105) · [E106](#e106) · [E107](#e107) · [E108](#e108) · [E109](#e109) · [E110](#e110) · [E111](#e111) · [E112](#e112) · [E113](#e113) · [E114](#e114) · [E115](#e115) · [E116](#e116) · [E117](#e117)
  * **Change:** Stage a historical observation at the edit. Use separate ledgers to attach it to both reviewed base results. Keep the same facts and omit unsupported explanations. Select by period for factual reads. Withhold any incomplete or oversized pair during the study. The linked blocks give the exact text.

### F05 · R03 · Move the dependency warning to the decision [`egm-style`] - Severity: Nit

* **Affected Scope:** [115](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L115) (When can a teammate use a lesson?)
* **Reviewed version:** [115](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L115)
* **Discrepancy Description:** The external dependency warning is separated from the eligibility decision.
* **Rationale:** [Stage 7 · F05](../review-fresh/critic_report.md#L57)

  > Line 115 names a limit of Git checks. Place the warning beside line 103 and say when the operator must withhold guidance and recheck a material dependency. Overlaps D01.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The limitation affects the decision to use the lesson. A reader should see it before interpreting `ready`. Putting the external check beside the delivery rule also identifies when to follow the recovery procedure. The [reproduction](checks/containment.json) demonstrates the consequence with unchanged source.
* ***Accepted Edit:***
  * **Location:** [E89](#e89) · [E91](#e91) · [E94](#e94) · [E96](#e96)
  * **Change:** Move the Git limitation to the eligibility rule. Give its operational consequence there and test it. The linked blocks give the exact text.

## Exact replacements

The source ranges refer to the preserved input through R02. The middle ranges show where each operational change appears after R03 and R04 alone. The applied ranges refer to the accepted copy through R05. All ranges are inclusive. The original recommendation labels below the findings record what the author accepted.

| Artifact | SHA-256 |
|---|---|
| [Before · 383 lines](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md) | `f9dfe244e2272cae3a4f53f6b7fc495178241b397922bc9052b26894f06087f1` |
| [Stage 1](after-r04/2026-12-21-tree-ring-repository-lessons-design.md) | `9e6dcb9fd76d888d6863a2b73fdbf696def23ad7dba7f0393dbff28b2be755ec` |
| [Applied · 419 lines](design/2026-12-21-tree-ring-repository-lessons-design.md) | `33f8587c3102cb25fa0b6cfe1b7ef4ab6e307cb7f5eb4009cdb5a59d78bf9bdf` |
| [R03 and R04 patch](r03-r04.patch) | `adf5af38ef3d5a423df0ea12fa51633d7839b98a4d0786b03fcdeca26d356656` |
| [R05 following R04](r05-after-r04.patch) | `a2964a90f85bb077077338659064036da091756e8e9c39581911088a6f47c0a2` |
| [Combined patch](r03-r05.patch) | `0d5cb699de23bc64c86ba7a56a1ab7d94ab7f4d227683eff35ca13f12d150c6e` |

## Stage 1 · Containment and deadlines

### E88

**R03 · State when to block advice and when other keys may resume**

Before [31–32](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L31-L32) · Stage 1 [31–32](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L31-L32) · Applied [31–32](design/2026-12-21-tree-ring-repository-lessons-design.md#L31-L32) · Findings D01 · C03

~~~markdown
| Know when advice no longer applies | Withhold guidance on an untested revision or mismatched host. A changed file calls for a recheck. Before changing a check or running a risky retest, block delivery and confirm suspension of its current result. A changed check starts a new baseline. Only opposite conclusive outcomes from the same version of a check establish a reversal. A setup error supplies no result. |
| Recover safely after a stop | Restart, roll back the checkout and try to resubmit old evidence after a fresh approval. The stopped advice must remain unavailable. An unrelated key may remain usable only if delivery is isolated and that key passes its own checks. Otherwise pause all delivery until containment is confirmed. |
~~~

### E89

**R03 · Put the dependency decision beside the readiness check**

Before [103](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L103) · Stage 1 [105–107](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L105-L107) · Applied [105–107](design/2026-12-21-tree-ring-repository-lessons-design.md#L105-L107) · Findings D01 · F05

~~~markdown
A live answer requires `ready` and an operator check of the actual dependencies. Git cannot establish the state of an external test, configuration or service. Compare the current check name, implementation and material dependencies with the approved run before use. If a dependency has changed or cannot be verified, withhold the answer and follow [containment and recovery](#3-connect-a-fixed-test-to-one-reviewed-result). A stored probe digest identifies the measured version. Recall cannot detect an external replacement by itself.

The ledger checks the latest attempt’s approval, deadlines and selected history in one snapshot. It tests **the head** against the clean live commit, watched files, modes, absences and applicable host. The [recipient](../../lessons/experiments/recipient.py) checks the returned fields, IDs, ordering, live identity and byte count. It relies on the ledger for the earlier record’s probe identity, stop and stored deadlines. Errors, malformed responses and conflicting reads withhold the answer.
~~~

### E90

**R03 · Pause readers before a suspect change**

Before [109](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L109) · Stage 1 [113](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L113) · Applied [113](design/2026-12-21-tree-ring-repository-lessons-design.md#L113) · Findings C03 · D01

~~~markdown
| A contradiction, safety concern, unverified dependency, planned check change or risky retest | Stop new deliveries, end affected sessions and discard outstanding responses. If you cannot isolate every affected key, pause all local lesson delivery. Suspend the expected head before proceeding. | Confirm the same key and ID, `suspended`, empty `context` and zero `used_bytes` on a fresh operator read. On any error or mismatch, keep the pause in force. A failed command can leave an entry `ready`. |
~~~

### E91

**R03 · Move the Git warning into the live-use decision**

Before [115](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L115) · Stage 1 [119](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L119) · Applied [119](design/2026-12-21-tree-ring-repository-lessons-design.md#L119) · Findings D01 · F05

~~~markdown
The first build [accepted a pre-stop result after a fresh approval](../../lessons/results/cutoff.json). Format 2 keeps the latest stop time per lesson independently of expiring text. It checks measurement time on both record and approval. The replay then kept the fresh finding current. This protection assumes a trusted local clock, operator and ledger.
~~~

### E92

**R03 · Apply containment to changes in the checks themselves**

Before [126](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L126) · Stage 1 [130](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L130) · Applied [130](design/2026-12-21-tree-ring-repository-lessons-design.md#L130) · Findings D01 · C03

~~~markdown
Between reviews, agents collect candidate findings while the deployed model, instructions and required checks stay fixed. Recheck ordinary changes when requested. Open a short [team investigation](../../lessons/team_round.md) when a contradiction, missed failure or disagreement could change the next action. For suspect advice, a planned change to a check or a risky retest, first [pause delivery and confirm the stop](#when-can-a-teammate-use-a-lesson). Discard affected work already in progress. A test run alone cannot suspend advice.
~~~

### E93

**R03 · Keep the operator pause independent of the ledger write**

Before [195](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L195) · Stage 1 [199](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L199) · Applied [201](design/2026-12-21-tree-ring-repository-lessons-design.md#L201) · Findings C03 · D01

~~~markdown
- Store a stop and its cutoff together. Reject a new entry or approval measured at or before that cutoff. Never lower the cutoff when the clock moves backward. The operator pauses delivery before requesting a stop. Keep the pause in force after a failed request even if the ledger still reports `ready`. [Capture](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py) stamps the observation after the check. Suspension preserves the entry ID. The operator must discard a run that overlaps the stop even when its timestamp is later. The ledger cannot prove when the run began.
~~~

### E94

**R03 · Define who stops readers, how to confirm and how to reopen**

Before [236](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L236) · Stage 1 [243–249](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L243-L249) · Applied [245–251](design/2026-12-21-tree-ring-repository-lessons-design.md#L245-L251) · Findings C03 · D01 · F05

~~~markdown
4. **Contain and recover.** The trusted operator must stop sending lessons before a check change or risky retest. Apply the same pause immediately for suspect results or unverified material dependencies. Stop affected readers and forwarding processes, close sessions that received the lesson, cancel queued work and suppress in-flight answers. Include every key and store using that dependency. For a first capture with no existing advice, keep the key closed until its first approval. If a previously known head disappears, treat that as an unresolved incident. Record the affected stores, keys, expected IDs and pause in the private incident notes. Across a restart, begin closed and reconcile open incidents before use. Already delivered bytes cannot be recalled.

   **If isolation is uncertain, stop all local lesson delivery.** Keep only the operator’s diagnostic access. The operator controls access to the private stores, including direct CLI output, `show`, `ask`, cached answers and study dispatch. This is an operating procedure. No CLI flag enforces the pause. Where these paths cannot be controlled, keep the companion offline for teammates.

   **Confirm each existing head’s stop.** With the common checkout, store and host options above, run `suspend --lesson KEY --expected ID --by ACTOR --reason REASON` with `safety`, `recheck`, `changed-check` or `failed-setup`. Run `recall --lesson KEY` afresh even on a dirty tree. Require the [exact stop result](#when-can-a-teammate-use-a-lesson). A rejected command, stale ID, error or ambiguous response leaves delivery paused. Inspect the actual head privately and reconcile any intervening write. If a stop is already committed, verify its recorded details and original cutoff. An identical retry preserves that cutoff. A different actor or reason cannot replace it. Otherwise repeat containment against the verified head. Never treat an empty packet or a missing key as proof of suspension. Do not begin the planned change or risky retest while the stop is unconfirmed.

   **Reopen deliberately.** After confirmation, recheck unaffected keys independently before resuming them. Keep each affected key paused through checkout rollback, a failed setup and a return to the old dependency. Discard work started before confirmation. Restart at step 1 with a fresh directory and a measurement strictly after the cutoff. Recheck the dependency and follow steps 2–3. Resume that key only after explicit approval and fresh strict recall of the new ID on the tested checkout and host. Record the resolution. Never retry an old approval to recover.
~~~

### E95

**R03 · Document the fallback when a single key cannot be isolated**

Before [255](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L255) · Stage 1 [268](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L268) · Applied [270](design/2026-12-21-tree-ring-repository-lessons-design.md#L270) · Findings C03 · D01

~~~markdown
**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Document how to locate the run report and check the proof, add a caution before filing, and verify external dependencies. Identify the trusted account, retention schedule and duties for copies. Show single-key recapture with a store when a full listing fails. In `scripts/repository_lessons/AGENTS.md` limit stored-key lookup to predecessor identification. Permit the runner to validate zero context and compare the ID and status transiently across measurement. Record only the predecessor ID in the trial. Keep lesson text, status and other lookup metadata out of run files and logs. Show how to stop affected sessions, block all delivery when isolation fails, confirm suspension and reconcile a rejected stop. Include the fresh read, discard and reopening rules from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.
~~~

### E96

**R03 · Test external changes, failed suspension and restart**

Before [369](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L369) · Stage 1 [383–384](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L383-L384) · Applied [403–404](design/2026-12-21-tree-ring-repository-lessons-design.md#L403-L404) · Findings C03 · D01 · F05

~~~markdown
| Source and host changes | Test comments, dirty files, new paths, renames, divergent history and a changed check. Recreate the [old continuity watch list](../../lessons/experiments/stress.py) only in an isolated fixture. With only the omitted writer changed on a clean descendant, require strict `recheck_revision` with zero bytes. In this fixture alone compare the offline override’s `unchanged_inputs`. Repeat from the base with the current writer watch and require `changed_inputs`. The [historical host comparison](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) at [`65494a6`](../../lessons/results/replay.json) should reach the provider on 0.10.1 and fail before contact on 0.11.3. Test the amended plugin separately against the two study hosts. |
| Containment | In a disposable run change only an external check. Show that the old entry can remain `ready` while operator delivery is blocked. Repeat with the dependency unavailable. Attempt suspension with a wrong ID. Require zero new deliveries, no risky retest and continued closure across restart. Verify a correct stop by key, ID, status, empty text and zero bytes. Repeat the stop with the same actor and reason, then with a different reason. Require an unchanged cutoff and rejection of the conflicting request. Revalidate an unrelated key and resume it separately. Require a fresh result and new approval for the affected key. A changed probe starts a new baseline. |
~~~

### E97

**R04 · Distinguish a retry from a different trial using the same proof**

Before [87](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L87) · Stage 1 [87](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L87) · Applied [87](design/2026-12-21-tree-ring-repository-lessons-design.md#L87) · Findings D02

~~~markdown
- **Previous attempt.** `record --proof` takes the trial on standard input. Its predecessor must match the latest ID for that lesson. A competing writer must inspect the intervening attempt. A new entry immediately withholds older advice while review is pending. An exact retry of the retained current entry preserves its ID and deadlines. Rewording a trial or changing its windows can create a new ID even with identical proof. The operator must enforce the first measurement’s deadlines.
~~~

### E98

**R04 · Fix both deadlines at measurement time**

Before [92](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L92) · Stage 1 [92–94](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L92-L94) · Applied [92–94](design/2026-12-21-tree-ring-repository-lessons-design.md#L92-L94) · Findings D02

~~~markdown
**Storage and retention.** Write only material a teammate can verify. The pilot defaults are 30 days to review and 90 days to expiry. Changes to these defaults apply only to new measurements. Their effect on work has yet to be measured.

**One measurement keeps its original dates.** When a measurement is first made, keep its run reference, proof digest, UTC observation time, original day counts and absolute review and expiry times with the private run record. Compute both dates from the observation time. Keep this record separate from editable filing copies. A read, import, new ID, rewording or approval cannot restart either clock. If earlier withdrawal is needed, stop or withdraw the lesson. A new policy alone cannot make old evidence current.
~~~

### E99

**R04 · Retain the original schedule with the measurement evidence**

Before [97–98](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L97-L98) · Stage 1 [99–100](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L99-L100) · Applied [99–100](design/2026-12-21-tree-ring-repository-lessons-design.md#L99-L100) · Findings D02

~~~markdown
| Trial body and review | The operator’s [owner-only store](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) binds `repository-lessons.sqlite` to one worktree outside both checkouts. Keep measurement and filing times distinct. | At review due, withhold evidence. At expiry, the body can be removed with `prune --apply`. The ledger evaluates the windows on that trial. The operator checks both dates against the original schedule for the measurement. `withdraw` removes series contents sooner. Preserve minimal identifiers and stop cutoffs while the ledger exists. |
| Reports, proofs, original schedules and trial drafts | The operator keeps each run in its own private directory outside both checkouts. Record a responsible owner and deletion date for originals and copies. | Before deleting required proof, stop dependent delivery and exclude disputed or unverifiable history from new approvals. |
~~~

### E100

**R04 · Name the boundary of storage enforcement**

Before [196](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L196) · Stage 1 [200–201](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L200-L201) · Applied [202–203](design/2026-12-21-tree-ring-repository-lessons-design.md#L202-L203) · Findings D02

~~~markdown
- Read the head, immediate predecessor and selected comparison in one snapshot. Never search backward for a deliverable answer. Apply review and expiry at the exact deadline, including for the selected comparison. Allow review in 1–90 days and later expiry within 365 days. Start the pilot at 30 and 90 days.
- The [proof fields](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L130-L177) omit review and retention days. A [successor](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L291-L336) can carry different windows. Format 2 protects committed cutoffs and exact retries. Checking the original deadlines across different filings of one measurement is a trusted operator duty.
~~~

### E101

**R04 · Compare the first schedule before filing, approving and releasing**

Before [234–235](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L234-L235) · Stage 1 [239–242](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L239-L242) · Applied [241–244](design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L244) · Findings D02

~~~markdown
2. **Inspect, prepare and record.** Verify the report digest against `proof.json` and the proof digest against `trial.json`. Check the original dates as described below, then verify the controls, binary, probe, tested commit and actual host. The CLI checks the proof against the trial and Git manifest. It never reopens the report. Replace any catalog citation with the [measured run](#what-earns-a-ring) and label the cause. For a failure intended for approval add a specific caution to the draft **before** `record --proof`. For example, keep the explicit-name check when only inferred names pass. Leave inconclusive trials without guidance. Record the finished trial on standard input. The measured revision must belong to the current history and can be an ancestor. Read back the returned ID with `recall --lesson KEY` and confirm the expected hold.

   **Check both clocks before filing, at approval and before delivery.** Match each source, including a selected comparison, to its first run and proof. Verify the original UTC review and expiry times against `observed_at` plus the original review and retention days respectively. Reject changed dates even before either deadline. At or after either deadline, withhold the evidence and require a new measurement. If the original schedule or identity is missing, inconsistent or unverifiable, do the same. This also applies after pruning, copying or changing the citation. A new proof file or timestamp alone cannot establish a new run. A stop or changed input also requires a fresh measurement. For an already approved mismatch follow step 4.
3. **Compare and approve.** Use `investigate` for consecutive measurements. Test each proposed cause. A new check name or digest starts a baseline. On the exact tested clean checkout, verify the relevant external dependency versions, configuration and service state against the run record. If a material dependency is unknown or changed, withhold approval and follow step 4 before remeasurement. Review the proof, limits and caution. A filed failure without guidance needs a successor naming its ID before it can supply advice. For a text-only correction preserve the proof, observation time and both original day counts. Recheck the original deadlines at approval. Use `approve --expected ID` for a conclusive finding, including a failure with a specific caution. The optional `--contrast` must identify an earlier, still valid, opposite outcome of the same check. Approval covers its historical use only. Confirm `ready` and the approved ID on a fresh recall before delivery.
~~~

### E102

**R04 · Rehearse due, expired and pruned observations separately**

Before [367](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L367) · Stage 1 [380–381](after-r04/2026-12-21-tree-ring-repository-lessons-design.md#L380-L381) · Applied [400–401](design/2026-12-21-tree-ring-repository-lessons-design.md#L400-L401) · Findings D02

~~~markdown
| Storage and time | Test fresh initialization, wrong checkout, private path aliases, concurrent successors, exact retry, review deadline, expiry, missing comparison, withdrawal and clock rollback. In every hold assert zero usable bytes. On an idle disposable ledger with two expired bodies and no new expiries, preview twice, apply once and preview again. Expect counts 2, 2, 2 and 0. Neither history nor recall may expose expired text. Verify both IDs survive and an unrelated approved result stays usable. |
| Original deadlines | On an eligible rewording require a different ID, the original dates and fresh approval. Test an extended review window and a retention-only change before either deadline. At the exact review and expiry times refuse reuse. In disposable stores compare the raw command with the operator rule on a 31-day-old proof first due at 30 days and on expired proof after pruning. The operator must refuse a longer window or a missing original schedule, even if a separately approved successor could read `ready`. Verify an exact retry, a committed cutoff and a genuinely fresh run under new defaults separately. |
~~~

## Stage 2 · Evidence for the next reader

### E103

**R05 · Separate ordinary recall from the study’s required comparison**

Before [88](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L88) · Applied [88](design/2026-12-21-tree-ring-repository-lessons-design.md#L88) · Findings C01

~~~markdown
- **Historical comparison.** At approval, `--contrast` names one retained observation by its distinct ID. It may predate the immediate predecessor. The [ledger and core](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) require the same lesson, check name and probe digest with opposite conclusive outcomes. The earlier observation and filing times must each be no later than their counterparts on the head. The earlier entry must pass its own clock, suspension, review and expiry checks. The head’s approval authorizes this historical use. The earlier observation does not require a separate approval as live advice. Preserve its own revision and host even when they differ from today’s. Only the head supplies guidance. A historical comparison remains optional for ordinary recall. The [transfer study](#6-test-whether-the-next-agent-chooses-a-better-check) requires a specific earlier failure in both evidence conditions.
~~~

### E104

**R05 · Make a failed check visible when no cause is supported**

Before [129–130](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L129-L130) · Applied [133–136](design/2026-12-21-tree-ring-repository-lessons-design.md#L133-L136) · Findings C01

~~~markdown
2. The operator runs `measure.py teach` without a future proposal. Test the base, edit and restoration, then measure the restored base again for review. Keep the failed assertion with its own revision. In both lessons pair the fresh base success with the same measured failure. Record a cause only if the controlled edit distinguishes the claims. Leave it unknown otherwise.
3. Remove the teacher. Give fresh a0lite readers the same unfamiliar proposal with a team lesson, a solo lesson or no record. Both lessons show the same results and procedure. Only an explanation supported for that edit may differ. Compare first choices against independent measurements, [one proposal at a time](#how-to-score-a-proposal). Report holds, stale disclosures, time and costs separately. The transfer test remains open.

**Example with no established cause.** The named-project check failed on the teaching edit and passed again on the restored base. A reader should be able to identify both results and their revisions even when team and solo predicted the same outcome. Neither the failure alone nor agreement explains why it happened.
~~~

### E105

**R05 · Assign validation to the reader and draft preparation to teaching**

Before [279–280](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L279-L280) · Applied [294–295](design/2026-12-21-tree-ring-repository-lessons-design.md#L294-L295) · Findings C01

~~~markdown
| `lesson-transfer/decide.py` | Adapt [option rotation](../../lessons/experiments/selection.py) and the [isolated provider](../../lessons/experiments/isolated.py) to the blinded input. Check both source identities and the frozen packet for the assigned condition. Verify the common observations before selecting fields. Log exposure separately. A selection cannot run a check. |
| `lesson-transfer/measure.py` | `teach` checks the frozen plan and predictions, runs controls and prepares one historical draft plus two current drafts for an eligible round. `candidate` checks the private case and nine sealed decisions, then measures the base and proposal. Both use one versioned implementation of the [controls](../../lessons/experiments/boundary.py), independent Finder assertions below and [repeat rules](../../lessons/experiments/selection_oracle.py) on trusted disposable checkouts. Include the instrument and its dependencies in the probe digest. A check change requires fresh baselines on teaching and decision fixtures. |
~~~

### E106

**R05 · Test compulsory evidence and time-specific results**

Before [282](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L282) · Applied [297](design/2026-12-21-tree-ring-repository-lessons-design.md#L297) · Findings C01

~~~markdown
| `lesson-transfer/test_transfer.py` | Run teaching with four predictions and no proposal. Verify the fourth measurement, historical draft, both current drafts and cleanup after success and failure. Test no eligible edit failure, filing from the wrong revision, a missing, swapped or overdue comparison, unequal observations, an unknown cause and a complete pair beyond each size limit. Before the first build in each phase, reject a mixed command, changed plan, wrong edit or restoration, missing prediction, altered digest, unsealed log or eight decisions. Require the same probe in both phases. Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test reply without proof, link-only failure in both repeats and a separate failed fixture. |
~~~

### E107

**R05 · Match the failed assertion to the actual evidence key**

Before [292](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L292) · Applied [307–309](design/2026-12-21-tree-ring-repository-lessons-design.md#L307-L309) · Findings C01

~~~markdown
Measure `plugin_0101` and `plugin_0190` independently on their pinned hosts. Use the [research host probe](../../lessons/experiments/intervention_host.py) through the boundary runner. A Global receipt is an activation record. It cannot establish that a specific note was retrieved. For each host retain the completed reply, active layer and receipt signals. A reply without Global proof passes only that host’s reply component. A recognized pre-contact failure fails its reply and proof components. An unrecognized error or disagreement between the layer and receipt is unresolved.

**Eligibility for teaching.** Require the same assertion to fail conclusively in both E repeats for the planned evidence key. Here B is the clean base and E is the teaching edit. The assertion must pass twice on B, on restoration and in the fresh approval measurement. Keep every confirmed failure in the controls. An old-host-only failure cannot supply the required opposite outcome for `plugin_0190`. A reply failure must be attributable to the evidence key’s own host. If that key did not fail, report the attempt and end preparation before choosing a proposal. Do not switch keys or invent a contrast.
~~~

### E108

**R05 · Keep the four measurements and review the same failure twice**

Before [297–298](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L297-L298) · Applied [314–315](design/2026-12-21-tree-ring-repository-lessons-design.md#L314-L315) · Findings C01

~~~markdown
2. **Measure before selecting a proposal.** Run `teach` on B, E and restored B in that order. Run every assertion twice per stage with fresh fixtures. Require conclusive agreement for each pair and all passes on B and restoration. Share those results across conditions. While on E, stage the measured failure as described below. Keep it private until all four stages have completed. Within each condition, compare both complete predictions with those three stages. Only a sole match with a distinguishing failure and verified edit can support a cause, limited to that edit. If both or neither match, or the predictions are indistinguishable, use `basis=unknown` and omit the explanation. Keep equivalent lessons. Never choose an explanation by vote.
3. **Approve two comparisons.** While still on B, `teach` runs every assertion twice more for approval. Require two fresh passes per assertion. Use that measurement for both current drafts. Keep E’s failure and identity separate. Preserve any hold, missing control, failed setup or budget overrun and stop the round. The operator follows the [filing sequence](#filing-the-teaching-pair) below for both conditions. Require two approved B heads, each with its designated E comparison. Freeze both packets and verify the common facts. Without both pairs, stop before naming a proposal. Only then select the next eligible unfamiliar Tree Ring proposal in that family on B. Exclude teaching edits and known replays. Record exclusions before scoring. Commit privately to the target before choices. Give all conditions the same description and menu. Only the two evidence conditions receive reviewed fields. A change to the planned base ends the round and requires fresh measurements, approval and a new plan.
~~~

### E109

**R05 · Fix the complete evidence shown to a new reader**

Before [299](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L299) · Applied [316–320](design/2026-12-21-tree-ring-repository-lessons-design.md#L316-L320) · Findings C01

~~~markdown
4. **Collect decisions before outcomes.** Use fresh readers with team evidence, solo evidence and no record. Use three cyclic menu rotations. The plan cycles condition order from team, solo, none to solo, none, team to none, team, solo. In rotation 0, 1 or 2 shift the three test IDs left by that many places before assigning A, B and C. Count the formatted input and one selection token against 2,048 tokens. Give the model the same proposal description and menu for each matched rotation. Show the pair below in both evidence conditions. No-record turns make no ledger read. Never substitute a different lesson or condition.

   **Hold the facts constant.** Show B’s current `observed` and `tried`, then E’s historical `observed`. For each observation include its role, full revision, observation time, applicable host and condition-neutral run reference. Use the same fixed test IDs and verbatim observations in both lessons. Compare these common fields byte for byte in the same order before adding a cause. Keep ledger IDs, proof digests and the mapping to the source files with the controller. Do not expose author or condition labels, hidden targets, raw packets, earlier advice or a historical explanation.

   **Keep the reason separate.** Only a reviewed `controlled_test` explanation supported by step 2 may follow the facts. Label it as applying to E alone. Otherwise state “Cause for that edit unknown” and omit `why`. Do not infer a cause from failure or add new observations in the explanation. Retain identical lessons. Only B can supply current guidance. Either source can block release of the pair.
~~~

### E110

**R05 · Withhold the whole selection when either source is lost**

Before [301](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L301) · Applied [322–324](design/2026-12-21-tree-ring-repository-lessons-design.md#L322-L324) · Findings C01

~~~markdown
   For each evidence turn, use [the validation gate](../../lessons/experiments/handoff.py) at retrieval, immediately before dispatch and after the response. Require strict `ready`, the clean pinned base and reader host, assigned store, key, check and applicable measured host. Verify the approved B ID, designated E ID, both revisions and original deadlines, and SHA-256 of the exact validated `context` bytes for the condition. Match each source’s receipt to its frozen proof and check that proof’s probe against the plan. Compare the whole validated row across reads within a turn. A new valid head between turns must fail the frozen-ID test even on the same base. If the base changes, end the round.

   Validate the entire packet within 6,000 UTF-8 bytes before selecting fields. Count the actual formatted input including the assistant prefix and reserve one reply token within 2,048. If a selected source is absent, disputed, overdue, expired, stopped or unverifiable, or the complete evidence cannot fit, withhold before dispatch or suppress after dispatch. On any other mismatch, uncertainty or error use the same rule. Keep the assigned slot, reason and confirmed exposure. Never send a shortened pair, substitute a current-only answer or relabel the turn as no record.
~~~

### E111

**R05 · Stage the edit on its own revision and reserve the fresh base for review**

Before [310](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L310) · Applied [333–335](design/2026-12-21-tree-ring-repository-lessons-design.md#L333-L335) · Findings C01

~~~markdown
   **Drafts belong to teaching.** Use separate fresh team and solo ledgers bound to the same disposable worktree path, with private output directories outside it. While E is checked out, stage one common failure draft from the two E repeats. Keep the time of that measurement and the failure’s own revision, test IDs, host and probe. Leave this historical draft without a cause or guidance. It will never be approved as current advice. If preparation stops, keep the attempt under the retention schedule and withhold every draft.

   Close the E report, proof and draft first. Bind their digests in the completed control record. After restoration and the independent fourth stage, derive both current drafts from that fresh B measurement. Each B report binds the closed `controls.json` digest. Use the original observation times and identical factual text. For the plugin, retain both hosts’ checks in the controls and use the measured 0.19.0 result for `plugin_0190`. Verify the planned key, probe, revision, tree and host for every draft.
~~~

### E112

**R05 · Preserve the measured assertion IDs in the verbatim observations**

Before [312](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L312) · Applied [337](design/2026-12-21-tree-ring-repository-lessons-design.md#L337) · Findings C01

~~~markdown
   In an isolated process for each draft, copy the fixed [definition](../../lessons/experiments/boundary.py) for the planned key from `boundary.SPECS`. Set `before` and `after` from the agreed assertion results, including each fixed test ID and pass or fail. Preserve the recorded outcome without truncation. Set `why` to null. Reject a pre-existing key in `capture.REGISTRY`. Temporarily register the copy there. Call [`write_trial`](../../lessons/experiments/capture.py#L140-L190) with the measured report, operator name, `previous=None` and the fixed watch list. This is a draft placeholder for B. Only its filing copy receives the E predecessor. Remove the registration in `finally`. Use the actual probe in the proof. The [archived draft helper](../../lessons/experiments/boundary.py#L193-L212) rejects a new probe. Leave it unchanged.
~~~

### E113

**R05 · Keep all draft chains separate from operator approval**

Before [314](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L314) · Applied [339](design/2026-12-21-tree-ring-repository-lessons-design.md#L339) · Findings C01

~~~markdown
   Verify all three report → proof → draft chains. Each draft starts with `basis=unknown` and no cause. Keep closed drafts and proofs intact. Only the operator may prepare the filing copies and add a supported cause to a B copy under step 2. The measurement commands cannot file or approve advice.
~~~

### E114

**R05 · File E at its own revision, approve only B and scope factual recall**

Before [315](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L315) · Applied [340–348](design/2026-12-21-tree-ring-repository-lessons-design.md#L340-L348) · Findings C01

~~~markdown
6. **Compare by proposal.** Compare team with solo first. Show each against no record on the same proposals. Publish every status, exclusion and cost, including null and adverse results. Keep equivalent lessons. Both conditions receive the same observations. This tests the incremental value of their interpretations and leaves discovery of better evidence untested. A gain confined to one menu order cannot justify changing practice.

#### Filing the teaching pair

After teaching completes, the operator checks both original schedules and all evidence files. Use the same worktree path for the following two visits. Neither visit reruns a measurement or renews a deadline. Keep readers disabled throughout filing. Both sources keep the deadlines of their own measurements across both stores.

- **Historical filing at E.** E is a child of B. The [companion](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L328-L338) refuses a filing for E while the checkout is at B. Switch back to the verified clean E only to file the staged E evidence in each empty study ledger. Use the original E proof and a filing copy with `previous=null` and a neutral source. Record each returned E ID. Require `pending_review` with zero bytes. Never approve E for live use.
- **Current filing at B.** Restore and verify the original clean B commit and tree, including on error. In each B filing copy set `previous` to that ledger’s E ID and cite the fresh B report. Record it with its B proof. Require a new pending ID and zero bytes. Use [the operator procedure](#3-connect-a-fixed-test-to-one-reviewed-result) in each ledger. Explicitly approve only the B head with `--expected B_ID --contrast E_ID` and its B proof. Require a fresh `ready` read with that exact pair. Require the same check, probe and applicable host for E and B, with opposite conclusive outcomes. In both stores verify the common observations and B procedure against the original reports before freezing them. On partial failure, leave the round closed to readers and preserve the reason. Never substitute one condition’s approval for the other’s.
- **Read by purpose.** Give the pair to the test selector, which may release only a test ID or abstain. A test choice recommends what to run. It cannot establish that the test failed on B. For a factual request about one revision, validate the whole packet first and then use the [direct field selector](../../lessons/experiments/quote_reader.py#L25-L90) for that period only. Return the exact attributed observation, or both labelled observations for an explicit comparison. If the time reference is unclear, ask which revision is meant. Do not let the selector write a new finding.
~~~

### E115

**R05 · Declare the evidence rule before either condition predicts**

Before [344](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L344) · Applied [377](design/2026-12-21-tree-ring-repository-lessons-design.md#L377) · Findings C01

~~~markdown
| Before predictions | Close `plan.json` with run ID, base, edit and expected restoration (full commits and trees), family, key, check, probe and dependency identities, pinned hosts, model and script digests, ordered menu, interleaving, numerical limits, allocations and review rule. Declare which two observations and procedure to include, the attribution format, cause rule, size limits and missing-pair exclusions before prediction. Keep the plan digest and closure time independently before the first prediction. Include a retention schedule for reports, drafts, proofs, cases, logs, independent digests, results, exports and copies. For each class specify owner, private location, permitted readers, UTC deletion date and disposal method. Stop before collection if any entry is missing. |
~~~

### E116

**R05 · Freeze both source chains and the shared factual fields**

Before [347–348](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L347-L348) · Applied [380–381](design/2026-12-21-tree-ring-repository-lessons-design.md#L380-L381) · Findings C01

~~~markdown
| Teaching outputs | While on E, stage `TEACH/contrast/{report,proof,trial}.json` from E’s verified repeats. Bind the plan and predictions to that report. Write `TEACH/controls.json` with both input digests, the historical file digests, key, menu, check, probe, expected and observed commits and trees, binary and host identities. For baseline, edit, restoration and approval record stage, subject, repeat, raw signals, outcomes, UTC start and finish, and costs. Preserve incomplete attempts with the reason. Only a completed run may supply `report.json`, `proof.json` and `trial.json` in each of `TEACH/team/` and `TEACH/solo/`. Drafts carry no authority. |
| Before choosing a proposal | Close `lessons.json` after both B approvals. Bind plan, predictions and controls. For each ledger bind both source IDs, report, proof, draft and filing digests, original deadlines, source references, check, probe, host, revision, conclusive outcome and its derivation. Include the expected packet digest per condition, a shared digest over the identical formatted facts before any explanation, and actual preparation costs. Keep the mapping from each neutral reference to the private report. Freeze the digest before naming a proposal. |
~~~

### E117

**R05 · Exercise unknown causes, period selection and lost comparisons**

Before [373](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md#L373) · Applied [408–409](design/2026-12-21-tree-ring-repository-lessons-design.md#L408-L409) · Findings C01

~~~markdown
| Teaching pair | Reproduce the known writer edit in disposable ledgers with agreeing predictions. Require `basis=unknown` and no `why`. Verify the same failed `explicit` assertion and revision E, passing B result and B procedure in both conditions. Check both exact period quotes independently. A test choice must never be returned as a current observation. Reject filing E from B. Test a missing failure before proposal selection, loss of the comparison between turns and after dispatch, mismatched common text, 6,000 versus 6,001 packet bytes and 2,047 versus 2,048 formatted input tokens plus a reply token. Preserve the assigned slot and actual exposure. Require zero ledger reads in the no-record arm. |
| Future decisions | Run `lesson-transfer/test_transfer.py` first. Add multiple detectors, a one-order improvement, D, malformed output, suppression, matched and unmatched holds, and a known failure beside an unresolved check. Recompute [the archived selections](../../lessons/results/selection_summary.json) under their original labels as a separate scoring check. Revised versus absent evidence gained two and lost two catches by rotation. All three conditions caught 0/6 proposals across every order, giving zero proposal gains and losses. These fixtures cannot establish a learning benefit. |
~~~

## Remaining scope

Five observations closed in this batch. The [independent review](../review-fresh/consolidated_review_report.md) now has 15 of 41 observations resolved across five of 14 actions. [R06–R14](../review-fresh/consolidated_review_report.md#r06-verify-the-proof-behind-each-approved-observation) cover the remaining 26 observations. The next action is to verify each approved source against its proof, check implementation and measured report. The [rehearsals](checks/README.md) do not establish a transfer benefit or authorize promotion. Keep shared deployment gated on independent, authenticated review.

The [original review packet](../tree-ring-r03-r05-review.zip) preserves the pre-approval documents. Its pending status is historical. [Verify the accepted packet](verify_packet.py) to replay both patch paths in scratch copies.
