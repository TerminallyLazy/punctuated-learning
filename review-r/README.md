# Tree Ring Memory · R01 and R02

[Compare the applied changes](index.html) · [Read the annotated report](goldfish_review_report.md) · [Inspect the evidence](checks/README.md)

**Resolved on 22 December 2026.** The [preserved output](../review-evidence/after-r02/2026-12-21-tree-ring-repository-lessons-design.md) matches the [accepted 383-line copy](design/2026-12-21-tree-ring-repository-lessons-design.md). The author accepted nine edits for R01 and six for R02. The [change index](changes.csv) maps each edit to the [362-line input](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md) and the resulting design. The [patch](tree-ring-r01-r02.patch) has already been applied. Project code is unchanged.

| Action | Decision applied | Evidence boundary |
|---|---|---|
| R01 | Separate teaching from future measurement. Freeze the teaching edit first, verify the restoration, and use a fresh measurement for both review drafts. | A known writer edit failed twice. Repeated checks and scripted approvals demonstrate the sequence. A learning advantage remains unmeasured. |
| R02 | Compare the ID and status around each check without receiving lesson text. A missing key reserves nothing. | Eight checks completed beyond both list limits. A same-ID stop withheld the draft. The installed script still needs an end-to-end acceptance run after amendment. |

The ten original findings retain their reviewer ratings. All ten **PROPOSE FIX** recommendations are accepted. No finding in this batch was contested, escalated or declined. This snapshot records the first ten resolutions. The [subsequent update](../review-fresh/consolidated_review_report.md) accepts R03–R05 and leaves 26 observations under R06–R14. The pilot keeps one trusted local operator. Shared deployment requires independent authenticated review.

## Review offline

Extract the archive and open `review-r/index.html`. The comparison view works without a server. Its controls display the saved evidence, the five findings for each action and the exact text in Markdown mode. The comparison is read-only.

From the extracted root, run the verification script with Python 3.11 or later and Git.

~~~bash
python3 -B review-r/verify_packet.py
~~~

The [verifier](verify_packet.py) checks the [manifest](packet.sha256), reproduces the earlier four edits, reconciles the ten findings and rebuilds the applied copy from the indexed passages. It applies and reverses the patch in a temporary directory. It reruns the order model and validates the saved results from the disposable rehearsals. The [reproduction notes](checks/README.md) explain how to run the executable checks with separate trusted checkouts and builds.

The [original proposal archive](../tree-ring-r01-r02-review.zip) preserves the material presented for approval. Its pending status is historical. The [independent review](../review-fresh/consolidated_review_report.md) retains the original ratings and line references. The [A13 and A14 report](../review-minor/goldfish_review_report.md) records the preceding four edits.
