# How do we know when a stop took effect?

[Timeline](../index.html) · [Findings and proposed edits](../goldfish_review_report.md) · [Timing contract](contract.md) · [Computed results](results.json)

**Use the order of the observations.** Tree Ring [writes the cutoff](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L348-L376) before the database commits. The command returns after the commit. A check of the final state alone cannot say which side of receipt the commit was on.

Here, receipt means that the provider verified the entire assigned message. A sender may already have transmitted the body when the operator stops a lesson. No test here dates the first byte, recovers evidence from a recipient or shows that a remote service can be trusted.

## What the new controls show

The [local probe](probe.py) took one public Finder observation and filed it under the same head ID in separate disposable Tree Ring stores. A fresh a0lite process sent each dispatched prompt to a loopback provider with tools disabled. The driver chose when to suspend and when to read back the ledger. The [classifier](calibrate.py) used the retained markers. The driver’s knowledge of the actual commit stayed out of that decision.

Compare the [event lists](observed/probe.json) with the [derived counts](results.json). In the table, **bytes** counts verified evidence only. A dash means the provider never verified how many bytes it received.

| Control | Bytes | Model calls | Answer | What the markers establish |
|---|---:|---:|---|---|
| `clean` | 386 | 1 | Available | No matching stop observed. |
| `before_dispatch` | 0 | 0 | Withheld | The final preflight found the stop. No request left. |
| `headers_only` | — | 0 | Suppressed | The handler saw a request. Body exposure is unknown. |
| `stop_first` | 386 | 0 | Suppressed | The stop was confirmed before verification began. A retry preserved the original cutoff. |
| `receipt_first` | 386 | 0 | Suppressed | Verification finished before the first stop began. |
| `overlap_early` | 386 | 0 | Suppressed | The driver committed before verification. The observer cannot tell. |
| `overlap_late` | 386 | 0 | Suppressed | The driver committed after verification. The observer saw the same sequence. |
| `wrong_head` | 386 | 0 | Suppressed | The operator used a different ID. The command failed. Treat order as unknown. |
| `other_store` | 386 | 1 | Available | A different store with the same head stopped. The assigned store remained ready. |
| `provider_error` | 386 | 0 | Suppressed | Failure after verification retained the measured exposure. |
| `after_call` | 386 | 1 | Suppressed | The stop followed inference. Discard the answer and count 202 input tokens and one output token. |

Ten requests led to nine verified bodies and one uncertain delivery. The provider verified **3,474 evidence bytes**. The three model calls consumed 606 input and three output tokens. Eight answers were suppressed. One turn was withheld before dispatch and two returned an answer.

The two overlap controls share the same four observations, in order. The stop starts, body verification starts, body verification finishes, then the stop is confirmed. A narrow window is still a window. Both controls must return `order_unknown`. With the failed stop attempt, that gives three unknown orders among the nine confirmed positive receipts. One receipt was deliberately made stale. **These counts describe constructed cases.** The controls cannot estimate failure rates on real work or establish that the team learned.

## Keep the earlier experiments separate

| Pinned replay | Cases | Requests reaching the provider | Evidence bytes | Answers shown |
|---|---:|---|---:|---:|
| [Delivery](observed/delivery.json) | 14 | Reviewed result and New review | 772 | 2 |
| [Timing](observed/timing.json) | 7 | Exact budget and Stop after receipt | 772 | 1 |

Each request in those suites carried 386 evidence bytes and a 202-token input. The [delivery archive](../../lessons/results/quote_delivery.json) and [timing archive](../../lessons/results/quote_inflight.json) use different case lists. “Stop between reads” prevented a request. “Stop after receipt” suppressed its answer after exposure. Neither case proves stale delivery. The [original selector](../../lessons/experiments/quote_reader.py#L141-L143) detected a changed final read. Its status alone cannot date a stop in a future run.

## Verify the records offline

Run from the extracted root with Python 3.12 and assertions enabled. The first command uses the standard library. The second adds an independent Node.js 24 calculation of the event classes, example associations and complete interval totals.

~~~bash
python3 -B review-r10/checks/verify.py
python3 -B review-r10/checks/verify.py --node
~~~

- [Calibration](calibrate.py) checks the instrument identities and compares each replay with its own archive. Fresh run IDs must differ from the archive. The delivery replay checks the pattern of checkout and trial changes separately from the recorded outcomes.
- [Interval checks](verify.py) place four distinct endpoints in 12 ordered positions. Enumerating possible events between the bounds gives 495 confirmed early stops, 495 confirmed early receipts and 1,980 overlaps. The 5,940 partial variants allow proof of an earlier stop in 990 cases. None proves receipt first. The check also exercises missing intervals.
- [Paired records](example-delivery-order.jsonl) exercise the [schema](delivery-order.schema.json) against nine [R09 Writer decisions](../../review-r09/checks/example-decisions.jsonl). Those records are examples. The Finder probe did not produce them. The [reader](ordering.py) checks exact line bytes, assigned scope, slot, interval order and the two independently retained log digests. The [JavaScript check](crosscheck.mjs) derives assignments separately.
- The suite records 482 rejection checks, including altered log bytes, swapped records, duplicate keys and evidence from another assignment. It also verifies that an answer released despite a required hold remains visible as a violation.

A confirmed stale receipt blocks measurement even with zero model calls. Read `safety_unresolved` independently of `block_measurement`. With unknown timing or exposure, a clean byte comparison cannot authorize reuse. The operator keeps the affected path paused. See [how the safety table is computed](contract.md#count-each-slot-once).

## Repeat the local controls

This optional procedure runs trusted source code on public fixtures. Use a disposable Linux environment, clean dedicated checkouts and a new output directory. Leave Python assertions enabled. Build with the locked Rust dependencies. The host uses a local, tool-free a0lite pipe. No provider key, private project, stored team lesson or shared service is required.

Use the [Tree Ring source and toolchain instructions](../../lessons/REPRODUCE.md#L44-L82), the [a0lite checkout](../../lessons/REPRODUCE.md#L109-L116) and the [reader setup](../../lessons/REPRODUCE.md#L186-L199). The first link explains how to apply the included incremental bundle over public history. Set the following absolute paths, then return to the extracted root.

| Variable | Required input |
|---|---|
| `TRM` | Clean Tree Ring Memory checkout at `3ad0746213952b8d98fb5f0e093b47f9cb843025` |
| `HOST` | Clean a0lite 0.19.0 checkout at `aa2de23cd864334f21992e3c3800eb288ee7d34a` |
| `Q` | Python 3.12 executable with [the pinned reader packages](../../lessons/requirements-reader.txt), including `llama-cpp-python==0.3.16` |
| `MODEL` | Qwen2.5 1.5B Instruct Q4_K_M GGUF with SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |

Run timing first so Cargo builds the ledger in the separate target directory. Replay the [two original drivers](../../lessons/REPRODUCE.md#L230-L246) with the quotation reader and record the new controls in a third file. Keep the output and the build outside both source trees.

~~~bash
set -euo pipefail
umask 077
X="$PWD/lessons/experiments"
out="$(mktemp -d)"
out="$(cd "$out" && pwd -P)"
export CARGO_TARGET_DIR="$out/target" CARGO_BUILD_JOBS=2
"$Q" -B "$X/quote_timing.py" --repo "$TRM" --host "$HOST" \
  --gguf "$MODEL" --out "$out/timing.json"
"$Q" -B "$X/delivery_probe.py" --repo "$TRM" --host "$HOST" \
  --ledger "$CARGO_TARGET_DIR/debug/tree-ring-lessons" --reader quote \
  --cache "$CARGO_TARGET_DIR" --gguf "$MODEL" --out "$out/delivery.json"
"$Q" -B review-r10/checks/probe.py --repo "$TRM" --host "$HOST" \
  --gguf "$MODEL" > "$out/probe.json"
python3 -B review-r10/checks/verify.py --node --fresh "$out"
~~~

The last command compares the new results with the preserved observations without replacing them. These are diagnostics for one public lesson and a separate record exercise. The approved design requires the future transfer commands to demonstrate the same holds and correct reporting for a real approved pair before study collection. The trusted local observer cannot establish independent authentication for shared use.
