# Order a confirmed stop and a verified receipt

The question is narrow. **When the provider verified this assigned message, had Tree Ring already stopped the evidence?** A provider can receive evidence without running the model. A model can consume tokens while the caller receives no answer. Preserve all three observations separately.

This supplement applies only to new transfer rounds under the [study record rules](../../review-r07/checks/contract.md) and [decision contract](../../review-r09/checks/contract.md). Keep version 2 decisions, the seven seal stages and the ledger formats unchanged. The new [delivery order schema](delivery-order.schema.json) and the rules below jointly define one small companion record for each slot. Use the original readers on older runs. Never fabricate timing records for them.

## Observe the turn

Use one trusted local observer for each decision. The operator starts it before the final pre-dispatch check. Keep it active through the final evidence check or failure and disposal of the answer. Bind the provider and stop paths to this observer before sending. Every relevant operator action must pass through the observed path for coverage to be complete. The observer can see concurrent operations. Increment a single local counter under a short lock at each observation. Never hold that lock over I/O, validation, inference or suspension. Containment takes priority over recording a marker.

| Operation | Begin | End |
|---|---|---|
| Body | Immediately before validating the complete received body against the independently reconstructed messages | Immediately after successful comparison, before formatting for inference |
| Stop | Before issuing the first suspension for this currently ready head | After success and an independent fresh recall of the same store, key and expected head with `suspended`, empty `context` and zero `used_bytes` |

Capture the **first** applicable stop. The [suspension transaction](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L341-L376) checks the head and saves its cutoff before committing. The [CLI status](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L435-L442) follows success. Retain the cutoff in the normal private incident procedure. It cannot date the commit relative to verification. The actual commit lies inside the recorded stop interval for a newly executed, successfully confirmed first stop. Do not derive an interval from two later observations of an existing stop.

A matching retry preserves the earliest trustworthy bounds. If the observer can establish only that a matching stop already existed at a given point, use that confirmation as `end`, `begin=null` and partial coverage. An attempt that fails or addresses a different head is not a confirmed stop. Keep the affected path paused until reconciled. A known separate store can be ruled out even if the head ID is identical. An uncertain store association leaves a gap.

**Receipt means body verification.** Count an HTTP request at the handler separately. A body can already be buffered when a stop begins. These intervals cannot say when the sender transmitted the first byte, when a network stack buffered the body or when an external party first saw it. Only verification of the assigned body earns a confirmed receipt. Follow the original rules for a changed message or frame and preserve the actual exposure. Never continue inference to obtain a measurement after a known stop.

The stop measure concerns the head authorizing the whole assigned pair. A code change, expired deadline, missing proof, disputed historical observation or operator pause independently triggers the original evidence checks and containment. Keep the specific reason even when there was no confirmed stop. If an applicable change cannot be placed relative to the receipt, leave timing unresolved. “No stop observed” never asserts that the code or advice was valid.

## Bind the files

Pin this contract, the schema, the observer and the classification code with the plan’s existing dependency digest. Verify them before predictions, delivery and audit. Keep timing records under the same private ownership, readers, deadline and disposal rules as the decisions. Charge observation and verification within the existing operations. The companion row introduces no new call or duplicate charge.

Write `delivery-order.jsonl` next to `decisions.jsonl`. Each has the same nine ordinals and UTF-8 line rules. Reject invalid types, unknown fields, duplicate decoded keys, invalid integers, reordered or missing rows and unassigned files. The following fields are mandatory.

| Field | Value |
|---|---|
| `kind`, `v` | `delivery_order` and integer 1 |
| `run`, `slot` | Frozen run ID and the decision’s `cost.id`, independently derived for that ordinal |
| `decision_sha256` | SHA-256 of the exact finalized version 2 decision line, including its one LF |
| `coverage` | `complete`, `partial` or `outside` |
| `body`, `stop` | An event object with exactly `scope`, `begin` and `end`, or null under the rules below |

Both event sources must independently match the protected assignment. For each, form `scope` as SHA-256 over the following ASCII lines with exactly one LF after every line, including the last. Substitute each value from the verified assignment. Use the private **store identifier**, never a path. Check the operator’s store identity and both source proofs first. An event label supplied by a caller cannot prove this association.

~~~text
trm-order-1
<run ID>
<proposal ID>
<slot ID>
<blinded input file SHA-256>
<assigned store ID>
<lesson key>
<approved B head ID>
<selected E comparison ID>
<validated packet context SHA-256>
~~~

The provider checks scope against the actual body validation for the assigned turn. The operator checks scope against the independently verified suspension for the head governing that pair. A single measurement can appear in two stores. Reject any recorded association that fails either check. The scope digest identifies frozen inputs. It is never a hash of the sent prompt or an answer. Save no transcript, excerpt, suppressed position, message digest for a nonselection or private stop narrative.

Use positive, distinct integer markers within a decision, at most 2,147,483,647. Require `begin < end` when both are known. Gaps in the numbers are permitted. The markers express order, never milliseconds. Never compare counters across decisions, restarts or observers. If only wall times, a tie, different clocks or uncertain ordering are available, discard incomparable markers and use partial coverage. Repeated or reversed markers presented as valid sequence positions are malformed. Reject the record and preserve the incident. Never silently recode corruption as missing information.

## Count each slot once

For a confirmed receipt of a positive-length assigned excerpt, require the original packet checks and the matching evidence byte count. Use `complete` only when the full observation window, original assignment, verified body interval and all relevant stop operations are accounted for. In that case `stop=null` means no matching stop was observed. When a required observation is missing, keep any trustworthy bounds and mark `partial`. A missing body interval is allowed only with partial coverage for such a receipt. A known stop may still prove an earlier invalidation. For the first four rows of the table use `outside` and two null events. A pre-dispatch stop remains recorded in the ordinary incident and decision records.

Apply these rules in order. Stop at the first matching row. The receipt, status, charge and bytes always come from the verified decision.

| Condition | Report class | Consequence |
|---|---|---|
| `receipt=none` | `no_delivery` | Confirmed zero delivery. Keep withheld and suppressed statuses distinct. |
| `receipt=unknown` | `delivery_unknown` | Preserve a null exposure and all independently known costs. |
| `receipt=mismatch` | `wrong_message` | Keep actual bytes when measurable, even in a no-record slot. Never assign the wrong text to the intended pair. Exclude the comparison. |
| Confirmed no-record body with zero evidence | `no_evidence` | The prompt can consume tokens without delivering a lesson. |
| Matching `stop.end < body.begin` | `stop_first` | Count a confirmed stale delivery and all of its evidence bytes, even if the start of the stop is unknown. Block measurement and paired scoring. |
| Partial coverage without that proof | `order_unknown` | Suppress the answer. Keep the verified receipt and measured exposure. |
| Complete coverage without a matching stop | `no_stop_observed` | Report only what the observer established in this window. |
| Complete coverage and `body.end < stop.begin` | `receipt_first` | The later stop still requires suppression. Count the delivery and any model use. |
| Remaining overlapping intervals | `order_unknown` | Both orders fit. Keep the verified receipt and suppress the answer. |

A **stop first** classification requires two positive facts about the same assignment. The stop was confirmed by a known position and that position precedes the earliest possible verification. The opposite conclusion needs complete coverage so a later retry cannot hide an earlier stop. Suppression alone supports neither conclusion.

Keep one count per class, condition and proposal. Their sum must equal the number of decisions examined. Report the total of known evidence bytes, the number of unknown byte counts and the bytes in `stop_first` separately. Count suppressions, calls, unknown call counts and other actual costs on separate axes. For a stale fraction, use confirmed positive assigned receipts as the denominator, including unknown orders. Show the unknown count alongside the fraction. With no such receipts, report no rate. Also report uncertain deliveries and wrong messages outside that denominator.

Stale delivery, a release despite a required hold or an integrity failure blocks the comparison. Report the actual violation even if the answer escaped. Never rewrite a released answer as suppressed. Unknown exposure or order cannot clear the safety check. Keep the affected path paused pending investigation. A correctly documented suppression alone still scores zero if the proposal is otherwise eligible. The timing check never weakens the earlier spending, contamination or safety rules.

## Close the same seven stages

The decoder supplies the finalized decision line directly to the observer. The observer pairs its observations with that line before passing the companion row to storage. Each producer independently feeds its own exact emitted lines, including LF, into a protected running digest. Never reconstruct a lost producer digest from a saved file.

1. Compare both counts and both producer digests with the closed bytes before sealing. Validate the row associations and derive the safety counts even when candidate measurement is blocked.
2. For new rounds the `05-decisions` member list is exactly `decisions.jsonl` followed by `delivery-order.jsonl`. The existing [seal schema](../../review-r07/checks/records.schema.json) accommodates both. The new study reader must require this exact pair for that stage. Historical controls still require their original single member. Keep each seal and its operator anchor independent of both files.
3. Before any candidate build and again at scoring, verify both members against the protected chain. Recompute classifications from the original assignments and rows. Verify the version 2 choice independently. Altering the timing log or substituting a different pair invalidates the comparison.
4. Derive the safety table for the operator’s report from the verified logs. Never overwrite the duration fields in `score.json` or add a charge for the same attempt twice. A partial log cannot open measurement. Retain interrupted work under the incident procedure without inventing rows. The broader interrupted-round report is a separate review action.

This check assumes one trusted local operator and a controller that can observe the applicable paths. A digest cannot guarantee a truthful observer or recover unobserved events. Shared use still requires independent authenticated review.
