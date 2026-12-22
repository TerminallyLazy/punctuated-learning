# Tree Ring Memory · Complete design review

**22 December 2026 · Review complete, recommendations open.** Read the [decision and blockers](consolidated_review_report.md#decision-for-the-operator), inspect the [recorded cases](checks/README.md) or download the [traceability matrix](traceability.csv). The two [R14 changes](../review-r14/goldfish_review_report.md) are part of the [frozen design](design/2026-12-21-tree-ring-repository-lessons-design.md). The prior 41 design findings remain resolved. This review produced 53 observations grouped into **3 blockers, 15 major actions and 3 nits**. No new recommendation has been applied.

Open [index.html](index.html) locally after extracting the packet. The viewer contains the five recorded cases, findings, design text and acceptance checks. Select an experiment and change its case. Search by keyword, reviewer, severity or ID. Expand a finding and then its cited text. Direct links such as [G02](index.html#G02) and [K12](index.html#K12) select the relevant action. The viewer makes no network requests, stores no answers and cannot approve, file, release or run anything.

## Who read what

The [approved text](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) and frozen copy are identical. The implementation plan starts at line 180. All 246 Markdown links were inventoried, including internal links, repeated targets and file fragments. They resolved locally. The [context list](context.txt) has 101 distinct files, with [digests](inputs.sha256) relative to the extracted root. The reviewed text did not change between stages.

| Stage | Scope | Reviewer sessions | Findings |
|---|---|---|---:|
| [5 · Architecture](zoom_out_report.md) | 1–621 and context | Architecture, inventive catalyst | 8 |
| [6 · Comprehension](comprehension_report.md) | 1–621, design alone | Comprehension, with both paraphrases first | 5 |
| [7 · Feature critique](critic_report.md) | 1–179 and context | Design, structure, feature style | 9 |
| [8 · Second architecture pass](intermediate_zoom_out_report.md) | 1–621, context and Stage 5 | New architecture reviewer | 3 |
| [9 · Implementation](implementation_readiness_report.md) | 180–621 and context | Readiness, codebase details, implementation style | 28 |

All ten sessions returned a review. Each started without the author’s conversation history. The role assignments were separate, using the same model and shared filesystem. The context inventory records what was supplied. Reviewers could inspect relevant source and test references. It does not claim exhaustive line-by-line inspection of every dependency. Stage 8 intentionally checked the initial report. Structure found no issues. Static review and follow-up executions are identified separately. This provides independent readings of one document. Shared deployment still requires enforceable, independently authenticated review.

## How to interpret the evidence

- [G01](consolidated_review_report.md#g01) and [G02](consolidated_review_report.md#g02) affect different parts of the same sequence. Investigating on the original base fails on the pinned CLI. The version 1 readers also reject all four schedules that file both historical observations before either current one. Solving either alone leaves the other failure.
- [G03](consolidated_review_report.md#g03) affects local recovery. The [real CLI exercises](checks/README.md#what-can-the-operator-confirm) used synthetic measurements and temporary stores. The separate approval controls isolate what the ledger allows. Do not bypass a stop in real work.
- [The scripted runs](checks/README.md#what-the-ordinary-reports-preserve) used a fresh source build and a pinned a0lite host. The [receipt and Finder examples](checks/README.md#what-can-the-probes-establish) use test doubles or normalized fixtures. The [proposal example](checks/README.md#could-two-operators-choose-different-work) uses fictional candidates. These tests establish specific behaviors and gaps. They provide no estimate of learning on new work.
- The [strict decoder reference](references/punctuated/contracts.py) is an unchanged copy of `punctuated/contracts.py` from `TerminallyLazy/punctuated-learning` commit `405b56681973245de40344e9de33fbb95ba2c362`. It is included so the decoder comparison also works in the standalone packet.

## Verify the packet

Use a clean copy on Linux with Python 3.12. From the root containing `review-complete` run the following command.

```bash
python3 -I -B review-complete/verify_packet.py
```

The default check validates [packet contents](packet.sha256), the R14 baseline, review inventory, design excerpts, ratings, links between findings and actions, viewer data and offline evidence. It replays the Python record readers and simulated cases. Add `--node` for the JavaScript record readers with Node.js 20 or later. Add `--binary "$CLI"` with the absolute path of a trusted, pinned `tree-ring-lessons` executable to repeat all five CLI checks in temporary homes. The expiry case crosses a real deadline.

For a fresh build and host runs, use the [reproduction guide](checks/README.md#reproduce-the-checks). To replay the earlier accepted patches and reviews, follow the [R14 verification instructions](../review-r14/README.md#verify-the-packet). Digest checks establish correspondence with the supplied files. Retain the archive digest separately to detect replacement of the entire packet.
