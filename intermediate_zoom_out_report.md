# 8 · Second architecture review

[Tree Ring Memory design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · Lines 1–286 · 21 December 2026

**A successful replay can verify the wrong build.** Some archived tools explicitly select the earlier commit. A separate problem arises when a reader can obtain a valid new lesson halfway through a comparison. Both can make a result look stronger than the evidence warrants.

The independent architecture reviewer read the full unchanged design, the Zoom Out Standard, the [initial review](zoom_out_report.md), [comprehension report](comprehension_report.md), [feature critique](critic_report.md) and [linked inputs](review-evidence/linked-files.txt). The reviewer checked the manifest, inspected the bundle and searched the local code for reuse. This stage evaluated the proposed remedies without applying them. No reviewers failed.

## M1 · Major — Separate historical replay from acceptance of a later revision

**Lines 155–159, 226, 230 and 266–275.** [Delivery](lessons/experiments/delivery_probe.py) lines 45–46 and 154–164 switches a clone to `3ad0746`. [Timing tests](lessons/experiments/quote_timing.py) lines 30–31 and 142–157, [writer coverage](lessons/experiments/coverage_trial.py) lines 67–79 and [rehearsal](lessons/rehearse.py) line 145 require that revision. A successful baseline run cannot clear an amended checkout.

**Use what exists.** Keep the original commands pinned. For amended acceptance, use [Reader](lessons/experiments/capture.py), [boundary measurements](lessons/experiments/boundary.py) and the [checked quotation path](lessons/experiments/quote_reader.py) in disposable fixtures. The [cutoff probe](lessons/experiments/cutoff_probe.py) lines 89–93 and 177–191 already checks the subject and binary before and after. Require the intended commit as well. A result tagged with the old build must fail acceptance of a newer build.

## M2 · Major — A valid successor changes the experiment

**Lines 248–251, 256–258, 262 and 276.** The [reader](lessons/experiments/handoff.py) lines 23–27 obtains the latest head. The [validator](lessons/experiments/recipient.py) lines 120–129 checks that the response agrees with itself. The [selector](lessons/experiments/quote_reader.py) lines 100–144 checks stability within a request. A new approved ID between calls can satisfy all three tests and violate the frozen study conditions.

**Use what exists.** Compare each condition’s ID with its frozen ID before dispatch and after return, as in [quote evaluation](lessons/experiments/quote_eval.py) lines 54–62. Withhold a mismatched read, retain confirmed exposure and reject a mixed set of records. Insert a valid successor on the same clean base between two option rotations. The second must not silently use that successor. A second snapshot store would duplicate an existing identity check.

## M4 · Major — Suspending a pair leaves a separate historical source

**Extends C1 and D4 · Lines 77–84, 98–104, 184–186, 206–207 and 235–236.** [SQLite suspension](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 353–369 affects the head. Approval lines 400–409 checks the cutoff on the new measurement. [Historical eligibility](Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) lines 345–357 can still accept an older, individually unsuspended source. A team that doubts that earlier observation could accidentally select it again.

**Use what exists.** Have the operator inspect both source reports. Record which source is disputed and withhold it from later comparisons. Use `withdraw` when the series contents must be removed. Test A as a failed observation, B as a passing head paired with A, a stop on B because A is disputed, then C measured after the stop. Review C without A. Verify the reader receives no A. Exclusion of that source is a trusted-operator rule in the pilot. A separate automatic revocation mechanism would require a different design.

## M3 · Nit — Pair gains by proposal

**Lines 250–251 and 258–260.** The [old scorer](lessons/experiments/score_selection.py) lines 75–103 flattens the three option orders for paired gains and losses. [The six edits](lessons/results/selection_summary.json) have two gains and two losses from no record to revised record at that level. All three conditions caught zero edits in all positions.

**Use what exists.** Retain the scorer’s `all(values)` result per proposal. Compare those results first. This historical example should give zero proposal gains and zero losses. Keep the individual choices as diagnostics. The [review lead’s paired analysis](review-evidence/proposal_sensitivity.md) examines another pattern in those choices.

## Which earlier proposals to carry forward

| Prior IDs | Smallest change that addresses the risk |
|---|---|
| D1, S1, F1 | One operator procedure covering stop, fresh confirmation, discard of overlapping work, new capture and explicit review. |
| D3, I4 | Reuse exact-key lookup and state listing limits. Defer pagination. |
| C3, C4, Z1 | Freeze the menu, evidence key and selection rule for each family before any prediction. |
| Z2, I1 | Measure link refusal independently so a failed assertion remains visible. |
| I2 | Extend the local [timing instrumentation](lessons/experiments/quote_timing.py) lines 67–101 to keep receipt separate from completion. Preserve unknown as a distinct outcome. |
| Z4, C2 | Report stable outcomes withheld. A claim about the value of withheld advice needs a separate comparison. |

The local pilot needs no new service, scheduling system or authentication layer to make these changes. Independent authenticated review remains a prerequisite for shared deployment.
