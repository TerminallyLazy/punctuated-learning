# Local reader study plan

Test whether a small real language model can read a policy decision across time. This isolates the reader, with a trusted host providing the correct project, topic and query times. The questions are synthetic and manually labeled before inference. No peer, training, external action or model-selected identity is involved.

The five worlds cyclically rotate weekday values. Each has four private observations, plus unrelated records in other partitions that must never reach a prompt. Use two phrasings of six questions, for 60 paired cases. Three are answerable (earlier, exact boundary, current). Three call for UNKNOWN (a late report not yet known, overlapping reports, a gap after a period ends). All facts are fictional. These dependent permutations of one structure do not support generalization claims.

Use fresh isolated A0 Lite 0.19.0 pipe processes, the same short system instruction, no tools, and one local Qwen2.5-0.5B-Instruct Q4_K_M completion per case and view. No key or network provider. The model server listens on loopback only. Greedy decoding, maximum eight generated tokens. Never ask the model to access the database. Feed only records from the correct partition that were known by the query cutoff.

1. **Available history** supplies all known rows, in recorded order.
2. **Latest** supplies the last known row, preserving its dates.
3. **Resolved** supplies the complete row the new Rust command permits, or an empty list. No status hint. Use the same display format across arms.
4. **Enforced** reuses the resolved result. If the host has no admissible evidence, stop before inference and answer UNKNOWN. On other trials use the model's resolved response unchanged. This is a deterministic counterfactual for skipped calls.

Score exact weekday or UNKNOWN, ignoring case, surrounding whitespace and a final period. Invalid and empty answers are wrong. Report positive and abstention scores, paired changes, inputs and outputs. Check printed packets against the fixture independently. Record any departures from the plan. There is no attempt to fine-tune a prompt, infer a retention interval or compare model families.

## Recorded amendment after the first run

The first run reused the inference server's normal prompt-prefix cache across otherwise fresh chats. Two of ten identical latest/resolved current prompts produced different completions. We preserve that run as `reader_warm.jsonl`. For the primary rerun, explicitly reset model state, key/value cache and seed on every request. Keep the same input order, model, schedule, system message, answer normalization and expected labels. Verify exact response agreement on every duplicated prompt. This is a procedural correction on an already inspected fixture.

Add a separate exploratory fourth model input, **compact**. Render the resolved observation as a source-labeled line with the original sentence last. Keep the reference, record ID, report date and both endpoints. All example times are midnight UTC, so date-only display is lossless here. Authorization, project, scope, review and expiry remain enforced and available in the host packet. No-evidence input stays identical. The compact test reuses the same cases after seeing errors and cannot confirm a format advantage on new tasks. It does not silently replace a failed condition.
