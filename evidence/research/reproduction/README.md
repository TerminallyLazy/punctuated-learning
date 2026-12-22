# Reproduction guide

Run commands from the extracted `research/reproduction` directory. The offline analysis uses Python’s standard library. The tested reference environment was x86-64 Linux and CPython 3.12.14. Keep assertions enabled. Python 3.12 is the reference for exact JSON, hash-order and floating-point comparisons.

## Verify the packet without network access

```sh
python3 -B run.py
```

This copies the small working files to a temporary directory, recomputes eight sets of results, checks the 110-row CSV and rebuilds the explorer. It also runs the unit tests. The original files remain unchanged. A successful run ends with “Recomputed eight result sets and checked the CSV and interactive page.”

```sh
python3 -B -m unittest -v test_research
```

Tests recompute the six inspection policies directly over all ordered primary–peer combinations. Other checks include direct enumeration of overlapping alerts, a separate trinomial power calculation, protocol rejection, incomplete and conflicting evidence, student ablation, unchanged learning when a later grade is altered, trigger timing, expiring budgets and modified decision records.

**Scope.** The offline path reuses saved results from the real AnTT checker and a0lite CLI. It does not rebuild those programs or query a model. Run the optional source steps below in a separate working copy to regenerate that evidence. Running individual scripts directly writes their own outputs. The external checkout commands assume empty destination paths.

## Find a result

| Script | Inputs and results |
|---|---|
| `check_notes.py` | Recreates the answer leak, enumerates all 363 small lists and checks 100 hash seeds. Passing a path to the original text also parses the five Python blocks using the syntax tree, without executing pasted code. The original upload is excluded. See `results/example.json` and `results/syntax.json`. |
| `peer_overlap.py` | Reads `overlap_counts.json`. Produces `results/peers.json` and `results/peer_pairs.csv`. Each ordered row describes both successes, primary only, peer only and both failures. `union` is an outcome-aware bound. Repository resampling uses seed 24601. |
| `replay.py` | Uses `instance_outcomes.json` and `dates.json`. Writes `results/replay.json` for three block sizes. The unit of resampling is a whole stream block, with 10,000 draws per contrast and seed 1234567 for each block size. |
| `economics.py` | Uses per-task reported costs from `instance_costs.json`. Writes `results/economics.json`, including extra model costs conditional on primary failure and the selection accuracy required to tie the primary on split decisions. |
| `alarms.py` | Exact state recursion for the probability of any alert. No Monte Carlo error. Results appear in `results/alarms.json`. |
| `planning.py` | Conditional sign test and one-sided zero-event upper limit under independent sampling. See `results/planning.json`. |
| `a0_probe.py` | Pinned real CLI, experiment-owned restrictions and scripted streaming HTTP replies over loopback. Records event names and request metadata in `results/a0_probe.json`. No inference, model credentials or external provider calls. |
| `antt_probe.py` | Uses `Witness.antt` and the upstream primer. Records object counts, verdicts, counters and statement comparisons in `results/antt.json`. Normalizes elapsed seconds. |
| `proof_exercise.py` | Hand-written methods on two initial and six related goals. See `results/proof_exercise.json`. Summary step totals cover accepted goals only. Never compare totals with different success denominators as a speed claim. |
| `lesson_lab.py` | Renders the controlled grammar. The local learner filters 16 possible policies against four teaching cases. It reads `results/lesson_checks.json` and produces `results/lesson_lab.json`. A policy’s four digits correspond to order patterns 00, 01, 10 and 11. Action 0 preserves direction and 1 reverses. |
| `shadow_trial.py` | Runs five policies on 24 permutations of four cases, using saved AnTT verdicts. Results in `results/shadow_trial.json` include an example frozen decision, per-step counts and all six outcome sequences. No production action can be triggered. |
| `build_explorer.py` | Combines the local facts, schedules and HTML template into a standalone page with no third-party scripts. |
| `build_report.py` | Rebuilds the illustrated PDF using selected calculation outputs. Requires ReportLab and fonts. The explanatory text describes this specific pinned analysis. |
| `check_explorer.py` | Optional browser tests using Playwright and headless Chromium over temporary loopback HTTP. |

## Refresh public measurements

Sources are pinned to [SWE-bench/experiments, 40f164d](https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation/verified) and [SWE-bench Verified, c104f84](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/tree/c104f840cc67f8b6eec6f759ebc8b2693d585d4a). No patches, task solutions, model transcripts, upstream papers or third-party repositories are bundled. The included task ID, created-at time, binary label and historical cost observations are linked to those sources. See `overlap_counts.json` for model column order, per-source SHA-256 values and aggregate counts. The date source digest is in `dates.json`.

```sh
python3 peer_overlap.py download
python3 economics.py download
python3 replay.py
```

A local checkout holding the specified commit can replace `download` in the first two commands. Only the 11 entries named in `peer_overlap.py` are read. The public results used mini-SWE-agent v2.0.0. This is historical data. a0lite is the only agent harness run here.

To re-extract dates, install DuckDB in an optional environment. The upstream parquet source contains sensitive evaluation material such as solutions. Keep that file outside learner and evaluation directories. This query projects only the two columns needed for ordering.

```sh
python3 -m venv /tmp/learning-report-env
. /tmp/learning-report-env/bin/activate
python3 -m pip install 'duckdb==2.0.1'
curl --fail --location "$(python3 -c 'import json;print(json.load(open("dates.json"))["source"])')" --output /tmp/swe-verified-pinned.parquet
python3 extract_dates.py /tmp/swe-verified-pinned.parquet
```

## Rerun a0lite with the local fixture

The test starts the unmodified installed checkout entry point under isolated Python, with a fresh temporary home, no model key and a loopback-only scripted provider. It checks both valid and forbidden response paths. The restriction extension is supplied by the test, separate from the upstream tree. It cannot stand in for operating-system containment.

```sh
git clone https://github.com/agent0ai/a0lite.git /tmp/learning-a0lite
git -C /tmp/learning-a0lite switch --detach 9e1744df7e551e7b6285a642825a338b761d918b
python3 a0_probe.py /tmp/learning-a0lite
```

Expected results are an allowed text packet and a denied tool request. Both OS exit codes are zero in this pinned version.

## Regenerate the proof checks

Use a clean x86-64 Linux build environment with Git, a C toolchain and rustup. The upstream project pins nightly-2026-08-15. It is a research preview. Build and run the trusted small fixtures in a disposable environment. The scripts check the checkout revision. Supply release binaries compiled from that checkout and keep the standard library unchanged.

```sh
git clone --filter=blob:none --no-checkout https://github.com/anthropics/rattle.git /tmp/learning-rattle
git -C /tmp/learning-rattle sparse-checkout set antt
git -C /tmp/learning-rattle switch --detach 3237c1496bb7566637d2bacf51c67d8c984d4e56
export ANTT_ROOT=/tmp/learning-rattle/antt
export CARGO_TARGET_DIR=/tmp/learning-antt-target
(cd "$ANTT_ROOT" && cargo build --locked --release -j 3 -p antt -p antt-core)
export PATH="$CARGO_TARGET_DIR/release:$PATH"
python3 antt_probe.py "$ANTT_ROOT"
python3 proof_exercise.py "$ANTT_ROOT"
python3 lesson_lab.py --refresh "$ANTT_ROOT"
python3 shadow_trial.py
python3 build_explorer.py
python3 -B -m unittest -v test_research
```

The check for the original statement has to succeed. The intentionally changed statement also succeeds under the native checks. Its statement manifest differs. The other valid proof of the same statement retains the original manifest. The exercise uses exact serialized comparisons in a pinned fixture. A real verifier needs a human-reviewed reference, independent input validation, separate authority, immutable project files and resource controls.

## Rebuild and test the presentations

The offline explorer runs in a normal browser with JavaScript enabled. Open the downloaded HTML directly. It sends no data through its controls. External source links, including historical pull requests, go online only when followed.

For optional PDF generation use ReportLab 4.4.9. The default font root is `/usr/share/fonts/truetype`, with Noto Sans, Liberation Serif, Liberation Mono and DejaVu Sans subdirectories. Set `REPORT_FONT_ROOT` if needed. For automated interaction tests, the reference setup uses Playwright 1.62.0 with a local Chromium executable.

```sh
python3 -m pip install 'reportlab==4.4.9' 'playwright==1.62.0'
python3 build_explorer.py
python3 build_report.py
python3 check_explorer.py --chromium /usr/bin/chromium
```

For screenshots add `--screenshots /tmp/learning-screens`. The automated tests compare every direction of each model pair, six viewport widths, budget and alert choices, lesson combinations and schedule configurations. The PDF carries its own source links and section navigation. The accompanying [evidence ledger](../evidence.md) explains the assumptions and why the numbers are exploratory.
