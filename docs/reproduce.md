# Reproduce the three learning rounds

[Home](../README.md) · [Task contract](bring-your-own-task.md) · [Earlier experiments](../evidence/README.md)

Use a disposable Linux environment for the full run. Run commands from the project root. The saved case sets are designed teaching exercises. The experimenter can read the outcomes. Use new, independently held tasks to evaluate transfer.

## Fast replay

~~~sh
python3 -m punctuated demo
python3 -m unittest discover -s tests -v
~~~

The demo runs from an installed package, too. It replays the saved cards and choices, reconstructs the candidate, recomputes the shadow choices and matches the generated release proposition to its saved digest. Its temporary review is a simulation. The default operator workflow requires live proofs. The optional kernel test skips if the prover binaries are absent.

The [portable version](portable.md) contains the same modules and case records. Rebuild the [charts, tables and traces](results.md) with `python3 -B tools/figures.py`, the offline walkthrough with `python3 -B tools/field_notes.py` and then the ZIP with `python3 -B tools/portable.py`. Run `python3 -B tools/verify.py --pilot-only` to compare the artifacts byte for byte and test the pilot. These commands use only the Python standard library. A separate optional test runs when the AnTT executables are available.

## Fresh kernel checks

The upstream AnTT project is a research preview. Use its pinned Rust toolchain in a trusted environment. The following setup needs Git, rustup, a C compiler and enough disk and RAM for a release build.

~~~sh
WORK="$(mktemp -d)"
git clone --filter=blob:none --no-checkout https://github.com/anthropics/rattle.git "$WORK/rattle"
git -C "$WORK/rattle" sparse-checkout set antt
git -C "$WORK/rattle" switch --detach 3237c1496bb7566637d2bacf51c67d8c984d4e56
export CARGO_TARGET_DIR="$WORK/prover"
(cd "$WORK/rattle/antt" && cargo build --locked --release -j 3 -p antt -p antt-core)
export PATH="$CARGO_TARGET_DIR/release:$PATH"
unset CARGO_TARGET_DIR
python3 -m punctuated demo --cold
python3 -m unittest discover -s tests -v
~~~

[The proof compiler](../punctuated/verification.py) encodes the parent, rule, input matches and per-action Boolean results in a finite AnTT program. It checks that a false guard leaves the previous choice unchanged. For the validation set it checks every preserved success, excludes conflicts and requires distinct gain witnesses and a preserved success. The student cannot supply a theorem or alternate code. The host supplies the task signals, match bits and verdicts. Neither the kernel nor this experiment proves that those inputs were honest, that the Python process was uncompromised or that another population will improve.

Each check reads `antt report --no-cache`, refuses holes, errors or untrusted assumptions, runs `antt check src` in a separate empty cache, then uses `antt-core --hashes --show` on both target declarations. The release receipt binds program bytes, statement hashes, dependencies, tool identities and step counters. The operator rechecks on approval. [The rejection test](../tests/test_runs.py) deliberately expands an earned rule to every writer task.

The Python reviewer separately recomputes the parent and proposed action on all earlier cases underlying the active policy. This comparison is recorded as `prior` and included in the review digest. A loss or conflict blocks the release. The proof covers the current validation set. In the second Tree Ring round, earlier cases w01 through w07 all remained correct. They are excluded from the five new validation tasks.

## Measure both workloads

~~~sh
python3 -B examples/antt/measure.py "$WORK/proofs"
(cd evidence/Tree-Ring-Memory && cargo fetch --locked)
python3 -B examples/tree_ring/measure.py --cache "$WORK/writer-target" --out "$WORK/writer.json"
~~~

The [AnTT adapter](../examples/antt/measure.py) fixes the theorem, generates two bounded proof terms per problem and accepts a successful term only after an independent cold kernel check. The eight problems reuse equality and symmetry. Their visible signals explicitly describe endpoint alignment.

The [Tree Ring adapter](../examples/tree_ring/measure.py) exports the pinned Git tree into a temporary directory. It compiles the baseline, 16 predetermined source variants and a restoration. Each build gets six fresh checks. A success for the selection task means the chosen check detects the regression. Build hashes, timestamps and elapsed times vary by machine. Compare signals and outcomes rather than expecting byte-identical reports. The original [Tree Ring Git history](../evidence/lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) is needed only for the separate historical companion.

## Run real a0lite turns on a local CPU

Use the pinned [a0lite](https://github.com/agent0ai/a0lite) checkout and the [Qwen2.5 1.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9) file. Review the upstream terms. This optional path needs approximately 1.1 GB of weights and a local build environment for llama.cpp. Run it with Python 3.12, GCC, G++, CMake and OpenMP. Keep the pinned AnTT tools on PATH.

~~~sh
HOST="$WORK/a0lite"
MODEL="$WORK/model.gguf"
git clone --no-checkout https://github.com/agent0ai/a0lite.git "$HOST"
git -C "$HOST" switch --detach aa2de23cd864334f21992e3c3800eb288ee7d34a
python3 -m venv "$WORK/reader"
PY="$WORK/reader/bin/python"
export CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_CUDA=OFF -DGGML_OPENMP=ON -DLLAMA_CURL=OFF"
CMAKE_BUILD_PARALLEL_LEVEL=2 "$PY" -m pip install -r evidence/lessons/requirements-reader.txt
curl -fL --retry 2 -o "$MODEL" 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf'
printf '%s  %s\n' 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e "$MODEL" | sha256sum --check
"$PY" -B examples/run_lab.py --host "$HOST" --gguf "$MODEL" --out "$WORK/rounds"
~~~

This command reads the recorded measurements in `examples/`. It generates fresh blinded predictions, teaches, checks live AnTT proofs and rehearses the release and rollback in a temporary state directory. [The a0lite adapter](../examples/a0lite_team.py) starts a fresh isolated pipe for each turn, disables tools, resets inference state and limits output to a single menu choice. Each four-card burst has eight team turns and eight solo turns. Token counts differ. The solo retry sees its prior choice. The two team roles use the same underlying model. They are separate sessions, not independent human reviewers.

The [recorded Tree Ring](../punctuated/samples/tree_ring.json) and [AnTT](../punctuated/samples/antt.json) files contain compact answers, costs, validation comparisons, generated proof programs and kernel receipts. They omit raw prompts, model reasoning, databases and credentials.
