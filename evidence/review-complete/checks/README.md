# Evidence for the complete design review

The independent reviews used static evidence. These follow-up checks ran separately against the pinned code. They use synthetic observations, fresh scripted probes in disposable homes, Git fixtures, private stores and saved measurements. They cannot estimate incident rates. No personal memory, live ledger, trained model or candidate proposal was used.

[Review](../consolidated_review_report.md) · [Design](../design/2026-12-21-tree-ring-repository-lessons-design.md) · [Findings](../traceability.csv)

## Why the study stops at the restored base

The [ancestry probe](ancestry.py) creates a base B, a single child E with a changed file and a later child C with B’s exact files. The [design](../design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470) requires E’s result to be filed on E, then the successful result on the original B. [The operator instructions](../design/2026-12-21-tree-ring-repository-lessons-design.md#L269-L291) require `investigate` and a stop on error.

| Checkout for the success | Files match B | E in history | Pending read | Investigation |
|---|---|---|---|---|
| B, team store | Yes | No | Reversal, zero bytes | Refused |
| B, solo store | Yes | No | Reversal, zero bytes | Refused |
| C, control store | Yes | Yes | Reversal, zero bytes | Succeeded |

**The original B is the required study checkout.** It cannot contain its own child E in its ancestry. The CLI reported `both observed revisions must be in this checkout history`. In both study stores the head remained pending. The [Git check](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L222-L227) explains why comparing files alone would miss this failure.

In a separate diagnostic step on each synthetic store, the test called contrast approval directly. The [ledger](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L393-L410) accepted the live pair. The test checked the two exact IDs, revisions and opposite results. This isolates the conflict to the operator procedure. It grants no exception to the stop rule. The [29-call trace](ancestry.json) reproduced with a second build. No study case was opened.

## Which filing order can be charged?

The [filing probe](filing.py) rebuilt six fictional Writer examples with the [version 1 fixture builder](../../review-r07/checks/build_example.py#L52-L96). Each store must record E before B, so six sequences are possible. The two-visit instruction further requires both E filings before either B filing. That leaves four. Each store has one [filing charge](../../review-r07/checks/records.schema.json#L1556-L1570), spanning its first through last event.

| Order of the four filings | Overlap | Version 1 readers |
|---|---|---|
| Both E visits before either B visit, all four permutations | Yes | Both rejected all four |
| Solo E → solo B → team E → team B | No | Both rejected the order |
| **Team E → team B → solo E → solo B** | **No** | **Both accepted** |

The Python and JavaScript readers agreed on all [six examples](filing.json). In every rejection the first failed Python check was [serial charge order](../../review-r07/checks/read.py#L193-L202). It processes [team before solo](../../review-r07/checks/read.py#L360-L362). The fixture used four disjoint time slots, recomputed elapsed totals and seals, and set a sufficient preparation allowance in all six plans. The simulated milliseconds do not estimate real costs.

The overlap follows from order alone. When the second E filing finishes, neither store has filed B yet. Both private intervals must still be open. Changing their lengths cannot fix the overlap. Passing the accounting example leaves the separate Git investigation failure in place.

## What the ordinary reports preserve

The [saved probes](signals.json) cover two ordinary `continuity` and two ordinary `host` runs on `3ad0746`. The host was a0lite 0.19.0 using the scripted provider. Each trial was a draft. No draft was filed. The [signal check](signals.py) matches the literal report bytes to the proof, the proof bytes to the draft and the probe to the two scripts used by capture.

| Case | Fresh results | What the report retains | What cannot be independently recomputed |
|---|---|---|---|
| [Continuity 1](observations/1/continuity/report.json) · [2](observations/2/continuity/report.json) | Both reported `note_recalled` | `other_project_hidden` | Whether the intended note appeared, separately from the result label |
| [Host 1](observations/1/host/report.json) · [2](observations/2/host/report.json) | Both reported `turn_delivered` | Version, host revision and one scripted call | The active Global layer and receipt as separate observed signals |

In the [archived trials](../../lessons/results/replay.json), all 21 continuity observations have the same control. Twenty recalled the note and one missed it. None of the 12 host rows includes both separate activation fields. The [ordinary host check](../../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py#L47-L54) does assert both before reporting success. Missing raw fields limit retrospective verification. They do not show that those checks failed. The [research host](../../lessons/experiments/intervention_host.py#L43-L64) shows how to preserve the signals without storing a conversation.

## Which result is current?

**A stale predecessor is refused. A later filing with the updated predecessor can still promote an older measurement.** This difference matters when one operator has two valid drafts in hand.

The [chronology probe](chronology.py) ran the real CLI with a single fixture revision, a fixed check and a fixed probe. All measurements in each pair were taken after a confirmed stop. Only filing order changed relative to observation order. In each run the operator first attempted to file the second draft against the original suspended ID. The ledger refused and kept the first approval usable. The operator then made a filing copy pointing to the intervening ID. The proof and observation time stayed unchanged.

| Measured first → last | Filed first → last | Requested historical contrast | What became current |
|---|---|---|---|
| Failure → success | Success → failure | Refused | **Earlier failure** after ordinary approval |
| Success → failure | Failure → success | Refused | **Earlier success** after ordinary approval |
| Failure → success | Failure → success | Accepted | Later success with the earlier failure as evidence |

In each case, the second filing first withheld guidance as `pending_review`. The operator approved it explicitly. All three calls to `investigate` reported `reversed`. That result identifies a difference between consecutive filings. The [contrast rule](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358) also checks observation order. The [adjacent comparison](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L221-L245) does not. The [58-call result](chronology.json) repeated exactly. A late submission with its original stale ID did **not** supersede anything. The operator’s decision to change the predecessor and approve the filing was essential.

## What can the operator confirm?

The [containment probe](containment.py) performed 62 CLI invocations per run across five disposable stores. Each invocation started a new process. The [saved results](containment.json) matched on repeat. The test uses Git identity fixtures. It does not start a0lite.

| Case | Observed result | Consequence |
|---|---|---|
| Expired entry before pruning | `expired`, zero bytes, suspension refused | The procedure cannot obtain `suspended`. |
| Expired entry after pruning | Same result | Removing the body does not unblock the procedure. |
| Withdrawn series | `withdrawn`, zero bytes, suspension refused | The marker remains the required predecessor. |
| Expiry between stop and confirmation | The stop returned `suspended`. The next process read `expired`. The retry failed. | A submission predating the stop was still rejected. The durable cutoff survived even though confirmation could no longer see the suspension. |
| Missing host checkout | Supplying the unavailable host failed before the stop. Restoring the fixture returned `ready`. | Omitting the missing host for the stop and its diagnostic read returned `suspended` with zero bytes. The same ID stayed suspended after host restoration. |

The first three cases used backdated or withdrawn test data. A synthetic successor naming each retained marker could be filed, then explicitly approved. This demonstrates what the ledger permits. It does not authorize the operator to proceed past an unconfirmed stop. The expiry-during-confirmation test used a record six seconds from expiry and waited for that boundary without changing the system clock. The missing-host test renamed a temporary directory. It kept the repository and store available. Host-free containment conveys no permission to release host-dependent content.

The [existing deadline exercise](../../review-r345/checks/check_deadlines.py) also reproduced the [saved observations](../../review-r345/checks/deadlines.json) byte for byte. An operator could extend the day counts on a new entry with the same proof. The original deadlines therefore need an independent check.

## Can a disputed source reappear?

In [two separate stores](dispute.json), a successful B cited a failed A. A simulated operator judged A unreliable. The operator suspended B, verified zero bytes and approved a fresh C alone. The [56-call probe](dispute.py) then explicitly requested a comparison on a later successful D.

| Requested historical source for D | Retrieved on a fresh read |
|---|---|
| The disputed A | D with A |
| A different eligible failure F | D with F |

Both A and F predated the cutoff. Neither returned automatically. The [cutoff check](../../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L400-L410) applies to the new head. The [comparison check](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358) evaluates the earlier source separately. The CLI has no field for this operator assessment of A. Preserve incident evidence across later selections and refilings. A blanket ban on older evidence would also discard the eligible F.

## Which host supplied the evidence?

The [attribution check](attribution.py) groups the 0.10.1 and 0.19.0 variants of the [archived experiment](../../lessons/results/interventions.json) by Tree Ring revision, binary, error handler and compatibility setting. Both repeats agreed in each configuration. In eight matched pairs the older host always replied. The conjunction of both replies therefore agreed with the 0.19.0 reply in all eight. Four of the eight pairs differed in Global proof across hosts. Treat these as deliberately selected configurations.

The [second part of the check](attribution.json) enumerates nine hypothetical combinations of three states per host. Two show a different verdict for “both replied” and “0.19.0 replied”. In one example, the old host stops before provider contact. The new host replies without Global proof. All three menu tests fail. The same three tests fail if neither host replies. The menu alone cannot distinguish the two cases. Keep per-host signals for attribution. Those two cases are logical examples. Their frequency in practice is unknown.

## What can the probes establish?

The [edge cases](edges.py) exercise the original functions with synthetic inputs. [Saved results](edges.json) cover two distinct checks.

- **Receipt identity.** With simulated host modules, a scripted reply and the Global layer active, both probes reported success for a file containing only `{` and for an unrelated JSON document. Both stopped on a missing file with Global active, or an unrelated file with Global inactive. The functions test presence. The [activation protocol](../../Tree-Ring-Memory/docs/protocol/harness-activation.md#L80-L101) requires more evidence. This test says nothing about the validity of the four real fixture runs above or the host’s internal verifier.
- **Finder setup.** With a passing base, two regular status passes, no prepared startup fixture and two link acceptances, the [Finder classifier](../../review-r08/checks/finder.py#L153-L200) marked the six-slot record unresolved. It retained the confirmed link failure and release hold and awarded no catch. Omitting the two unprepared slots made the same function reject the record. For an exact storage refusal the regular startup verdict was fail and the link verdict was pass. This example uses normalized slots. A missing slot carries no test execution.

## What do the draft and the reader actually say?

The [format checks](formats.py) used the pilot’s capture module, its default JSON decoder and the [strict decoder from the runnable project](../references/punctuated/contracts.py#L37-L45). The duplicate-field test substitutes a synthetic command response. The normal decoder keeps the last `lesson` value. The strict decoder rejects the duplicate and accepts the normal control.

The actual [draft helper](../../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L171-L190) wrote `"why": null` for unknown cause. Two serializations, with the member present as null or absent, gave different file hashes. The same CLI and proof produced the same ledger ID on retry. Both left the filing pending. [Saved format results](formats.json).

The [selector probe](study.py) passed synthetic data through the existing prompt renderer and extractor. For a pair, the prompt included the current explanation and choice C. Choosing C returned zero quotes. A and B each returned two. The single-current control returned one C quote. This checked rendering and extraction without sending a prompt to a model.

## Could two operators choose different work?

The [study fixture](study.json) contains two fictional proposals with opposite creation and arrival orders. Both are assumed unfamiliar. With creation order, P17 is next. With arrival order, P18 is next. The [original R07 generator](../../review-r07/checks/build_example.py) produced a separate version 1 example for each selection. Both had the same sealed teaching inputs and the same prior exclusion. Both [Python](../../review-r07/checks/read.py#L420-L439) and [JavaScript](../../review-r07/checks/read.mjs) accepted each example.

This checks what the version 1 records establish. It does not test a completed transfer controller. An operator still needs a fixed source, order, tie-breaker, familiarity rule and base relationship before selecting unfamiliar work.

The accounting example also separates menu assertions from host actions. There are four teaching stages and two candidate-measurement stages, each with two repeats and three assertions. The totals are 24 and 12 assertion executions. Computing those assertions from one turn per host takes 16 and 8 turns. Running separate reply and activation turns takes 32 and 16. These alternative plans illustrate the range of possible work. The study needs to define which signals share a run.

## Reproduce the checks

Use a clean copy of this packet. Commands below start in the extracted root on Unix with Git, Bash and Python 3.12. The cross-language check used Node.js 24. The saved pilot behavior is specific to commit `3ad0746213952b8d98fb5f0e093b47f9cb843025`.

The first set reuses the supplied fixtures, source and logs. No compiler or model is needed.

```bash
set -euo pipefail
umask 077
R=review-complete/checks
python3 -I -B "$R/attribution.py" | cmp - "$R/attribution.json"
python3 -I -B "$R/signals.py" | cmp - "$R/signals.json"
python3 -I -B "$R/study.py" --node | cmp - "$R/study.json"
python3 -I -B "$R/filing.py" --node | cmp - "$R/filing.json"
python3 -I -B "$R/edges.py" | cmp - "$R/edges.json"
python3 -I -B "$R/formats.py"
```

To repeat the CLI probes, set `TRM` to the absolute path of the [recovered Tree Ring Git checkout](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion). Use a trusted Linux toolchain and cached locked dependencies. The review used Rust `nightly-2026-08-15` on x86-64. The prompt, menu and fixture checks compare normalized outputs. Absolute paths, timestamps and ephemeral trial IDs stay in temporary directories.

```bash
set -euo pipefail
umask 077
R=review-complete/checks
RUN="$(mktemp -d)"
RUN="$(cd "$RUN" && pwd -P)"
git clone --quiet --no-tags --no-local --no-checkout "$TRM" "$RUN/source"
(
  cd "$RUN/source"
  git -c core.hooksPath=/dev/null switch --quiet --detach 3ad0746213952b8d98fb5f0e093b47f9cb843025
  test "$(git rev-parse HEAD^{tree})" = e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527
  test -z "$(git status --porcelain)"
  export CARGO_TARGET_DIR="$RUN/target" CARGO_BUILD_JOBS=2
  export CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
  cargo build --locked --offline -p tree-ring-memory-cli --features repository-lessons --bin tree-ring-lessons
  test -z "$(git status --porcelain)"
)
CLI="$RUN/target/debug/tree-ring-lessons"
for test in ancestry containment chronology dispute formats; do
  python3 -I -B "$R/$test.py" "$CLI" | cmp - "$R/$test.json"
done
```

The script leaves the cloned source and build outputs in `$RUN`. Each probe creates and discards its own fixture. The earlier [deadline test](../../review-r345/checks/README.md#r04--can-old-proof-acquire-new-dates) checks its original binary digest and is kept separate. A different compiler can produce a different binary.

### Repeat the ordinary captures

Keep `$RUN` from the build above. Set `Q` and `HOST` as in the [a0lite preparation instructions](../../review-r12/lesson-transfer/README.md#prepare-the-subject). The following uses a disposable host home, the unmodified source and no store. It checks a real scripted turn and requires no model file. The script compares normalized signals. The timestamps and receipt digests in a fresh run will differ.

```bash
set -euo pipefail
umask 077
R=review-complete/checks
test "$(git -C "$HOST" rev-parse HEAD)" = aa2de23cd864334f21992e3c3800eb288ee7d34a
test -z "$(git -C "$HOST" status --porcelain)"
test -z "$(git -C "$RUN/source" status --porcelain)"
export CARGO_TARGET_DIR="$RUN/target" CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=2
OBS="$(mktemp -d "$RUN/captures.XXXXXXXX")"
for n in 1 2; do
  for kind in continuity host; do
    extra=()
    if [ "$kind" = host ]; then extra=(--a0lite "$HOST"); fi
    "$Q" -B "$RUN/source/scripts/repository_lessons/capture.py" \
      --repo "$RUN/source" --case "$kind" --by fixture --out "$OBS/$n-$kind" "${extra[@]}"
    mkdir -p "$OBS/$n"
    cp -R "$OBS/$n-$kind/$kind" "$OBS/$n/$kind"
  done
done
python3 -I -B "$R/signals.py" --observations "$OBS" | cmp - "$R/signals.json"
test -z "$(git -C "$HOST" status --porcelain)"
test -z "$(git -C "$RUN/source" status --porcelain)"
```
