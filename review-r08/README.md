# R08 · When does a refusal pass?

**Resolved on 22 December 2026.** [Approved R08 copy](../review-evidence/after-r08/2026-12-21-tree-ring-repository-lessons-design.md) · [Prior version](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md) · [Original findings](../review-fresh/consolidated_review_report.md#L152-L160)

[Try the comparison](index.html) · [Read the two findings](goldfish_review_report.md) · [Inspect ten replacements](changes.csv) · [Read the patch](r08.patch)

Tree Ring Memory reported `activation preflight storage unavailable`. Did the team find a regression? On a valid regular `.DS_Store`, refusing startup is a failure. On a verified symbolic link, the same refusal is the intended behavior. If the fixture could not be verified, the team cannot draw either conclusion.

The author approved all ten edits. Both Major findings are resolved. The [approved Finder rule](design/2026-12-21-tree-ring-repository-lessons-design.md#classify-finder-results) separates the three tests, checks that both repeats agree and keeps a link safety failure visible even when the result cannot be scored. The [evidence](checks/README.md) distinguishes 72 measured command outcomes from deliberate fixture changes and simulated cases.

## Try it in a minute

Open [the comparison](index.html) offline. In **Regular refusal**, both startup commands report the same error. Compare the two fixtures. Try choosing `startup` in all three positions. Then choose **Link accepted**. Even a correct set of choices leaves the safety hold in force. In the case with a link acceptance and a missing regular fixture, the failure remains visible and the score is withheld.

These controls illustrate a scoring rule. No choice saves data, approves an edit, runs a model or changes the pilot. The [annotated report](goldfish_review_report.md) includes the exact applied text for readers without JavaScript.

## Verify the packet

From the extracted root, use Python 3.12, Git and Node 24 with assertions enabled. Verification uses local files only.

~~~bash
sha256sum --check --quiet review-r08/packet.sha256
python3 -B review-r08/verify_packet.py
~~~

The [pre-approval archive](before-approval.zip) contains the original manifest and the files that changed at acceptance. The verifier reconstructs the reviewed packet, checks all ten replacements and applies and reverses the patch in temporary storage. It recomputes the Finder outcomes from the supplied evidence. The [optional replay](checks/README.md#rebuild-the-local-evidence) uses the pinned Tree Ring Git history and a local Rust toolchain to reproduce the earlier changes.

R08 left 17 findings open. The subsequent [R09 decision](../review-fresh/consolidated_review_report.md#r09-check-both-the-message-sent-and-the-option-chosen) resolved two more. The pilot still uses one trusted operator. Shared deployment requires independent authenticated review.
