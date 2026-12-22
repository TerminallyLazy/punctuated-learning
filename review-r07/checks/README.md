# Can the operator prove the budget was met?

[Review R07](../goldfish_review_report.md) · [Field guide](contract.md) · [JSON Schema](records.schema.json) · [All 130 cases](results.json) · [Local model results](provider.json)

**One lost usage report can change whether the entire comparison counts.** Two measured calls used 70 tokens. For a third call, suppose the operator can prove an upper limit of 35. That gives a maximum of 105 while the true total remains unknown.

| Proof available to the operator | Team token cap | Budget decision | Consequence |
|---|---:|---|---|
| One entry, at most 34 input tokens and 1 output | 105 | Bounded, within cap | Retain all nine slots. The suppressed choice earns no catch. |
| Same controls | 104 | Cannot prove compliance | Exclude all arms. The actual could still be below 104. |
| No verified ceiling | 105 | Unbounded | Exclude all arms. Do not count the missing call as zero or delete it. |

The first and second rows differ by one token. Solo used 104 tokens and no record used 81. Both fit under either cap. Only the team’s unproven last token changes the eligibility of all three. The first and third rows differ only in proof. The following tests distinguish a real metering failure from a synthetic accounting example.

## A real call can lose its counts

The [existing adapter](../../lessons/experiments/isolated.py#L54-L93) checks the expected body before model entry, then obtains usage from the model’s return. The [selection logger](../../lessons/experiments/selection.py#L142-L157) writes a row after the call returns. The [archived selection file](../../lessons/results/selection.jsonl) has 54 rows, 14,538 input tokens and 54 generated tokens. Its largest input was 381 tokens. Those rows cannot prove a bound on unrecorded work, establish a new budget retrospectively or replace the new protocol. The separate [in-flight stop](../../lessons/results/quote_inflight.json) shows that suppression can follow receipt of 386 evidence bytes.

[The diagnostic](check_provider.py) used the unchanged pinned a0lite 0.19.0 checkout, the archived adapter and local Qwen2.5 1.5B Instruct Q4_K_M on CPU. Each request ran in a fresh temporary host home. The probe compared the complete synthetic request to a fixed rendering, counted the input with the actual tokenizer, checked the decoder’s one-token limit and permitted a single model entry. A deliberate exception interrupted the return after inference in trial 2. A different exception in trial 3 occurred after usage was published. Trial 4 checked recovery.

| Trial | Calls | Recorded input | Recorded output | Charge for a maximum check |
|---|---:|---:|---:|---:|
| Success | 1 | 34 | 1 | 35 |
| Inference finished, usage lost | 1 | null | null | ≤35 |
| Failure after usage arrived | 1 | 34 | 1 | 35 |
| Success again | 1 | 34 | 1 | 35 |

**Four real calls, 105 known tokens, unknown actual total, upper total 140.** These are counts at the experiment’s meter. The 34-token input is a property of this unrelated diagnostic. A coding prompt needs its own measured rendering and a separate enforced limit. Replaying a similar turn cannot reconstruct the missing value. The probe never ran a teaching phase, selected a candidate or released advice.

## A complete fictional Writer round

Start with the [plan](example/run/plan.json), the [private teaching seal](example/held/02-teach.seal.json) and the [member binding for the private case](example/held/04-case.seal.json). Compare the [permit for team rotation zero](example/held/team-r0.permit.json), the first [decision](example/run/decisions.jsonl) and the [score](example/run/score.json). Both readers check 25 files containing 36 objects, including four prediction rows and nine decisions.

This example borrows **only the numerical boundary** from the diagnostic. Its dates, commitments, timings, lessons, labels and results are fictional. All teaching predictions are identical. The cause remains unknown. Both arms see the same facts. The explicit project check fails twice on the candidate. Solo picks it three times. Team loses one answer to suppression. No record misses. This is an expected test answer, with no estimate of improvement.

| Cost | Private contribution | Common work | Exact comparison |
|---|---|---|---|
| Preparation | 100 tokens, 30 ms, 3 operator ms per arm | 24 tests, 260 ms, 26 operator ms | 12 tests, 160 ms, 16 operator ms per arm |
| Use | At most 105 tokens, 30 ms, 3 operator ms per arm | 12 tests, 140 ms, 14 operator ms | 4 tests, 230/3 ms, 23/3 operator ms per arm |

Compare `3 × 30 + 140 = 230` to `3 × 77 = 231`. A 76 ms cap would permit only 228. Both readers exclude the latter. Report shared work once. Fractions in the comparison do not create fractional executions.

## Reproduce offline

Run from the extracted packet root on Linux with Python 3.11+ and Node 20+ on PATH. Verified with Python 3.12 and Node 24. No model, private logs, ledger, Git checkout, network or package installation is needed for the record checks.

~~~bash
python3 -B review-r07/checks/read.py
node review-r07/checks/read.mjs
python3 -B review-r07/checks/verify.py
~~~

The [Python reader](read.py) verifies the history forward and inspects decoded key pairs. [Node](read.mjs) walks backward from the score and parses object members before assignment. They implement the applicable schema keywords separately. Neither uses the other’s parser, calculated totals or decision. They share the written contract, schema and test data. Both were authored for this review. They do not supply independent human approval.

The [test driver](verify.py) regenerates each test with the [fixture builder](build_example.py) in a private temporary directory. It compares complete responses, checks a declared expected result for each test and compares the saved matrix byte for byte. Most malformed and inconsistent records are sealed **after** mutation so that semantic checks cannot depend on a broken hash. Other cases change the stored bytes after closure. The driver checks 12 accepted records, 22 whole-comparison exclusions and 96 rejections. A structurally accepted stable, unresolved or invalid-base record has null catches. Tests of budget loss submit an already populated score to make sure the readers discard it.

For an independent shape check, a standard Draft 2020-12 validator also accepted the 36 well-formed objects. Schema validation alone cannot find a duplicate name after an ordinary JSON parser has discarded it. It also cannot establish chronology, budget compliance or a lesson’s truth.

## Optional local replay

Use the [host checkout](../../lessons/REPRODUCE.md#L107-L118) and [model setup](../../lessons/REPRODUCE.md#L186-L199) from the historical guide. Set `HOST`, `MODEL` and `Q` to the clean host directory, the pinned GGUF and the Python interpreter with the reader dependencies. The probe uses only loopback for inference.

~~~bash
D=$(mktemp -d)
"$Q" -IB review-r07/checks/check_provider.py --host "$HOST" --model "$MODEL" > "$D/provider.json"
cmp "$D/provider.json" review-r07/checks/provider.json
python3 -B review-r07/verify_packet.py --fresh "$D/provider.json"
~~~

The [packet verifier](../verify_packet.py) also checks the source findings, all design replacements, archive totals, the earlier approval and both patch directions in temporary storage.

## What remains outside these checks

The example models protected custody using a second directory. It contains placeholder digests for the external source materials. The record readers compare the bindings and assume the operator’s anchors and enforcement receipts are authoritative. They cannot authenticate a hostile operator, enforce timers or verify the referenced Git objects, binaries or ledger contents. The [R06 evidence check](../../review-r06/checks/README.md) remains necessary. The demo readers exercise complete Writer records only. They are not production gatekeepers for early stops, Finder, Plugin, rendering, stops in flight or shared deployment. The [remaining review actions](../../review-fresh/consolidated_review_report.md#L152-L223) retain those decisions.
