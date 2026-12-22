# Goldfish review record

**21 December 2026 · BRAINSTORM · 7 of 7 reports received**

The [concepts brief](../concepts_brief.md) combines the findings below. The native tool returned canonical task names as reviewer IDs. Each link opens that reviewer’s raw findings, including the files they reported reading.

| Native reviewer ID | Raw findings | Status | Saved by |
|---|---|---|---|
| `/root/egm_synthesizer/design_critic` | [egm-design](design_critic.md) | Received · all reads complete | Synthesizer |
| `/root/egm_synthesizer/codebase_details` | [egm-codebase-details](codebase_details.md) | Received · all reads complete | Reviewer |
| `/root/egm_synthesizer/zoom_out` | [egm-zoom-out](zoom_out.md) | Received · all reads complete | Reviewer |
| `/root/egm_synthesizer/comprehension` | [egm-comprehension](comprehension.md) | Received · all reads complete | Synthesizer |
| `/root/egm_synthesizer/implementation_readiness` | [egm-implementation-readiness](implementation_readiness.md) | Received · all reads complete | Reviewer |
| `/root/egm_synthesizer/structural` | [egm-structural](structural.md) | Received · all reads complete | Synthesizer |
| `/root/egm_synthesizer/inventive_catalyst` | [egm-inventive-catalyst](inventive_catalyst.md) | Received · all reads complete | Synthesizer |

## Timing and isolation

The native tool accepted the seven launches between approximately 16:19 and 16:20 UTC. The host allowed seven active agents including the parent and synthesizer. The first five reviews overlapped. Structural started after design finished, and inventive catalyst started after comprehension finished. All seven final replies arrived before synthesis. No retries were needed.

Each native `collaboration.spawn_agent` call used `fork_turns: "none"`. Each reviewer received its role, its own persona path, the target, two selected readings and the reporting instructions. Zoom-out also received its [standard](https://github.com/google/elephant-goldfish-model/blob/95a088f4348798a1e0053d026d27d9b4b81ec613/resources/document_standards/zoom-out-standard.md). No earlier findings or parent conversation were supplied. Reviewers were instructed to avoid chat history, memory services, peer reports and other sources. They shared the filesystem. Exclusion of host instructions and access to shared resources were not independently tested.

The initial dispatch requested a report file. The persona instructions require read-only review. Three reviewers had already saved their own reports when the clarification arrived. The synthesizer saved the other four reports from the reviewers’ native messages. All seven native replies confirmed the reads and supplied findings. The reports record those confirmations. The host did not expose independent file access logs to the synthesizer.

## Sources and limits

Reviewers assessed the stated behavior and the reported measurements. This review did not inspect implementation code, perform a repository-wide search for reusable components, run the tests, or check raw reader responses. Reuse recommendations rely on the protocol. This record covers the versions below. The SHA-256 values were taken at synthesis.

| Shared source | Lines | SHA-256 |
|---|---:|---|
| [Working hypothesis](../working_hypothesis.md) | 1–19 | `a876e99db47b756e687e5c203ea7a73b70493103ea4b9e0518323d221ee0ff22` |
| [Repository lessons](protocol-at-review.md) | 1–109 | `572e5d5987e945a17097ac6d28faa11b524ec8a94de77a30f1f194d6d1572af2` |
| [Reader summary](../results/reader_summary.json) | 1–118 | `d471d1b6b25a60c862fddc92c61eb717b0de565278d0387872928cec848a571a` |
