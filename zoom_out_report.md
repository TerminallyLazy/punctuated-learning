# 5 · Initial architecture review

[Tree Ring Memory design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · Lines 1–286 · 21 December 2026

**Revise the transfer experiment before running it.** The separate ledger and checked read path serve the local pilot. The largest immediate risk is measuring the wrong thing. One selectable check can disappear from scoring precisely when it should detect a failure.

| Independent reviewer | Scope and completion |
|---|---|
| Z · Skeptical architect | Completed the full design and Zoom Out Standard. Searched the code for existing receipt, validation, measurement, scoring, comparison and stop behavior. |
| I · Inventive catalyst | Completed the full design in review mode. Tested the trade-offs against the runner, storage and delivery paths. |

Both reviewers received the [67 linked files](review-evidence/linked-files.txt). Both confirmed access. The two reviews produced eight observations, grouped into six issues below. The catalyst’s proposed changes are advisory. The synthetic checks below were separate reviewer follow-ups by the review lead. They involved no live model, ledger or candidate build.

## Major findings

### Z2 · I1 — A valid failure can look like a broken test

**Design lines 248–251 and 257–260.** The [menu](lessons/experiments/selection.py) offers a choice to check whether startup refuses a symbolic link. The [existing fixture](Tree-Ring-Memory/scripts/repository_lessons/checks.py) at lines 22–29 and 240–272 requires refusal before it returns. Every completed return names the refusal as successful. Unexpected acceptance raises an exception. The [boundary runner](lessons/experiments/boundary.py) at lines 116–124 and 152–172 then reports `probe_unavailable`. The [scorer](lessons/experiments/score_selection.py) never sees this specific failure as a failed assertion.

The [earlier cleanup case](lessons/results/selection_summary.json) shows all nine choices selected this test. That case does not establish an actual link failure. With mocked startup results, the review lead obtained the same `probe_unavailable` outcome for unexpected acceptance and for a missing prerequisite.

**Repair and check.** Treat refusal as a separately measured assertion in the proposed `measure.py`. Run the controls twice, separating confirmed refusal, confirmed acceptance and invalid setup. An otherwise passing candidate with two confirmed acceptances must credit the link choice and fail the safety check. Broken setup must stay unresolved. This costs fixture time and requires a newly versioned check and baseline. Preserve the frozen study.

### Z1 · I3 — The reader has one host input

**Design lines 230–237 and 257–259.** The architect rated this major. The catalyst rated it a nit if the study restricts eligibility in advance. [The wrapper](lessons/live.py) at lines 62–83 and 177–198 passes the same host to recall and inference. [Recipient validation](lessons/experiments/recipient.py) at lines 130–137 requires that host to match the model pin and any recorded host. The [guide](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) limits `plugin_0101` to direct inspection. Synthetic validation admitted its matching direct read and rejected its model read.

**Repair and check.** Freeze the lesson key and test menu per family. Use evidence eligible on 0.19.0 for model decisions. Keep 0.10.1 as an independent measurement control alongside the newer host and the combined reply test. This limits the claims to supported inputs. Separate source and inference hosts would require two independently validated checkouts and invalidation tests for both.

### Z3 — A request for both periods can return only the present

**Design lines 31, 109–111 and 230–239.** For a current record with no selected contrast, [field selection](lessons/experiments/quote_reader.py) at lines 25–35 rejects `both`. [Unfiltered display](lessons/live.py) at lines 101–161 instead prints the current observation and guidance and succeeds. With the same synthetic record, the review lead observed exit 2 for `show finder --time both --field observed` and exit 0 for `show finder --time both`. A previously selected contrast that later expires is a separate case already checked in Rust.

**Repair and check.** Label unfiltered display as an operator summary. Require an explicit field for a teammate comparison and withhold missing pairs. Cover no selection, eligible contrast and lost contrast on all supported comparison paths. The [14 delivery cases](lessons/results/quote_delivery.json) do not request `both`.

### I2 — A suppressed answer does not establish zero exposure

**Design lines 230–239, 258–262 and 274.** The [local provider](lessons/experiments/isolated.py) reads the request before inference. The [wrapper](lessons/experiments/quote_reader.py) at lines 128–147 and 181–187 can lose receipt counts on an exception. The [timing record](lessons/results/quote_inflight.json) shows 386 evidence bytes received before a late stop suppressed an answer. That test covers completed generation. A failure after receipt still needs separate accounting.

**Repair and check.** In the evaluation controller, record dispatch, provider receipt and answer release separately by decision ID. Keep confirmed byte counts on failed inference or failed final validation. Mark uncertain receipt unknown. Test both exceptions and suppress both answers. This adds event ordering and retention responsibilities. Store no prompt text.

## Smaller issues

### I4 — Listing limits obstruct individual recovery

**Design lines 135, 181–186 and 202–208.** [Storage](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) at lines 433–473 and 501–518 rejects a scan beyond 256 keys and history beyond 512 rows. Expired markers count. [Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) at lines 266–271 scans even for one requested key. The [boundary runner](lessons/experiments/boundary.py) at lines 242–245 already reads the exact predecessor. Reuse that approach. Document the history limit or provide operator-only bounded reads anchored to the head. Test 257 keys and 513 rows after pruning. Paging adds restart rules on update or withdrawal.

### Z4 — Stability and usefulness need different measures

**Design lines 32, 119 and 260.** Repeating a withheld result measures stability. Measuring usefulness requires observing a decision with and without the evidence. Call the former “stable results withheld.” Running all controls also prevents an inference about time saved by the first choice. Define a timing comparison or restrict the claim to first-choice accuracy.
