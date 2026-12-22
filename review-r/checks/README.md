# Evidence for the two accepted design corrections

[Annotated report](../goldfish_review_report.md) · [Accepted design](../design/2026-12-21-tree-ring-repository-lessons-design.md) · [Original review checks](../../review-fresh/checks/README.md)

These are review fixtures. The writer, Finder and capture checks used disposable checkouts or stores against the existing local pilot. The expected results below are observations from this run. No unseen proposal was scored, no external model was called and no project lesson was installed.

## R01 · Can teaching finish before a proposal exists?

The [order model](check_order.py) used integer ticks and a deliberately small subset of the proposed fields. It reached a build callback once for teaching and once for a sealed candidate. [Twenty-two invalid requests](order.json) reached it zero times. These included a teaching request containing a candidate, a changed teaching edit, a new commit with the original tree for restoration, a missing pass, an unsealed log, eight or ten slots, and a changed decision file. This checks order and binding. R07 still needs the full record schemas, immutable seals and budget tests.

The [writer replay](check_teaching.py) took the known change from the [archived control](../../lessons/experiments/coverage_trial.py) and made a one-file child of the frozen base in a temporary Git clone. It sealed four identical scripted forecasts, built Tree Ring at each stage and repeated the three assertions twice per stage. Its [saved results](teaching.json) contain the actual commit, tree, binary and outcome vectors. Each cell counts passed repeats.

| Stage | Checkout | Inferred project | Explicit project | Unrelated note stays hidden |
|---|---|---:|---:|---:|
| Baseline | Original B | 2/2 | 2/2 | 2/2 |
| Teaching edit | Child E | 2/2 | 0/2 | 2/2 |
| Restoration | Original B | 2/2 | 2/2 | 2/2 |
| Approval measurement | Original B, new run | 2/2 | 2/2 | 2/2 |

The child’s explicit `Willow_A` note was missing twice. On restored B the companion rejected a request for E’s manifest because E was outside the checkout history. Each draft therefore recorded the fourth stage on B. Each measured report separately bound the same control file, including E. The proof bound the report and the trial bound its proof. Both temporary ledgers passed through `pending_review` to `ready` under scripted operator action. Identical forecasts left `basis=unknown` and the explanation empty. The later R05 decision requires the paired failure for each evidence condition. This earlier rehearsal tested draft creation only. The experiment cannot establish that a team outperforms a single agent.

The [Finder adapter](check_finder.py) used six fresh homes. [Both repeats](finder.json) observed active status and startup with intact regular metadata, then exit 2 with the expected storage refusal for a symbolic link in a separate fixture. The archived helper rejected the new fingerprint. A temporary key definition supplied to the existing writer produced two matching draft receipts, and the definition was removed after both success and an induced write error. This is baseline and adapter coverage. Failure classification, including regular startup refusal and mutation, remains R08.

## R02 · Can a runner obtain the current ID without taking lesson text?

The [capture rehearsal](check_capture.py) used the existing `Reader.run`, `observe` and `write_trial` functions around a proposed two-read loop. It generated expired filler in a private ledger and pruned bodies to leave markers. The [results](capture.json) separate real operations from injected errors.

| Exercise | Observed result |
|---|---|
| Listing limits | `scan` accepted 256 series and rejected 257. `history` accepted 512 attempts for one key and rejected 513. |
| Ordinary checks after both overflows | All eight passed. The 16 reads around them returned zero lesson bytes. One offline scripted a0lite turn exercised the host. |
| Stable marker and approved head | The trial named the pruned predecessor. A newly approved successor returned `ready` on the operator’s normal read and `over_budget` with the same ID at zero bytes. |
| Same-ID suspension | A stop inserted between reads prevented drafting. After operator confirmation, a fresh real measurement postdated the cutoff and named the suspended ID. The new ID required explicit approval. |
| Concurrent insertion | Insertion between the two reads prevented drafting. A different first filing after two missing reads was rejected by the transaction. |
| Withdrawal | A withdrawal between reads prevented drafting. A later lookup retained its marker ID. |
| Injected failures | Seventeen invalid responses were tested in both positions. Read errors were tested in both positions and on a later key. An invalid first read skipped the measurement. An invalid second read prevented that draft. Offline capture supplied a null predecessor. |

The zero-byte budget limits the lesson body received by the runner. The companion still evaluates evidence internally and emits metadata. Status is used transiently alongside the ID. A fresh suspension changes the visible status even when it preserves the ID. The current [stop transaction](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L375) cannot replace a stop on the same head. Expiry can also force a conservative retry. The operator must discard overlapping work outside the two reads. These checks cannot establish the start time of an external observation.

**Boundary of this evidence.** The harness injected a stop at the measurement boundary. It exercised the functions used by all eight cases, including a real fresh measurement after the stop. The installed [ordinary runner](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L254-L281) still calls `scan`. R12 must exercise the amended command itself, including the full `--case all` path, incomplete-run handling and failed lookups. A draft left on disk after a later error is ineligible for filing. That operator rule requires separate acceptance.

## Reproduce the review

Run from the workspace root or the extracted packet root. Keep Python assertions enabled. The first command needs Python 3.11 or later and no Git worktree, model or build. The second also uses Git to check the proposed patch in a private temporary copy.

~~~bash
python3 -B review-r/checks/check_order.py
python3 -B review-r/verify_packet.py
~~~

For the other checks, use the clean pilot checkout, trusted executables, pinned a0lite checkout and a populated offline Cargo cache. The [reproduction guide](../../lessons/REPRODUCE.md) describes the Git bundle, toolchain and dependencies. This run used Linux x86-64, Python 3.12.14, Git 2.56.1 and Rust `nightly-2026-08-15`. The following paths refer to this cloud workspace. The archive includes source excerpts and the pilot bundle. It omits full worktrees, executables and build caches. On another machine, supply separate trusted paths. Binary checks deliberately stop on a different build. Treat a re-pinned build as a new run with its own results.

~~~bash
set -euo pipefail
umask 077
cd /workspace
export CARGO_HOME="$PWD/scratch/rust/cargo"
export RUSTUP_HOME="$PWD/scratch/rust/rustup"
export PATH="$RUSTUP_HOME/toolchains/nightly-2026-08-15-x86_64-unknown-linux-gnu/bin:$PATH"
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_BUILD_JOBS=3
repo="$PWD/Tree-Ring-Memory"
ledger="$PWD/scratch/lessons/build/debug/tree-ring-lessons"
cli="$PWD/scratch/lessons/build/debug/tree-ring"
host="$PWD/scratch/lessons/guide.nJDrlRsz/a0lite-0190"
python3 -B review-r/checks/check_teaching.py --repo "$repo" --binary "$ledger"
python3 -B review-r/checks/check_finder.py --repo "$repo" --binary "$ledger" --cli "$cli"
python3 -B review-r/checks/check_capture.py --repo "$repo" --binary "$ledger" --cli "$cli" --host "$host"
~~~

| Input | Identity in this run |
|---|---|
| Tree Ring | `3ad0746213952b8d98fb5f0e093b47f9cb843025` |
| Tree Ring tree | `e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527` |
| Temporary edited tree | `2dc85b97212d4c833061f641ae771c80642755ce` |
| a0lite 0.19.0 | `aa2de23cd864334f21992e3c3800eb288ee7d34a` |
| Companion SHA-256 | `59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454` |
| Ordinary CLI SHA-256 | `3235e96585f7fa94ddb6faef9d4212c3bb2da4000a866a30eeeb8739cb937a4f` |

The recorded writer run used a dedicated warm Cargo target through `--cache` and forced the local crates to rebuild at each stage. The [second writer run](teaching-cold.json) used the command above with a fresh temporary target. All binary digests and assertion results matched. Finder and capture summaries repeated byte for byte. The generated child commit includes its local creation time. Compare the edited tree, sole parent, assertion vectors and restored identity across runs. Review-probe digests identify these fixtures and cannot serve as approved production probe identities. Only summary data survives the disposable runs.
