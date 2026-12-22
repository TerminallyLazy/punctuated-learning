# R06 · Which proof belongs to this lesson?

**Resolved on 22 December 2026** · [Approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · [Prior version](../review-evidence/after-r05/2026-12-21-tree-ring-repository-lessons-design.md)

[Interactive comparison](index.html) · [Annotated findings](goldfish_review_report.md) · [Edit index](changes.csv) · [Evidence](checks/README.md)

The operator must be able to follow each selected observation back to its run, even when two stores return identical IDs. A checked row can stay `ready` while an external file changes. The approved design specifies how to locate the original bytes, test their meaning and stop the affected delivery.

The author accepted all 18 edits across five findings, three Major and two Nit. [The applied 438-line version](design/2026-12-21-tree-ring-repository-lessons-design.md) is identical to the reviewed text. The [patch](r06.patch) has already been applied. No agent gains authority to approve deployment. The approved controller still needs implementation and a transfer study.

The [independent review](../review-fresh/consolidated_review_report.md#priorities) has 21 observations open under R07–R14. [R07](../review-fresh/consolidated_review_report.md#r07-specify-immutable-files-and-budget-accounting) addresses study records and accounting.

## Verify the packet

From the root of the extracted packet, run the following commands with Git and Python 3.12. Leave assertions enabled.

~~~sh
sha256sum --check --quiet review-r06/packet.sha256
python3 -B review-r06/verify_packet.py
~~~

The [pre-approval archive](before-approval.zip) stores only the original files that changed during acceptance, including the original manifest. Every other original file is already in the packet. The verifier checks both versions, including all original files and reviewer ratings. It checks hashes, reviewer text, proposed ranges, original files and saved diagnostics. It tests the patch and its inverse in a new temporary directory and leaves the design untouched. The checks detect changes relative to the packet. They do not authenticate an author. The [evidence guide](checks/README.md) separates the public replay from work that requires the measured binary and source history.
