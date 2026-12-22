# Run the amended Tree Ring checks

An old test can pass on the wrong code. This guide runs the candidate’s own capture command with a real ledger, then checks what a second workflow can read. Start with the [saved results](../checks/README.md) for a quick offline inspection.

## What this exercises

| Question | Executable entry | Evidence |
|---|---|---|
| Does the change preserve compatibility? | [compatibility.py](compatibility.py) | Locked builds, original test names and warnings |
| Can capture continue after listings stop? | [test_amended.py](test_amended.py) with `--suite capture` → [capture_cases.py](capture_cases.py) | Direct and observed command runs, withheld drafts and competing writers |
| What reached the model? | `--suite delivery` → [reader_cases.py](reader_cases.py) | Fourteen Finder turns, including a changed input and a withdrawal |
| What happened during a stop? | `--suite timing` → [reader_cases.py](reader_cases.py) | Seven independent turns, then four separate size controls |
| Can another operator verify the claim? | `--suite handoff` → [handoff_cases.py](handoff_cases.py) | The controlled Writer edit, correction, restoration and final check |

The example uses synthetic notes and keys. Its public fixtures may be approved automatically in these private temporary stores only. No installed project store, production approval, external provider or shared agent deployment is involved.

## Keep the historical run separate

Reproduce the baseline using the [frozen guide](../../lessons/REPRODUCE.md). Verify the original [packet manifest](../../lessons/MANIFEST.sha256), [Tree Ring bundle](../../lessons/repository-lessons.bundle) and [test names](../../lessons/results/builds.json). Use the historical drivers only there. They pin or return to `3ad0746213952b8d98fb5f0e093b47f9cb843025`. Preserve that checkout, its scripts and its outputs.

Before the next steps, return to the directory containing `lessons/` and `review-r12/`. Run Bash in the same shell. Keep the example directory structure intact. The source excerpts in the review archive lack Git history. Never run the example against an installed project, a live ledger or untrusted code.

## Prepare the subject

Use an idle Unix environment with a trusted Git, Rust and Python. The recorded run used Python 3.12.14 with assertions enabled, Git 2.56.1 and Rust `nightly-2026-08-15` with Clippy and rustfmt. Install the locked dependencies or use a populated Cargo cache. Keep the new working directory on a private, executable filesystem outside the source checkouts.

Reuse these shell variables from the historical setup or assign absolute paths to equivalent clean inputs.

| Variable | Value |
|---|---|
| `TRM` | [Recovered Git checkout](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) at the full historical ID above. Keep the incremental bundle’s parent history. |
| `HOST` | [a0lite 0.19.0](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) at `aa2de23cd864334f21992e3c3800eb288ee7d34a` |
| `Q` | Python in the [local reader environment](../../lessons/REPRODUCE.md#7-replay-fresh-model-turns-without-a-live-ledger), with [pinned packages](../../lessons/requirements-reader.txt) |
| `MODEL` | Local Qwen2.5 1.5B Instruct Q4_K_M GGUF from that guide, SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |

First inspect the [four-file change](../checks/subject.patch) and [preparation script](subject.py). The script creates one detached test commit in a **new clone** with fixed fixture identity and timestamp for repeatability. Its timestamp has no role in dating a lesson. The operator pins the expected commit before preparing the subject. The amended code checks one key before and after measurement, stages drafts and updates related instructions.

```bash
set -euo pipefail
umask 077
D="$PWD/review-r12/lesson-transfer"
WORK="$(mktemp -d)"
WORK="$(cd "$WORK" && pwd -P)"
AMENDED="$WORK/amended"
OUT="$WORK/results"
mkdir -m 700 "$OUT"
EXPECTED=21d0a92f32748e263646e64510c9d703c63ad8b1
"$Q" -I -B "$D/subject.py" --repo "$TRM" --dest "$AMENDED"
test "$(git -C "$AMENDED" rev-parse HEAD)" = "$EXPECTED"
test "$(git -C "$AMENDED" rev-parse 'HEAD^{tree}')" = bc60aa44ba511a918d47870761f929922ae5a820
```

For an independently reviewed compatible candidate, skip `subject.py` and the example ID and tree checks. Set `D` as above, create an empty private `OUT` and set `AMENDED` and `EXPECTED` to the clean candidate and its separately authorized full commit ID. Do not derive the expected ID from the current checkout. The fixtures assume the documented file layout, command interface, Writer edit site and pinned test names. A mismatch stops the run. Review a changed fixture or test inventory separately before relying on it.

## Execute the five commands

The first invocation keeps the feature executables in a separate target from the workspace tests. Each later invocation clones the intended subject again and starts with an empty private target and ledger. The driver validates source and host, builds both executables, checks their digests around each case and refuses existing output paths. It writes one JSON result only after all checks in that invocation pass. A missing result leaves the suite unverified.

```bash
set -euo pipefail
subject=(--repo "$AMENDED" --expected "$EXPECTED")
"$Q" -I -B "$D/compatibility.py" "${subject[@]}" --out "$OUT/compatibility.json"
run=("$Q" -I -B "$D/test_amended.py" "${subject[@]}" --host "$HOST")
"${run[@]}" --suite capture --out "$OUT/capture.json"
"${run[@]}" --suite delivery --model "$MODEL" --out "$OUT/delivery.json"
"${run[@]}" --suite timing --model "$MODEL" --out "$OUT/timing.json"
"${run[@]}" --suite handoff --model "$MODEL" --out "$OUT/handoff.json"
```

For the exact example above, verify the new results against the saved run. This checks fresh identities and recorded behavior. Model abstention is allowed in the Writer handoff, including on the final question. The pinned Finder suites have separate, fixed expectations. The example verifier deliberately recognizes only this reviewed fixture.

```bash
"$Q" -I -B review-r12/checks/verify.py --fresh "$OUT"
```

## What the commands actually run

The capture suite sets the following paths inside its disposable checkout and calls the ordinary script as shown. These are the two subprocess calls inside `capture_cases.py`, shown for inspection. No separate store preparation is required. `REPO` is the clean clone, `STORE` is the initialized store at both limits and `PRIVATE` is its private parent. The script imports sibling modules, so the direct invocations allow the checked script directory on the Python path.

```bash
capture=("$Q" -E -s -B "$REPO/scripts/repository_lessons/capture.py"
         --repo "$REPO" --by fixture --a0lite "$HOST")
"${capture[@]}" --case continuity --out "$PRIVATE/direct-single" --store "$STORE"
"${capture[@]}" --case all --out "$PRIVATE/direct-all" --store "$STORE"
```

The [observer](observe_runner.py) then runs the same file at its command entry point. It watches the real calls and rejects a listing or override. For malformed-response cases, it changes one reply after the real companion returns. The logged read is the pre-injection reply. For races it actually writes to the temporary store between the reads. The observer’s exit 73 denotes its expected rejection. The ordinary successful commands exit zero. The observer never belongs in a live capture.

For delivery and timing, `test_amended.py` verifies and copies the frozen support files, overlays the candidate’s capture helpers and revises the operator’s final-check message in that private copy. The selector runs on a fresh local a0lite pipe with tools disabled. A verified body, model entry and quotation are counted separately. In the timing control, the stop occurs after receipt and before inference. The reader withholds the returned selection. Stop testing uses several controlled points and cannot settle every possible interleaving.

For Writer, use `boundary.observe` and `boundary.draft` with the candidate’s zero-byte predecessor checks. `writer_boundaries` is outside the eight ordinary CLI cases. The handoff imports only the edit literals and path from the archived coverage driver. It runs the new worktree through the planned sequence and executes `live.py` with explicit private paths. The operator verifies `show --field` even if `ask` abstains. The original amended commit gets a separate fresh measurement and empty ledger at the end.

## On failure or completion

Keep the suite name, build identities, exit, approved public observations and actual usage for review. Stop on the first discrepancy. A partial set cannot certify a candidate. Keep affected delivery paused, inspect the failed prerequisite and rerun into an empty output directory. Do not switch to a historical checkout to make a test pass.

Temporary clones, builds, evidence directories and ledgers are removed on normal exit. The example clone and the five JSON files remain in `WORK` for inspection. The Writer results embed the public originals so the relative citations remain checkable after cleanup. Follow the operator’s retention plan for any retained copies. This example provides local compatibility evidence only. Shared use still requires independent authenticated review.
