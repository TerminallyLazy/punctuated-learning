# R11 · The missing ninth decision

**Resolved on 22 December 2026.** The [approved R11 copy](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#how-to-report-an-interrupted-round) preserves the seven study stages and accounts for interruptions separately. The author accepted [16 edits](changes.csv) for [M02 and T04](../review-fresh/consolidated_review_report.md#L182-L190). The [previous version](../review-evidence/after-r10/2026-12-21-tree-ring-repository-lessons-design.md) preserves R10.

[Explore the records](index.html) · [Read both findings](goldfish_review_report.md) · [View the exact patch](r11.patch) · [Repeat the checks](checks/README.md)

## Follow the last call

1. Open the [comparison](index.html) and switch between **Before turn 9** and **After usage**. Both workers left eight decisions with eight timing records. Only the second incurred the cost of the last call.
2. Choose **Between writes**. A ninth decision survives. Its timing row is missing, so candidate work stays blocked.
3. Choose **Complete**. The hold at turn six has both records and uses no model call. This run reached two builds and 12 checks. Each group scored zero on one familiar edit.
4. Open **Which attempts count?** and choose **Interruptions only**. The estimate disappears. All 12,810 bytes of evidence exposure in those four attempts remain visible.
5. Expand **Try a different token limit**. A one-token cut excludes the whole comparison. Equal limits allow the groups to spend different amounts.

The page uses embedded data and works offline. It cannot alter a study, approve a lesson or apply edits. Without JavaScript, see the [observations and cost examples](checks/README.md).

## What the author approved

- The operator must enroll a run before prediction, preserve receipts and record exactly one [interruption or score reference](checks/contract.md#close-once). A failed prediction can therefore appear in the report before a proposal exists.
- One count covers all enrolled work. A separate count covers only eligible comparisons. Interruption evidence can inform an investigation. It grants no authority to teach, restore or deploy advice.
- The register retains opaque references, known costs and unresolved gaps under the study’s private retention rules. The [schema](checks/interruption.schema.json) and [example entries](checks/example-interruptions.jsonl) illustrate this boundary.

The four a0lite runs and one simulated overrun are diagnostics. They exercise a known Tree Ring fault with simulated study inputs. The approved operator commands still need implementation. R11 left ten findings open. The [R12 decision](../review-r12/README.md) closed two more. The tests cannot establish transfer to unfamiliar tasks or independent authentication for shared deployment.

## Verify the packet

From the extracted root, use Python 3.12 with assertions enabled, Git and Node.js 24. No network, model or Tree Ring checkout is needed for the offline checks.

~~~bash
sha256sum --check --quiet review-r11/packet.sha256
python3 -B review-r11/verify_packet.py
~~~

The [pre-approval archive](before-approval.zip) contains the original manifest and the earlier version of every changed file. The [verifier](verify_packet.py) reconstructs the reviewed input, checks the complete [R10 packet](../review-r10/README.md), matches the report to both source findings and the viewer, and rebuilds the edited text. It applies and reverses the patch only in a temporary directory. It then runs [independent calculations](checks/README.md#verify-the-records-offline) on the recorded controls. Checksums detect differences from the distributed bytes. They do not authenticate a reviewer.
