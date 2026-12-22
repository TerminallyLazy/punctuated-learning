# Tree Ring Memory · R03 through R05

**Resolved on 22 December 2026** · [Approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · [Change index](changes.csv)

Start with the [interactive comparison](index.html) or the [annotated findings and exact replacements](goldfish_review_report.md). All 30 edits across five findings were applied in one batch. Project code, installed lessons and deployment permissions remain unchanged.

| Order | Decision | Accepted rule | Verified version |
|---|---|---|---|
| 1 | R03 and R04 together | The trusted operator pauses delivery before suspension and preserves both original deadlines on every reuse of a measurement. | [398 lines](after-r04/2026-12-21-tree-ring-repository-lessons-design.md) · [15 edits](r03-r04.patch) |
| 2 | R05 following R04 | Team and solo readers receive identical observations of the edit and restored base. Only supported interpretations can differ. For a factual answer the reader quotes the requested period. | [419 lines](design/2026-12-21-tree-ring-repository-lessons-design.md) · [15 more edits](r05-after-r04.patch) |

The [383-line input](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md) preserves the design through R02. The [combined patch](r03-r05.patch) has already been applied. It yields the same bytes as the two stages in order. The approved file matches the [419-line copy](design/2026-12-21-tree-ring-repository-lessons-design.md) presented for review. The original [proposal archive](../tree-ring-r03-r05-review.zip) preserves the pending decision and the full evidence as reviewed.

## What the checks established

The existing ledger allowed advice to remain ready after an external dependency changed. In two throwaway stores, new approvals with longer windows made old evidence eligible. The approved safeguards are operator procedures for this pilot. A local operator who bypasses them can still get an unsafe result.

In a known writer example, the local model named a past failure correctly but missed that every check passed on the restored base. The error persisted when it saw only the restored evidence. Direct selection returned the two correct attributed observations. The [evidence notes](checks/README.md) separate CLI behavior, simulated safeguards and 48 local reader diagnostics. No unfamiliar task was scored. Team learning remains unproven.

## Verify the packet

Extract the archive before opening the comparison. From the packet root run the [offline verifier](verify_packet.py) with Python 3.11 or later and Git.

~~~bash
python3 -B review-r345/verify_packet.py
~~~

This checks the [manifest](packet.sha256), prior packet, five original findings, the intermediate and applied copies, all three patches and recorded outcomes. Only temporary copies receive patches. Repeating the experiments requires the separate trusted runtime described in the [reproduction notes](checks/README.md#reproduction).

The [independent review](../review-fresh/consolidated_review_report.md) has 26 observations open under R06 through R14. [R06](../review-fresh/consolidated_review_report.md#r06-verify-the-proof-behind-each-approved-observation) is next. It covers proof verification for both observations. Shared deployment still requires independent, authenticated review.
