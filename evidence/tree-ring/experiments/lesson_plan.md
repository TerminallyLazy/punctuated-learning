# Does keeping a peer's success change future answers?

**Exploratory plan before the new trials, 21 December 2026.** The earlier exception sets, including both readers' outputs, are now development data. This is a same-author diagnostic. It is not an independent replication or an external preregistration. The evaluation is offline completion of synthetic questions via a0lite. No multi-agent reviewer, online adaptation or production change is involved.

## One controlled choice about storage

Take the statement-last trials on shipment label colors. The small reader failed on at least one side of each of the first two paired records. The larger reader succeeded on both sides. On the next two, both succeeded. In each group, one record puts the usual color first and the other puts the exception first. This gives two equally structured collections of verified successes with short, familiar, one-word values. No colors will be answers on the new tasks.

Before running the new trials, build two example cards using the earlier verified answers. One comes from examples the recipient mastered. The other comes from examples only the larger reader mastered. Do not name the reader in the prompts. Save the exact statement and the two contrasting uses on each. Compare their actual token counts and check that removing the colors makes the two cards identical. An answer key can supply the same text without a second reader. The cards deliberately discard who made an error and why. This tests what survives that compression. It cannot identify a causal effect of having a team.

## New questions

Use four new properties with four value rotations each. Two properties preserve the earlier sentence style and two change its phrasing. Reverse clause order on half. Each source gets two questions. Only one meets the exception. Ask two more with missing evidence per topic. For each of these 40 questions, supply the same verified, compact dated source across conditions, or [] if missing. No access to the earlier conversations. Check against the Rust timeline command, which also sees an outdated record and a private decoy. Stop on any false disclosure. The missing-evidence prompts are forced diagnostics. A real host should stop before the model.

Test five displays for the smaller Qwen2.5-0.5B-Instruct reader and an additional untreated Qwen2.5-1.5B-Instruct reference. Use the same quantization, instruction, host and exact output grader as the earlier exception test. Vary only the optional prefix in the user message.

1. **Bare.** No lesson.
2. **Own.** Its two prior verified successes.
3. **Peer.** The two prior verified successes it missed.
4. **Rule.** A short handwritten instruction for choosing between the usual value, the exception and UNKNOWN.
5. **Diagnosis.** The peer display with a warning derived from the recurring error, repeating one answer across the pair.

Use the provided seed 20261221 for generation and shuffle case and arm pairs within each model with seed 20261223. One invocation in a fresh chat per trial. Reset the model and clear its key/value cache on every call. No tools. The case list and prompts are fixed before the first run. No post-score prompt optimization or case removal.

## Scoring and decision

Primary comparison is peer versus own on number of sources with both questions right out of 16, with gains and losses. Also compare each display with bare and diagnosis with peer. Show empty-source abstentions, answer-level counts, old color intrusions, tokens and any regressions. Record the results by property and order. A strong alternative is simply using the more capable reader. Its compute cost differs. All contrasts except peer versus own can differ in prompt length. Compare actual input and output counts without treating token parity across models as equal compute. Count creation cost separately.

A candidate example set is worth independent retesting only if it beats bare, own and the simple rule on pairs, loses no successes to bare, and refuses every empty case. Never automate this workload on the basis of this study. A win limited to a visible, externally supplied example is a prompt effect. It does not establish weight learning, peer necessity, autonomous lesson discovery or a particular timing advantage.
