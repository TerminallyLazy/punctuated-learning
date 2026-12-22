# Verify the operator instructions

The same error appeared before any model call and after a model had already answered. Both times the wrapper withheld the quotation. To tell whether the model received the evidence, we had to observe the request separately.

[Review the six findings](../goldfish_review_report.md) · [Compare the traces](../index.html) · [Inspect all seven stores’ public test records](observed/operator.json)

## Three filing decisions

The [fixture](exercise.py) runs the [literal Bash examples](commands.py) in private, temporary stores. It checks the same key and ID after each action. Each successful filing receives a new attempt ID and yields zero usable bytes until approval. The filed proof is checked again on approval.

| Starting point | What the operator tried | What happened |
|---|---|---|
| Measured failure | The explicit name failed twice. Inferred recall and the unrelated-project control passed twice. The operator added a caution to the filing copy. | A wrong ID and a proof with one extra newline each failed review. The original proof and correct ID worked. The next strict read returned the caution. |
| Same failure without guidance | The operator filed the result as measured, then tried to approve it. | Filing succeeded. Approval failed. A successor preserved the proof, observation time and both day counts. The earlier ID failed. Only the new ID and its approval restored advice. |
| Inconclusive measurement after a stop | The operator suspended a reviewed result, confirmed the cutoff, then made the control unavailable. | A trial without guidance could be filed. Approval failed. Adding a caution was rejected at filing. A new, controlled observation with a new proof and a separate approval restored access. |

The failure came from a controlled edit that changed the explicit project label. The filing carried this caution.

> Keep the explicit-name check. This build did not return the note when Willow-A was supplied explicitly. Recheck before relying on it.

Changing the documentation alone put the recovered lesson on `recheck_revision`. Changing the watched Writer input put it on `changed_inputs`. Neither read released text. The ledger cannot detect every external dependency. The operator must still check the measured environment and pause delivery when it is uncertain.

**Counts** · 10 successful filings, 8 approvals and 6 refusals across 7 disposable stores. The refusals comprise one attempted filing with guidance on an inconclusive run and five failed approvals. The harness approves only these synthetic observations. Keep a human review between filing and approval in the local pilot. Shared deployment requires independent authenticated review.

## When did the model receive evidence?

The [meter](meter.py) runs only in the fixture. It forwards strict reads to the real companion. On `ask` it observes the pinned local provider and Qwen model. It checks that the prompt contains only the expected instructions, eligible fields and question. Each trace separates the HTTP request, validated receipt, model entry, return and final read. The test-only interruption at the last read returns an error from the shim. It does not simulate a successful ledger response.

| Selected case | Wrapper result | Model calls observed | Calls in response | Quote released |
|---|---|---:|---:|---|
| Finder display | `ready` | 0 | 0 | Yes |
| Finder question | `ready` | 1 | 1 | Yes |
| Stop before the second read | `changed_before_delivery` | 0 | 0 | No |
| Stop after the model returned | `changed_after_delivery` | 1 | 1 | No |
| Lost final read after the model returned | `reader_error` | 1 | Unknown | No |
| `plugin_0101` display on 0.10.1 | `ready` | 0 | 0 | Yes |
| `plugin_0101` question on 0.10.1 | `reader_error` | 0 | Unknown | No |
| `plugin_0101` question on 0.19.0 | `changed_host` | 0 | 0 | No |
| `plugin_0190` question on 0.19.0 | `ready` | 1 | 1 | Yes |

The table shows selected turns. The full record has **10 local displays** with zero model entries and **10 instrumented questions** with four model entries. One additional ordinary Finder question ran without the meter. Its response matched the instrumented control and reported one call. The scripted replies used to test plugin activation are separate from these reader counts. No external provider was used.

The Finder control and both late interruptions selected the observed result. Only the control released the quotation. The two interrupted turns demonstrate suppression even when a valid answer is available. A stop cannot undo earlier disclosure or guarantee suppression if it arrives after the last check. A generic error alone never establishes the order.

## Check the saved evidence

Run from the root of the extracted review packet with Python 3.12 and assertions enabled. This check requires no model, network, private data or installed Tree Ring. It uses the [R12 evidence verifier](../../review-r12/checks/verify.py) to reconstruct the trial IDs and compare the controlled source changes.

```bash
python3 -I -B review-r13/checks/verify.py
```

The [verifier](verify.py) checks the report, proof, draft, filing and predecessor chain, absolute review and retention dates, host and build identities, model events and returned quotes. It separately rejects 29 altered copies of the records. The packet manifest checks the saved bytes. These tests check internal consistency. They cannot authenticate an operator or establish that a malicious local administrator reported an honest run.

## Repeat with new measurements

Use an idle, trusted Unix environment. Start at the root of the extracted packet. Follow the [R12 preparation instructions](../../review-r12/lesson-transfer/README.md#prepare-the-subject) for the source checkout `TRM`, interpreter `Q`, 0.19.0 checkout `HOST`, model `MODEL` and Rust prerequisites. Set `H10` to the [clean 0.10.1 checkout](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) at `997174eae2e1c316df3e00796e805f0177ade1e0`. Set all five variables to absolute paths. Keep the temporary directory on a private executable filesystem outside the checkouts. The reader uses local loopback and a fresh home. The recorded runs used cached Cargo dependencies.

Run this block once per fresh test. It builds the same [R12 example](../../review-r12/checks/subject.patch) in a new clone. The script takes no preexisting ledger, remote service or operator identity. The output is a synthetic test record.

```bash
set -euo pipefail
umask 077
RUN="$(mktemp -d)"
RUN="$(cd "$RUN" && pwd -P)"
"$Q" -I -B review-r12/lesson-transfer/subject.py --repo "$TRM" --dest "$RUN/amended"
test "$(git -C "$RUN/amended" rev-parse HEAD)" = 21d0a92f32748e263646e64510c9d703c63ad8b1
"$Q" -I -B review-r13/checks/exercise.py \
  --repo "$RUN/amended" --host "$HOST" --legacy "$H10" \
  --model "$MODEL" --out "$RUN/operator.json"
python3 -I -B review-r13/checks/verify.py --fresh "$RUN/operator.json"
```

The fresh check requires distinct IDs. Local model selections can vary by build. It checks the selected evidence and permits abstention on an ordinary question. It requires the ordinary and instrumented Finder controls within a run to agree. The recorded results above describe the saved run only. This exercise tests the operator instructions on known cases. It does not measure whether agents transfer a lesson to an unfamiliar task.
