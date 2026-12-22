# A shorter display still has to preserve exceptions

Exploratory follow-up. The first schedule study had one weekday per record. Partial results showed poor extraction from full JSON and promising performance from the compact view. That setup lets a model answer by repeating the last weekday it sees. This plan is fixed before running the new tasks. The same author designed all materials.

## Fixture and contrast

Use four new properties. Each has four possible one-word values rotated in order. Each of the 16 independent synthetic records describes a default value and a distinct exception. The same record receives two queries, only one of which triggers the exception. Alternate which clause comes first by rotation. This creates 32 answerable trials. For each domain add two trials with no admissible observation. Every arm gets identical empty input for those 8 controls. The host supplies trusted agent, project, topic and times. No semantic ranking. Use one packet from a real Rust CLI read per record, with one out-of-window counterexample in the same partition and a private decoy in a different partition. Check the selected packet against the fixture before inference.

Compare three displays. **Full** is the original JSON array. **Compact** keeps the exact source sentence, ID, reference, arrival day and both window dates. The full validated record remains at the host. The original sentence comes last. **First** moves that sentence to the top of the compact rendering, keeping all fields. Use only midnight UTC timestamps. Separate these effects from a change of evidence, an answer hint or a model deciding access. The format change affects both length and structure. It is not a pure test of token count.

## Runtime and scoring

Test Qwen2.5-Instruct 0.5B and 1.5B Q4_K_M via the same isolated A0 Lite 0.19.0 pipe and local transport. Each model gets 40 cases in three views, 120 calls. Use one shared system instruction, greedy decoding, fixed seed, 8 output tokens, fresh chats and a cleared model cache. Randomize the input order with seed 20261222 and use identical order for both models. Do not provide examples or answer options. Check all repeated prompts. Compute a case-insensitive exact single-word match allowing a trailing period. Any invalid result is wrong.

**Primary endpoint** is correct on both questions for the same source out of 16 pairs, full versus compact, by model. Report correct default and exception answers separately. Show compact-first as a position diagnostic, plus input tokens, gains and losses, and correct abstentions for empty records. Repeating a fixed field from the same source on both questions cannot pass a pair. No pooled significance or claims about general reader quality. Inputs are authored, highly patterned and small. This illustrates whether an apparent win transfers, at very small scale, to different tasks with conditional meaning. A single wrong exception is enough to withhold automatic execution in this illustration.
