# Reproduce the evidence and inspect the branch

Use a clean, disposable directory. All commands here use Bash. Run them from the extracted `tree-ring` folder unless a command changes directories. The first two sections need no benchmark download, credentials or model weights. Use normal Python with assertions enabled. Never add `-O`.

## 1. Verify the packet

The recorded environment was Debian 13 on x86_64, Python 3.12.14, Git, curl, unzip, GCC, G++, a CPU with AVX2, and no GPU. The checksums establish consistency with this packet. Independently review source before running builds. The experiments use synthetic records and explicit paths.

```bash
set -euo pipefail
LAB="$(pwd -P)"
WORK="$(mktemp -d)"
X="$LAB/experiments"
PUBLISHED="$LAB/results"
OUT="$WORK/out"
mkdir -p "$OUT"
sha256sum -c MANIFEST.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
```

Open [memory_lab.html](memory_lab.html) directly for the offline tour. The HTML includes aggregated data and fictional packets. Its source links open external pages only if selected.

## 2. Recompute scores from the saved cases

Use an environment with the packages in [requirements-search.txt](requirements-search.txt). A package index is needed for installation unless the wheels are already available. Once installed, this step is offline. It does not run the model or recompute embeddings.

```bash
python3 -m venv "$WORK/search"
P="$WORK/search/bin/python"
"$P" -m pip install -r "$LAB/requirements-search.txt"
"$P" -B -m unittest discover -s "$LAB/tests" -v
"$P" -B "$X/check_results.py"
```

The script recomputes retrieval, cache, neighborhood, schedule, exception and lesson aggregates from numeric CSVs and saved local completions. It compares them with eight included JSON summaries, then regenerates the HTML and Markdown in memory. It checks 928 completed trials, including the earlier 180-call cache diagnostic. The observations share templates. This count includes related cases and cannot estimate general agent ability.

## 3. Recover the source

Use the [source repository](https://github.com/TerminallyLazy/Tree-Ring-Memory) at the exact base. These steps put the test change in a new disposable checkout. They do not update a remote or a working branch. If the object is already available, a clean local clone also works.

```bash
BASE=ce54b040748427509064b8a03e4b2533999cfe6d
REV=c51ec74d8fd7d828456272c3b8f0214bbdb81915
TRM="$WORK/trm"
git clone https://github.com/TerminallyLazy/Tree-Ring-Memory.git "$TRM"
git -C "$TRM" switch --detach "$BASE"
git -C "$TRM" apply --check "$LAB/tree-ring-memory.patch"
git -C "$TRM" bundle verify "$LAB/temporal-memory.bundle"
git -C "$TRM" fetch "$LAB/temporal-memory.bundle" refs/heads/research/temporal-memory
git -C "$TRM" switch --detach FETCH_HEAD
test "$(git -C "$TRM" rev-parse HEAD)" = "$REV"
test "$(git -C "$TRM" rev-parse 'HEAD^{tree}')" = 7ee3857df2ca75eb156f5986f9e3af323cd00796
git -C "$TRM" diff --stat "$BASE" "$REV"
git -C "$TRM" worktree add --detach "$WORK/base" "$BASE"
```

The [patch](tree-ring-memory.patch) can alternatively be applied once on top of a clean base using `git apply`. Skip the bundle import in that case. The companion full source ZIP contains the same 427 tracked files and lacks Git history. SHA-256 of that ZIP is `8238dace364961d1f509ce6ebb90264de186d39b03411b009080f1bcabcf1f01`. Use a Git checkout for version and mixed-client checks.

## 4. Build and test Tree Ring

Use Rustup and a C toolchain. The recorded Rust compiler was `1.99.0-nightly (d453bdd8f 2026-08-14)`. Cargo was `1.99.0-nightly (eb98b54bc 2026-08-11)`. Use the pinned lockfile. A first build needs the dependencies in the Cargo cache or access to their registries. Build the base and experimental versions in separate target directories to keep both binaries.

```bash
export RUSTUP_TOOLCHAIN=nightly-2026-08-15
rustup toolchain install "$RUSTUP_TOOLCHAIN" --profile minimal --component rustfmt --component clippy
export CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=2
(
  cd "$WORK/base"
  export CARGO_TARGET_DIR="$WORK/base-build"
  cargo build --locked -p tree-ring-memory-cli
  cargo test --workspace --locked
)
(
  cd "$TRM"
  export CARGO_TARGET_DIR="$WORK/build"
  cargo build --locked -p tree-ring-memory-cli
  cargo test --workspace --locked
  cargo fmt --all -- --check
  cargo clippy --workspace --all-targets --locked
  python3 -B scripts/validate-plugin-packages.py
  python3 -B scripts/package-a0lite.py
)
B="$WORK/build/debug/tree-ring"
OLD="$WORK/base-build/debug/tree-ring"
REL="$TRM/target/a0lite/release/tree-ring"
PKG="$TRM/dist/tree-ring-memory-a0lite-0.4.1-linux-x86_64.zip"
(cd "$TRM/dist" && sha256sum -c "$(basename "$PKG").sha256")
"$P" -B "$X/check_results.py" --binary "$B"
python3 -B "$X/replay.py" "$B" "$OUT/demo.json"
python3 -B "$X/mixed_versions.py" "$B" "$OLD" "$OUT/mixed_versions.json"
cmp "$OUT/demo.json" "$PUBLISHED/demo.json"
cmp "$OUT/mixed_versions.json" "$PUBLISHED/mixed_versions.json"
python3 -B "$X/latency.py" "$REL" "$OUT/latency.json"
```

See the [branch checks](verification.md) for the six inherited Clippy warnings and latency context. Timings and local binary checksums can change with platform and toolchain. The 2,352-case replay uses separate CLI invocations and takes longer than the table checks. Fixed calendar fixtures assume a serving date after June 2025 and before 2034. Never change a machine clock to satisfy a test.

For a manual test use the [dated observation guide](timeline.md) with the experimental executable. Keep a separate root, stop any other clients and use fabricated inputs. The version marker cannot protect an already-open older connection.

## 5. Test the real a0lite plugin

These probes use the locally built ZIP, temporary homes and local scripted model functions. The ZIP and the host execute code. Use only the reviewed builds and revisions. No sign-in or provider key is required. The two historical versions are included because they are the versions named by the adapter.

```bash
HOST="$WORK/a0lite"
git clone https://github.com/agent0ai/a0lite.git "$HOST"
git -C "$HOST" switch --detach aa2de23cd864334f21992e3c3800eb288ee7d34a
git -C "$HOST" worktree add --detach "$WORK/h10" 997174eae2e1c316df3e00796e805f0177ade1e0
git -C "$HOST" worktree add --detach "$WORK/h11" 9cef947a44a320ef8fb9f8816305d604319eb384
python3 -B "$TRM/scripts/probe-a0lite.py" "$WORK/h10/a0lite" "$PKG"
python3 -B "$TRM/scripts/probe-a0lite.py" "$WORK/h11/a0lite" "$PKG"
python3 -B "$X/probe_019.py" "$HOST" "$PKG" "$OUT/probe019.json"
python3 -B "$X/host_restart.py" "$HOST" "$PKG" "$OUT/host.json"
python3 -B "$X/withdrawal.py" "$HOST" "$PKG" "$OUT/withdrawal.json"
for f in probe019 host withdrawal; do
  cmp "$OUT/$f.json" "$PUBLISHED/$f.json"
done
```

The original repository probe on 0.19.0 fails at its fresh-home assertion. Reproduce that separately with `python3 -B "$TRM/scripts/probe-a0lite.py" "$HOST/a0lite" "$PKG"`. The newer test runs fresh processes and checks saved messages. It does not change the host, adapter, version claims or command permissions. [Verification](verification.md) distinguishes the failure from the successful port. The withdrawal experiment intentionally demonstrates a leak in this synthetic scenario. The test passes when it observes both the vulnerable route and a controlled restart that withholds the old copy.

## 6. Rebuild the public retrieval study

This section downloads public benchmark data, MiniLM weights and a tokenizer from pinned Hugging Face revisions using curl. The [input manifest](experiments/inputs.py) verifies each digest. Review the upstream terms before reuse. The archive omits all downloaded conversations, models and vectors. Use a fresh cache when changing CPU, code, input lengths or tokenizer. The measured cache took about 559 MiB. Creating it may take an hour or longer on a CPU.

```bash
PUBLIC="$WORK/public"
mkdir -p "$PUBLIC"
"$P" -B "$X/inputs.py" "$PUBLIC"
"$P" -B "$X/retention.py" "$PUBLIC" "$OUT/retention.json"
"$P" -B "$X/speaker_audit.py" "$PUBLIC" "$OUT/speakers.json"
"$P" -B "$X/embed.py" "$PUBLIC" --jobs 3
"$P" -B "$X/retrieve.py" "$PUBLIC" "$OUT"
"$P" -B "$X/report.py" "$OUT" retrieval
"$P" -B "$X/storage.py" "$PUBLIC" "$OUT"
"$P" -B "$X/neighbors.py" "$PUBLIC" "$OUT"
"$P" -B "$X/routing.py" "$PUBLIC" "$B" "$OUT/routing.json"
"$P" -B "$X/transfer.py" "$PUBLIC" "$OUT"
for f in retention.json speakers.json corpus.json retrieval.csv retrieval.json storage.csv storage.json adjacency.json neighbors.csv neighbors.json routing.json transfer.json; do
  cmp "$OUT/$f" "$PUBLISHED/$f"
done
```

Inspect the [retrieval](experiments/plan.md), [cache](experiments/storage_plan.md), [neighbor](experiments/neighbor_plan.md) and [routing](experiments/route_plan.md) plans before interpreting differences. The input caches contain distinct strings across the benchmark. The scorer isolates each question's own history. Different numerical libraries and CPU instructions can change ties. Keep any changed scores separate from these published results.

## 7. Re-run local language models

Use a clean 0.19.0 checkout from section 5. This path builds the local CPU reader, downloads about 1.5 GB of GGUF weights and executes synthetic inputs. It does not need the public retrieval corpus. Use [requirements-reader.txt](requirements-reader.txt) and a build environment with Python headers, GCC, G++, CMake and OpenMP. The test uses a temporary loopback HTTP endpoint and one isolated a0lite Pipe process per input. The reader has no tools or external model service. The host plugin probes above are separate.

```bash
python3 -m venv "$WORK/reader"
Q="$WORK/reader/bin/python"
export CC=/usr/bin/gcc CXX=/usr/bin/g++ CMAKE_BUILD_PARALLEL_LEVEL=2
export CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_CUDA=OFF -DGGML_OPENMP=ON -DLLAMA_CURL=OFF"
"$Q" -m pip install -r "$LAB/requirements-reader.txt"
SMALL="$WORK/qwen.gguf"
LARGE="$WORK/second.gguf"
curl --fail --location --retry 2 -o "$SMALL" 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf'
curl --fail --location --retry 2 -o "$LARGE" 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf'
printf '%s  %s\n' 74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db "$SMALL" | sha256sum -c -
printf '%s  %s\n' 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e "$LARGE" | sha256sum -c -
NEW="$(mktemp -d "$WORK/inference.XXXXXX")"
"$Q" -B "$X/reader.py" "$HOST" "$B" "$SMALL" "$NEW/reader_warm.jsonl" --warm --threads 1
"$Q" -B "$X/reader.py" "$HOST" "$B" "$SMALL" "$NEW/reader.jsonl" --threads 1
"$P" -B "$X/report.py" "$NEW" reader reader_warm
"$Q" -B "$X/exceptions.py" "$HOST" "$B" "$SMALL" 0.5B "$NEW/exception_0.5B.jsonl" --threads 1
"$Q" -B "$X/exceptions.py" "$HOST" "$B" "$LARGE" 1.5B "$NEW/exception_1.5B.jsonl" --threads 2
python3 -B "$X/exception_report.py" "$NEW" "$B"
```

Each log resumes from completed case and arm pairs. Use an empty directory for a fresh run. Greedy decoding can vary with environment, floating point behavior or reused state. In particular, the initial warm run disagreed on two repeated inputs. Read the [cache amendment](experiments/reader_plan.md) and [exception plan](experiments/exception_plan.md). For the later teaching comparison, use a separate directory and the earlier **published** exception logs as frozen development examples. This fixes selection even if new generations differ.

```bash
TEACH="$(mktemp -d "$WORK/teaching.XXXXXX")"
cp "$PUBLISHED"/exception_*.jsonl "$TEACH/"
"$Q" -B "$X/lessons.py" "$HOST" "$B" "$SMALL" 0.5B "$TEACH/lesson_0.5B.jsonl" --threads 2
"$Q" -B "$X/lessons.py" "$HOST" "$B" "$LARGE" 1.5B "$TEACH/lesson_1.5B.jsonl" --threads 2
python3 -B "$X/lesson_report.py" "$TEACH" "$B"
"$Q" -B "$X/copy_probe.py" "$TEACH" --binary "$B" --host "$HOST" --gguf "$SMALL"
```

The final command repeats the [selected copying diagnostic](experiments/copy_plan.md) on four of the same prompts. The [lesson plan](experiments/lesson_plan.md) and [transport amendment](experiments/lesson_amendment.md) describe the fixed example sets and one interrupted request. To generate cards from your own earlier trials, pass `--earlier "$NEW"` to both lesson commands and put the two matching development logs in a new scoring folder. The code deliberately stops if the earlier answers no longer qualify for the planned contrast.

## 8. Check the presentation

Use a scratch copy of the lab. The builders regenerate the original figures and narrative from the saved experiment. They are specific to this run. Do not replace the data underneath fixed prose and assume the text still applies. To inspect the provided PDF and HTML without rebuilding, skip the three builder calls.

```bash
python3 -m venv "$WORK/docs"
D="$WORK/docs/bin/python"
"$D" -m pip install -r "$LAB/requirements-presentation.txt"
cp -R "$LAB" "$WORK/presentation"
G="$WORK/presentation/experiments"
"$D" -B "$G/build_report.py"
"$D" -B "$G/build_lab.py"
"$D" -B "$G/field_note.py"
"$D" -B "$G/check_pdf.py"
"$D" -B "$G/check_lab.py" "$WORK/presentation/memory_lab.html" "$WORK/screens"
pdftoppm -scale-to 760 -png "$WORK/presentation/field_note.pdf" "$WORK/screens/page"
```

The PDF builder uses Debian’s Open Sans and Liberation TrueType font files under `/usr/share/fonts/truetype`. See the font paths in [field_note.py](experiments/field_note.py). PDF inspection uses Poppler. Browser checks use a system Chromium on PATH (version 156 here) and serve only the one HTML file on a temporary loopback port. The test fails if any nonlocal request occurs. The static HTML requires no service for normal use.

All temporary roots, models and other rebuild outputs are under the disposable `$WORK` directory. Manage that directory according to the source and retention rules for the material you put there.
