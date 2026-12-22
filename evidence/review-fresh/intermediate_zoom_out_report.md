# Second architecture review

The Stage 8 reviewer read the [complete frozen design](design/2026-12-21-tree-ring-repository-lessons-design.md#L1-L362), the [initial architecture report](zoom_out_report.md) and the [75 supplied inputs](context.txt) as the reading list. All paths were readable. The reviewer matched all 46 assigned research digests, searched the supplied implementation for reuse and reported no reading gaps. There were no intervening design edits to audit. The reviewer ran no project code.

## New findings

### M01 · Major · Distinguish a stop before receipt from a stop after it

Lines 34, 256, 287–291, 314, 331 and 354 require a stale-delivery count. A single row can show confirmed receipt, a byte count and a suppressed answer in either of two situations. The stop might have preceded provider receipt, or it might have followed it. Turn start and end times cannot settle that ordering.

Use the [timing probe’s stop event](../lessons/experiments/quote_timing.py#L42-L55), [body verification event](../lessons/experiments/quote_timing.py#L73-L84), [ordering checks](../lessons/experiments/quote_timing.py#L189-L198) and [available suspension time](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L201-L204). Retain only the minimum ordered events for that decision, tying a stop to the same evidence. Mark indeterminate order unknown. Exercise both orders. A timestamp on a record alone need not establish transaction commit order.

### M02 · Major · Interrupted rounds need a way to appear in the report

Lines 264, 283, 297, 301 and 329–333 require both strict checks and disclosure of incomplete rounds. Eight decisions cannot open the measurement gate. A preparation overrun can stop the round before a case exists. Neither path can supply the complete inputs that the proposed scorer and [archived](../lessons/experiments/selection_oracle.py#L164-L170) [functions](../lessons/experiments/score_selection.py#L40-L56) require.

Use the exclusion log to close an interrupted round. Record the run ID, last completed stage, reason and known costs. Include it once in the overall report and exclude it from paired scores. Test early overrun and an eight-row log. Neither should create a measurement or trigger a candidate build.

### M03 · Nit · Preserve the reader’s selected position

Lines 256, 285, 289–291, 310 and 331 store a mapped test ID. A different valid ID from the same menu can pass a membership check and change the score. Retain a normalized option index only for released choices. Reconstruct the ID from the frozen order as in the [archived selection check](../lessons/experiments/selection.py#L119-L127). Reject a valid ID assigned to the wrong position. No response text is needed.

## Reassessment of Stage 5

- **Z01 and I01** describe one missing teaching entry point. **Z02** remains a concern about reading excess evidence.
- **Z03** was rated Nit in Stage 5. The second reviewer recommends **Major** for the study. The [provider](../lessons/experiments/isolated.py#L63-L65) checks the message against the [caller’s own string](../lessons/experiments/isolated.py#L128-L136). If the caller chose the wrong condition, those strings can still agree. Derive the expected rendering independently from frozen inputs and compare the actual dispatch against that commitment. Reuse the [archived prompt digest pattern](../lessons/experiments/selection.py#L98-L127). Record this as a reassessment of Z03, with one underlying finding.
- **I02** remains an optional safeguard under the operator’s discard rule. The local component boundaries, one trusted operator and separate requirement for independent authenticated review before shared use remain appropriate.
