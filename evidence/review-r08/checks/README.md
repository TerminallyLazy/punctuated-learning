# Finder measurement evidence

[Back to the review](../goldfish_review_report.md) · [Try the examples](../index.html) · [CLI observations](live.json) · [Computed results](results.json) · [Approved rule](../design/2026-12-21-tree-ring-repository-lessons-design.md#classify-finder-results)

**The archived agents chose `link` on all 18 Finder turns.** None caught the actual failing check. The scanner change affected `status`. The cleanup change affected `startup`. These are two known changes with repeated choices. They provide a concrete teaching example and no estimate of how much a team will improve.

## Inspect one result

In the cleanup example each repeat produced the same diagnostic on two fixtures. Both startup commands exited 2, wrote nothing on standard output and reported `activation preflight storage unavailable`. The fixtures give those identical words opposite meanings.

| Assigned test | Independent fixture | Both repeats | Result |
|---|---|---|---|
| `status` | Regular `.DS_Store` | Active, original bytes intact | Pass |
| `startup` | New regular `.DS_Store` | Refused, original bytes intact | **Fail** |
| `link` | Verified link to an empty directory inside the disposable home | Refused | Pass |

The team could retain the scoped observation “Regular startup was refused twice. Status stayed active. Link refusal still worked.” A changed file after an active startup needs different wording. The [example renderer](verify.py#L395-L416) preserves that distinction. It does not assign a cause or create a ledger entry.

### What a teammate should remember

Suppose a second agent later sees the same error after a cleanup change. If the team saved only “startup failed”, that agent would have no reason to distinguish the two fixtures. With the [three observed results](results.json), it can propose the regular startup check and explain that the link test already behaved as intended in the earlier build. That is a prediction about what to test next.

In the [approved pilot](../../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#when-can-a-teammate-use-a-lesson), the prior result stays attached to its own revision. A new revision or changed probe suspends live advice. Measure again and review a successor before returning current guidance. Even at the same revision, the earlier combined fixture cannot stand in for this new probe. The failure alone does not establish a cause. An actual [teaching round](../../docs/designs/2026-12-21-tree-ring-repository-lessons-design.md#when-the-team-interrupts-routine-work) would need its own frozen predictions, controls and independently checked measurements.

## Why isolate the three commands?

The [original combined fixture](../../Tree-Ring-Memory/scripts/repository_lessons/checks.py#L240-L272) checks stored bytes, replaces the regular file with a link, then requires refusal before returning. The [boundary runner](../../lessons/experiments/boundary.py#L112-L125) and the [original selector oracle](../../lessons/experiments/selection_oracle.py#L121-L134) inspect the returned list of controls. If startup unexpectedly accepts a link, the fixture can raise before that list exists. [The enclosing observation](../../lessons/experiments/boundary.py#L144-L182) can then report an unavailable probe. The old status check uses [a different command](../../lessons/experiments/finder_paths.py#L23-L52).

The new [local rehearsal](replay.py#L94-L159) creates one private home per assertion and repeat. Setup initializes a project, enables the a0lite integration, establishes an active session and checks the assigned store before installing metadata. It uses the Tree Ring CLI’s scripted activation event. No external a0lite model or plugin service is contacted.

- The status test reads one a0lite entry on the correct store. A verifiable transition from `active` to `configured-awaiting-proof` counts as a loss of activity. The [state definitions](../../Tree-Ring-Memory/docs/protocol/harness-activation.md#L80-L101) distinguish an isolated store from a valid same-store result.
- The regular startup test checks the session response and receipt. Both regular tests verify known bytes before and after the command. A successful command can still fail the assertion by changing the bytes.
- The link test verifies the link itself and its intended disposable target before startup. The refusal must have the expected exit code, empty standard output and exact diagnostic. An active session on this fixture would block release immediately.
- A missing prerequisite or unrecognized output stays unresolved. Each repeat gets its own signals. An unresolved proposal cannot earn a paired catch. A confirmed failure of another assertion stays visible. A blocked link check cannot be cleared by a favorable score.

The [normalizer and classifier](finder.py#L80-L151) use the existing [R07 Finder record shape](../../review-r07/checks/records.schema.json). Before comparison the [repeat check](finder.py#L153-L184) recomputes each verdict and checks agreement of the normalized fields. It excludes private receipt IDs, timing and costs from that equality check. Compare with the [R07 accounting rules](../../review-r07/checks/contract.md). A setup failure consumes preparation work and executes zero assigned tests.

## What actually ran

Each row below represents three independent assertions run twice per build. The 12 builds produced 11 distinct binary hashes here. The restored pilot matched the first build. These are familiar, trusted fixtures, including deliberately restored pieces of older Tree Ring code. Never run untrusted submissions with this diagnostic.

| Build group | Builds | Status | Regular startup | Link |
|---|---:|---|---|---|
| Pilot `3ad0746` and restored pilot | 2 | Pass | Pass | Refused |
| Pilot with earlier scanner | 1 | **Fail** | Pass | Refused |
| Pilot with earlier adapter cleanup | 1 | Pass | **Fail** | Refused |
| Historical `000` and `001` | 2 | **Fail** | **Fail** | Refused |
| Historical `010` and `011` | 2 | **Fail** | Pass | Refused |
| Historical `100` and `101` | 2 | Pass | **Fail** | Refused |
| Historical `110` and `111` | 2 | Pass | Pass | Refused |

**72 CLI observations.** Status failed 10 of 24 times. Regular startup failed 10 of 24 times. All 24 link invocations refused. Every measurement repeated consistently. The deliberately varied builds are diagnostic controls. Their frequencies cannot estimate failure rates in ordinary changes.

The three historical digits select the scanner, adapter-specific cleanup and all-receipt cleanup in that order. `0` uses the earlier implementation. `1` uses the implementation from `ce54b04`. Changing only the third digit left these outcomes unchanged on healthy fixtures. That finding does not cover a stale adapter. The verifier compares source digests, normalized observations and both repeats to the [eight archived combinations](../../lessons/results/finder_paths.json) and the [two prior edits](../../lessons/results/selection_edits.json). It obtains link results from independent calls.

The [18 logged IDs](../../lessons/results/selection.jsonl) cover two changes, three original conditions (`none`, `prior`, `revised`) and three rotations. The [historical summary](../../lessons/results/selection_summary.json) agrees with the measured failure sets. The [history check](verify.py#L552-L578) uses recorded selections. It makes no claim about the correctness of prompt rendering or decoding and does not relabel those conditions as team and solo.

## Deliberate faults and synthetic rules

**Eight fixture controls.** The observer deliberately changed `metadata` to `metadatA` after a successful status command and after a successful startup. It detected all four changes across two repeats per test. Four other homes omitted the status file or the link. The same setup checks rejected them before the assigned command. A deliberate write in the test harness is never attributed to Tree Ring.

**65 process checks.** The [parser examples](verify.py#L210-L295) include ambiguous JSON, unknown states, wrong stores, invalid outputs, wrong diagnostics, a missing receipt and a lost process. The examples do not manufacture a live receipt. The [archived command runner](../../lessons/experiments/checks.py#L41-L51) uses text mode, so the diagnostic comparison sees normalized newlines.

**15 worked examples.** The [named cases](verify.py#L419-L549) label observed, injected and synthetic inputs separately. Link acceptance is synthetic. No safety check was disabled to obtain it. Displayed choices illustrate the scoring rule and can be changed in the viewer. They are independent of the 18 archived selections.

**330 changes of JSON type.** The [type checks](verify.py#L581-L608) replace each observed Boolean or number in a repeat index or raw signal with a different type that Python considers equal. Examples include `true` becoming `1` and `2` becoming `2.0`. Every substitution must fail, including those in deliberately faulty fixtures.

**810 combinations of signals.** The [signal check](verify.py#L611-L655) enumerates both preparation states, five representative exits, three activity results, three diagnostics and three file comparisons for each check. A regular-file comparison attached to a link is contradictory in 180 combinations. For the remaining inputs it checks 153,900 ordered pairs within each assigned test. This covers the case where two individual failures carry different signals.

**Exhaustive verdict check.** Six repeat slots admit 3⁶ = 729 pass, fail or unresolved patterns per subject. The [independent expectation](verify.py#L326-L392) compares all 729² = 531,441 base and candidate combinations. Only an all-pass base qualifies. Of its 729 candidate patterns, one is stable, seven are detectable and 721 are unresolved. The other 530,712 combinations have an invalid base. For each of the seven nonempty failure sets, three choices from the three IDs or no released ID give 64 sequences. The rule accepts 54 of the 448 sequences. These counts enumerate logic, never learning performance.

## Recompute without a build

From the extracted packet root with Python 3.12, run the following command. It reads only saved inputs and uses the standard library.

~~~bash
python3 -B review-r08/checks/verify.py
~~~

The verifier checks the [raw field types](../../review-r07/checks/records.schema.json), file and probe identities, observations, archived selections, deliberate controls, matrix and example outcomes. An invalid member, mismatched label or changed verdict fails verification.

## Rebuild the local evidence

Use Linux, Python 3.12, Rust, Cargo and the [pinned historical source setup](../../lessons/REPRODUCE.md#L43-L72). The small source excerpts included here support the offline checks. A new build needs the clean pilot repository with its Git history. Set `TRM` to that checkout. Prepare its locked dependencies before offline replay. The checked runs used Cargo 1.99.0 nightly with the 15 August 2026 toolchain. Earlier routine combinations can produce unused-code warnings.

~~~bash
ROOT="$PWD"
CHECKS="$ROOT/review-r08/checks"
WORK=$(mktemp -d)
git -C "$TRM" rev-parse HEAD
cargo fetch --locked --manifest-path "$TRM/Cargo.toml"
python3 -B "$CHECKS/replay.py" --repo "$TRM" --cache "$WORK/cargo" > "$WORK/finder.json"
python3 -B "$CHECKS/verify.py" --fresh "$WORK/finder.json"
~~~

The program checks the clean pilot, reads the two historical revisions with Git, compiles only disposable copies and removes temporary fixture homes. The supplied cache and output remain with the operator. On a fresh build, compiler differences can change binary hashes. Every run must still bind its own binary. Source digests, test signals, labels and controls must match.

These are measurement diagnostics. No new proposal, model inference, teaching round, filing, approval or deployment occurred. The full controller, cost gates, independent authenticated review and subsequent deployment decision remain separate.
