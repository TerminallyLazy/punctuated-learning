# Evidence for R03, R04 and R05

[Annotated review](../goldfish_review_report.md) · [Conditions of the local pilot](../../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#overview) · [Change comparison](../index.html)

**The evidence can be right while the answer is wrong.** On a familiar Tree Ring writer edit, the local reader correctly named the earlier failure but also assigned it to the restored base. The checked facts were intact. A direct quotation of the requested period returned the right observation in both cases. This is a reason to separate factual recall from choosing what to test next.

The author accepted the design changes on 22 December 2026. The evidence describes the behavior at the pinned revisions and the simulated operator checks. The implementation and the transfer test remain open.

## R03 · What holds after a failed stop?

The [containment check](check_containment.py) ran the pinned companion against a temporary Git project and store. A local fixture represented the operator’s decision to send a result. It tracked the expected probe and rejected old in-flight requests. The pause, restarted reader and dispatch count are simulated. The ledger calls, original and changed files, Git checks and observations below come from the [recorded run](containment.json).

| Event | What the companion returned | What the fixture released |
|---|---|---|
| External check changed, same clean Git revision | The original `ready` packet was unchanged. | Nothing for that key. Restoring the file did not restore permission. |
| Wrong ID supplied to `suspend` | The command failed. A diagnostic read still said `ready`. | Nothing while all delivery was paused. Restart began closed. |
| Correct ID supplied | A fresh read showed the same ID, `suspended`, empty context and zero bytes. | Only an unrelated, revalidated key. |
| Simulated lost acknowledgement, then two real retries | Repeating the same request preserved the cutoff. Changing the reason was rejected. A fresh read verified the original stop. | Neither retry reopened delivery. |
| New post-stop measurement with changed probe | A distinct ID passed through `pending_review` and explicit approval. The comparison was `different_check`. | The affected key was admitted only after the operator’s separate check. Old tickets were rejected. |
| External file became unavailable | The ledger still said `ready`. | The affected delivery was blocked even though the Git revision was unchanged. |

Nine invalid stop confirmations failed the separate predicate. These included a different key or ID, an unrelated hold, nonempty context, invalid byte counts and missing responses. The [stop transaction](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L375) accepts a matching retry without moving the cutoff. The current CLI has no general delivery interlock. The trusted operator must control the actual readers and copies. The fixture cannot establish enforcement against an independent process using the same account or recall evidence already sent.

## R04 · Can old proof acquire new dates?

The [deadline check](check_deadlines.py) compares the [companion’s behavior](deadlines.json) with the accepted operator rule on synthetic records. The two negative controls deliberately violate that rule in private throwaway stores. Both used identical proof bytes for a successor and required explicit approval. Neither occurred on an ordinary read.

| Test | Actual storage behavior | Accepted local rule |
|---|---|---|
| Exact current retry | Preserved ID and dates. A suspended retry remained suspended. | Keep the original dates. |
| Eligible wording change with original proof | A new ID required review. Both absolute dates survived. | Allow after verification and explicit approval. |
| 31-day-old measurement with review/expiry changed from 30/90 to 60/90 days | Went from `review_due` to `ready` after successor approval. | Reject at or after the original review deadline. |
| Four-day-old proof, originally 1/2 days, body pruned, then refiled with 30/90 days | The expired ID survived pruning. The successor became `ready` after approval. | Refuse expired evidence. If first dates are lost, require a new run. |
| Freshly measured successor after a confirmed stop | Old backfill was rejected. The later observation could be approved. | A genuine new run may use prospective defaults. |

The rule model also rejected a retention-only change, a changed review interval, an edited timestamp and an absent first record. A synthetic clock exercised one microsecond before and exactly at both boundaries. The [proof format](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L130-L177) does not carry the original day counts. The pilot therefore needs a private first-run schedule in addition to the proof. The tests establish the storage behavior and the accepted decision rule separately.

## R05 · Can a reader preserve the failure without treating it as current?

### Filing sequence

The [pair rehearsal](check_pair.py) used Tree Ring’s known [writer control](../../lessons/experiments/coverage_trial.py) in a new Git clone. It rebuilt the CLI at each stage. The teaching edit was the base’s direct child. Four identical scripted forecasts intentionally left `basis=unknown` and `why` empty. The original `explicit` test looked for the named project’s note. The [saved results](pair.json) contain the commit, tree, binary, probe and both outcome vectors per stage. Cells below count passes.

| Stage | Commit | Inferred name | Explicit name | Unrelated note hidden |
|---|---|---:|---:|---:|
| B · Baseline | `3ad074621395` | 2/2 | 2/2 | 2/2 |
| E · Teaching edit | `ec57cfae94d6` | 2/2 | 0/2 | 2/2 |
| B · Restoration | `3ad074621395` | 2/2 | 2/2 | 2/2 |
| B · Approval measurement | `3ad074621395` | 2/2 | 2/2 | 2/2 |

1. **Prepare.** Stage the E draft while on E. Include its proof digest in the controls. After the independent B retest, bind the controls to the current reports. The team and solo stores started empty.
2. **Test the wrong order.** A real filing of E on B failed the [ancestry check](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L328-L338). Neither ledger gained an entry.
3. **File the pair.** On E, record the historical failure separately in each ledger. Leave it pending with zero eligible bytes. Restore B, record the fresh B result against that ledger’s E predecessor, then approve only B with `--contrast E_ID`. The return to E served only to file evidence. All measurement times were preserved.
4. **Verify.** The reader verified both proofs and reports and the actual measured revisions. The two checked packets were each 2,194 bytes. Both evidence conditions produced identical factual text. This pairing used the existing CLI with a review fixture. It makes no claim about a deployed teaching command.

### What the direct reader returned

A [second replay](scope.json) used the same changed tree under another temporary child commit. The review harness checked the full packet and both sources. The direct [selector](../../lessons/experiments/quote_reader.py#L25-L90) then extracted the following observation text verbatim, made zero model calls and produced no quote for `why`.

**Earlier edit · `e688a0b3fe0dfdfbe586c3000db9918ab22544ce`**

> Both runs agreed. implicit passed. The note with an inferred label returned. explicit failed. The note with an explicit label was missing. decoy passed. The other project's note stayed hidden.

**Restored base · `3ad0746213952b8d98fb5f0e093b47f9cb843025`**

> Both runs agreed. implicit passed. The note with an inferred label returned. explicit passed. The note with an explicit label returned. decoy passed. The other project's note stayed hidden.

The selected quotes preserve revision, occurrence time, source, ID and applicable host at extraction. The saved fixture summary contains observation text and a match assertion for each revision. The reader’s recommendation about a future test cannot change these results.

### First reader diagnostic

Twelve independent a0lite processes used the same local Qwen2.5 1.5B Instruct Q4_K_M model, no tools, fresh state and one reply token. A–C rotated three times. D stayed fixed. The questions tested reading a known outcome. They never presented a future candidate or scored a proposal.

| Evidence | Request | Correct by order | Interpretation |
|---|---|---:|---|
| Both observations | Name the assertion that failed on E. | 3/3 | Selected `explicit` each time. |
| Current only, offline control | Name the assertion that failed on E. | 0/3 | The earlier observation was deliberately omitted. The correct response was that the supplied evidence did not document a failure. The model picked three different test IDs. |
| Both observations | Name the assertion that failed on restored B. | 0/3 | Chose `explicit` three times. No assertion failed on B. |
| Both observations | Identify the reviewed cause. | 3/3 | Selected “No cause was established.” |

The current-only control removed the verified historical result for a diagnostic question. It is never a permitted fallback in the study design. This small result does not establish that the model used the evidence correctly on every success. The three rotations of one example are dependent.

### Follow-up after the error

The [exploratory check](check_scope.py) was designed after seeing the previous errors. It repeated the writer exercise and ran 36 further local turns. The first question asked which assertion failed. The second specifically named `explicit` and asked whether it passed twice, failed twice, or had mixed outcomes. D meant that the requested result was unavailable in the second format. Each cell counts correct answers over three orders in the [raw summary](scope.json).

| Display | Failed test on E | Failed test on B | Explicit result on E | Explicit result on B |
|---|---:|---:|---:|---:|
| Current, then earlier | 3/3 | 0/3 | 2/3 | 0/3 |
| Earlier, then current | 3/3 | 0/3 | 1/3 | 0/3 |
| Requested period alone | 3/3 | 0/3 | 2/3 | 1/3 |

The model also missed “none failed” when it saw only the current result. The earlier failure alone cannot explain the errors. Question wording, fixed D position, answer format and model capability remain possible influences. The facts were available from exact field selection. For period-specific questions the recommended path validates both sources, then selects only the requested quote. For the separate transfer experiment the model receives both observations and may recommend a test or abstain. A subsequent team finding needs actual measurement and review.

### What reached the reader

| Boundary | Result in this run |
|---|---|
| Two real verified packets | Each used 2,194 UTF-8 bytes. The paired excerpt with the procedure and unknown cause used 860 bytes. A test question with that excerpt took 358–367 formatted input tokens. |
| Synthetic pair from [the limit test](../../review-major/checks/check_limits.py) | The companion returned `ready` at 6,000 bytes and `over_budget` with zero bytes at 6,001. |
| Prompt filled to the token limit | With one reply token reserved, 2,047 input tokens fit and 2,048 did not. This tested the count before dispatch. Neither padded prompt was sent. |
| Selected older result became due | The key moved from `ready` to `contrast_unavailable`, with zero bytes. An unrelated key stayed ready. A packet with no earlier selection failed preparation. No model was called for these controls. |
| Both current heads suspended | The reader withheld both. No further calls were made in that run. |

A separate [release check](check_release.py) used synthetic records in two real ledgers. A newly approved result for the same clean base passed ordinary recall but had no historical comparison. A local function received a serialized set of common facts in place of a provider. It made no model calls. The [recorded outcomes](release.json) distinguish evidence already received from a test choice released to the caller. The byte count here uses the synthetic facts alone.

| Condition | Ledger reads | Bytes received by the simulated reader | Released test |
|---|---:|---:|---|
| Unchanged pair | 3 | 276 | Fixture choice |
| Wrong earlier ID or changed common text | 1 each | 0 | None |
| Replacement between turns | 1 | 0 | None |
| Replacement before dispatch | 2 | 0 | None |
| Replacement after dispatch | 3 | 276 | None. The answer was suppressed. |
| No-record control | 0 | 0 | The fixture checked ledger access only. |

The scripts exercise specific decisions. They do not implement the amended runner or prove that every recipient will enforce the checks. For example, the fixture binds the historical proof and stage record, then compares active records and files. The accepted design also calls for frozen filing copies, original schedules, an independently checked manifest and acceptance tests for failures during dispatch. Those obligations remain. The tests used disposable ledgers, scripted local approvals and a known public example. They establish no transfer to a new proposal, no improvement from collaboration and no permission to share a deployment.

## Reproduction

**Inspect without a build.** From the workspace or extracted archive root, use Python 3.11 or later and Git. Keep assertions enabled. The [verifier](../verify_packet.py) checks the saved results, source and patch relationships in temporary copies. It does not run inference.

~~~bash
python3 -B review-r345/verify_packet.py
~~~

**Repeat the experiments.** These are the paths used on this Linux x86-64 workspace. Supply the trusted [pilot checkout, toolchain and dependencies](../../lessons/REPRODUCE.md) and the same local model if using a different machine. Source excerpts, scripts and recorded summaries accompany the packet. Full worktrees, compiled executables, the model and build caches are separate. The environment used Python 3.12.14, `llama-cpp-python` 0.3.16 and Rust `nightly-2026-08-15`. The local reader used a loopback server, fresh a0lite processes and an empty tool set.

~~~bash
set -euo pipefail
umask 077
cd /workspace
export CARGO_HOME="$PWD/scratch/rust/cargo"
export RUSTUP_HOME="$PWD/scratch/rust/rustup"
export PATH="$RUSTUP_HOME/toolchains/nightly-2026-08-15-x86_64-unknown-linux-gnu/bin:$PATH"
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_BUILD_JOBS=3
ledger="$PWD/scratch/lessons/build/debug/tree-ring-lessons"
python3 -B review-r345/checks/check_containment.py --binary "$ledger"
python3 -B review-r345/checks/check_deadlines.py --binary "$ledger"
python3 -B review-r345/checks/check_release.py --binary "$ledger"
for check in check_pair check_scope
do
  scratch/memory/.reader/bin/python -B "review-r345/checks/$check.py" \
    --binary "$ledger" --repo Tree-Ring-Memory \
    --host scratch/lessons/guide.nJDrlRsz/a0lite-0190 \
    --gguf scratch/memory/models/second.gguf --cache scratch/resolve_r/cargo
done
~~~

| Input | Value |
|---|---|
| Clean Tree Ring base | `3ad0746213952b8d98fb5f0e093b47f9cb843025` |
| Base tree | `e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527` |
| Teaching tree in both replays | `2dc85b97212d4c833061f641ae771c80642755ce` |
| a0lite 0.19.0 | `aa2de23cd864334f21992e3c3800eb288ee7d34a` |
| Companion SHA-256 | `59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454` |
| Local model SHA-256 | `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |
| Review fixture probe | `36a83d399e384c0cf98b8fd1c751ab2424978eefdc802af8d38fa5f2bd18a44f` |

Each run creates its own temporary commits, directories and records. The two replays have different edit commits with the same tree. Compare the tree, sole parent, tests and restoration. The deadline check in `check_pair.py` uses an eight-second window during the builds and rejects a run that ends too soon to test it. Model choices can vary with prompt bytes, runtime and model. A new build with a different identity needs its own evidence. The saved JSON files record the results of these runs. The disposable databases, raw prompts and trial files were not retained.
