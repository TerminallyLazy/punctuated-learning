# R07 · Does the round count?

**Resolved on 22 December 2026.** [Approved R07 copy](../review-evidence/after-r07/2026-12-21-tree-ring-repository-lessons-design.md) · [Prior version](../review-evidence/after-r06/2026-12-21-tree-ring-repository-lessons-design.md) · [Original findings](../review-fresh/consolidated_review_report.md#L142-L150)

[Try the budget example](index.html) · [Read the annotated report](goldfish_review_report.md) · [See the 17 replacements](changes.csv) · [Inspect the patch](r07.patch)

A team can know that a call ran and still lose its usage report. The approved design keeps that actual unknown, uses a verified ceiling only when one was independently enforced, and excludes the whole comparison if any limit is unprovable. It also defines a write-once chain of seven seals for each study round.

For a quick check, open the [comparison](index.html) offline. Lower 105 tokens to 104. Both other conditions still fit. The team’s upper total no longer does. Restore 105, then remove the proof. A high allowance cannot replace evidence that the call stayed within it.

The author approved all 17 edits and both Major findings are resolved. The [464-line copy](design/2026-12-21-tree-ring-repository-lessons-design.md) matches the approved text. The [field guide](checks/contract.md) and [JSON Schema](checks/records.schema.json) retain the exact bytes the author reviewed. The [evidence](checks/README.md) separates four real model calls from 130 synthetic record cases. No unfamiliar proposal was scored.

R07 left 19 findings open. The subsequent [R08 decision](../review-fresh/consolidated_review_report.md#r08-classify-each-finder-result-before-scoring) resolved two more. The pilot still uses one trusted operator. Shared deployment requires independent authenticated review.

## Verify the packet

From the extracted root, use Python 3.12, Git and Node 24 with assertions enabled. No network or model is required.

~~~bash
sha256sum --check --quiet review-r07/packet.sha256
python3 -B review-r07/verify_packet.py
~~~

The [pre-approval archive](before-approval.zip) contains the original manifest and the files that changed at acceptance. The verifier reconstructs the reviewed packet, checks all 17 replacements and applies and reverses the patch in a temporary folder. It also runs both readers. To replay the provider failure locally, follow the [optional instructions](checks/README.md#optional-local-replay).
