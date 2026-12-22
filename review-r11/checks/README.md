# Checking what survives an interrupted round

The question is whether an agent team can account for every attempt without treating missing decisions as failures. [The approved reporting rules](contract.md) give the operator two ways to close a run. A verified score can support a comparison. An interruption preserves the evidence of work done. A run with no verified outcome stays outstanding.

[Interactive comparison](../index.html) · [Five controls](results.json) · [Example interruptions](example-interruptions.jsonl) · [Schema](interruption.schema.json)

## What the workers left behind

Four disposable workers used the [a0lite reader](../../review-r09/checks/probe.py) on the same public Tree Ring Writer example. Each faced nine turns, three for each evidence condition. The [driver](live.py) refused the sixth turn, `team-r1`, before dispatch. This deliberate hold left a decision, a timing row and a zero-call meter record. Other turns could return a selection or an abstention.

The driver wrote each start into SQLite. After an operation finished it committed its meter record, then wrote and synced a decision and a separate timing record. Three workers exited abruptly at different points. The parent recovered the files and meter after each exit. The table counts the decision phase alone. In these controls, each verified pair has one decision and one matching timing row.

| Worker exit | Meter rows | Decisions | Verified pairs | Model calls | Tokens | Evidence bytes | Builds |
|---|---:|---:|---:|---:|---:|---:|---:|
| 81 · Before turn nine | 8 | 8 | 8 | 7 | 2,112 | 3,718 | 0 |
| 82 · After the last call, before saving its decision | 9 | 8 | 8 | 8 | 2,520 | 4,546 | 0 |
| 83 · After decision nine, before its timing row | 9 | 9 | 8 | 8 | 2,520 | 4,546 | 0 |
| 0 · Finished | 9 | 9 | 9 | 8 | 2,520 | 4,546 | 2 |

The [recovered meter](observed/live.json) shows an extra **408 tokens and 828 bytes** in the second run. The decision and timing counts alone cannot recover them. The third run shows why counting decisions alone is unsafe. Both runs have a confirmed receipt outside the verified prefix. A receipt accounts for exposure. It cannot complete a pair.

The [admission check](gate.py) matches files, receipts and assignments using the [decision rules](../../review-r09/checks/contract.md) and [delivery checks](../../review-r10/checks/contract.md). Only the complete worker reached the [build driver](measure.py). It compiled the clean Tree Ring revision and the [known faulty edit](../../lessons/experiments/coverage_trial.py) in a temporary clone. The [trace](observed/measured.json) contains two repetitions of each of three [Writer checks](../../lessons/experiments/selection_oracle.py#L75-L99) on each build. Both repetitions of the explicit project name failed on the changed build. The implicit and decoy checks passed on both builds.

A catch requires choosing a failing check in every order. The no-evidence group chose the explicit test in one order. The other two groups never chose it. All three scored zero, giving one tie in each comparison. The three interrupted workers had **no score**.

### A stop before the case exists

The [fifth control](exercise.py#L112-L142) used a simulated prediction of 51 tokens against half a 100-token pool. The check stopped it before any case could be selected. Its interruption has `last=plan`, a null proposal, one charge and no slots. No future files are required. The three interrupted workers above have `last=case` and eight verified pairs each.

The [study summary](results.json) groups the four interruptions by the last verified step and reason. One overrun stopped after the plan, two missing decisions after the case and one missing timing row after the case. Two receipts fell outside a verified pair. Only one score reference and one comparison qualify. The four interrupted controls alone account for **12,810 evidence bytes** and give no estimate. A skipped proposal copied into multiple records never creates a new registration.

A separate reporting test supplies a completed score excluded at audit. The register retains one score, zero interruptions and zero comparisons. Its exposure and costs remain visible. This simulated record lives in a separate database and adds no run to the five controls.

## Equal limits and unequal spending

The [cost check](account.py) uses each charge once. A duplicate copy in a decision row adds nothing. The completed worker spent 888 tokens with team evidence, 1,224 with solo evidence and 408 with no evidence. The limits below are simulated. They exercise the rule on the same observations.

| Limits for team, solo and no evidence | Result |
|---|---|
| 1,224 each | Keep the comparison. The groups have identical allocations and each fits its limit. |
| 1,223 each | Exclude the entire comparison. Solo exceeded its limit by one. |
| 1,224 · 1,224 · 1,300 | Exclude the entire comparison. Giving one group a larger allowance violates equal allocation. |

One extra shared token also breaches a cap with no room left. The calculation compares three times private spending plus shared spending against three times the limit. Rounding each share to zero would miss the violation. The 12 physical checks are charged once and allocate four to each group. No checks are charged on a blocked build.

When an actual count is lost, the tests preserve its known subtotal and leave the actual null. A separately verified ceiling can bound the unknown amount. With no proof, the upper total stays null and compliance cannot be established. See the [original cost rules](../../review-r07/checks/contract.md#when-an-actual-is-unknown).

## What is measured and what is simulated

The four a0lite workers made **31 local model calls** in one replay. They used 9,672 decision tokens and exposed 17,356 evidence bytes in total. The complete control produced **two builds and 12 Writer checks**. Saved observations omit prompts, raw answers, credentials and private work.

The [R07 example](../../review-r07/checks/example/run/plan.json) supplies illustrative preparation and case charges. Four sets of teaching costs and one early overrun add 17 simulated calls and 96 simulated checks. Consequently `study.physical` in [results.json](results.json) reports 48 calls and 108 checks for the accounting example. Those totals combine measured work and fixtures. Use the table above for the live decision costs.

Assignments, study enrollment, plan and stage digests, evidence custody and the final score reference are examples. The worker itself writes the durable meter. This exercise demonstrates recovery after those writes. A crash inside an unrecorded provider call could still leave unknowns. The approved design requires the operator to independently preserve receipts and reconcile work in flight. Only the public diagnostic uses this fixed worker and these constructed inputs. Its checks do not implement the full study controller or authorize shared deployment.

## Verify the records offline

From the extracted root, run Python 3.12 with assertions enabled. The first command uses only the standard library. The second adds an independent Node.js 24 calculation.

~~~bash
python3 -B review-r11/checks/verify.py
python3 -B review-r11/checks/verify.py --node
~~~

- The [Python verifier](verify.py) reconstructs the controls and requires exact agreement with the four example entries and summary. It tries all 220 ordered combinations of meter, decision and timing lengths from zero to nine. Missing decisions block 210, missing timing blocks nine and only one reaches the measurement callback. It also checks that a stopped worker with nine pairs stays blocked.
- The [register](register.py) runs in a temporary SQLite database. A child exits after committing a closure. A retry finds the original entry. Eight concurrent attempts on another run produce one closure and seven identical retries. Missing, disputed or conflicting results block a final summary. One database represents one study in this exercise.
- The verifier rejects 387 altered inputs, including malformed bytes, missing fields, contradictory costs, wrong assignments and rewritten row digests. The schema checks record shape. Cross-file rules also require the original evidence.
- The [JavaScript calculation](crosscheck.mjs) independently reads the observations and interruption entries, then recomputes file references, allocations, physical totals, interruptions by stage and reason, unpaired receipts, failures, catches and the 220 cases.

## Repeat the local controls

Use a disposable Linux environment with trusted code and locked Rust dependencies. Start with the [Tree Ring checkout and toolchain](../../lessons/REPRODUCE.md#L44-L82), [a0lite checkout](../../lessons/REPRODUCE.md#L109-L116) and [local reader](../../lessons/REPRODUCE.md#L186-L199). Return to the extracted root. Set these absolute paths first.

| Variable | Input |
|---|---|
| `TRM` | Clean Tree Ring Memory checkout at `3ad0746213952b8d98fb5f0e093b47f9cb843025` |
| `HOST` | Clean a0lite 0.19.0 checkout at `aa2de23cd864334f21992e3c3800eb288ee7d34a` |
| `Q` | Python 3.12 executable with [the reader packages](../../lessons/requirements-reader.txt), including `llama-cpp-python==0.3.16` |
| `MODEL` | Qwen2.5 1.5B Instruct Q4_K_M GGUF with SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |

~~~bash
set -euo pipefail
umask 077
out="$(mktemp -d)"
out="$(cd "$out" && pwd -P)"
export CARGO_BUILD_JOBS=2
"$Q" -B review-r11/checks/live.py --host "$HOST" --model "$MODEL" \
  > "$out/live.json"
python3 -B review-r11/checks/measure.py --repo "$TRM" \
  --capture "$out/live.json" --cache "$out/target" > "$out/measured.json"
python3 -B review-r11/checks/verify.py --node --fresh "$out"
~~~

The last command validates the saved controls and compares the new outcomes and counts. Fresh durations and file identities may differ. The Node.js calculation uses the distributed observations. Nothing overwrites the saved evidence. This workload intentionally revisits a familiar failure. It cannot estimate whether agents will transfer a lesson to unfamiliar work.
