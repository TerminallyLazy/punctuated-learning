Status: resolved

# Goldfish Annotated Review Report

**Target:** [Tree Ring Memory · Which team lessons still apply?](../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) (full file, lines 1–559 after application)

**R12 resolved on 22 December 2026** · All 14 edits accepted and applied

[Explore the Writer change](index.html) · [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Exact patch](r12.patch) · [Change index](changes.csv) · [Run the checks](lesson-transfer/README.md) · [Inspect the records](checks/README.md)

## What should the next agent believe?

The team had approved a test showing that a note saved under `Willow-A` reached the next workflow. A documentation change put that result on hold. A second change to the Writer broke the explicit project name. The inferred project still worked, so an agent that repeated only the inferred check would have missed the regression.

| Build | Before the new measurement | Explicit note | Inferred note | Other project |
|---|---|---|---|---|
| Amended base | No prior record | Found | Found | Hidden |
| Documentation only | Recheck revision | Found | Found | Hidden |
| Controlled Writer edit | Inputs changed | Missing | Found | Hidden |
| Original code restored | Inputs changed | Found | Found | Hidden |
| Amended base with a fresh store | No prior record | Found | Found | Hidden |

The [saved evidence](checks/observed/handoff.json) identifies what happened. The edited Writer stored `Willow_A`. Both repetitions failed the explicit check. Restoring the original code restored recall. The explanation earned a new trial ID and review without resetting the deadline. The previous failure remained available as a dated observation.

The model returned **one exact quotation and three abstentions** across four dispatched Writer questions. Direct field inspection remained available for the fresh final observation. The tests establish how this fixture handles changed evidence. Whether a team makes better decisions on unfamiliar work remains open.

## Did the ordinary runner work?

The [example amendment](checks/subject.patch) produced disposable commit `21d0a92f32748e263646e64510c9d703c63ad8b1`. The [recorded build](checks/observed/compatibility.json) matched 627 default and 649 feature-enabled test names. Six pre-existing SQLite warnings remained. The compatibility command keeps its feature binaries in a separate target because the default tests can replace them.

At **257 keys and 513 attempts on one key**, both listing commands refused without partial output. [Direct capture](checks/observed/capture.json) still returned one complete draft and all eight drafts in separate invocations. The traced replay showed 16 zero-byte reads in the eight-key run. A failed first read prevented that key’s measurement. A later failure discarded the earlier staged work. All 34 negative runs withheld their drafts.

The [14 delivery turns](checks/observed/delivery.json) made two requests and showed two answers. The [seven timing turns](checks/observed/timing.json) made two requests and showed one answer. A stop before dispatch sent nothing. A stop after verified receipt suppressed the returned choice. The four separate size controls and the Writer questions are excluded from those totals.

## Decision

The author accepted **14 edits, E206–E219**, and the [runnable example](lesson-transfer/README.md) with its [check records](checks/README.md). Require the same checks on the independently chosen commit before accepting a real change. The example uses public synthetic data in disposable clones. It leaves the research packet and Tree Ring source checkout unchanged.

The [R12 action](../review-fresh/consolidated_review_report.md#L192-L200) has two Major findings. The author accepted both **PROPOSE FIX** recommendations in one batch. Zero contested, escalated, declined or unresolved in R12. Original locations refer to the [362-line review copy](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md). The replacements refer to the preserved [540-line R11 input](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md).

## Prioritized Findings & AI Suggestions

### P06 · R12 · Assign a runnable amended acceptance procedure [`egm-implementation-readiness`] - Severity: Major

* **Affected Scope:** [174](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L174) (1. Establish the baseline) · [225](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L225) (3. Connect a fixed test to one reviewed result) · [243](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L243) (3. Connect a fixed test to one reviewed result) · [277](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L277) (5. Hand a checked observation to a fresh a0lite reader) · [300–306](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L300-L306) (6. Test whether the next agent chooses a better check) · [504–512](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L504-L512) (7. Verify and roll back) · [515](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L515) (7. Verify and roll back) · [521–522](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L521-L522) (7. Verify and roll back)
* **Reviewed version:** [215](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L215) · [264–268](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L264-L268) · [339–351](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L339-L351)
* **Discrepancy Description:** The amended tests lack executable steps for the new runner, delivery, timing and handoff.
* **Rationale:** [Stage 9 · P06](../review-fresh/implementation_readiness_report.md#L29)

  > Lines 215, 264–268 and 339–351 describe the intended new subject and outcomes. [Delivery](../lessons/experiments/delivery_probe.py#L45-L46) and [coverage](../lessons/experiments/coverage_trial.py#L67-L79) select the historical commit. The [SQLite overflow test](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L667-L695) cannot validate the amended Python runner. The proposed README already owns the instructions. Give it exact procedures or name the allowed test file for ordinary capture, delivery, timing and handoff. Cover a wrong key, malformed ID and a later lookup failure after the first key under `--case all`.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The approved design already separates historical and amended results. It omits an executable procedure for the four amended paths. [Delivery](../lessons/experiments/delivery_probe.py#L45-L46) and [coverage](../lessons/experiments/coverage_trial.py#L67-L79) select the historical build. The [new entry point](lesson-transfer/test_amended.py) requires a full expected ID before cloning and checks both binaries, the reader and host around each case. The [planned transitions](checks/transitions.json) show why recording only a tree is insufficient. The documentation and restoration commits have identical trees but different parents and IDs. The [Writer check](checks/README.md#a-lesson-that-went-stale) verifies the citation and returns to a separate empty store for the final question.
* ***Proposed Edit:***
  * **Location:** [E206](#e206) · [E207](#e207) · [E209](#e209) · [E211](#e211) · [E212](#e212) · [E213](#e213) · [E214](#e214) · [E215](#e215) · [E216](#e216) · [E217](#e217) · [E218](#e218) · [E219](#e219)
  * **Change:** Assign the setup and five executable commands to the guide. Track every build and verify the four runtime suites against new stores. Separate the controlled Writer diagnostic from ordinary capture and from any study of transfer. The linked blocks contain the exact replacement text.

### K05 · R12 · Exercise the amended ordinary runner itself [`egm-codebase-details`] - Severity: Major

* **Affected Scope:** [225–239](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L225-L239) (3. Connect a fixed test to one reviewed result) · [243](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L243) (3. Connect a fixed test to one reviewed result) · [273](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L273) (4. Keep the operating instructions consistent) · [306](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L306) (6. Test whether the next agent chooses a better check) · [506–508](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L506-L508) (7. Verify and roll back) · [515](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L515) (7. Verify and roll back)
* **Reviewed version:** [215](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L215) · [264–268](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L264-L268) · [347](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md#L347)
* **Discrepancy Description:** Neither storage nor CLI tests cover Python capture at capacity or a partial multi-key read failure.
* **Rationale:** [Stage 9 · K05](../review-fresh/implementation_readiness_report.md#L51)

  > Lines 215, 264–268 and 347 have no named file for these tests. The [SQLite test](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L667-L693) and [CLI fixture](../Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs#L74-L97) do not invoke the Python path. Run `--case all` above the listing limit. Reject a wrong key, missing or malformed ID on a nonmissing response and a failed read before that key’s measurement. The [archived lookup](../lessons/experiments/boundary.py#L242-L248) uses `.get("id")` and cannot establish these checks.

* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The [old runner](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L254-L281) asks for a full listing. The [earlier guard](../review-r/checks/check_capture.py) tests an independent implementation. A green storage test cannot show whether the Python command attempted to measure a key after a bad reply. [The new fixture](lesson-transfer/capture_cases.py) runs the ordinary command directly, then repeats through [an external observer](lesson-transfer/observe_runner.py). In the [later failure cases](checks/README.md#ordinary-capture-at-both-limits) the first key had already staged a draft. The second key was measured only when its first read succeeded. Neither run published files. Two actual writes separately changed status and inserted a first record.
* ***Proposed Edit:***
  * **Location:** [E207](#e207) · [E208](#e208) · [E209](#e209) · [E210](#e210) · [E213](#e213) · [E214](#e214) · [E215](#e215) · [E217](#e217)
  * **Change:** Run the amended command directly and under observation at both overflows. Reject malformed predecessor replies and intervening writes. Prevent measurement after a failed first read and publication after any lookup failure. The linked blocks contain the exact replacement text.

## Exact replacements

The before and applied ranges are inclusive. Shared blocks appear once. The approved design matches the proposal byte for byte. The [verifier](verify_packet.py) checks the archived input and tries both patch directions in temporary storage.

| Artifact | SHA-256 |
|---|---|
| [R11 input](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md) | `fad51036c4ff3347f80305fc339130c1fa065016a932682eab48c15e1544bdb7` |
| [Applied design](design/2026-12-21-tree-ring-repository-lessons-design.md) | `d080f72fe21cd5d6864cd6edbf3eec48b8abd9ee2f095f29ff4944ee2a488ffa` |
| [Example Tree Ring change](checks/subject.patch) | `30c11773bbf2f542a94c9ff174b7c82376cbfb7021c612e35b54a90bd7c4ce43` |
| [Runnable procedure](lesson-transfer/README.md) | `a57ac399359732eba98018ff5597d066340ce65181444d986df3c6c63079d2bb` |
| [Acceptance entry point](lesson-transfer/test_amended.py) | `036a15ce851993ea32b9a222ad491b30998efad319b442969aa63e14eea0d8d0` |
| [Suite summary](checks/results.json) | `12054a1c78676056bcc6a66bd804c4ceb7f61b10ca9b595e5204a5b052401d71` |
| [Writer evidence](checks/observed/handoff.json) | `783897dfdf0429998d21fdb046f9f8b4e96afd076592054cc837e2f0e0b9373d` |
| [Capture trace](checks/observed/capture.json) | `e63eae9345b142a563c3182413a99772bac3560374748e8c529fee4ca9236a53` |
| [Delivery evidence](checks/observed/delivery.json) | `b7b16043f84238ac84158fa9e42f43263f1aa31bde888814e6e0f3333b833509` |
| [Timing evidence](checks/observed/timing.json) | `82974b32567a9bfb9246780b6b8aa72557e00c4a543489116bf811a72d50136e` |
| [Compatibility evidence](checks/observed/compatibility.json) | `df7802760ba250d7805a0c8ca46ae4cb2e48efa0e2c8ab4247a6f441525954d2` |
| [Patch](r12.patch) | `562ca35706c84270d0c8dfa7fa326063d10414088639508cbe1d57de2559f67e` |

### E206

**R12 · Separate the historical result from the build under review**

Before [174](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L174) · Applied [174](design/2026-12-21-tree-ring-repository-lessons-design.md#L174) · Findings P06

~~~markdown
**The branch already contains the local companion.** Reproduce the historical result first. After any edit, use the [amended acceptance commands](#how-to-test-an-amended-build) with the full commit chosen by the operator. The next revision must [read each requested predecessor by key](#3-connect-a-fixed-test-to-one-reviewed-result), [update the operator instructions](#4-keep-the-operating-instructions-consistent), [verify the handoff](#5-hand-a-checked-observation-to-a-fresh-a0lite-reader) after those edits and [test whether a lesson improves a future decision](#6-test-whether-the-next-agent-chooses-a-better-check). The historical tests cannot settle that last question.
~~~

### E207

**R12 · Require the command a coding agent actually runs**

Before [225](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L225) · Applied [225](design/2026-12-21-tree-ring-repository-lessons-design.md#L225) · Findings P06 · K05

~~~markdown
**Pending runner change.** In the [ordinary runner](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L254-L281), remove the initial `scan`. With a store, use `Reader.run("recall", "--lesson", key, "--bytes", "0")` immediately before each `observe` and again after it returns, before `write_trial`. Do this per key even for `--case all`. Omit `--allow-unchanged`. Do not call `history` or the default `Reader.read`. The companion can evaluate an entry internally and return metadata. The runner checks identity and status and must receive zero lesson text. The [capture suite](../../review-r12/lesson-transfer/capture_cases.py) must launch the checkout’s `scripts/repository_lessons/capture.py` with its own argument parser. A storage test or a separate implementation of the lookup cannot establish what that command did.
~~~

### E208

**R12 · Define the result of a failed multi-key run**

Before [237](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L237) · Applied [237](design/2026-12-21-tree-ring-repository-lessons-design.md#L237) · Findings K05

~~~markdown
**Compare before drafting.** Keep only the ID or absence and status in memory for the pair. Abort on a read error, invalid response or change to either value, including a same-ID suspension. Skip measurement if the first read fails. Stage the run in a private directory beside the requested output. Publish it only after all selected keys finish both required reads and drafting. If a later read fails, discard the staged files and leave the requested path absent. A measured failure with valid predecessors may still produce a draft. Inspect the current head and restart in a fresh directory. Pass only the stable ID as `previous`, including a retained marker. Use null only after two missing reads or when no store was supplied. Without a store, skip both reads. For recovery use a store and follow step 4. A stable suspended ID is usable for a new measurement only after the operator confirms the stop.
~~~

### E209

**R12 · Keep the Writer fixture outside the ordinary eight checks**

Before [243](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L243) · Applied [243](design/2026-12-21-tree-ring-repository-lessons-design.md#L243) · Findings P06 · K05

~~~markdown
1. **Capture.** Start with `continuity`. The target note must cross workflows and the unrelated note must stay hidden. Repeat separately with `inferred_project`. Run the [full eight checks](../../lessons/operator.md#checks-for-this-repository) with the intended host. Use a new private output directory for each run. The separate [Writer handoff](../../review-r12/lesson-transfer/handoff_cases.py) uses the three project checks in `writer_boundaries`. That key is outside the ordinary `--case` choices. A nonzero exit can mean a measured failure, an inconclusive control or failed setup. Inspect the result before classifying it.
~~~

### E210

**R12 · Keep the test observer out of operator captures**

Before [273](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L273) · Applied [273](design/2026-12-21-tree-ring-repository-lessons-design.md#L273) · Findings K05

~~~markdown
**Pending documentation edits.** In `README.md` replace “A failed replay can suspend earlier advice” with “The operator must suspend suspect advice before a risky replay. Running a check alone leaves the ledger unchanged.” In `docs/protocol/repository-lessons.md` state the approved local review rule and the independent, authenticated review requirement for shared deployment. Document how to locate the run report and check the proof, add a caution before filing, and verify external dependencies. Identify the trusted account, retention schedule and duties for copies. Show single-key recapture with a store when a full listing fails. In `scripts/repository_lessons/AGENTS.md` limit stored-key lookup to predecessor identification. Permit the runner to validate zero context and compare the ID and status transiently across measurement. Record only the predecessor ID in the trial. Keep lesson text, status and other lookup metadata out of run files and logs. Only an external test observer may retain the lookup sequence for synthetic keys in a disposable acceptance run. Leave that observer out of ordinary use. Show how to stop affected sessions, block all delivery when isolation fails, confirm suspension and reconcile a rejected stop. Include the fresh read, discard and reopening rules from step 4. Check parent instructions, resolve every changed relative link and compare every documented command and option with the amended binary’s `--help` output, including each referenced subcommand. Leave the archived guide untouched. Even a documentation commit needs fresh evidence before live use.
~~~

### E211

**R12 · Identify which reader sources change for acceptance**

Before [277](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L277) · Applied [277](design/2026-12-21-tree-ring-repository-lessons-design.md#L277) · Findings P06

~~~markdown
Keep the research packet byte-for-byte intact. For amended acceptance, verify the [manifest](../../lessons/MANIFEST.sha256) and prepare a private [reader copy](../../review-r12/lesson-transfer/test_amended.py). Use the candidate’s capture helpers there and apply the neutral operator message below. Verify the copy’s digest around every case. Point [live.py](../../lessons/live.py) explicitly at the test paths with `TRM_REPO`, `TRM_STORE` and `TRM_LEDGER`. For host or model work set `TRM_HOST` and the [pinned reader variables](../../lessons/REPRODUCE.md#7-replay-fresh-model-turns-without-a-live-ledger). The wrapper accepts one host checkout. Use the measured host for direct `show` on host evidence. Every model turn requires pinned 0.19.0. A host-dependent lesson must match that same checkout. Keep `plugin_0101` direct-only on 0.10.1. A request to send it to the model must make zero calls.
~~~

### E212

**R12 · Assign setup, commands and interpretation to the study guide**

Before [300](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L300) · Applied [300](design/2026-12-21-tree-ring-repository-lessons-design.md#L300) · Findings P06

~~~markdown
| `lesson-transfer/README.md` | Document the operator’s freeze sequence, private and blinded inputs, numerical budgets, identities, checks, study register and reproducible commands. Show how to close an interruption, recover a lost acknowledgement and reconcile the exclusion log against every registered run. Keep historical reproduction separate. Include the [amended setup and commands](../../review-r12/lesson-transfer/README.md), expected holds, data to retain and conditions that invalidate a run. |
~~~

### E213

**R12 · Give ordinary capture, delivery, timing and handoff their own test entry point**

Before [306](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L306) · Applied [306–307](design/2026-12-21-tree-ring-repository-lessons-design.md#L306-L307) · Findings P06 · K05

~~~markdown
| `lesson-transfer/test_amended.py` | Run one named acceptance suite per invocation with an explicit candidate, expected commit, host and new result path. The [working example](../../review-r12/lesson-transfer/README.md) separates checkout preparation and compatibility from four suites. The suites own their private builds, stores and test evidence. Keep their outputs out of the blinded study. |
| `lesson-transfer/test_transfer.py` | Run teaching with four predictions and no proposal. Verify the fourth measurement, historical draft, both current drafts and cleanup after success and failure. Test no eligible edit failure, filing from the wrong revision, a missing, swapped or overdue comparison, unequal observations, an unknown cause and a complete pair beyond each size limit. Before the first build in each phase, reject a mixed command, changed plan, wrong edit or restoration, missing prediction, altered digest, unsealed log or eight decisions. Require the same probe in both phases. Cover a known catch, miss, abstention, stable edit, invalid base and unstable repeat. Reject missing, duplicated or late rows, altered target or digest and candidate data in a blinded input. Test equivalent lessons, unequal budgets, a same-base successor between rotations, an in-flight stop, provider failure after receipt, final-read failure and uncertain receipt. Require zero calls on unsupported host reads. Test a reply without proof. Isolate an inactive status, refusal beside a regular file, changed bytes during each regular check, acceptance of a link and a missing fixture. Repeat each twice. Include a mixed pair, two different failure signals for one check, a broken base and a confirmed link failure beside an unresolved check. Verify the score and the release hold separately. |
~~~

### E214

**R12 · Bind every case to the intended commit and both executables**

Before [506](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L506) · Applied [507–509](design/2026-12-21-tree-ring-repository-lessons-design.md#L507-L509) · Findings P06 · K05

~~~markdown
#### How to test an amended build

The operator supplies the full expected commit independently of the current checkout. Resolve its tree with Git. In each suite start with a fresh disposable clone, private locked build target, empty evidence directory and new ledger. Before each case record the checked commit and tree, both executable digests, runner, checks, reader and applicable host identities. Link each case to that build and check the identities again afterward. Reject a dirty tree, an unexpected switch, a reused output or a changed binary. Use explicit paths to the newly built [companion](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) and the amended runner’s `Reader`. Follow the identity checks in the [cutoff probe](../../lessons/experiments/cutoff_probe.py).
~~~

### E215

**R12 · Provide runnable commands and keep planned changes visible**

Before [508](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L508) · Applied [511–526](design/2026-12-21-tree-ring-repository-lessons-design.md#L511-L526) · Findings P06 · K05

~~~markdown
For a planned change, check the parent and exact diff, record the child commit and tree, then rebuild and measure that child. Retain the worktree and ledger within the sequence. A restoration child has its own identity even when the tree matches an earlier one. For the final handoff, rebuild at the intended commit and start an empty ledger. Reject both a switch to `3ad0746` and a passing historical report offered for the candidate.

Use the [setup guide](../../review-r12/lesson-transfer/README.md#prepare-the-subject) to set `D` to the suite directory, `Q` to the reader Python, `AMENDED` to the trusted source, `EXPECTED` to the reviewed commit, `HOST` to the 0.19.0 checkout, `MODEL` to the local GGUF and `OUT` to a new private directory. Run in Bash with assertions enabled. Stop at the first error.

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

The [reference run](../../review-r12/checks/README.md) tests one disposable change. Its expected ID, evidence and caller labels belong to that example. Repeat the commands for the actual revision under review. A pass here covers these paths only. The remaining checks and the decision study still apply.
~~~

### E216

**R12 · Protect the feature build from the default test build**

Before [512](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L512) · Applied [530](design/2026-12-21-tree-ring-repository-lessons-design.md#L530) · Findings P06

~~~markdown
| Build and compatibility | Run `cargo fmt --all -- --check`, `git diff --check`, `cargo test --workspace --locked` with and without `--features repository-lessons`, feature-enabled Clippy for all targets and the [plugin validator](../../Tree-Ring-Memory/scripts/validate-plugin-packages.py). Keep the acceptance binaries in a [separate target directory](../../review-r12/lesson-transfer/compatibility.py). Workspace tests can replace the default executable. Match the [pinned test names](../../lessons/results/builds.json) on the baseline. The 649 feature tests include 627 defaults plus 5 core, 7 SQLite and 10 CLI tests. Distinguish [existing warnings](../../lessons/verification.md#source-transfer-and-tests) from new diagnostics. |
~~~

### E217

**R12 · Require direct and observed runs on the same overflowing store**

Before [515](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L515) · Applied [533–534](design/2026-12-21-tree-ring-repository-lessons-design.md#L533-L534) · Findings P06 · K05

~~~markdown
| Large histories | Retain expired markers. Require complete lists at 256 keys and 512 attempts on one key. At 257 and 513 require nonzero exits and no partial bytes. With both limits exceeded, run the amended command directly for `--case continuity` and `--case all` with the intended host. Repeat both with the [test observer](../../review-r12/lesson-transfer/observe_runner.py). Require two zero-context reads per key around measurement, no listing, and the exact predecessor for a ready head, hold, expired marker and missing key. Without a store expect no reads. File and approve a fresh successor. |
| Failed lookups | At each read position test a wrong key, missing or malformed ID on an existing head, an ID on absence, duplicate fields, invalid status, nonempty text, wrong byte count and command error. In `--case all` fail the second key’s first read, then its second read in a separate run. A failed first read must prevent measurement of that key. Either failure must leave no output, including the first key’s draft. Interleave a first insertion and a same-ID suspension separately. Reject each changed pair and a competing first filing. |
~~~

### E218

**R12 · Check each Finder event and keep boundary probes separate**

Before [521](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L521) · Applied [540](design/2026-12-21-tree-ring-repository-lessons-design.md#L540) · Findings P06

~~~markdown
| Amended delivery and timing | Use [the two Finder suites](../../review-r12/lesson-transfer/reader_cases.py) with new captures and the [checked selector](../../lessons/experiments/quote_reader.py). Run 14 delivery cases and seven timing cases independently. Stop once before dispatch and once after verified receipt. Count the second model entry even when the answer is withheld. Compare each expected status, request, verified receipt, model call and disclosure separately. Use fresh identities, times, actual byte counts and token lengths. Preserve the original sequences of events. Separately test complete multibyte packets of 6,000 and 6,001 bytes. The latter must send nothing. With the assistant prefix and one reply token reserved, 2,047 input tokens fit and 2,048 must stop before dispatch. |
~~~

### E219

**R12 · Verify the Writer handoff through the evidence and a fresh final read**

Before [522](../review-evidence/after-r11/2026-12-21-tree-ring-repository-lessons-design.md#L522) · Applied [541](design/2026-12-21-tree-ring-repository-lessons-design.md#L541) · Findings P06

~~~markdown
| Operator handoff | Run the [archived writer rehearsal](../../lessons/REPRODUCE.md#9-rehearse-a-complete-learning-round) only on its pinned base. On the amended base capture and approve `writer_boundaries`. Exercise a documentation-only child, the [isolated explicit-name edit and restoration](../../lessons/experiments/coverage_trial.py), in order. Require a hold before each fresh review. Only the explicit name should fail on the edited build. Require both controls to pass throughout. Verify exact quotes, a new ID and approval for a stronger explanation, abstention handling and zero calls after a confirmed stop. Follow the failed trial’s citation back to its controls and verify both digests. On a separate fixture, file a failure without guidance and require approval to fail. File a corrected successor with a specific caution and the same eligible proof. Verify a new ID and fresh approval. Reject guidance on an inconclusive filing. On the restoration child check current, historical and paired quotations against their cited trials. An abstention returns no text. Finish on the intended commit with a new ledger, measurement, filing and approval. Verify the exact current observation without a model, the absence of a historical comparison and the result of a fresh local question. Report quotations and abstentions separately. |
~~~

## Remaining scope

The [fresh review](../review-fresh/consolidated_review_report.md#priorities) has 33 of 41 findings resolved. Eight remain across R13 and R14. [R13](../review-fresh/consolidated_review_report.md#r13-distinguish-filing-approval-and-model-access) concerns filing, approval and model access. One trusted operator controls the local pilot. Shared deployment requires independent authenticated review.
