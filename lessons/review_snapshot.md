# Which Tree Ring Memory lessons still apply after a change?

**Author** Chadwick Jones  
**Date** 2026-12-21  
**Status** Working proposal after seven independent reviews

## Overview

A teammate can receive obsolete advice even when the code they are reading has stayed the same. In one experiment, changing how the writer stored a project name caused the unchanged reader to miss a note. In another, a plugin that finished a turn on a0lite 0.10.1 failed before the first model call on 0.11.3. A watch list can miss either change. [Working hypothesis, lines 5–11](working_hypothesis.md)

The pilot gives a teammate a fresh answer to three questions. What did we try? What happened? Which finding applies here? One local operator keeps the evidence private, checks the current checkout and relevant host, and decides what may be shared. **The most important gap is what happens when a safety failure interrupts a check before a new result can be recorded.** The previous advice could become available again when someone returns to the earlier checkout.

## Analysis

### Stop unsafe advice before deciding what replaces it

The [protocol, lines 26–44 and 77–88](reviews/protocol-at-review.md) already withholds advice on a revision mismatch. Recording a successor immediately suspends the prior recommendation. Neither step establishes that a safety incident before recording stays suspended across a restart or a return to an old commit. The [rollout review](reviews/implementation_readiness.md) recommends testing that gap first.

| What the operator sees | Proposed response |
|---|---|
| Different commit, dirty checkout or missing required host | Send no advice. Restore a trusted checkout or rerun the named check. Check a0lite only where the test depends on it. |
| Setup error or inconclusive check | Send no advice for this attempt. Repair the setup and retry. A nonzero exit alone cannot establish a reversal. |
| Observed reversal or safety failure | Stop serving the lesson immediately, even if recording fails. If the stop cannot persist, disable delivery. Require a fresh check and operator review before resuming. |
| Test changed | Treat the result as a new baseline. Keep earlier measurements in operator history and approve the exact new observation by ID. |
| Fresh `ready` response | Send only the complete approved brief. On other statuses, errors or malformed responses, clear prior text and proceed without the lesson. |

A measured failure can support a reviewed caution. Keep the observation, proposed cause and evidence source distinct. A new session limits reuse of old text. It cannot erase a copy in a saved chat or export. [Operator workflow](reviews/comprehension.md) · [Test identity and dependencies](reviews/structural.md)

### Does an older failure help the reader?

The [balanced comparison, lines 48–116](results/reader_summary.json) reports **80 correct answers with a compact pair and 57 with no record**. There were 26 gains and three losses. Across questions, 16 improved, 14 stayed the same and two worsened. The reported token figures rose from 113.4 to 287.7. Only the initial comparison included a current finding alone. The balanced result leaves the added value of the historical failure unresolved.

The [inventive review](reviews/inventive_catalyst.md) proposes two ways to test the trade-off.

1. **Separate the two forms of approval.** Allow a standalone observation or a pair with one earlier failure from the same check and test digest. Put the current finding first. Label the older result as history and omit its former guidance. The operator must distinguish a deliberate standalone approval from an incomplete pair. If a chosen comparison expires or disappears, withhold the entire pair.
2. **Prepare matched versions in advance.** On cases with comparable evidence, give separate fresh readers the same questions with no record, the current result alone, or the compact pair. This costs extra reader calls and excludes first observations from the paired comparison. Score first observations separately.

**Ideal outcome.** A teammate receives the shortest approved account that supports a sound decision. The operator can tell when adding history helped, when it misled someone and what it cost.

### Measure what actually reached the reader

For each local read, link a run ID to the reviewed observation, checkout, applicable host, test digest, policy, status and delivered byte count. Include empty reads and errors. Any delivery after a refusal is a safety failure. Keep text and transcripts out of this log. [Operational review](reviews/codebase_details.md)

Recheck withheld cases independently. Report obsolete advice delivered per obsolete case, useful advice withheld per valid case, unknown outcomes and checks run. Count setup failures separately. Track waiting time, build time and operator minutes. The 6,000-byte limit covers only the context string. Measure the full prompt with the recipient’s tokenizer. Monitor storage and evidence retention before reaching 256 series per scan or 512 history entries per key. [Capacity review](reviews/design_critic.md)

## Goals vs. Non-Goals

- **In scope** — One trusted Unix working tree, one local operator, a private ledger, fixed checks, fresh reads and offline comparisons. Keep team policy fixed. Treat file changes as reasons to investigate. The pilot cannot verify every external dependency.
- **Out of scope** — Shared write access, automatic policy changes, model approval, transcript storage, remote authorization and changes to ordinary memory. A label or local hash cannot establish who approved a lesson.

## Alternatives Weighed

| Option | Trade-off and proposed disposition |
|---|---|
| Retest only when watched files change | Saves work on harmless edits but risks missing a writer or host change. Compare offline with revision-only checks and fresh tests. |
| Require a contrary result every time | Gives historical context but excludes first observations and changed tests. Keep the comparison optional at approval. |
| Build a shared service now | Could coordinate reviewers but requires authenticated access and a decision about authority. Reuse the documented local companion and capture script during the pilot. |
| Give readers no record | Avoids stale advice and extra tokens. Keep this as the control and fallback because some paired answers regressed. |

These are review recommendations. The [simplicity review](reviews/zoom_out.md) and [protocol, lines 92–98](reviews/protocol-at-review.md) explain the local limits.

## Key Decisions & Staging for Next Steps

**Established in the hypothesis.** The local operator alone can reinstate advice. Untested revisions receive no action text by default. The authority to reinstate a lesson in a wider deployment remains open.

1. **Test suspension and rollback.** Interrupt recording after a safety failure, restart, return to the old commit and verify zero advice reaches a fresh reader. Exercise changed tests and missing contrasts. On failure, stop using the companion and return to the default build with a fresh session.
2. **Compare policies offline.** Keep live eligibility strict. Combine identical pending checks and limit simultaneous builds. Measure missed help, stale deliveries and operator effort before adding automation.
3. **Repeat the reader comparison.** Define scoring, denominators, token units and unacceptable mistakes first. Replay the three losses involving Finder metadata, same-name sources and local roots. Separate questions about earlier behavior from questions about current advice. Test unfamiliar cases before claiming broader gains.

### Review coverage

All seven reviewers completed their assigned reads and returned findings. The [review record](reviews/index.md) lists native reviewer IDs, timing and isolation limits.

| Reviewer | Status | Main concern |
|---|---|---|
| [Design](reviews/design_critic.md) | Completed | Recheck load and token cost |
| [Operational details](reviews/codebase_details.md) | Completed | What reached a reader after a refusal |
| [Zoom-out](reviews/zoom_out.md) | Completed | Reuse of the existing local tools |
| [Comprehension](reviews/comprehension.md) | Completed | Distinguishing past results from current guidance |
| [Implementation readiness](reviews/implementation_readiness.md) | Completed | Interrupted checks and rollback |
| [Structure](reviews/structural.md) | Completed | Dependencies and test changes |
| [Inventive catalyst](reviews/inventive_catalyst.md) | Completed | Whether the older failure adds value |

The review covered the hypothesis, protocol and aggregate reader summary. It did not inspect the implementation, rerun checks, examine individual answers or validate a live installation. The proposed safeguards and comparisons still need testing.
