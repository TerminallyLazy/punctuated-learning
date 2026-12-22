# Tree Ring Memory · R14 review

**Resolved on 22 December 2026.** The author accepted [both R14 edits](goldfish_review_report.md#exact-replacements). They update the [approved R14 design](../review-evidence/after-r14/2026-12-21-tree-ring-repository-lessons-design.md). Compare it with the [R13 input](../review-evidence/after-r13/2026-12-21-tree-ring-repository-lessons-design.md) and the [original review files](before-approval.zip).

## Read the evidence

Start with the [offline examples](index.html) or [text guide](checks/README.md). Compare the two identical replies, then inspect the separate project-note and lesson checks. The examples use recorded observations. The page sends no requests and stores no answers.

- [E234](goldfish_review_report.md#e234) explains how to distinguish Global activation, recall of a particular project note and permission to reuse a team lesson.
- [E235](goldfish_review_report.md#e235) points to the SQLite lookup and core eligibility check for a historical comparison.

[Review report](goldfish_review_report.md) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Change index](changes.csv) · [Exact patch](r14.patch) · [Review history](../review-fresh/consolidated_review_report.md#priorities)

## Verify the packet

Extract the full archive and start in its root. The offline check uses Git, Bash, Python 3.12 and Node.js 24 for the earlier reviews. Run with Python assertions enabled.

```bash
python3 -I -B review-r14/verify_packet.py
```

This checks the [manifest](packet.sha256), earlier reviews, original reviewer text, both accepted replacements and the saved evidence. It applies and reverses the patch in a temporary directory. The approved design stays untouched.

To check the R14 evidence alone, run `python3 -I -B review-r14/checks/verify.py`. To repeat the 22 Rust tests, follow the [clean checkout instructions](checks/README.md#repeat-the-rust-tests). Pass the resulting log directory to `review-r14/verify_packet.py --logs "$RUN"` using the same Python command.

All 41 findings in this review are resolved at the design stage. This does not establish learning on new work or authorize shared deployment.
