# Checks prompted by the fresh review

## Does the capture script need to receive the finding?

[Stage 5](../zoom_out_report.md) raised two related questions. Can a runner obtain a predecessor ID without receiving a full packet, and can two reads reveal suspension of the same ID? The [lookup test](check_lookup.py) exercised both against the pinned companion. It uses [the earlier fixture](../../review-major/checks/check_ledger.py) in a temporary directory and checks that the archived and ordinary capture scripts match byte for byte. All observations are synthetic. The [saved output](lookup.json) omits IDs and advice.

| Subject | Result of a zero-byte recall | ID | Stop time |
|---|---|---|---|
| Missing key | `missing` | Absent | Absent |
| Unreviewed entry | `pending_review` | Present | Absent |
| Approved entry | `over_budget` | Present | Absent |
| Same entry after suspension | `suspended` | Same ID | Present |
| Withdrawal | `withdrawn` | New marker ID | Absent |
| Expired before and after cleanup | `expired` | Same ID | Absent |

The ordinary ready read contained the synthetic guidance. All seven zero-budget reads returned empty context and zero bytes. A second ordinary read still returned `ready`. An `over_budget` response to this special lookup only establishes that no body fit. It cannot authorize guidance. A second read can catch the observed stop transition. It does not establish when an external measurement began or eliminate the interval after the read.

After a missing-key read the fixture prepared two first drafts. One was recorded before the other. The second filing failed with `predecessor changed`. This deterministic interleaving tests the write check. The [missing branch](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L383-L390) returns before any second snapshot. A missing read supplies no evidence and makes no reservation.

The CLI still reads the entry internally and returns metadata. The runner contract currently limits use to identifiers. Any use of the stop timestamp in the runner should be stated explicitly. This test exercises existing commands. It does not implement or validate a new capture runner.

## Can the reader see a teaching failure after restoration?

The [document-only reviewer](../comprehension_report.md) could not tell how an operator would transfer the earlier failure. The [handoff check](check_handoff.py) filed a synthetic failure on a separate edit, returned to the original commit, filed a success and approved the success with the failure as its historical comparison. It validated the resulting pair through the existing recipient. The [output](handoff.json) records three distinctions.

1. The teaching failure was present in the earlier observation. Selecting only the restored record’s `observed`, `tried`, `why` and `basis` did not pass that observation on. This is a concrete allowed example. An author could write a different current record, which is why the study needs one explicit rule for both conditions.
2. Each source’s `receipt` equalled the SHA-256 digest of its exact `proof.json` bytes. The proof held the probe digest and the digest of the report. The checked source by itself did not expose the probe. The code [checks the receipt](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L176) and the [recipient checks its format](../../lessons/experiments/recipient.py#L61-L69). The study controller still has to verify the frozen files.
3. A stop aimed at the historical ID failed. A fresh read still returned `ready`. A stop aimed at the current ID succeeded, the next read returned `suspended` with no text and a separate approved lesson stayed usable. A refused stop is insufficient to contain delivery.

These are scripted data and checks against the real storage and validation code. No teaching edit was evaluated for its real effect on Tree Ring, no prompts were sent and no transfer benefit was measured.

## Which changes does the ledger detect?

The [feature review](../critic_report.md) raised two questions about the limits of automatic invalidation. The [policy check](check_policy.py) uses independent keys and an external stand-in file in a throwaway directory. The [result](policy.json) shows that changing the file whose original digest appeared in the proof did not affect the read. A confirmed stop did block a successor using the old measurement, even with a longer review window.

For the other key, a synthetic observation dated 31 days earlier had a 30-day review window and a 90-day retention window. An identical retry kept the same ID and the result was due. A separately filed successor had a 60-day review window and an unchanged proof. With explicit approval it became ready. This is a negative test of a prohibited operator action. It establishes a difference between the local rule and the storage checks. It does not show that a normal read extends any deadline or that the check’s behavior actually changed.

## Can the proposed records support the intended checks?

The [offline check](check_protocol.py) has four parts. Its [output](protocol.json) distinguishes historical observations from constructed examples.

- **Teaching order.** A hand-coded dependency graph reflects the literal assumption that both uses of the measurement code take the only documented command. Teaching needs the decisions, which need the proposal, which needs approved lessons, which need the teaching results. Providing a separate teaching entry point removes that cycle and keeps the nine-decision gate on candidate measurements. This tests an interpretation of the document. The proposed study has no executable implementation yet.
- **Stop order.** In the [archived timing run](../../lessons/results/quote_inflight.json#L78-L91), the provider parsed the request before the stop. The 386 evidence bytes had arrived and the answer was suppressed. Two hypothetical timelines with opposite orders yield the same proposed summary fields. The test uses ordered events on one timeline. Unknown ordering remains unknown. The archived run does not establish that stopped evidence arrived after a stop.
- **Menu order.** The 54 selections in the [archived log](../../lessons/results/selection.jsonl) matched their recorded option positions. Deliberately shifting each by one slot produces 54 wrong IDs that all still belong to the menu. This is a check of the proposed validation rule. None of the 54 real choices showed that mapping error.
- **Provider counts.** The [14 delivery cases](../../lessons/results/quote_delivery.json) made two requests, at “Reviewed result” and “New review”. The [seven timing cases](../../lessons/results/quote_inflight.json) made two more, at “Exact budget” and “Stop after receipt”. Suppression of a response leaves a confirmed receipt in the count.

## Reproduce locally

From the workspace root, run `python3 -B review-fresh/checks/check_protocol.py` with Python 3.11 or newer and assertions enabled. This check needs only the archive. For the three ledger checks below, also use Git, the pinned [source](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) and the original pilot executable. Those scripts check the executable digest before beginning. The archive includes the relevant source files and no compiled executable.

~~~sh
python3 -B review-fresh/checks/check_lookup.py \
  --binary scratch/lessons/build/debug/tree-ring-lessons
python3 -B review-fresh/checks/check_handoff.py \
  --binary scratch/lessons/build/debug/tree-ring-lessons
python3 -B review-fresh/checks/check_policy.py \
  --binary scratch/lessons/build/debug/tree-ring-lessons
~~~

The separate [cleanup and feature checks](../../review-minor/checks/README.md) cover the A13 and A14 edits. None of the checks uses a live ledger, a model service or a shared deployment.
