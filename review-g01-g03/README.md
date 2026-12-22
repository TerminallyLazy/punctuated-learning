# Tree Ring Memory · Three decisions before the next study

**Resolved on 22 December 2026.** The author accepted 30 design edits for G01–G03. The [approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) matches the final copy exactly. The Tree Ring source and installed runtime are unchanged.

[Open the comparison](index.html) · [Read the annotated report](goldfish_review_report.md) · [Inspect the evidence](checks/README.md) · [Return to the complete review](../review-complete/README.md)

## Why the two filings belong together

An operator needs to verify a prior failure before the team can learn from it. The ordinary investigation cannot compare a child commit from its parent’s checkout. The teaching investigation below verifies both objects without changing the identity of the base. It also gives each condition an uninterrupted filing interval. Both approvals can succeed and the common check can still refuse delivery.

| Order | Decision | Applied copy | Patch input |
|---|---|---|---|
| 1 | G01 + G02 · 14 edits to investigation, order and cost accounting | [636 lines](after-g02/2026-12-21-tree-ring-repository-lessons-design.md) | [First patch](g01-g02.patch) on the [621-line source](../review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md) |
| 2 | G03 · 16 edits to stop confirmation and recovery from a marker | [665 lines](design/2026-12-21-tree-ring-repository-lessons-design.md) | [Second patch](g03-after-g02.patch) on the first preview |
| Both | 30 distinct replacements covering nine findings | [Exact replacements](goldfish_review_report.md#exact-replacements) | [Combined patch](g01-g03.patch) on the source |

G03 specifies two new operations to the optional companion. Both require a trusted operator and exclusive use of the amended client. The [experimental code](checks/marker-prototype.diff) is separate from the design patches. It ran only in a disposable clone. The ordinary Tree Ring application, the a0lite host and active stores were untouched. Shared operation still requires independent authenticated review.

The [pre-approval records](before-approval.zip) preserve the original decision request. The [mapping](traceability.csv) connects every finding to the exact [before and after text](changes.json). The [complete review](../review-complete/consolidated_review_report.md) retains the original evidence. G04 through G21 remain open.

## Check the packet

From the extracted root, run `python3 -I -B review-g01-g03/verify_packet.py --node`. Python 3.12, Git and Node.js suffice for the offline report and fixture checks. Omit `--node` to run just the Python reader. The [rebuild instructions](checks/README.md#reproduction) describe the separate Rust and CLI tests.

The [manifest](packet.sha256) covers the previous review and every new artifact except the manifest itself. It keeps the original design and both applied copies at different paths. The verification script applies and reverses the design patches only in temporary directories. To use the interactive comparison offline, extract the archive first and open `review-g01-g03/index.html`.
