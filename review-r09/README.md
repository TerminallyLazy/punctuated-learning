# R09 · Did the team choose that test?

**Resolved on 22 December 2026.** The [approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#check-the-sent-message-and-the-released-choice) adds checks for the assignment, message, choice and log. It keeps the existing seven closures and applies a new format only to future decision rows. The [prior version](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md) and [original findings](../review-fresh/consolidated_review_report.md#L162-L170) remain available.

[Run the replay](index.html) · [Read the findings](goldfish_review_report.md) · [Inspect the 13 edits](changes.csv) · [View the patch](r09.patch) · [Check the evidence](checks/README.md)

## Try one failure

Open [the replay](index.html) locally. Start with **Scanner · prior**. The reader picked `link` every time. The old scanner failed `status`. Choose **Original lookup** to see three misses. Choose **Shift one place** to see three apparent hits from the very same choices. Each replacement ID is on the menu. The simulator rejects all three. **Wrong excerpt** shows the separate a0lite delivery check.

Only the lookup is changed for the illustration. The original 54 positions agree with the archived log. The page reads embedded data and makes no requests, writes no choice and approves no change.

## What the author approved

- [E163–E175](goldfish_review_report.md#exact-replacements) specify the two message comparisons, position decoding, rejection rules and independent check at closure.
- The [decision contract](checks/contract.md), [schema](checks/decision-v2.schema.json) and [reader profile](checks/profile.json) specify exact bytes and allowed records. The older study record definitions and evidence keep their original meanings.
- The [diagnostics](checks/README.md) support the design. The eventual transfer commands still need to implement and pass these checks. No new lesson, transfer result or deployment follows from a successful replay.

## Verify after extracting

Run from the extracted root with Python 3.12, Git and Node 24. Leave assertions enabled. No checkout, model download, credentials or network service is needed for this verification.

~~~bash
sha256sum --check --quiet review-r09/packet.sha256
python3 -B review-r09/verify_packet.py
~~~

The [pre-approval archive](before-approval.zip) retains the original manifest and all files that changed at acceptance. The verifier reconstructs the reviewed packet, checks the previous approval, traces both findings to the original reports, compares the viewer and all replacement blocks, applies and reverses the patch on a temporary file, and reruns the offline exercises. The [optional local replay](checks/README.md#repeat-the-local-probe) is separate.

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) has 15 findings open across R10–R14. The next action asks whether a stop preceded delivery. The local pilot uses one trusted operator. Shared deployment requires independent authenticated review.
