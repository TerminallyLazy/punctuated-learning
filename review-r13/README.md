# R13 · What can the next agent use?

**Resolved on 22 December 2026.** The author approved [all 14 edits](changes.csv) covering six [R13 findings](../review-fresh/consolidated_review_report.md#r13-distinguish-filing-approval-and-model-access). The [approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#file-and-approve-one-observation) separates filing, review and evidence delivery. The [R12 input](../review-evidence/after-r12/2026-12-21-tree-ring-repository-lessons-design.md) and [pre-approval files](before-approval.zip) preserve the decision history.

[Compare the traces](index.html) · [Read the annotated report](goldfish_review_report.md) · [Read the applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Inspect the patch](r13.patch)

## Two decisions for an operator

1. **Can this attempt support guidance?** A recorded failure may help another teammate avoid the same mistake. It needs a concrete caution before approval. An inconclusive trial needs a new measurement. Follow the [three filing cases](checks/README.md#three-filing-decisions).
2. **Did evidence reach a model?** Local display uses zero model calls. A question may reach the model even if the wrapper withholds its answer. In two runs the same error accompanied different call counts. Inspect the [delivery traces](checks/README.md#when-did-the-model-receive-evidence).

The exercise used synthetic notes, fresh stores, a controlled change in a disposable Tree Ring clone and a local model. It leaves learning on unfamiliar work unmeasured. One trusted operator controls the local pilot. A shared deployment requires independent authenticated review.

## Verify the review packet

From the extracted root containing `review-r13/`, use Python 3.12 with assertions enabled, Git, Bash and Node.js 24. The [packet check](verify_packet.py) verifies the inherited R12 files, the review records and the correspondence between the commands in the proposal and those under test. Earlier reviews use Node.js for independent checks. The verifier applies and reverses the patch only in a temporary directory.

```bash
python3 -I -B review-r13/verify_packet.py
```

With Python alone, [verify the R13 evidence](checks/README.md#check-the-saved-evidence). For a fresh test with both a0lite versions and the local model, follow the [replay instructions](checks/README.md#repeat-with-new-measurements). The [saved records](checks/observed/operator.json) contain only public fixtures. A successful replay does not authorize a deployment.

The [remaining review action](../review-fresh/consolidated_review_report.md#r14-explain-the-three-systems-and-link-both-checks) covers two Nit findings. Transfer to new tasks remains unmeasured.
