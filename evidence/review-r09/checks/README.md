# R09 evidence and reproduction

The [approved design](../design/2026-12-21-tree-ring-repository-lessons-design.md#check-the-sent-message-and-the-released-choice) addresses two different errors. A reader can receive the wrong lesson. A scorer can credit the reader with a test it never chose. The first matters for what agents learn. The second matters for whether the team believes it improved.

[Interactive replay](../index.html) · [Decision contract](contract.md) · [Machine-readable results](results.json) · [Local observations](live.json)

## Recheck the evidence offline

From the extracted root, use Python 3.12 without optimization. Node 24 adds an independent reconstruction of the examples. Git and Node are needed for the full [review packet](../README.md#verify-after-extracting).

~~~bash
python3 -B review-r09/checks/verify.py
python3 -B review-r09/checks/verify.py --node
~~~

The commands perform no model calls. They rebuild the results from the public archive, check the recorded observations and exercise the approved rules in temporary storage. The Python path checks JSONL syntax before parsing can discard duplicate keys. The [JavaScript cross-check](crosscheck.mjs) independently rebuilds the displayed bytes, exposures and selected IDs for the Writer examples and the archived position totals. It does not validate every lexical rule or simulate a complete study.

## A valid test can be the wrong test

[history.py](history.py) runs the [original checker](../../lessons/experiments/selection.py#L98-L127) and [scorer](../../lessons/experiments/score_selection.py) on all [54 selections](../../lessons/results/selection.jsonl) and [measured edits](../../lessons/results/selection_edits.json). All historical prompt hashes, response positions, rotated IDs and [reported outcomes](../../lessons/results/selection_summary.json) agree. The old hash covers system text, one LF and user text. It cannot establish the bytes that actually reached a provider.

Repeat the calculation with each chosen position moved one place forward, wrapping C to A. Only the lookup changes. For the earlier scanner, the archived choices for each of `none`, `prior` and `revised` give the same example.

| Order | Options A, B, C | Recorded index | Recorded test | Test at the next index |
|---|---|---:|---|---|
| 0 | status, startup, link | 2 | link | status |
| 1 | startup, link, status | 1 | link | status |
| 2 | link, status, startup | 0 | link | status |

Only `status` failed. That one shift converts a miss into a catch in all three orders. Across all 54 rows, 54 IDs change and 54 still pass membership. The shift loses all 14 original hits, produces 18 false hits and changes the count of three-order catches from 0 to 3 out of 18 edit and condition pairs. Moving two places instead gives 22 false hits and three such catches for cleanup. The [earlier Finder measurements](../../review-r08/checks/README.md#inspect-one-result) explain the two distinct failures.

The shifts are counterexamples. The archived mapping passed. The six changes were familiar. These are repeated observations, with three historical conditions per edit and three orders per condition. They provide no estimate of team learning on unfamiliar work.

## What can the old readers verify?

The [version 1 fixture builder](../../review-r07/checks/build_example.py) creates two independent fictional rounds in temporary directories. The first reproduces the original decision log. In the second, the only changed decision field is `solo-r1.selected`. It changes from `explicit` to `decoy` before closure. The derived score and seals are computed separately for each round. Both IDs are on the menu. The Python and JavaScript readers accept both consistent rounds. Only the first gives solo an all-order catch.

No already sealed file was changed. The exercise shows why a membership check at collection cannot verify the original position. The [new record](decision-v2.schema.json) adds a position and the digest of the actual verified model input for released choices only. [decisions.py](decisions.py) implements the additional checks on top of an assumed verified assignment. Rewriting both position and ID can fool recomputation alone. The protected running digest supplies the separate comparison at closure. A modified log after closure must fail the existing anchor check.

## Where the wrong message stopped

The [probe](probe.py) runs isolated, tool-free a0lite 0.19.0 pipes against a loopback provider and one local Qwen2.5 1.5B Instruct Q4_K_M model. Each attempt uses a fresh reader, resets model state and reserves one output token. The [sender](example.py) and [independent reconstruction](guard.py) use different code paths. The observer reads the received HTTP body, checks both messages, then compares the buffer at model entry. It keeps no message or reply text in the diagnostic log.

The Writer fields come from a [public rehearsal](../../lessons/results/rehearsal.json). One illustrative condition includes the published explanation. Another uses the unknown-cause text. These are simulated assignments with neutral references. They are not a new adjudication of the cause or evidence about the relative quality of team and solo work. No live ledger, teaching cycle, new proposal, project mutation or remote provider was involved.

The first nine cases span all rotations and conditions. They produced four selections and five abstentions. The next five cases reuse the same `solo-r0` slot deliberately as isolated controls outside that round.

| Control | What the check observed | Provider evidence bytes | Model calls | Result |
|---|---|---:|---:|---|
| `wrong_excerpt` | The sender offered the other explanation with the expected assignment still in place. | 0 | 0 | Withheld before transmission. |
| `caller_echo` | A deliberate bypass let the [old caller comparison](../../lessons/experiments/isolated.py#L56-L69) see the wrong public excerpt. It passed. The independent observer recorded `mismatch`. | 1,031 | 0 | Suppressed before inference. |
| `changed_prefix` | The correct body arrived. A deliberate fault removed the final assistant LF before model entry. | 828 | 0 | Suppressed with confirmed receipt. |
| `late_hold` | A simulated failed final evidence check followed a real model call. | 828 | 1 | Suppressed. All 407 input tokens and one output token remain counted. |
| `restored` | A clean call repeated the original solo slot. | 828 | 1 | Same released choice, digest and position. |

One run of 14 cases made 13 transmissions and 11 model calls. The observer counted 9,092 evidence bytes, 3,769 input tokens and 11 output tokens. Five selections, five abstentions, three suppressions and one withheld attempt account for all 14. These counts describe the controls. They are not transfer scores, study cost estimates or evidence about stop timing.

## What the rejection tests cover

- **Messages.** Fifteen dispatch faults in each of nine assignments give 135 rejections. The receiver separately checks nine matches, 18 swapped excerpts, nine cases where exposure cannot be isolated and 72 invalid envelopes. Each no-record rendering makes zero source lookups. For each rotation, two identical approved excerpts pass in their own assignments and fail when assignments are exchanged.
- **Sizes and encoding.** The fixtures check UTF-8, escapes, line endings, non-normalized Unicode and blocked template delimiters. A synthetic budget test distinguishes 2,047 from 2,048 input tokens. Separate tests distinguish 6,000 from 6,001 packet or excerpt bytes. Those isolated boundary values are test inputs.
- **Choices.** For all three menus and rotations, exercise every permutation, index and ID. Of 486 combinations, 405 have the wrong order, 54 the wrong ID and 27 match. A second exercise rejects 54 index changes, 54 ID changes, 54 coordinated changes against the protected digest, and 27 substituted render digests. It also tries 17 decoder inputs and 51 cases in which a hold or failed check must take priority.
- **Records.** [example-decisions.jsonl](example-decisions.jsonl) contains nine fictional rows spanning the five statuses. Times and costs are examples. The [verifier](verify.py) also checks duplicate decoded keys, versions, malformed numbers, unwanted fields, incomplete logs, 28 disclosures on unreleased choices and four incorrect confirmed exposure counts. The illustrative template bundle is the ASCII text `Illustrative teaching templates only.` followed by one LF. [results.json](results.json) includes its manifest digest and the common observation digest.

The diagnostic tools assume already verified study inputs. They do not implement the actual Tree Ring transfer CLI, enforce the complete seven-stage chain or prove the trustworthiness of an operator. The proposed study must still test these checks together with provenance, budgets and the original independent seals.

## Repeat the local probe

This step is optional. Use the [pinned reader setup](../../lessons/REPRODUCE.md#L186-L199) for the local GGUF and Python environment. Set `HOST` to a clean a0lite checkout at `aa2de23cd864334f21992e3c3800eb288ee7d34a`, `MODEL` to the local file with SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` and `Q` to the Python executable with `llama-cpp-python==0.3.16`. No model weights or local runtime are bundled.

~~~bash
result_dir=$(mktemp -d)
"$Q" -B review-r09/checks/probe.py --host "$HOST" --model "$MODEL" > "$result_dir/live.json"
python3 -B review-r09/checks/verify.py --node --fresh "$result_dir/live.json"
~~~

The probe uses two CPU threads, a 2,048-token context and the pinned seed. It verifies host cleanliness before and after the run. The fresh comparison requires the same normalized observations. Model builds and hardware can affect generated choices. Investigate a difference before interpreting it. Keep the archived outputs intact.
