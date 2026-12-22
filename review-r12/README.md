# R12 · Test the actual amended runner and handoff

**Resolved on 22 December 2026.** The author approved [14 edits](changes.csv) covering [P06 and K05](../review-fresh/consolidated_review_report.md#L192-L200). The [approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#how-to-test-an-amended-build) assigns an entry point to each test suite and identifies the build behind every result.

[Explore the failure](index.html) · [Read the findings](goldfish_review_report.md) · [Inspect the design patch](r12.patch) · [Rebuild the example](lesson-transfer/README.md)

## What changed

A note written under an explicit project name disappeared in the next workflow. The [three Writer checks](checks/README.md#a-lesson-that-went-stale) found the problem twice. An inferred project name still worked. Restoring the code restored recall. A new explanation required its own ID and review without resetting the deadline.

The ordinary runner also captured new evidence when both listing limits were exceeded. A failed first lookup prevented measurement of that key. A failed later lookup kept the entire batch from being published. These controlled examples establish what the local procedure does on a known edit. The four Writer questions on the saved run produced one exact quotation and three abstentions. Transfer to new tasks remains unproven.

The [Tree Ring change](checks/subject.patch) is a disposable test fixture. The review approves a design and its acceptance procedure. It leaves the original research branch, installed code and deployment authority unchanged.

## Verify offline

Run from the extracted root with Bash, Git, Python 3.12 with assertions enabled and Node.js 24. The checks need no model, network or private store.

~~~bash
sha256sum --check --quiet review-r12/packet.sha256
python3 -B review-r12/verify_packet.py
~~~

The [verifier](verify_packet.py) checks the [preserved R11 design](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md), all 14 replacements, both patch directions and the saved measurements. The [pre-approval archive](before-approval.zip) contains the reviewed manifest and original versions of files changed at approval. Use the [five live commands](lesson-transfer/README.md#execute-the-five-commands) to test a fresh copy.

The [remaining design actions](../review-fresh/consolidated_review_report.md#priorities) are R13 and R14. Eight findings remain open. Shared deployment requires independent authenticated review.
