# Review packet · Tree Ring Memory

Start with the [independent review](consolidated_review_report.md) or the [offline viewer](index.html). For the accepted A13 and A14 edits, use the [annotated report](../review-minor/goldfish_review_report.md) and [exact patch](../review-minor/tree-ring-minor.patch). The [worked example](lesson_handoff.md) explains why the historical observation matters when a cause is unknown.

## Which file is which?

| Document | Purpose | SHA-256 |
|---|---|---|
| [Preserved input](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md) | A01–A12 incorporated, 360 lines | `90a97767c784eee02a22a21fc98074d7a01d5e574f591b697fed64e8c4bf9dfe` |
| [Review copy](design/2026-12-21-tree-ring-repository-lessons-design.md) | Matches the [preserved A14 design](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md), 362 lines | `2367ae3de252d7ad7ed27515083126ebd982d4ce93ef46009f3c4c2a63e9424a` |
| [Applied patch](../review-minor/tree-ring-minor.patch) | Two replacements per original action | `ce27dafd9eb5e80efb46125f862db71a178f13cc7d3f111e40e85402add52aa8` |

The author accepted the four edits on 21 December 2026. The [original review archive](../tree-ring-fresh-review.zip) preserves the earlier status, documents and manifests. The live A12 manifest refers to the preserved input by its new path with the same digest. This directory records the 21 December review against the preserved 362-line design. The author accepted R01 and R02 on 22 December. Their 15 edits are in the subsequent 383-line design. The author subsequently accepted 30 edits for R03–R05. Those changes cover containment, the original review and expiry dates, and the evidence available to a new agent. That design had 419 lines. The 18 accepted R06 edits brought it to 438 lines and required the operator to verify the assigned proof and report for both observations at each gate. The 17 R07 edits brought the design to 464 lines and added a versioned record contract with independently checked limits. The ten R08 edits brought the design to 487 lines and specified the three Finder checks, when to withhold a score and when to block release. The 13 R09 edits brought the design to 500 lines. The new decision records check the message received and the selected test against the frozen assignment. The 14 R10 edits brought it to 522 lines and separated a confirmed stale receipt from a later suppression or an uncertain order. The 16 R11 edits brought it to 540 lines and require a private record of interrupted work even when no score is possible. The 14 R12 edits brought it to 559 lines and added [runnable checks](../review-r12/README.md) on an amended Tree Ring commit. The 14 R13 edits brought it to 615 lines and clarified [filing, approval and model access](../review-r13/README.md). The two [R14 edits](../review-r14/README.md) brought the design to 621 lines and explain how to verify memory behavior. This review preserves the original 41 ratings and 14 actions. The [current status](consolidated_review_report.md#priorities) shows all 14 actions resolved at the design stage.

## Method and scope

The frozen review used Tree Ring branch `research/repository-lessons` at `3ad0746213952b8d98fb5f0e093b47f9cb843025` and EGM resources at `95a088f4348798a1e0053d026d27d9b4b81ec613`. The [reading list](context.txt) records absolute paths from the original cloud workspace. The [input manifest](inputs.sha256) records the same 75 files and the candidate using relative paths. The first review’s outputs, pending patch, new tests and conversation were outside the reviewer inputs.

| Stage | Independent roles | Additional context |
|---|---|---|
| [5](zoom_out_report.md) | Architecture and Inventive Catalyst | Entire design, source list, architecture standard for the architect |
| [6](comprehension_report.md) | Comprehension | Both sections, no linked material or document standard |
| [7](critic_report.md) | Design, structure and feature style | Feature only, source list, feature standard for design and structure |
| [8](intermediate_zoom_out_report.md) | Second architect | Entire design, source list, architecture standard and the Stage 5 report from this review |
| [9](implementation_readiness_report.md) | Implementation readiness, codebase details and plan style | Detailed plan only, source list, implementation standard for the first two roles |

Each session began without prior chat history. Readability checks covered all assigned paths. Source-aware reviewers inspected the relevant portions of that list. These ten AI reviews share a model and overlapping evidence. Agreement is useful for finding issues and cannot establish independent empirical replication or authenticated human approval. The Stage 6 paraphrases and findings are verbatim. The other reports organize each reviewer’s findings and preserve individual ratings. The [matrix](traceability.csv) gives one primary action for each finding.

The [post-review checks](checks/README.md) and [A13–A14 checks](../review-minor/checks/README.md) used existing code, published research artifacts and disposable fixtures. The [Finder fixture](../lessons/experiments/finder_paths.py), [handoff fixture](../lessons/experiments/handoff_test.py), [selection log](../lessons/results/selection.jsonl) and [selection outcomes](../lessons/results/selection_edits.json) were verified separately against [the original manifest](../lessons/MANIFEST.sha256). They were outside the reading list. The protocol check includes a small dependency model and illustrative event orders. It does not claim new model performance. No missing reviewer was replaced by coordinator analysis.

## Reproduce the checks

Extract the archive and work from the directory that contains `review-fresh`. The HTML viewer embeds the findings, reviewed lines, four applied edits and writer example. It works without a server. Keep the extracted files in place for its links to reports, evidence and source.

With Python 3.11 or newer and Git, run `python3 -B review-fresh/verify_packet.py`. The [verifier](verify_packet.py) checks the manifests, compares the viewer, matrix and review, replays the patch in a temporary directory and reruns both offline checks. It leaves the approved file unchanged. Checksums can identify changes relative to the snapshot. They do not authenticate the reviewer.

The individual checks can also be run from the extracted root.

~~~sh
sha256sum --check --quiet review-fresh/packet.sha256
sha256sum --check --quiet review-fresh/inputs.sha256
sha256sum --check --quiet review-major/resolved-inputs.sha256
git apply --no-index --check --reverse --whitespace=error-all review-minor/tree-ring-minor.patch
python3 -B review-fresh/checks/check_protocol.py
python3 -B review-major/checks/check_scoring.py
~~~

Compare the last two outputs to [protocol.json](checks/protocol.json) and [scoring.json](../review-major/checks/scoring.json). The new packet manifest covers every other extracted file, excluding itself. The previous manifest checks historical inputs as they existed after A12. Older proposals and reports are retained so earlier references can be inspected in their original context.

The [pilot reproduction guide](../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) explains recovery from the archived Git bundle. The packet omits build outputs, a complete Cargo checkout, model weights and live ledgers. The three [disposable ledger checks](checks/README.md#reproduce-locally) require the pinned binary. A different rebuild is a distinct subject. The [cleanup and feature check](../review-minor/checks/README.md#reproduction) also requires Cargo and its full workspace.
