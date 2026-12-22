# Tree Ring Memory research lab

**21 December 2026 · Local research branch · Before independent review**

A redacted decision disappeared from Tree Ring’s new brief. A resumed a0lite chat still sent a previous copy to the scripted provider. Even a summary made after withdrawal could repeat it. That is the most important constraint on the design. **Check permission again before resuming, compressing or acting on a memory.**

## Start here

1. Open [the offline lab](memory_lab.html) in a browser with JavaScript enabled. No installation, server, sign-in or model is needed. With February 2 selected, move the evidence cutoff from February 2 to February 3. Then try the withdrawn record and the two-date comparison. All 2,352 combinations replay real command outputs on fictional records.
2. Read [the illustrated field note](field_note.pdf) for the decision, diagrams and findings. Its opening page has a linked index. The [working design](working_design.md) specifies when to save something, where it belongs, what should expire and which decisions belong to an operator.
3. Read [the measurements](measurements.md) and [the evidence review](evidence.md). Separate the cost of losing a source, failing to find it, sending it to the wrong person and misunderstanding an exception. These require different tests.
4. Review the [implementation and checks](verification.md), [operator guide](timeline.md) and [reproduction instructions](REPRODUCE.md). The [patch](tree-ring-memory.patch) and [Git bundle](temporal-memory.bundle) are alternative ways to inspect the same change. The supplied [MIT license](LICENSE-Tree-Ring.txt) accompanies Tree Ring source and the adapted host test.

## What changed

| Stage | Status | Scope |
|---|---|---|
| Dated facts | Implemented on local Tree Ring commit `c51ec74` | Operator writes, bounded point reads, all-or-nothing two-date comparison, expiry, review, scope separation and version checks |
| Ordinary memory | Existing Tree Ring lifecycle | Existing startup and keyword paths omit the new dated rows. The experimental format requires offline opt-in. |
| Semantic recall | Offline comparison | Word matching and MiniLM together retained all marked evidence on 358 of 470 answerable questions, versus 337 for word matching. These are retrieval scores. No vector store was added to the branch. |
| Compact context | Local model trials | Two Qwen2.5 readers used verified, synthetic sources with tools disabled. The smaller reader’s simple schedule performance did not transfer reliably to exceptions. |
| Withdrawal | Demonstrated limitation | An external test controller blocked three affected chat IDs. There is no distributed erasure service. The test does not erase earlier files. |
| Team learning | Research only | The peer examples failed on new tasks. Changing a prior color changed answers to unrelated packaging questions. No shared policy, training update or release has been activated. |

A new fact and a new team rule need different treatment. Correct a fact or stop its use as soon as authority changes. Keep behavior fixed between reviewed releases. Try a candidate lesson on unfamiliar work without its teacher, keep the failures as tests, and charge the cost of teaching.

Use a disposable database. Opting in changes the store format. Stop other clients first. Agent and project names select records and confer no permission. A generic command line, inventory, export, database file or saved chat may expose private information. The examples use synthetic content. Nothing was pushed upstream or installed into an existing user instance.

## Method and access

This is a follow-up to the punctuated learning study. The [EGM Brainstorm workflow](https://github.com/google/elephant-goldfish-model/blob/95a088f4348798a1e0053d026d27d9b4b81ec613/skills/egm-brainstorm/SKILL.md) calls for a clear use case and explicit readiness before independent review. The fictional schedule is a test case. It sets no real retention policy. The outstanding choice for a pilot is one recurring decision, who owns the source, and what makes an old answer unsafe to reuse.

The requested curated package was unavailable here. I used the publisher’s public [AI Engineering](https://github.com/imMamdouhaboammar/matts-skills-into-chatgpt/blob/main/skills/ai-engineering/SKILL.md) and [ML Best Practices](https://github.com/imMamdouhaboammar/matts-skills-into-chatgpt/blob/main/skills/ml-best-practices/SKILL.md) instructions for comparison design and verification. Life Science Research and PubMed informed the human-memory discussion. I could not access the separately tagged browser skill “ai ml skills”. The evidence review identifies primary sources, preprints and engineering inferences separately.
