# R10 · Was the lesson already stopped?

**Resolved on 22 December 2026.** The [approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#did-the-stop-precede-receipt) distinguishes evidence verified after a confirmed stop from a response withheld after receipt. The [previous version](../review-evidence/after-r09/2026-12-21-tree-ring-repository-lessons-design.md) preserves R09.

[Compare the events](index.html) · [Read the three findings](goldfish_review_report.md) · [Inspect the 14 edits](changes.csv) · [View the patch](r10.patch) · [Repeat the checks](checks/README.md)

## Try the two orders

Open the [timeline](index.html) with JavaScript enabled. Switch between **Stop first** and **Receipt first**. Both provider requests carried 386 evidence bytes. Both ended without a model call or an answer. Only the first shows a suspension confirmed before the provider checked the message.

Then choose **Overlap**. Switch the commit from early to late. The test driver knows which it did. The observer sees identical markers. Any rule that picks a winner from those markers gives the wrong answer in at least one case.

The page reads embedded data. It makes no network requests, updates no store and approves no change. The [raw observations](checks/observed/probe.json) and [classifications](checks/results.json) are available separately.

## What the author approved

- [E176–E189](goldfish_review_report.md#exact-replacements) address [M01, P05 and T02](../review-fresh/consolidated_review_report.md#L172-L180) together. All three reviewers rated their findings Major.
- Keep the R09 decisions. For future rounds, pair each with [one timing record](checks/delivery-order.schema.json) under the [same fifth seal](checks/contract.md#close-the-same-seven-stages). No event history is invented for earlier runs.
- Count verified exposure even if the answer was discarded. A confirmed stale receipt fails the safety test. Unresolved timing keeps the affected path paused. These checks say nothing about whether teams choose better tests.

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) has 29 of 41 findings resolved. Twelve remain across R11–R14. R11 asks how to report an interrupted round. The local pilot assumes one trusted operator. Shared deployment requires independent authenticated review.

## Verify after extracting

Run from the extracted root with Python 3.12, Git and Node.js 24. Keep assertions enabled. The offline checks need no source checkout, model weights, credentials or network access.

~~~bash
sha256sum --check --quiet review-r10/packet.sha256
python3 -B review-r10/verify_packet.py
~~~

The [pre-approval archive](before-approval.zip) preserves every changed file and the original manifest. The [verifier](verify_packet.py) reconstructs the reviewed packet, checks the previous approval, matches all three findings to the original reports and reconstructs every replacement from the viewer, report and index. It tests both patch directions in a temporary directory, then runs the [offline checks](checks/README.md#verify-the-records-offline). The manifest detects differences from the packaged bytes. It cannot authenticate the observer or establish a deployment decision.
