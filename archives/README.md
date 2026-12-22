# Research archive

The individual files in the main repository are the easiest way to browse this work. These ZIP files preserve the original handoffs, including the status of the work at that moment. Extract each one in its own directory to keep the versions separate.

| Stage | Original packet | Browse directly |
| --- | --- | --- |
| Learning schedules and teaching | [Punctuated learning](punctuated-learning.zip) | [Research](../research/README.md) |
| Temporal and semantic memory | [Memory lab](tree-ring-memory-lab.zip) · [source at that stage](tree-ring-source.zip) | [Temporal experiments](../tree-ring/README.md) |
| Repository workload | [Team lessons](tree-ring-team-lessons.zip) · [pilot source](tree-ring-repository-lessons-source.zip) · [checksums](tree-ring-team-lessons.sha256) | [Team round](../lessons/team_round.md) |
| A01–A06 | [First corrections](tree-ring-resolved-blockers.zip) | [Change review](../tree-ring-blocker-changes.html) |
| A07–A12 | [Major corrections](tree-ring-resolved-major.zip) | [Report](../review-major/goldfish_review_report.md) |
| A13–A14 | [Final two actions](tree-ring-resolved-minor.zip) | [Report](../review-minor/goldfish_review_report.md) |
| R01–R02 | [Accepted packet](tree-ring-resolved-r01-r02.zip) | [Report](../review-r/goldfish_review_report.md) |
| R03–R05 | [Accepted packet](tree-ring-resolved-r03-r05.zip) | [Report](../review-r345/goldfish_review_report.md) |
| R06 | [Accepted packet](tree-ring-resolved-r06.zip) | [Report](../review-r06/goldfish_review_report.md) |
| R07 | [Accepted packet](tree-ring-resolved-r07.zip) | [Record rules](../review-r07/checks/contract.md) · [Report](../review-r07/goldfish_review_report.md) |
| R08 | [Accepted packet](tree-ring-resolved-r08.zip) | [Try the Finder checks](../review-r08/index.html) · [Report](../review-r08/goldfish_review_report.md) |
| R09 | [Accepted packet](tree-ring-resolved-r09.zip) | [Replay the choices](../review-r09/index.html) · [Report](../review-r09/goldfish_review_report.md) |
| R10 | [Accepted packet](tree-ring-resolved-r10.zip) | [Compare stop and receipt](../review-r10/index.html) · [Report](../review-r10/goldfish_review_report.md) |
| R11 | [Accepted packet](tree-ring-resolved-r11.zip) | [Compare interrupted rounds](../review-r11/index.html) · [Report](../review-r11/goldfish_review_report.md) |
| R12 | [Accepted packet](tree-ring-resolved-r12.zip) · [Clean replay](tree-ring-r12-replay.zip) | [Inspect the Writer regression](../review-r12/index.html) · [Report](../review-r12/goldfish_review_report.md) |
| R13 | [Accepted packet](tree-ring-resolved-r13.zip) | [Compare the delivery traces](../review-r13/index.html) · [Report](../review-r13/goldfish_review_report.md) · [Reproduce](../review-r13/checks/README.md) |
| R14 | [Accepted packet](tree-ring-resolved-r14.zip) | [Compare memory checks](../review-r14/index.html) · [Report](../review-r14/goldfish_review_report.md) · [Reproduce](../review-r14/checks/README.md) |
| Complete design review | [Open recommendations and R14 baseline](tree-ring-complete-review.zip) | [Decision](../review-complete/consolidated_review_report.md) · [Evidence](../review-complete/checks/README.md) · [Offline viewer](../review-complete/index.html) |
| G01–G03 | [Accepted packet](tree-ring-resolved-g01-g03.zip) | [30 edits](../review-g01-g03/goldfish_review_report.md) · [Compare the cases](../review-g01-g03/index.html) · [Reproduce the checks](../review-g01-g03/checks/README.md) |

To compare both R12 runs offline, extract its accepted packet and clean replay together. From the extracted root run `python3 -B review-r12/verify_packet.py --fresh r12-replay`. The replay README identifies the original proposal by its earlier archive digest. The [approved packet](../review-r12/README.md) preserves the measured inputs and checks the same example.

Five earlier proposal and review ZIPs remain at repository root. Historical manifests and patch checks address them by those exact paths. The [initial draft](../design_draft.md) and root review reports are historical, too. Use the [approved design](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) to see the current rules.

For an offline transfer check, run `sha256sum -c SHA256SUMS` from this directory. These digests detect changes relative to the saved files. They cannot establish who measured a result or whether the result was true.
