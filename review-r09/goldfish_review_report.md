Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–500 after application)

**R09 resolved on 22 December 2026** · All 13 edits accepted and applied

[Try the replay](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r09.patch) · [Decision contract](checks/contract.md) · [Checks and evidence](checks/README.md) · [Change index](changes.csv)

## How a miss can become a catch

For the [earlier scanner](../review-r08/checks/README.md#inspect-one-result), the status check failed. Each archived reader chose `link` across all three orders. Leave those choices alone and change just the lookup by one place. Now every choice maps to `status`. All nine IDs still belong to their menus. A report based on those IDs would credit each condition with catching a failure it missed.

| Lookup in the displayed order | IDs on the menu | Wrong IDs | Individual hits | Edit and condition pairs hitting in all three orders |
|---|---:|---:|---:|---:|
| Recorded position | 54/54 | 0 | 14/54 | 0/18 |
| Next position, wrapping at the end | 54/54 | 54 | 18/54 | 3/18 |
| Two positions ahead, wrapping at the end | 54/54 | 54 | 22/54 | 3/18 |

**Evidence boundary.** The [archive](../lessons/results/selection.jsonl) agrees with the original [position check](../review-fresh/checks/protocol.json) on all 54 rows. Both shifts are deliberate errors introduced during [offline replay](checks/history.py). Six familiar edits, three historical conditions and three rotations account for the 54 turns. The one-place shift lost all 14 real hits and manufactured 18 others. Its apparent all-order successes came from one edit across three conditions. These repeated observations cannot establish improved learning.

**The other failure happens earlier.** In the [local a0lite check](checks/live.json), the wrong excerpt passed the old caller comparison in a controlled bypass. The provider received 1,031 public evidence bytes intended for a different condition. The independent check blocked inference. With the sender check enabled, the same mistake sent zero bytes. A separate test removed the final LF after the provider saw a correct message. That also stopped inference. The [14 cases](checks/README.md#where-the-wrong-message-stopped) used simulated assignments, one familiar Writer description and 11 real model calls.

## Decision

The author accepted **13 edits, E163–E175**, together with the [closed decision schema](checks/decision-v2.schema.json), [reader profile](checks/profile.json) and [decision contract](checks/contract.md). Only new decision rows use version 2. Bind each rendering to its actual assignment. Record a normalized position and digest only for a released selection. Derive its ID again before building and scoring. Preserve a wrong delivery and its exposure even when it invalidates the comparison.

The decision includes two protections beyond a simple position check. First, give a positively observed wrong message its own receipt value. Second, compare the file with an independent digest accumulated as the decoder emits its rows. This catches simultaneous changes to position and ID before the existing seal is made. It relies on the trusted local operator and decoder.

[R09](../review-fresh/consolidated_review_report.md#L162-L170) has **Major** priority. The original findings Z03 and M03 are each **Nit**. The [stage 8 reassessment](../review-fresh/intermediate_zoom_out_report.md#L26) raises the importance of Z03 for this study without adding a third finding. The author accepted both **PROPOSE FIX** recommendations. All 13 edits were applied together. Zero contested, escalated, declined or unresolved in R09. The report maps the [original 362 lines](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md) to the [approved R08 design](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md). Relative links in the quotations point back to their original targets.

## Prioritized Findings & AI Suggestions

### Z03 · R09 · Check the exact message given to each reader [`egm-zoom-out`] - Severity: Nit

* **Affected Scope:** [300](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L300) (6. Test whether the next agent chooses a better check) · [302](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L302) (6. Test whether the next agent chooses a better check) · [304](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L304) (6. Test whether the next agent chooses a better check) · [323–335](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L323-L335) (6. Test whether the next agent chooses a better check) · [349](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L349) (6. Test whether the next agent chooses a better check) · [381–387](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L381-L387) (Verify the assigned evidence) · [391](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L391) (How to score a proposal) · [433–449](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L433-L449) (Round files and commands) · [477](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L477) (7. Verify and roll back)
* **Reviewed version:** [265](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L265) · [285–289](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L285-L289) · [329–331](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L329-L331)
* **Discrepancy Description:** The planned input and packet digests do not verify the excerpt and menu actually sent.
* **Rationale:** [Stage 5 · Z03](../review-fresh/zoom_out_report.md#L19)

  > [Lines 265, 285–289 and 329–331](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L285-L289) bind the common input and the approved packet separately. An incorrect excerpt could still be sent with the right menu. Use the existing [rendering digest](../lessons/experiments/selection.py#L98-L127) and [provider message check](../lessons/experiments/isolated.py#L56-L65). Compare the exact rendered condition, rotation and excerpt against the expected message at dispatch, retaining only a digest. Include a wrong-condition test.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [archived adapter](../lessons/experiments/isolated.py#L56-L69) compares messages to [values set by its caller](../lessons/experiments/isolated.py#L128-L136). That check can catch transport changes. It cannot tell whether the caller selected the right lesson. In a local [negative control](checks/README.md#where-the-wrong-message-stopped), the original check accepted 1,031 public evidence bytes in a slot expecting 828. The independent observer stopped the call before inference. A separate formatter fault shows why the final assistant prefix also matters. Checking only hashes in the case or lesson record would miss both. Keep the provider’s actual count when a wrong message arrives. Otherwise an excluded round can look as though nothing was delivered.
* ***Proposed Edit:***
  * **Location:** [E163](#e163) · [E164](#e164) · [E165](#e165) · [E166](#e166) · [E167](#e167) · [E168](#e168) · [E170](#e170) · [E171](#e171) · [E172](#e172) · [E173](#e173) · [E174](#e174) · [E175](#e175)
  * **Change:** Pin one rendering rule, reconstruct the assigned messages independently, check receipt and the last formatted byte, and retain only the permitted decision evidence. The linked blocks contain the exact replacement text.

### M03 · R09 · Preserve the reader’s selected position [`egm-zoom-out`] - Severity: Nit

* **Affected Scope:** [300](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L300) (6. Test whether the next agent chooses a better check) · [302](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L302) (6. Test whether the next agent chooses a better check) · [304](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L304) (6. Test whether the next agent chooses a better check) · [323](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L323) (6. Test whether the next agent chooses a better check) · [333–337](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L333-L337) (6. Test whether the next agent chooses a better check) · [349](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L349) (6. Test whether the next agent chooses a better check) · [391](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L391) (How to score a proposal) · [435](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L435) (Round files and commands) · [449–451](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L449-L451) (Round files and commands) · [477](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L477) (7. Verify and roll back)
* **Reviewed version:** [256](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L256) · [285](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L285) · [289–291](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L289-L291) · [310](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L310) · [331](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L331)
* **Discrepancy Description:** A released position cannot be checked from the mapped ID alone.
* **Rationale:** [Stage 8 · M03](../review-fresh/intermediate_zoom_out_report.md#L19)

  > Lines 256, 285, 289–291, 310 and 331 store a mapped test ID. A different valid ID from the same menu can pass a membership check and change the score. Retain a normalized option index only for released choices. Reconstruct the ID from the frozen order as in the [archived selection check](../lessons/experiments/selection.py#L119-L127). Reject a valid ID assigned to the wrong position. No response text is needed.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Two [fictional version 1 logs](checks/README.md#what-can-the-old-readers-verify) use the same rotated Writer menu. Both readers accepted each one. Changing a single decision from `explicit` to `decoy` and recalculating the declared score reversed the solo result. Neither file establishes a recorded position. Independently capture that position during decoding and reconstruct the test at audit. A simultaneous change to the index and ID can still be internally consistent. The decoder’s running digest caught all 54 such substitutions in the [decision checks](checks/results.json). The operator already retains the original seal for later comparisons. This adds no extra seal and requires no raw replies.
* ***Proposed Edit:***
  * **Location:** [E163](#e163) · [E164](#e164) · [E165](#e165) · [E166](#e166) · [E169](#e169) · [E170](#e170) · [E171](#e171) · [E172](#e172) · [E174](#e174) · [E175](#e175)
  * **Change:** Save a normalized position only on release, check the exact emitted log before sealing and recompute each mapped ID from the frozen order before building and scoring. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Shared blocks appear once. The approved design matches the reviewed proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [R08 input](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md) | `2928bbbaa7912bc23b31a106440f7c13448c1c089211357a26906ec315dd4126` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `6501b1970ad8425a20b09ebde9eb49438b901285aac149335d599d4ef8ea6cbc` |
| [Local a0lite observations](checks/live.json) | `909ccb2a243464477bba739a4d2a37c1d90caed26d43b48e14d75506d4e9a285` |
| [Recomputed outcomes](checks/results.json) | `85ba1c30618ebd818670823fae67928178fd7bef8cd6462a9c1d095e0d5e9eb6` |
| [Decision contract](checks/contract.md) | `5e51482323b9600f3604f325715a98606e6ae4ac8e510d98ae555a758a887604` |
| [Decision schema](checks/decision-v2.schema.json) | `11167662743eb50f9d674ca4d3ec08149cbc6f6d59582b3c0dac7560bab160ff` |
| [Reader profile](checks/profile.json) | `72edb1085063acc2a82f091c191b0448b6c857dec488f6e8a717fc407c9da1e7` |
| [Patch](r09.patch) | `60296cfef0f00dc5b53734f7801579943b1d693550ec2f5ff39045d6a14cf9e2` |

### E163

**R09 · Check what reaches the reader and capture its choice once**

Before [300](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L300) · Applied [300](design/2026-12-21-tree-ring-repository-lessons-design.md#L300) · Findings Z03 · M03

~~~markdown
| `lesson-transfer/decide.py` | Adapt [option rotation](../../lessons/experiments/selection.py) and the [isolated provider](../../lessons/experiments/isolated.py) to the blinded input. Invoke `provenance.py` for both sources and the frozen packet of the assigned condition. Verify the common observations before selecting fields. Check the [assigned message and choice](#check-the-sent-message-and-the-released-choice) independently. Record exposure separately from inference and release. A selection cannot run a check. |
~~~

### E164

**R09 · Reconstruct each released choice before scoring**

Before [302](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L302) · Applied [302](design/2026-12-21-tree-ring-repository-lessons-design.md#L302) · Findings Z03 · M03

~~~markdown
| `lesson-transfer/score.py` | Recheck the operator’s frozen digests, reject contaminated or incomplete records, reconstruct the sent bytes and mapped test for each released choice, derive failing tests from raw repeats and report costs, holds and paired results by proposal. Reuse [the existing scoring logic](../../lessons/experiments/score_selection.py) only where it accepts the new inputs. |
~~~

### E165

**R09 · Exercise the new record without rewriting the old example**

Before [304](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L304) · Applied [304](design/2026-12-21-tree-ring-repository-lessons-design.md#L304) · Findings Z03 · M03

~~~markdown
| `lesson-transfer/test_records.py` | Run [both readers](../../review-r07/checks/README.md) against the same complete Writer example. Require identical costs, failures and scores. Reject an altered seal, duplicate decoded key, malformed row, wrong predecessor and repeated charge. Test a lost meter with and without an independently enforced limit, a failure after known usage, a fractional shared cost, a cap met exactly and the same cap lowered by one. Require all three conditions to leave the comparison together when compliance cannot be proved. Keep the version 1 example intact. Also run the [decision checks](../../review-r09/checks/README.md) and repeat both suites against the implemented study tools with their respective versions. |
~~~

### E166

**R09 · Freeze descriptions and rotate them with their tests**

Before [323](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L323) · Applied [323](design/2026-12-21-tree-ring-repository-lessons-design.md#L323) · Findings Z03 · M03

~~~markdown
4. **Collect decisions before outcomes.** Use fresh readers with team evidence, solo evidence and no record. Use three cyclic menu rotations. The plan cycles condition order from team, solo, none to solo, none, team to none, team, solo. In rotation 0, 1 or 2 shift the three test IDs and their [fixed descriptions](../../review-r09/checks/profile.json) left together by that many places before assigning A, B and C. Count the formatted input and one selection token against 2,048 tokens. Give the model the same proposal description and menu for each matched rotation. Show the pair below in both evidence conditions. No-record turns make no ledger read. Never substitute a different lesson or condition.
~~~

### E167

**R09 · Compare the two messages before sending and the final bytes before inference**

Before [331](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L331) · Applied [331](design/2026-12-21-tree-ring-repository-lessons-design.md#L331) · Findings Z03

~~~markdown
   Validate the entire packet within 6,000 UTF-8 bytes before selecting fields. Build the expected messages separately from the sender. Verify the assignment, roles and content before sending. Check the body at the provider and compare the final bytes including the assistant prefix just before model entry. Count that same input and reserve one reply token within 2,048. If a selected source is absent, disputed, overdue, expired, stopped or unverifiable, or the complete evidence cannot fit, withhold before dispatch or suppress after dispatch. On any other mismatch, uncertainty or error use the same rule. Keep the assigned slot, reason and confirmed exposure. Never send a shortened pair, substitute a current-only answer or relabel the turn as no record.
~~~

### E168

**R09 · Distinguish receipt of the wrong message from no delivery**

Before [335](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L335) · Applied [335](design/2026-12-21-tree-ring-repository-lessons-design.md#L335) · Findings Z03

~~~markdown
   Record status, reason, mapped test or null, dispatch, release, provider receipt and actual evidence bytes. Retain `confirmed`, `none` and `unknown`. Use `mismatch` only when the provider saw a different message. Suppress the answer, record `wrong_message` and keep the measured byte count, or null if unmeasurable. A correct body followed by a changed model input retains `confirmed` with `entry_mismatch`. Keep each attempt and cost in its assigned slot. An observed replacement ID can explain a hold but cannot authorize delivery. A missing row invalidates the comparison.
~~~

### E169

**R09 · Derive a zero-based position directly from a single token**

Before [337](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L337) · Applied [337](design/2026-12-21-tree-ring-repository-lessons-design.md#L337) · Findings M03

~~~markdown
   **Decode one token.** Before collection, confirm that the pinned tokenizer gives each bare letter A–D a distinct single token. Rotate only A–C. D always means `abstain`. A pre-dispatch block gives `withheld`. A failure, uncertainty or failed final check after dispatch gives `suppressed`. Both override any text. Otherwise require one generated token. Strip surrounding ASCII whitespace. Map one uppercase A, B or C to `option_index` 0, 1 or 2 and `status=selected`. Empty, malformed or multi-token output gives `invalid`. Record actual usage even on a violation. Never derive the position from a supplied test ID.
~~~

### E170

**R09 · Bind each delivery and decoded choice to its frozen assignment**

Before [349](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L349) · Applied [349–361](design/2026-12-21-tree-ring-repository-lessons-design.md#L349-L361) · Findings Z03 · M03

~~~markdown
6. **Compare by proposal.** Compare team with solo first. Show each against no record on the same proposals. Publish every status, exclusion and cost, including null and adverse results. Keep equivalent lessons. Both conditions receive the same observations. This tests the incremental value of their interpretations and leaves discovery of better evidence untested. A gain confined to one menu order cannot justify changing practice.

#### Check the sent message and the released choice

**Start with the plan.** For row `n` (0–8), set `r = n // 3`. Take condition `(r + n % 3) % 3` from `[team, solo, none]`. Check that assignment against the frozen order. Use the plan’s menu and the closed proposal description. Never use a row or caller to choose the expected slot, evidence or order.

**Compare at both boundaries.** Follow the [decision contract](../../review-r09/checks/contract.md). The sender uses the freshly checked packet. A separate check rebuilds the two messages from the protected assignment and verified filing fields. Equal text is allowed across conditions. Each still requires its own store and approved pair. For no record use the fixed absence text and read neither source. Check the actual request and the complete formatted input byte for byte. A caller’s copy of its own string cannot establish correctness.

**Keep only the evidence needed for audit.** On a released selection save `render_sha256` over the exact verified model input, the decoded `option_index` and `selected = menu[(r + option_index) % 3]`. On every other status set all three to null, `released=false` and give a reason. Never log the prompt, raw reply or a suppressed choice.

**Protect the log as it is written.** The trusted decoder feeds the exact final bytes of each row including LF into an independent running SHA-256 held by the operator. Compare its nine-row result with the closed file before sealing. A coordinated change to both position and ID can pass a mapping check. Do not rebuild this digest from the saved log. A missing or different digest blocks measurement.

**Verify again before building and scoring.** Each verifier checks the original decision seal and anchor, then independently reconstructs the slot, order and every released digest and test ID from the frozen records. Use the protected teaching evidence for audit. A later ledger change cannot rewrite the historical choice. Reject a mismatch even if the reported ID is on the menu. A correctly logged choice that misses a regression remains a miss.
~~~

### E171

**R09 · Exclude an unverified delivery or choice from the whole comparison**

Before [391](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L391) · Applied [403](design/2026-12-21-tree-ring-repository-lessons-design.md#L403) · Findings Z03 · M03

~~~markdown
First verify the frozen inputs, equal allocations and nine distinct decision slots. A missing, duplicate, late or contaminated row invalidates the comparison. Block candidate builds and paired scoring for a wrong or unverifiable rendering after dispatch, an altered log or a choice that fails reconstruction. Preserve the reason and cost. A refusal before sending has no exposure. Check every cap using measured amounts and the [upper limit for each unknown](#when-a-count-is-missing). Actual spending may differ. If any allocation differs, any limit is exceeded or compliance cannot be proved, record the reason and exclude the **whole proposal** from paired results. Keep all recorded attempts and costs. A documented hold in its assigned slot is valid. Never drop just the condition that missed.
~~~

### E172

**R09 · Version only new decision rows and preserve the original readers**

Before [435](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L435) · Applied [447](design/2026-12-21-tree-ring-repository-lessons-design.md#L447) · Findings Z03 · M03

~~~markdown
Use the [version 1 definitions](../../review-r07/checks/records.schema.json) and [record rules](../../review-r07/checks/contract.md) with one change for new rounds. Every `decision` row must use [version 2](../../review-r09/checks/decision-v2.schema.json) and the [decision contract](../../review-r09/checks/contract.md). All other study records retain `v=1`. Keep historical runs on their original readers. Never mix decision versions, remove fields to pass an old reader or infer a missing position. Pin both definitions before collection. Require the assigned kind and run ID. Reject missing or extra fields, duplicate decoded keys at any depth and malformed records before a parser discards duplicate names. Keep the ledger’s existing file formats unchanged.
~~~

### E173

**R09 · Commit the exact rendering rules before prediction**

Before [443](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L443) · Applied [455](design/2026-12-21-tree-ring-repository-lessons-design.md#L455) · Findings Z03

~~~markdown
| `01-plan` · Before predictions | Close `plan.json` with run ID, base, edit and expected restoration (full commits and trees), family, key, check, probe and dependency identities, pinned hosts, model, script, controller and enforcement digests, ordered menu, interleaving, `prepare` and `use` caps, `prediction_pool` and review rule. Bind the [template manifest](../../review-r09/checks/contract.md#freeze-the-inputs) in `prompt_templates`. Pin the sender, verifier, provider, tokenizer and decoder with their dependencies. Declare which two observations and procedure to include, the attribution format, cause rule, size limits and missing-pair exclusions before prediction. Keep the plan digest and closure time independently before the first prediction. Include a retention schedule for reports, drafts, proofs, filings, lookup, cases, logs, independent pins and permits, seals, results, exports and copies. For each class specify owner, private location, permitted readers, UTC deletion date and disposal method. Stop before collection if any entry is missing. |
~~~

### E174

**R09 · Require the decoder’s independent digest at the existing seal**

Before [449](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L449) · Applied [461](design/2026-12-21-tree-ring-repository-lessons-design.md#L461) · Findings Z03 · M03

~~~markdown
| `05-decisions` · After all nine turns | `decide.py --plan PLAN --lessons LESSONS --input INPUT --out DECISIONS` runs only after the operator verifies the three inputs against the held digests. The controller loads the assigned `SOURCES` configuration independently of the blinded input and checks it afresh for each evidence read. Write `decisions.jsonl` in the planned order. Require one row per proposal, condition and rotation. Preserve every hold and failure with its own charge. Before any candidate build or measurement the operator checks spending so far, checks each row against its assignment, closes the log and compares it with the decoder’s independent digest. Only a verified log can open measurement. Use the existing seal and operator anchor for subsequent checks. |
~~~

### E175

**R09 · Test delivery mistakes and valid-looking wrong choices separately**

Before [477](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md#L477) · Applied [489–490](design/2026-12-21-tree-ring-repository-lessons-design.md#L489-L490) · Findings Z03 · M03

~~~markdown
| Delivery and choice | Run the [Writer exercise and position replay](../../review-r09/checks/README.md). Hold a wrong excerpt before dispatch. On forced wrong delivery keep measured exposure and suppress the answer. Reject a changed assistant prefix and a valid ID from another position. Change both position and ID together and require the original decoder digest to catch it. Verify two identical lessons in their own slots and zero source reads for no record. Run the same checks on the study commands before collection. |
| Future decisions | Run `lesson-transfer/test_transfer.py` first. Add multiple detectors, a one-order improvement, D, malformed output, suppression, matched and unmatched holds, and a known failure beside an unresolved check. Recompute [the archived selections](../../lessons/results/selection_summary.json) under their original labels as a separate scoring check. Revised versus absent evidence gained two and lost two catches by rotation. All three conditions caught 0/6 proposals across every order, giving zero proposal gains and losses. These fixtures cannot establish a learning benefit. |
~~~

## Remaining scope

Of the [41 findings](../review-fresh/consolidated_review_report.md#priorities), 26 are resolved and 15 remain open across R10–R14. [R10](../review-fresh/consolidated_review_report.md#L172-L180) asks whether a stop preceded receipt. A receipt and a suppressed answer do not answer that question. The approved changes specify future study behavior. The diagnostic cases cannot establish transfer, approve lessons or authorize shared deployment.
