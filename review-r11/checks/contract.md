# Closing a round that stops early

A run that stopped after eight decisions still used time, tokens and evidence. It belongs in the study totals. It has no paired score. A ninth decision that explicitly withholds advice is different. With a matching timing record and the other checks satisfied, it fills its own slot and earns no catch for that condition.

Use this supplement together with the [seven closures and cost rules](../../review-r07/checks/contract.md), [decision rules](../../review-r09/checks/contract.md) and [delivery checks](../../review-r10/checks/contract.md). It applies to new study rounds only. The [interruption schema](interruption.schema.json) defines the exclusion entry. No change to the ledger, older readers or seven study seals is required.

## Enroll before any charged work

One trusted operator owns a private study register, kept outside both the worker and evaluator directories. Give the study a stable identifier. Under it use a fresh, opaque `run` for each attempt. Keep a separately protected list of the expected run IDs and plan digests. During `01-plan` closure add the run ID and exact plan digest to the register. Verify the roster against the independent plan anchors **before the first prediction**. A crash between the two writes leaves a discrepancy to reconcile. It cannot authorize work or silently remove the plan.

A run starts at verified plan closure, before any proposal exists. Keep preflight rejections such as invalid plans in the separate setup report. Do not count a rejected plan as an enrolled run. If an invalid plan or unequal assignment is discovered after enrollment, retain the run and exclude its comparison. Record skipped candidates with their reasons once in the selection history, including any skips before a case could close. References copied into a case or a score do not enroll extra runs. A proposal that has reached the readers can never reenter as unfamiliar work under another ID.

Put ownership, allowed readers, deletion dates and disposal methods for the register, its backups, independent receipts and exports under the plan’s existing retention schedule. Pin the reporter and schema with the dependency manifest. No agent may write the register, learn which other candidates were excluded or use a report to restore a lesson.

## Preserve work as it happens

The operator checks the run is open before authorizing any phase, build or retry. Use a single writer for this local pilot. Reserve each `(run, cost.id)` **before** the corresponding operation. Associate the phase, arm or shared owner, preceding anchor and any previously verified permit. Retain only the minimum cost and safety facts in protected storage. Close the reservation with the original measured amounts as they become available. An existing charge in a decision or test file corroborates that operation. It never adds a second charge.

- Record dispatch, verified exposure, model entry and counts as separate facts. Keep an independent receipt before relying on a worker to write a decision. A crash can leave confirmed use and no choice. Keep the independently measured count. A started operation with lost observations has unknowns. Do not infer zero from an absent file. A reservation known never to have started incurs no charge.
- Preserve the [original R07 cost groups](../../review-r07/checks/contract.md#charge-each-operation-once) for the work incurred. Sum physical charges once. For the cap check share actual common work equally across the original participants, including when a run stops. Never debit unexecuted tests to reach the planned total. Compare `n × private + shared` with `n × cap` in integers for each dimension. Require identical positive allocations within each phase. Different actual consumption within those limits is allowed.
- Check each prediction against half its assigned pool. Check again before each dependent step, at a stop and at final audit. Keep measured subtotals, actual totals and independently verified upper totals separate. Use the original [missing-count rules](../../review-r07/checks/contract.md#when-an-actual-is-unknown). A missing proof leaves its upper total null. An exceeded cap or unproved compliance removes every condition from the paired comparison.
- A verified prefix of decision and timing pairs can support incident reporting. Never turn an unmatched decision into a hold. An unpaired provider receipt keeps its independently known bytes and calls, outside the count of verified pairs. Report that uncertainty separately, preserve every known failure and safety incident, and keep the affected path paused. Never construct an event to complete a log. Follow the original containment procedure immediately when required.

When a controller fails, stop dependent work and account for any request still in flight. Close admission to new work before recovery. The operator verifies the worker has stopped, settles what can be known, and records the remaining gaps. A failure of the meter itself must leave an incident. Unknown work outside the reservations prevents a claim of complete accounting.

## Close once

Use one unique terminal entry per `(study, run)`. Verify its contents independently before writing. Permit only the following alternatives.

| Evidence held by the operator | Terminal entry | What may follow |
|---|---|---|
| A verified `07-score` with all preceding checks | A reference to the original score and final seal digests | Derive the eligible comparison or the existing null result from that verified score. |
| No valid score and a confirmed interruption | One `interruption` entry in the exclusion log | Report the evidence and costs. No candidate work, scorer, substitute score or replacement slots. |
| No terminal entry and unresolved active work, missing custody or a conflict | None until reconciled | Show the run as outstanding. Withhold a final study result. |

For a stop before a case, require no case, proposal, decisions or measurement. If the operator already holds both complete decision logs and a valid `05-decisions` seal, a later failure preserves those facts. A partial measurement remains partial. A completed measurement can be excluded at audit without fabricating another attempt. A valid `07-score` with a stable, unresolved, invalid or excluded outcome still closes the run through the score reference. It must never acquire an interruption entry as well.

The operator serializes closure against all new admissions. Recheck the roster, closure state and held evidence in the same critical section. Commit the verified terminal bytes, their digest and the operator closure time durably under a uniqueness constraint. Never replace a row. Archive the independent closure receipt before publishing. A retry after lost acknowledgement reads and verifies the committed bytes and returns the same receipt. Only byte-identical replays are harmless. Reject conflicting content, a second branch or a reused run ID. A missing independent receipt is a recovery issue. Do not recreate it from the run directory.

Once the round has a terminal record, later evidence cannot reopen it. Preserve contradictions as incidents linked to the original receipt. Block further use or publication of a disputed result until reviewed. Shared deployment requires independent authenticated review. Local file hashes and a single operator cannot establish independence.

## What to store

Use the R07 byte, ID, digest and timestamp rules. Store immutable records privately. For a completed round the small reference has exactly `kind=score_reference`, `v=1`, `run`, `plan`, `seal` and `score`. The last three values are the exact file digests of the plan, seventh seal and verified score. Obtain costs, status and comparisons from that score and the associated sealed records.

For a stopped run require all fields in the [version 1 schema](interruption.schema.json). The schema and the checks below are both necessary. Do not include proposal text, a prompt, a response, a candidate path, a catch or a comparison.

| Field | Source and checks |
|---|---|
| `kind`, `v`, `run`, `plan` | `interruption`, integer 1, the registered ID and digest of the original `plan.json`. |
| `last`, `seal` | Last fully verified contiguous stage, using the step name from `plan` through `measured`, and the corresponding seal digest. Reopen every predecessor and compare it with its operator anchor. An incomplete stage cannot advance this position. Preserve any discrepancy with a later anchor and reconcile it before closing. |
| `proposal` | Null before `04-case`. From `04-case` onward require the opaque ID in that verified case. Never guess it from an output or directory name. |
| `reason` | Specific stop code from the schema. Use the event that stopped the run. Retain other causes and adverse findings in the linked incident evidence. |
| `evidence` | SHA-256 of the exact closed, independently retained operator recovery record. It binds the run, ordered charge IDs and their original receipts, partial file identities and lengths, any gaps and safety evidence. Pin its original digest outside the worker. Use the same bytes on retry. |
| `budget`, `charges`, `costs` | Recomputed budget class for incurred work, number of distinct incurred charges and the R07 preparation and use groups. Zero for work proven absent. Preserve nulls for unknowns. Even `exact` costs cannot qualify an incomplete run. |
| `slots` | Longest verified prefix of matched decision and timing rows in planned order, each with its charge ID and actual status. Empty before `04-case`. Nine after `05-decisions`. Nine alone grant no authority. Preserve later isolated observations separately. |
| `exposure` | `known_bytes` sums independently verified evidence exposure once per attempt. `unknown_byte_counts` counts uncertain amounts. `unpaired_receipts` counts confirmed receipts outside the verified prefix. `stale_deliveries` and `uncertain_orders` count the corresponding R10 classes in that prefix. Retain all other delivery classifications and unmatched incidents in the protected evidence. |

Use one frozen list of registered plans as the denominator for round accounting. Reconcile it with the terminal entries by run ID. Check the external custody of each record, repeat the original validation and recompute the costs. Missing, extra, altered or conflicting entries block a final report. A dashboard may show explicitly provisional counts and outstanding runs without a final estimate.

Report enrollments, interruptions by reason and stage, verified scores, proposal exclusions, known costs, unknown counts, safety outcomes and open incidents separately. In a reconciled study, **enrolled = interrupted + scored**. The paired denominator is the subset of verified scores for unique, eligible, detectable proposals. Use the same denominator for all three comparisons. With no eligible proposals report no estimate. Never report an interruption as a zero catch or a tie.
