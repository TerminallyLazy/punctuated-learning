# Reproduce the Tree Ring Memory study

[Overview](README.md) · [Operator commands](operator.md) · [Results](evidence.md) · [Verification record](verification.md)

Choose the depth that matches the question. The first section works entirely from the download. Subsequent sections execute code from trusted Git revisions. Use a disposable Unix environment and public fixtures. All commands use Bash and start in the extracted `lessons` directory. Keep Python assertions enabled. Run commands in the same shell and keep generated files outside the checkouts.

## 1. Audit without a model, repository or private database

~~~bash
set -euo pipefail
umask 077
LAB="$(pwd -P)"
X="$LAB/experiments"
WORK="$(mktemp -d)"
WORK="$(cd "$WORK" && pwd -P)"
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c MANIFEST.sha256
python3 -B "$X/test_recipient.py"
python3 -B "$X/audit.py"
python3 -B "$X/proof_archive.py"
python3 -B "$LAB/rehearse.py"
python3 -B "$X/cadence.py" --out "$WORK/cadence.json"
python3 -B "$X/cadence_focus.py" --out "$WORK/cadence_focus.json"
cmp "$WORK/cadence.json" "$LAB/results/cadence.json"
cmp "$WORK/cadence_focus.json" "$LAB/results/cadence_focus.json"
~~~

I used Python 3.12.14. These checks use the standard library. The [audit](experiments/audit.py) rebuilds episode chains, proof IDs, prompt selections, experimental scores and the data behind the HTML. It verifies the selected review snapshots, the measured perturbations, the time of delivery and the scheduling comparisons. It cannot prove that an observation is true or that a named operator was independent. The manifest is a transfer check, with no external signature.

[Open the saved HTML](lesson_lab.html) in a browser with JavaScript. Its embedded measurements are historical. To test the presentation independently, use a disposable copy of the lab, Playwright for Python and a local Chromium. The browser test launches Chromium with its sandbox disabled for this isolated test environment. Run it only on this reviewed local page, inside an appropriate sandbox. It serves the single HTML file over a temporary loopback port and separately loads the same bytes with networking disabled.

~~~bash
cp -R "$LAB" "$WORK/ui"
python3 -B "$WORK/ui/experiments/build_explorer.py"
cmp "$LAB/lesson_lab.html" "$WORK/ui/lesson_lab.html"
python3 -m venv "$WORK/browser"
"$WORK/browser/bin/python" -m pip install playwright==1.62.0
# If there is no system chromium, install Playwright's compatible one.
if ! command -v chromium >/dev/null; then "$WORK/browser/bin/python" -m playwright install chromium; fi
"$WORK/browser/bin/python" -B "$WORK/ui/experiments/verify_explorer.py" --shots "$WORK/screens"
~~~

## 2. Recover the exact source and build the companion

The [bundle](repository-lessons.bundle) is incremental. It needs the public Tree Ring history at `ce54b04`. A bundle preserves the experimental commit IDs. The source ZIP lacks Git metadata. Mail patches can reproduce the files but ordinarily have different commit IDs. A dirty or different checkout should fail a live evidence check.

~~~bash
TRM="$WORK/Tree-Ring-Memory"
BASE=ce54b040748427509064b8a03e4b2533999cfe6d
TIP=3ad0746213952b8d98fb5f0e093b47f9cb843025
BRANCH=research/repository-lessons
git clone --no-checkout https://github.com/TerminallyLazy/Tree-Ring-Memory.git "$TRM"
git -C "$TRM" cat-file -e "$BASE^{commit}"
git -C "$TRM" bundle verify "$LAB/repository-lessons.bundle"
git -C "$TRM" fetch "$LAB/repository-lessons.bundle" "refs/heads/$BRANCH:refs/heads/$BRANCH"
git -C "$TRM" switch "$BRANCH"
test "$(git -C "$TRM" rev-parse HEAD)" = "$TIP"
test "$(git -C "$TRM" rev-parse 'HEAD^{tree}')" = e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527
test -z "$(git -C "$TRM" status --porcelain)"
cmp "$LAB/operator.md" "$TRM/docs/protocol/repository-lessons.md"
python3 -B "$X/proof_archive.py" --repo "$TRM"
~~~

If reviewing by mail patch, use `git am` on a new branch over the pinned upstream base with [from-upstream.patch](from-upstream.patch), or over `c51ec74d8fd7d828456272c3b8f0214bbdb81915` with [repository-lessons.patch](repository-lessons.patch). Choose one. Do not combine these paths. Use the original bundle for the exact-revision experiments.

Install Rust, Cargo, rustfmt, Clippy and a C toolchain. I used `nightly-2026-08-15` via rustup on Linux x86-64. Rustup calls this version `1.99.0-nightly`. A first build needs the locked dependencies cached or access to the package registry. The root remains a Cargo workspace. The optional command is separate from normal Tree Ring operations.

~~~bash
export CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=2
export CARGO_TARGET_DIR="$WORK/target"
(
  cd "$TRM"
  cargo fmt --all -- --check
  cargo test --workspace --locked
  cargo test --workspace --locked --features repository-lessons
  cargo clippy --workspace --all-targets --locked --features repository-lessons
  python3 -B scripts/validate-plugin-packages.py
  cargo build --locked -p tree-ring-memory-cli --features repository-lessons --bin tree-ring --bin tree-ring-lessons
)
LEDGER="$CARGO_TARGET_DIR/debug/tree-ring-lessons"
~~~

## 3. Start from zero

This is sufficient to create usable evidence without a host or model. The operator chooses a fixed check and inspects the receipt before recording. No part of a lesson is executed. Do not run the build against untrusted source. The command creates private local files under `WORK`. It does not import historical approval.

~~~bash
STORE="$WORK/ledger"
"$LEDGER" --repo "$TRM" --store "$STORE" init
python3 -B "$TRM/scripts/repository_lessons/capture.py" \
  --repo "$TRM" --store "$STORE" --case continuity --by operator --out "$WORK/drafts"
DRAFT="$WORK/drafts/continuity"
cat "$DRAFT/report.json" "$DRAFT/proof.json" "$DRAFT/trial.json"
export TRM_REPO="$TRM" TRM_STORE="$STORE" TRM_LEDGER="$LEDGER"
~~~

The draft is outside the ledger. Follow [Try one check](operator.md#try-one-check) to review the report, record the draft, inspect the exact proposed head and approve only the ID you have checked. In that guide use `project="$TRM"`, `ledger="$STORE"`, `tool="$LEDGER"` and `case_dir="$DRAFT"`. A pending head yields zero usable bytes. An unknown explanation is normal on a fresh capture. A model receives no approval ability.

~~~bash
python3 -B "$LAB/live.py" list
python3 -B "$LAB/live.py" show continuity --time current --field observed
python3 -B "$LAB/live.py" show continuity --time current --field tried
~~~

The last two commands assume the exact draft has been reviewed and approved. `show` and `ask` return exit code 2 on a withheld or unavailable field. Do not fall back to old text after an error. `--field why` requires `--time current` and an actual reviewed explanation. To examine stale records safely, follow [Recheck a changed result](operator.md#recheck-a-changed-result). Do not backdate evidence or move a clock to extend a review period. The draft captures a successful attempt as a new current candidate. A failed or inconclusive check may return a nonzero exit. Inspect its evidence before drawing conclusions. Setup failures supply no observation.

## 4. Use real a0lite hosts in disposable checkouts

The plugin experiments run trusted local code using temporary homes and scripted provider replies. The later reader experiments use local model inference. These are different tests. Neither requires a provider credential. The pinned hosts are [a0lite](https://github.com/agent0ai/a0lite) source checkouts, not user installations.

~~~bash
HOST="$WORK/a0lite-0190"
H10="$WORK/a0lite-0101"
H11="$WORK/a0lite-0113"
git clone --no-checkout https://github.com/agent0ai/a0lite.git "$HOST"
git -C "$HOST" switch --detach aa2de23cd864334f21992e3c3800eb288ee7d34a
git -C "$HOST" worktree add --detach "$H10" 997174eae2e1c316df3e00796e805f0177ade1e0
git -C "$HOST" worktree add --detach "$H11" 9cef947a44a320ef8fb9f8816305d604319eb384
export TRM_HOST="$HOST"
HOSTS=(--host-0.10.1 "$H10" --host-0.11.3 "$H11" --host-0.19.0 "$HOST")
python3 -B "$TRM/scripts/repository_lessons/capture.py" --by operator \
  --repo "$TRM" --store "$STORE" --a0lite "$HOST" --case all --out "$WORK/eight"
python3 -B "$X/boundary.py" --by operator --case all --repo "$TRM" \
  --old "$H10" --new "$HOST" --store "$STORE" --out "$WORK/four"
python3 -B "$X/shortcut_probe.py" --repo "$TRM" --host "$HOST" --other "$H10" \
  --out "$WORK/shortcut.json"
~~~

This prepares eight ordinary and four additional draft series. The four cover nine logical checks across the writer, Finder and two hosts. The isolated installation used a fresh empty store for all twelve. Use a fresh output folder per attempt. `boundary.py --case writer` needs no host. Approval and direct recall of the `plugin_0101` result require `--a0lite "$H10"` on the companion and `TRM_HOST="$H10"` on the read shortcut. A host-specific measurement cannot authorize a different host. Model questions use only 0.19.0, so the 0.10.1 check is available for direct inspection only.

`shortcut_probe.py` starts its own disposable test store and tries 15 requests plus a list call while a host is present, missing or changed. It records and approves only the two synthetic test fixtures inside that directory. The separate `STORE` is unaffected.

## 5. Rebuild the historical evidence

These experiments need disk space for 21 Rust source snapshots and their binaries. Build one set at a time. Keep the output, caches, checkout, ledger and temporary homes distinct. The histories include both failed and successful probes. Machine-local binary hashes, paths, times and durations can differ.

~~~bash
HISTORY="$WORK/history"
CACHE="$WORK/variant-builds"
python3 -B "$X/build_history.py" "$TRM" "$HISTORY"
python3 -B "$X/replay.py" "$TRM" "$HISTORY" "${HOSTS[@]}" --out "$WORK/history-1.json"
python3 -B "$X/replay.py" "$TRM" "$HISTORY" "${HOSTS[@]}" --out "$WORK/history-2.json"
python3 -B "$X/identity_panel.py" "$HISTORY" --out "$WORK/names.json"
python3 -B "$X/interventions.py" --repo "$TRM" --history "$HISTORY" --cache "$CACHE" \
  "${HOSTS[@]}" --out "$WORK/interventions.json"
python3 -B "$X/finder_paths.py" --repo "$TRM" --cache "$CACHE" --out "$WORK/finder-paths.json"
python3 -B "$X/coverage_trial.py" --repo "$TRM" --ledger "$LEDGER" --cache "$CACHE" --out "$WORK/coverage.json"
~~~

The historical builds use `git archive` over [exact IDs](data/history.txt). Git archive mtimes can be misleading across builds that report the same version. The builder touches the extracted Rust sources before compiling them. Check `checks` and `edges` between the two new runs on the same machine. The archived repeat digest is in [repeat.json](results/repeat.json). The [intervention plan](data/intervention_plan.md) records the amendment made after a partial plugin result. [Coverage](data/coverage_plan.md) explains what the seventh edit tested.

For the stop regression, use one binary per version and separate target directories. The experiment uses temporary checkouts and stores. The earlier executable is deliberately incomplete. Never point it at a working ledger.

~~~bash
V1="$WORK/first-stop"
git -C "$TRM" worktree add --detach "$V1" f8b4fb6efd5ef84ada4847e66ace3bf9ba67918a
(
  cd "$V1"
  CARGO_TARGET_DIR="$WORK/old-target" cargo build --locked -p tree-ring-memory-cli \
    --features repository-lessons --bin tree-ring-lessons
)
python3 -B "$X/cutoff_probe.py" --repo "$V1" --ledger "$WORK/old-target/debug/tree-ring-lessons" --out "$WORK/stop-1.json"
python3 -B "$X/cutoff_probe.py" --repo "$TRM" --ledger "$LEDGER" --out "$WORK/stop-2.json"
~~~


## 6. Check candidate search

The lexical search uses only Python. To reproduce the dense and combined conditions, obtain the two pinned [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) files. Use the model only under its upstream terms. The evaluator checks each digest before use. The semantic experiment uses an AVX2 ONNX export, Python 3.12 and the versions in [requirements-search.txt](requirements-search.txt).

~~~bash
echo "Which check covers an absent local memory root?" | python3 -B "$LAB/live.py" find
python3 -m venv "$WORK/search"
export TRM_ENCODER_PYTHON="$WORK/search/bin/python" TRM_MODELS="$WORK/models"
"$TRM_ENCODER_PYTHON" -m pip install -r "$LAB/requirements-search.txt"
mkdir -p "$TRM_MODELS"
ENCODER=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
curl --fail --location --retry 2 "$ENCODER/onnx/model_quint8_avx2.onnx" -o "$TRM_MODELS/mini.onnx"
curl --fail --location --retry 2 "$ENCODER/tokenizer.json" -o "$TRM_MODELS/tokenizer.json"
"$TRM_ENCODER_PYTHON" -B "$X/route.py" --all-cases --models "$TRM_MODELS" --evaluate "$WORK/search.json"
echo "Finder metadata beside receipts" | python3 -B "$LAB/live.py" find --semantic
~~~

Compare the totals with [routing-ten.json](results/routing-ten.json). The search corpus contains ten short descriptions. Neither a hit nor a high score grants access or determines current applicability. The four additional control checks support exact-key lookup. They are outside this ranking test.

## 7. Replay fresh model turns without a live ledger

Use a clean pinned 0.19.0 Git checkout and the [Qwen2.5 1.5B Instruct GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9) Q4_K_M file. Review the upstream terms. Use Python headers, GCC and G++, CMake and OpenMP with a CPU build of [llama-cpp-python](requirements-reader.txt). This runs local inference through a temporary loopback endpoint with a fresh, tool-free a0lite pipe for each prompt. No private ledger is required to replay the public cases.

~~~bash
python3 -m venv "$WORK/reader"
Q="$WORK/reader/bin/python"
export CC=/usr/bin/gcc CXX=/usr/bin/g++ CMAKE_BUILD_PARALLEL_LEVEL=2
export CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_CUDA=OFF -DGGML_OPENMP=ON -DLLAMA_CURL=OFF"
"$Q" -m pip install -r "$LAB/requirements-reader.txt"
MODEL="$WORK/reader.gguf"
curl --fail --location --retry 2 -o "$MODEL" 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf'
printf '%s  %s\n' 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e "$MODEL" | sha256sum -c -
export TRM_GGUF="$MODEL" TRM_READER_PYTHON="$Q"
for group in first matched focus incidents; do
  python3 -B "$X/frozen_reader.py" "$group"
done
"$Q" -B "$X/frozen_reader.py" matched --host "$HOST" --gguf "$MODEL" --out "$WORK/sample.jsonl" --limit 1
"$Q" -B "$X/frozen_reader.py" matched --host "$HOST" --gguf "$MODEL" --out "$WORK/matched.jsonl"
"$Q" -B "$X/frozen_quotes.py" --host "$HOST" --gguf "$MODEL" --out "$WORK/quotes.jsonl"
~~~

Without `--out`, `frozen_reader.py` reconstructs prompts and checks their digests. The four groups contain 598 scored responses across several related exercises. The full matched replay has 288 calls. Other groups can be run with the same options and a fresh output filename. `frozen_quotes.py` runs the 40 field requests in reverse order on the archived material, checks each quote against its source and records only digests and decisions. These are test fixtures. They supply no live guidance. Greedy decoding may vary with platform, numeric libraries or build flags.

The original [live field study](experiments/quote_eval.py) checks the exact lesson IDs and contexts in the original ledger. Do not import the historical records to satisfy that check. Use the public frozen replay above for portability. For a new locally approved key in your own ledger, try a direct reading and an optional model turn.

~~~bash
python3 -B "$LAB/live.py" show continuity --time current --field observed
echo 'Did the note appear in the next workflow?' | python3 -B "$LAB/live.py" ask continuity --time current
~~~

The selector may decline. Its output is a field choice, and the wrapper only quotes checked evidence. `--max-tokens` counts input and one reserved output token. Any question, refused request or model result stays outside the ledger. The live shortcuts read the `TRM_` environment variables above. In the prepared Cloud workspace they use the separate pilot paths when these overrides are absent.

## 8. Replay the decision and delivery experiments

The [selection plan](data/selection_plan.md) fixes the six proposals. Generate the choices before compiling any of the edited variants. The test runner controls the commands. A model choice cannot change the fixture or cause a command to execute. The scoring script checks choice and test digests, order and controls. Use new output files and allow the run to finish.

~~~bash
"$Q" -B "$X/selection.py" --host "$HOST" --gguf "$MODEL" --out "$WORK/decisions.jsonl"
python3 -B "$X/selection_oracle.py" --repo "$TRM" --cache "$CACHE" \
  --choices "$WORK/decisions.jsonl" --old "$H10" --new "$HOST" --out "$WORK/edits.json"
python3 -B "$X/score_selection.py" --choices "$WORK/decisions.jsonl" \
  --tests "$WORK/edits.json" --out "$WORK/selection-results.json"
~~~

The following probes exercise both the former sentence generator and the current selector in private test ledgers. They create disposable approvals to test withholding. None authorizes a lesson for your team.

~~~bash
for mode in free quote; do
  "$Q" -B "$X/delivery_probe.py" --repo "$TRM" --ledger "$LEDGER" --host "$HOST" \
    --gguf "$MODEL" --cache "$CACHE" --reader "$mode" --out "$WORK/$mode-delivery.json"
done
for probe in timing_probe quote_timing; do
  "$Q" -B "$X/$probe.py" --repo "$TRM" --host "$HOST" --gguf "$MODEL" --out "$WORK/$probe.json"
done
~~~

A stop after the local provider has parsed a prompt is too late to prevent it receiving the evidence. A withheld subsequent read cannot clear another chat or exported file. Retire temporary stores, cloned projects and caches according to their separate retention needs. The included packet contains neither a live ledger nor model weights.

## 9. Rehearse a complete learning round

The [walkthrough](team_round.md) begins with an attempt to drop a project-name check. With no arguments, [rehearse.py](rehearse.py) validates the [saved run](results/rehearsal.json) and prints its history. Use the following command to run the controlled edit on real Rust builds, starting from `TIP`. Use a dedicated target cache outside the repo. A cold build needs time and space for dependencies. This mode has no model or a0lite dependency. It prints the checked procedure, current and past findings, and the reason recorded after restoration.

~~~bash
python3 -B "$LAB/rehearse.py" --repo "$TRM" --ledger "$LEDGER" \
  --cache "$WORK/rehearsal-builds" --out "$WORK/round.json"
~~~

The script creates a disposable clone, empty private ledger, fixture approvals and a stop. Neither a personal store argument nor authorization from an exported record is accepted. The temporary history disappears when the run exits. A named public output and the selected Cargo cache remain. Use a fresh output name per run. The changes to the writer and restoration are preselected development examples. Do not grant the script access to sensitive files or use an untrusted executable.

Add the pinned reader for a fresh, one-token choice of evidence. The controller knows the test in advance. Its hard-coded explanation is specific to the controlled condition. The model can select or decline a field. It cannot edit the explanation, approve a record or execute a repair. After stopping the lesson, the same request must produce zero model calls and zero evidence bytes.

~~~bash
"$Q" -B "$LAB/rehearse.py" --repo "$TRM" --ledger "$LEDGER" \
  --cache "$WORK/rehearsal-builds" --host "$HOST" --gguf "$MODEL" --out "$WORK/round-with-reader.json"
~~~

## What remains specific to this study

Files such as `seed.py`, `finish_round.py`, `close_round.py` and `refine.py` describe preparation of the public experiment. They contain study-specific identities and review actions. Do not run them on a personal ledger. The [proof archive](results/proof_archive.json) accompanies the historical reconstruction. It omits earlier instructions from those descriptions. The verifier can reconstruct the digest using the versioned study catalog. Selected reasons and older instructions are still visible in other research files. Treat this release as a public-content research packet with independent retention, never a deletion-safe export of personal memory.

