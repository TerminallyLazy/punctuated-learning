# 9 · Implementation readiness

[Tree Ring Memory design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · Lines 151–286 only · 21 December 2026

**Changes required before the new study.** A developer following the current instructions must decide what the reader may see, how to freeze its inputs and what a failing test means. Several archived commands verify only the earlier build. These choices affect which results the team could trust.

| Independent role | Scope and completion |
|---|---|
| P · Implementation readiness | Read the assigned range and implementation readiness standard. Checked the proposed files, data flow, cases and decisions left to an implementer. |
| K · Codebase details | Read the same range and standard. Searched actual paths, commands and tests. Verified the named Git commit and tree and the change inventory of 14 additions and 13 modifications. |
| T · Style | Read only the assigned range with no separate standard. Checked operational meaning, argument names and sequence. |

All three reviewers received and confirmed access to the [67 inputs](review-evidence/linked-files.txt). No reviewers failed. The stage preserves the 25 individual ratings, including disagreement about the impact of the pruning language. Seven observations were rated blocker, 14 major and four nit. They overlap. The [consolidated review](consolidated_review_report.md) ranks the actions once.

## Implementation readiness

### P1 · Blocker — Pin the approved lesson for the entire comparison

**Lines 248–251, 256–258, 262.** The [handoff](lessons/experiments/handoff.py) lines 23–27 validates the latest head. [Quote selection](lessons/experiments/quote_reader.py) lines 122–144 compares reads within a request. A successor approved between turns can pass both checks. In `decide.py` bind each read to the condition, lesson ID, base, check and applicable host chosen in advance. Compare before dispatch and again on return. Withhold a mismatch, discard a late response and keep exposure information. Test a valid same-base successor between rotations and a stop during dispatch.

### P2 · Blocker — A blinded decision needs a separate input

**Lines 248–251, 257–262.** The plan puts the target in `case.json` and forbids the decision program from seeing it. File names alone leave the engineer to invent the boundary, the unique row key, the digest format and how to prove when the choices were final. A replaced log must not supply its own expected digest.

Define the three program interfaces and who creates each artifact. Give `decide.py` a projection of the case without the candidate. Give `measure.py` the operator’s previously frozen digest through a separate input. Require `score.py` to verify the chain before trusting either. Reject a changed target, duplicate rotation, modified log or decision collected after measurement began.

### P3 · Major — Map the three menus to actual evidence

**Lines 230–237, 248–249, 257–259.** [Selection](lessons/experiments/selection.py) lines 52–68 uses `inferred_project`, `finder` and `host`. [Boundary tests](lessons/experiments/boundary.py) lines 25–28 and 112–141 add four different keys. [Reader settings](lessons/live.py) provide one host. [Validation](lessons/experiments/recipient.py) lines 130–137 pins model use to 0.19.0. Specify each family’s key, measured host and mapping to the three assertions. Keep the older host as a separate control with direct lookup.

### P4 · Major — Keep a real failure visible

**Lines 249–251 and 259.** The [Finder fixture](Tree-Ring-Memory/scripts/repository_lessons/checks.py) lines 240–272 raises on unexpected link acceptance. [The runner](lessons/experiments/boundary.py) lines 144–172 can stop before the second repeat. [Scoring](lessons/experiments/score_selection.py) lines 16–22 expects a measured Boolean. Record confirmed acceptance twice as a failed assertion. A separate fixture with broken setup must remain unresolved.

### P5 · Major — Define abstention and gains

**Lines 248–251, 258–260 and 276.** The [selector](lessons/experiments/selection.py) lines 20–25 and 144–150 maps everything outside A/B/C to `None`. Reserve an explicit abstention token and retain invalid, withheld and suppressed outcomes separately. The [old scorer](lessons/experiments/score_selection.py) lines 75–103 can count three gains per proposal. Require all three choices in the condition to land in the measured failing set. Pair those yes/no results by proposal. Include multiple detectors, a gain confined to one order, an abstention, invalid output and a hold in the test cases.

### P6 · Major — The historical instructions pin the previous checkout

**Lines 226, 266–275.** The [recovery guide](lessons/REPRODUCE.md) lines 57–61 checks the original commit, tree and exact protocol bytes. The [measurement program](lessons/experiments/selection_oracle.py) lines 164–181 also pins its base. Distinguish historical commands from amended acceptance. The latter needs an explicit new commit, private fresh capture paths, a separate ledger and assertions about the new live handoff.

### P7 · Major — Prepare a caution before recording a failure

**Lines 205–206 and 226.** [Draft creation](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 183–186 leaves `guidance` empty when a test fails. [Core](Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) lines 145–149 and 314–325 rejects approval without guidance and forbids guidance on an inconclusive result. For a conclusive failure intended for approval, add a specific reviewed caution to the draft before filing. Verify the ID of the resulting entry. A previously filed claim needs a successor for any change.

### P8 · Nit — Preview the count

**Line 186.** [The CLI](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) line 446 returns `expired_payloads` and `applied`. [SQLite](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 501–518 counts eligible rows on preview. State that the operator sees a count.

## Codebase details

| ID and severity | Design lines | What the code does and what the plan needs |
|---|---|---|
| K1 · Blocker | 226, 266, 274–275 | [Coverage](lessons/experiments/coverage_trial.py) lines 67–79, [rehearsal](lessons/rehearse.py) line 145 and [timing](lessons/experiments/quote_timing.py) lines 30–32 and 142–145 require `3ad0746`. [Delivery](lessons/experiments/delivery_probe.py) lines 45–46 and 154–164 switches to that commit. Specify a separate amended test and make it verify the requested revision, binary, fresh ledger and evidence throughout. |
| K2 · Blocker | 249, 257–259 | [Checks](Tree-Ring-Memory/scripts/repository_lessons/checks.py) lines 27–29 and 263–272 and [the oracle](lessons/experiments/selection_oracle.py) lines 121–130 assume link refusal for every completed return. In `measure.py` isolate this assertion, complete both repeats and test a link-only failure with all other controls passing. |
| K3 · Blocker | 230, 235–237, 257–258 | [The single host input](lessons/live.py) at lines 62–83 and 177–190 must meet both [model and source requirements](lessons/experiments/recipient.py). Restrict model-facing plugin evidence to 0.19.0. A 0.10.1 record may be inspected directly on that host. Verify zero calls for a mismatched model read. |
| K4 · Blocker | 198 | The ordinary [host turn](Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) lines 35–54 recognizes a specific pre-contact failure or full success. Reply without Global proof raises and [capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) reports an inconclusive result. Use the [research instrument](lessons/experiments/intervention_host.py) lines 43–64 via [boundary](lessons/experiments/boundary.py) lines 126–137 for separate contact, active layer and receipt signals. |
| K5 · Major | 248, 256–258, 262 | [Validation](lessons/experiments/recipient.py) lines 120–129 and [selection](lessons/experiments/quote_reader.py) lines 100–124 and 141–143 permit a new valid head between calls. Test the frozen arm, key, ID, base and host against each read. An intervening successor must cause a hold before any new transmission. |
| K6 · Major | 248–251, 258–260 | The [old choices](lessons/experiments/selection.py) support A/B/C only. Explicitly represent abstention, invalid and withheld decisions. Replace [rotation-level pairing](lessons/experiments/score_selection.py) with the all-three proposal score, tested on mixed rotations. |
| K7 · Major | 247–251, 255–262 | [Collection](lessons/experiments/selection.py) lines 71–120 and [measurement](lessons/experiments/selection_oracle.py) lines 164–207 assume six edits, 54 decisions and a pinned base. Define new interfaces, fields, unique proposal / condition / rotation rows, order, exact digested bytes and error handling. Require numerical caps and their allocation before teaching. Match each blocked read to its retest and define the delay clock. |
| K8 · Major | 177, 205–206 | [Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 170–189 supplies no caution on failure. [Approval](Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) requires one. Add a failed-draft case and a successor test because guidance affects the ID. |
| K9 · Major | 208, 271–272 | [Checkout assessment](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) lines 208–217 allows `unchanged_inputs` with `--allow-unchanged`. Specify strict `scan` and `recall` for live use. The [normal watch list](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 51–54 now includes the writer. Recreate the old omission in the [disposable stress fixture](lessons/experiments/stress.py) lines 39–67 and 89–103. Compare strict and offline reads, then verify the expanded watch identifies the edit. |
| K10 · Blocker | 186 | [SQLite](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 145–148 and 501–517 hides expired payloads and previews only a count. Verify that count before and after cleanup. The reviewer rated the documented body preview impossible as written. |
| K11 · Nit | 226, 270 | [Documentation instructions](Tree-Ring-Memory/docs/AGENTS.md) lines 35–39 call for checking links and CLI help. Include both in verification of the two new operator edits. |

## Language and sequence

| ID and severity | Design lines | Consequence and repair |
|---|---|---|
| T1 · Major | 184, 207–208 | An empty response on a dirty tree can mean temporary mismatch. Verify the expected ID, `suspended` status, empty context and zero bytes on a fresh read, as in the [CLI tests](Tree-Ring-Memory/crates/tree-ring-memory-cli/tests/repository_lessons.rs) lines 428–437. Disable delivery if unconfirmed. |
| T2 · Major | 230, 237 | Two host roles can imply two settings. The [pinned reader](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) has one. For host evidence use `show` on the measured host. `ask` requires 0.19.0. Keep `plugin_0101` direct-only. |
| T3 · Major | 177, 205–206 | Move the caution for an actionable failed trial into step 2, before the [draft](Tree-Ring-Memory/scripts/repository_lessons/capture.py) becomes immutable. Leave inconclusive trials without guidance. |
| T4 · Major | 250, 259–260 | The [six historical edits](lessons/results/selection_summary.json) show gains by individual position and zero catches across all positions. A proposal gain means one condition catches it in all three positions and its comparator does not. Reverse those roles for a loss. |
| T5 · Nit | 186 | Use `prune` to count eligible bodies. `prune --apply` clears them. See [storage](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 501–518. |
| T6 · Nit | 171 | The [manifest](Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml) lines 19–25 exposes one `repository-lessons` flag. Require it for the companion and forward it to both dependency crates. |
