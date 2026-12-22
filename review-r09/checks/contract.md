# Checking a study decision

A team can make a poor choice with good evidence. The study must count that miss. If the wrong evidence reached the reader, or the logger substituted another choice, the experiment no longer answers the question. Keep that attempt and its costs, then exclude the proposal.

Use this supplement with the [study record rules](../../review-r07/checks/contract.md) and [decision schema](decision-v2.schema.json). It applies to a new Tree Ring transfer round. It changes only the `decision` kind. The [examples](README.md) show the checks in isolation. They cannot authorize a round.

## Freeze the inputs

Before predictions, commit the exact teaching templates, [reader profile](profile.json), decision schema and this contract. Define `plan.prompt_templates` as the SHA-256 of these five ASCII lines, with one LF after **each** line, including the last. Replace angle-bracketed names with 64 lowercase hex characters. Hash each file as stored, including its final LF.

~~~text
trm-decision-2
<teaching templates SHA-256>
<profile.json SHA-256>
<decision-v2.schema.json SHA-256>
<contract.md SHA-256>
~~~

The first digest names the operator’s frozen teaching template bundle, including both roles and both passes. Retain the exact bundle under the plan’s private input schedule. Verify the four originals and the resulting manifest digest against the anchored plan before relying on them. Pin the sender, verifier, scorer, tokenizer, model, provider, decoder, budget guards and dependencies in the existing plan identities. Changes require a new plan.

Use `v=2` for all nine new decision rows and `v=1` for the other study kinds. Keep the original seven seals. Apply the existing lexical, duplicate-key, charge, deadline, attribution, chronology and anchor checks. Never infer an old position, convert a version 1 run or mix versions. Historical checks use their own format.

## Derive a slot without accepting the sender’s claims

Use the operator’s pinned inputs for this run. Verify the plan, lessons, blinded input and their cross-references first. Keep the private case and candidate measurements out of the decision process. Verify the profile’s initial ID sequence against the assigned key and ordered plan menu. Require the same key, menu and interleaving in the blinded input. Assign exactly nine rows in order.

| Ordinal | Rotation | Condition order | Test order for A, B, C |
|---|---|---|---|
| 0–2 | 0 | team, solo, none | 0, 1, 2 |
| 3–5 | 1 | solo, none, team | 1, 2, 0 |
| 6–8 | 2 | none, team, solo | 2, 0, 1 |

Each row must match the assigned run, input digest, proposal ID, condition, rotation, rotated IDs, `cost.id` and expected packet binding. Slot 3, for example, is `solo-r1`. The first Writer option there is `explicit`. A reader choosing A selected `explicit` even though the initial menu starts with `implicit`.

The sender reads the assigned packet. An operator-controlled verifier independently uses the closed records and verified filing fields for that condition. No caller-supplied message, selected ID or row can set the expected value. Compare the whole assignment separately even when equal IDs and text arise in two stores. A digest of equal bytes cannot distinguish their origins.

- For evidence, retain all three existing source checks at retrieval, just before dispatch and after the response. Require the same clean base, assigned store, pair of approved sources, packet, proofs, hosts and original deadlines. Withhold or suppress on any discrepancy. Validate the full packet within 6,000 UTF-8 bytes before extracting fields.
- For no record, take no packet, look up no source and call no ledger. Both packet bindings are null. Render the profile’s `absent` string. Its evidence count is zero.
- For later audit, use the frozen protected records from the round. Do not consult a changed live ledger to infer what happened earlier.

## Rebuild the exact input

Limit each request to the ordered system and user messages. Each has exactly `role` and `content`. Apply strict decoding before comparison. Reject duplicate keys, extra roles or fields, tools, unplanned context and any alternative template. Send no store or condition labels, ledger or proposal IDs, hashes, source paths, target code, private dialogue or advice.

Use UTF-8 without BOM. Encode variable strings as compact JSON strings with double quotes, standard short escapes for quote, backslash, backspace, tab, LF, form feed and CR, lowercase `\u00xx` for the other C0 controls and literal Unicode for other scalars. Do not escape slashes, normalize, trim, reorder or truncate. Reject empty strings, invalid Unicode, NUL and `<|` in inserted text. Separators are literal LF. Quoted newlines inside a value stay escaped.

1. Build `current` from B and `historical` from E. Write the keys `revision`, `observed_at`, `host`, `reference` and `observed` in that order. Append `tried` to B only. Use the full verified revision, UTC observation instant, measured host revision or JSON null, condition-neutral run reference, reviewed observation and B procedure. Use no spaces around JSON punctuation.
2. Write the object `{"current":B,"historical":E}` with the two encoded objects substituted for B and E. Compare those exact bytes across the two conditions and match their SHA-256 to each frozen `facts` value. No trailing LF.
3. Replace only the closing brace of that outer object with `,"cause_for_E":X}`. X is the object `{"why":Y}` with the reviewed string substituted for Y only for a supported `controlled_test` attribution to E. Otherwise X is the quoted `unknown` string from the profile. Include no other explanation.
4. Count evidence bytes over the resulting object alone. Enforce the 6,000-byte limit on this excerpt as well. Count the entire formatted input separately in model tokens. The no-record sentinel consumes input tokens but contains no evidence.

Use the profile’s literal `system` as the first message. The second message joins these lines with LF and **no** final LF. The blank lines are significant. Angle brackets mark substitutions. The three ID and description pairs rotate together. `absent` is unquoted. The proposal description includes its JSON quotes.

~~~text
<evidence label>
<evidence object or absent>

<proposal label>
<quoted description>

<question>
A. <ID> | <description>
B. <ID> | <description>
C. <ID> | <description>
<abstain line>
~~~

The final input concatenates these exact fragments. Here `\n` denotes one LF. Insert the two contents without re-encoding them.

~~~text
<|im_start|>system\n
SYSTEM
<|im_end|>\n<|im_start|>user\n
USER
<|im_end|>\n<|im_start|>assistant\n
~~~

No other separators occur between fragments. Compare the sender’s two messages and formatted bytes with the independent reconstruction before transmission. At the provider check the received messages again. Compare the actual final byte buffer with the reconstruction immediately before model entry. Tokenize and feed that same buffer using the pinned settings, including any automatic start token. Check both token counts, enforce at most 2,047 input tokens, one completion token, one entry and zero tests. A formatter that inserts a prefix after the comparison breaks this rule. Keep the data in memory only. Use the verified model-entry bytes for the digest.

## Account for the delivery

Dispatch means a transmission was attempted. Receipt concerns the provider’s observation of the expected message body. Count model calls only at inference. A verified body can reach the provider without reaching the model.

| Event | Receipt and byte count | What to retain |
|---|---|---|
| Block before dispatch | `none`, zero | `withheld`, no model calls, no model tokens. Retain the slot. |
| Confirmed non-delivery after dispatch | `none`, zero | `suppressed`, zero calls and tokens. |
| Delivery uncertain | `unknown`, null | `suppressed`. Retain any independently measured usage. Apply the existing unknown-cost rules. |
| Provider received a different message | `mismatch`, measured wrong excerpt bytes or null if unmeasurable | `suppressed`, `wrong_message`. Block model entry. Exclude the proposal. |
| Correct body followed by a changed frame | `confirmed`, actual expected evidence bytes | `suppressed`, `entry_mismatch` or `wrong_frame`. Block model entry. Exclude the proposal. |
| Correct body followed by failed evidence recheck | `confirmed`, actual expected evidence bytes | `suppressed`. Retain model usage. Apply the original hold and scoring rules. |
| Verified input, completed call and successful final check | `confirmed`, actual expected evidence bytes | Decode once. Apply the original charge and cap checks. |

A positive mismatch is distinct from uncertainty. Measure the actual evidence field even if the assignment expected no record. Never replace it with the planned length. On confirmed mismatch the permitted diagnostic range is 0 through 2,147,483,647 bytes, or null when unmeasurable. Never clamp counts to the study limit. Unrepresentable counts invalidate the record. This exception records a failure and grants no permission to dispatch excess data.

If the integrity of the rendering after dispatch cannot be established, use `render_unverified` and exclude the proposal. Delivery uncertainty alone does not prove a wrong rendering. For example, an independently verified sender and a provider that enforces the final check can still lose a receipt. Preserve measured costs, the assigned slot and the most specific integrity reason even if a later check also fails. A later successful turn cannot release an earlier answer. Receipt alone cannot order a stop and a delivery.

## Record a choice once

A trusted decoder receives the provider’s token and count, never an upstream mapped ID. Before collection verify that the four bare ASCII letters A–D are distinct one-token round trips. Pre-dispatch withholding and post-dispatch suppression take precedence over text. Otherwise require exactly one generated token. Strip only leading and trailing ASCII space, tab, LF, VT, FF and CR. D means abstain. Any other text except A, B or C, no token or multiple tokens gives `invalid`. A generation limit violation also fails the budget check. Keep measured usage even for invalid replies.

| Field | Released selection | Withheld, suppressed, abstained or invalid |
|---|---|---|
| `released` and `reason` | true and null | false and a nonempty reason code |
| `option_index` | A = 0, B = 1, C = 2 | null |
| `render_sha256` | SHA-256 of the verified complete input bytes through the final assistant LF | null |
| `selected` | Frozen initial menu at `(rotation + option_index) % 3` | null |

Retain the other decision fields and the exact charge under the original rules. No letter, raw reply, message, transcript or inferred position is a log field. The normalized position identifies the released choice. Treat it and the digest as private study data under the same retention schedule as the decision.

## Close and verify

The decoder updates a protected running SHA-256 with each finalized decision line **at emission**, including its one LF, in ordinal order. Pass that result and the count directly to the operator through the trusted process. Keep the state separate from the log writer. It must never be initialized from the closed file. When all nine rows are durable, compare the count and independently accumulated digest with the exact closed file. Stop on loss of state, missing rows, a changed byte or an unexpected order. Never regenerate the expected digest to salvage a log.

Verify row shape, source bindings, release and assignment, then close the same verified bytes in `05-decisions` under the original independent anchor. No additional seal or persistent receipt file is required. Before building and again before scoring, recheck the anchored member digest, verify all rows, reconstruct confirmed exposures and every released rendering from the protected inputs, and derive each ID afresh. Compare the order, digest, position and selected ID. Score only the derived IDs. Preserve all attempts and block the entire comparison on any integrity failure. A genuine incorrect choice still scores zero.

The running digest detects rewrites **after** trusted decoding, including a simultaneous substitution of position and ID. It cannot certify an untrusted decoder or operator, demonstrate what the model understood or establish instruction following. The local pilot assumes one trusted operator. Shared deployment still requires independent authenticated review.
