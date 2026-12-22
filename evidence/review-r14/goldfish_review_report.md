Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../review-evidence/after-r14/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–621 after application)

**R14 resolved on 22 December 2026** · Both edits accepted and applied

[Explore the examples](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r14.patch) · [Change index](changes.csv) · [Evidence and tests](checks/README.md)

## What does a reply prove?

A scripted a0lite turn answered “done” twice with the Global layer inactive. A second variant answered “done” twice with Global active and a receipt present. The expected project note was never part of either test.

| Question | What to inspect |
|---|---|
| Did a0lite answer? | The [scripted turn](../lessons/experiments/intervention_host.py#L27-L45) reached the provider and returned the expected message. |
| Did Global activate? | The [host test](../lessons/experiments/boundary.py#L133-L137) checks the layer and its activation receipt separately from the reply. |
| Did the agent retrieve this project note? | Look for the [specific note in a later workflow](../lessons/experiments/selection_oracle.py#L75-L118). The Writer test exposed a miss that an inferred project name concealed. |
| Can a teammate use this lesson now? | Check the approved ID against the current build, applicable host and review window. The [replay](../review-r13/checks/README.md#three-filing-decisions) withheld the same ID after two different codebase changes. |

## Decision

The author accepted **E234 and E235**. E234 introduces the three systems at the start of the design. E235 connects the historical comparison to both checks in the code. Both [R14 findings](../review-fresh/consolidated_review_report.md#r14-explain-the-three-systems-and-link-both-checks) retain their Nit ratings. Both recommendations were **PROPOSE FIX**. Zero contested, escalated, declined or unresolved in R14.

All [22 focused Rust tests](checks/results.json) passed on the pinned Tree Ring revision. The examples reuse measured host, Writer and ledger records from different experiments. The tests check the cited behavior. Reader comprehension has not been measured. Original line numbers refer to the [362-line review snapshot](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). The two edits were applied to the [615-line R13 design](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md).

## Prioritized Findings & AI Suggestions

### C04 · R14 · Orientation to the existing system [`egm-comprehension`] - Severity: Nit

* **Affected Scope:** [14](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md#L14) (Overview)
* **Reviewed version:** [14](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L14) · [20–24](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L20-L24) · [67](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L67) · [75](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L75) · [209](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L209) · [278](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L278)
* **Discrepancy Description:** The ordinary store, host activation and lesson lookup need a short introduction.
* **Rationale:** [Stage 6 · C04](../review-fresh/comprehension_report.md#L21)

  > The examples let me infer that Tree Ring stores project notes and a0lite hosts a memory plugin. A short introduction connecting the ordinary note store, the plugin’s Global layer and the separate lessons reader would make it easier to understand why a completed turn, activation and successful recall are three different outcomes. The distinction arrives most clearly in the experiment instructions near the end.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The overview introduces a learning team before explaining what the underlying systems do. A reader can mistake successful delivery for successful retrieval. In [one historical variant](../lessons/results/interventions.json#L280-L311) a scripted reply arrived twice without Global activation. A [second variant](../lessons/results/interventions.json#L472-L503) produced the same reply with activation. The [project-note test](../lessons/experiments/selection_oracle.py#L75-L118) asks whether the next workflow can see the intended text. A [lesson read](../lessons/operator.md#L89-L100) asks whether the team can still rely on a reviewed result. Defining those checks up front makes the later failure examples interpretable.
* ***Proposed Edit:***
  * **Location:** [E234](#e234)
  * **Change:** Add three short bullets after the overview’s introduction. Identify the evidence needed for project recall, Global activation and reuse of a reviewed result. The linked block contains the exact replacement text.

### S01 · R14 · Link both implementations of the comparison rule [`egm-structural`] - Severity: Nit

* **Affected Scope:** [92](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md#L92) (What earns a ring)
* **Reviewed version:** [88](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L88)
* **Discrepancy Description:** The comparison rule names two implementations and links to just one.
* **Rationale:** [Stage 7 · S01](../review-fresh/critic_report.md#L29)

  > Line 88 names two components and links to one. Link [the SQLite approval check](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L403-L409) and [the core comparison rules](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358) separately.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The current link opens the whole core file. It omits the call site that retrieves the selected observation for this lesson. [SQLite](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L403-L409) performs that lookup inside approval, then calls [`supports_contrast`](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358). The [SQLite test](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L642-L664) rejects a same-outcome comparison and accepts an earlier opposite result. Direct links let maintainers check both parts without changing the rule.
* ***Proposed Edit:***
  * **Location:** [E235](#e235)
  * **Change:** Replace the combined link with precise ranges for SQLite’s lookup and the core eligibility rule. Preserve the existing chronology, review and guidance requirements. The linked block contains the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. The approved text matches the proposal byte for byte. The [packet verifier](verify_packet.py) applies and reverses the patch in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [R13 input](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md) | `81aa1d41b55df74f3da71525172157e3c0896f2d186af6b94474610ccceffa7d` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `ec50cdea2bb1615e08702ae487b88278b40f6280f24e659fc75d7cd1f829fc70` |
| [Run guide](checks/README.md) | `45c7392badd9067c2a25879410705f1f6284213271f8e4e17ad332f1dfb60307` |
| [Saved observations](checks/results.json) | `45bbe3df11fcf240380ba42ba9376da79701d6880d51c754fb6d41467478c64e` |
| [Offline verifier](checks/verify.py) | `7ec0074b2c56d0e42c8e94a305c2fe3efc8887b57d0c21cc4c6d8e2819635c62` |
| [Patch](r14.patch) | `de20f4a5dc0e6de7ab9177c3d1e6958e69b624ba0024148809505f65842cb3a2` |

### E234

**R14 · Introduce project notes, plugin activation and the lesson ledger**

Before [14](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md#L14) · Applied [14–20](design/2026-12-21-tree-ring-repository-lessons-design.md#L14-L20) · Findings C04

~~~markdown
Tree Ring Memory is the first project the agents will learn from. During routine work, the team can save a useful attempt, including a failure, without changing how other agents work. When a finding breaks down, the team can pause its use, compare competing explanations and test a correction. A fresh a0lite agent should be able to check the evidence without the original author present.

**What did the agent retrieve?**

- **Project notes.** Tree Ring stores notes for a project. To [verify recall](../../lessons/experiments/selection_oracle.py#L75-L118), open a later workflow in the same project and look for the specific note.
- **Plugin activation.** a0lite hosts Tree Ring’s memory plugin. Its [Global layer](../../Tree-Ring-Memory/docs/integrations/a0lite.md#L63-L72) carries preferences across projects. In one [controlled test](../../lessons/results/interventions.json#L280-L311), a0lite replied with Global inactive. Our [activation check](../../lessons/experiments/boundary.py#L133-L137) requires both the active layer and its receipt. A [receipt can record zero matches](../../Tree-Ring-Memory/docs/integrations/a0lite.md#L152-L156).
- **Team lessons.** The optional `tree-ring-lessons` command keeps a separate ledger of test results. Its [reader](../../lessons/operator.md#L89-L100) checks whether a reviewed finding still applies to the current build and, when relevant, the host.
~~~

### E235

**R14 · Link SQLite’s lookup and the core comparison rule separately**

Before [92](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md#L92) · Applied [98](design/2026-12-21-tree-ring-repository-lessons-design.md#L98) · Findings S01

~~~markdown
- **Historical comparison.** At approval, `--contrast` names one retained observation by its distinct ID. It may predate the immediate predecessor. The [SQLite approval check](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L403-L409) looks up that ID for the current lesson and calls the [core comparison rule](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358). The rule requires the same lesson, check name and probe digest with opposite conclusive outcomes. The earlier observation and filing times must each be no later than their counterparts on the head. The earlier entry must pass its own clock, suspension, review and expiry checks. The head’s approval authorizes this historical use. The earlier observation does not require a separate approval as live advice. Preserve its own revision and host even when they differ from today’s. Only the head supplies guidance. A historical comparison remains optional for ordinary recall. The [transfer study](#6-test-whether-the-next-agent-chooses-a-better-check) requires a specific earlier failure in both evidence conditions.
~~~

## Remaining scope

All [41 findings in this review](../review-fresh/consolidated_review_report.md#priorities) are resolved at the design stage. The source reports retain their original ratings. The [previous design](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md) and [pre-approval files](before-approval.zip) preserve the decision history. Transfer to unfamiliar work remains unmeasured. Shared deployment still requires independent authenticated review.
