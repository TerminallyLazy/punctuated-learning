# 7 · Feature design critique

[Tree Ring Memory design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · Lines 1–150 only · 21 December 2026

**A check already running when a stop is ordered can finish after it.** The recorder dates the result at the end. The local operator must discard overlapping work and start a fresh capture after confirming the stop. The sequence needs to be hard to misread at the point where a team investigation starts.

Three fresh reviewers completed one independent pass each. D reviewed the design and S reviewed the structure against the feature specification standard. F reviewed style and factual precision without a separate standard. All three confirmed their scope and access to the [67 listed inputs](review-evidence/linked-files.txt). They reported 19 observations, 11 major and 8 minor. No reviewers failed. The feature critique stands on its own, so some limits may also appear in the implementation plan.

## Design risks

### D1 · Major — Recovery needs a start boundary

Lines 14, 30 and 98–104. [Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 217–251 and 267–280 selects the predecessor before testing and stamps `observed_at` after testing. The [research runner](lessons/experiments/boundary.py) lines 144–190 also stamps at the end. [SQLite](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 307–315, 357–374 and 400–402 keeps the same ID at suspension and checks the recorded time. A pre-stop result could therefore be stamped after the cutoff. This is a timing analysis. No approval bypass was attempted.

Carry the [operator rule](lessons/operator.md#stop-advice-before-a-risky-recheck) into the design. Cancel or discard every overlapping capture. Start a new run after confirming suspension. Include an overlap in the recovery test. An enforced guarantee would need evidence of when the run began or which stop it observed.

### D2 · Major — Temporary homes isolate test data only

Lines 64–71, 86, 92 and 104. [Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 193–224 builds and runs checked-out code. [Host tests](Tree-Ring-Memory/scripts/repository_lessons/checks.py) lines 274–301 load plugins under the operator’s account. [Store permissions](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs) cannot isolate other software running under the same account. Specify reviewed, idle code and tools on a private account as required by the [recovery guide](lessons/REPRODUCE.md). Exclude untrusted revisions or use a separate disposable environment without live ledger access.

### D3 · Major — One large ledger can break unrelated capture

Lines 68–70, 83–88 and 135. The [listing limits](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) at lines 67–69 and 433–474 count retained markers even after pruning. [Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 266–280 calls `scan` before a single requested check. At 257 series this can prevent unrelated rechecks. At 513 entries one lesson’s history becomes unavailable. Use the [existing per-key lookup](lessons/experiments/boundary.py) at lines 242–248 for the predecessor and qualify history availability. Adding pagination would require rules for a changing ledger.

### D4 · Major — The historical citation could mislead the next teammate

Lines 28, 77, 84, 110 and 121. The [rehearsal](lessons/results/rehearsal.json) lines 23–31 cites PR 74 for the controlled `Willow_A` failure, while lines 53–63 cite the actual experiment for the restored result. The [boundary runner](lessons/experiments/boundary.py) lines 29–38 and 206–212 and [trial writer](Tree-Ring-Memory/scripts/repository_lessons/capture.py) lines 171–180 can default to a catalog reference. Require the operator to identify the measured run and its report. Keep background PRs separate. Annotate this example in the new document and leave the archive intact.

### D5 · Major — The diagram omits the featured route

Lines 12, 68–71, 97, 108–111 and 121. [Search](lessons/experiments/route.py) lines 29–40 cannot find `writer_boundaries` among the ten public cards. The [separate runner](lessons/experiments/boundary.py) supplies this exact key. Show both entry routes and a direct read such as `show writer_boundaries --time current --field why`. [Model validation](lessons/experiments/recipient.py) lines 130–137 requires a0lite 0.19.0 even for local questions. The [0.10.1 case](lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) permits only direct inspection on its matching host.

### D6 · Nit — An exact quote can still miss the question

Lines 31, 110–111 and 121. On [36 supported requests](lessons/results/quotation_summary.json) the selector chose the requested field 22 times, another field three times and declined 11 times. Explain this risk and prefer `show --field` for a decision that requires a particular fact.

## Structure and procedure

| ID and severity | Design lines | Problem and repair |
|---|---|---|
| S1 · Major | 98, 113–119 | The team procedure jumps from predictions to testing. Put a stop and fresh read before a risky investigation. Disable delivery on failed confirmation. See the [team instructions](lessons/team_round.md#how-to-run-the-next-round-with-a-team) and [operator guide](lessons/operator.md#stop-advice-before-a-risky-recheck). |
| S2 · Major | 70, 135 | The full-history promise exceeds the [documented limits](lessons/operator.md#data-contract-and-limits). Put 256 series, 512 entries per key, whole-list rejection and continued exact-key recall beside the interface. |
| S3 · Nit | 4–6, 14 | The [original brief](lessons/concepts_brief.md) still requests an authority decision at line 92. Label it historical and keep the dated decision in the design. |

The structural reviewer checked the three tables, heading sequence, diagram and all 36 links in the feature section, including both section anchors.

## Language that changes what a reader might do

| ID and severity | Design lines | Finding and precise edit |
|---|---|---|
| F1 · Major | 98, 100 | [Write replies](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) at lines 345–346 and 434–441 omit context. Demonstrate a fresh `recall --lesson KEY` after each write. Confirm `suspended` after the stop and `pending_review` for a valid new attempt on the tested checkout. In both cases require empty context and zero usable bytes. |
| F2 · Major | 131 | The [replay](lessons/results/replay.json) withheld nine changed and 44 stable outcomes for recheck, allowing 67 stable results. Only measurement establishes an outcome change. |
| F3 · Major | 22 | Separate [answer accuracy](lessons/results/comparison.json) from [first-test choices](lessons/data/selection_plan.md). The second study supplied a key and varied current records. It never tested whether the pair’s benefit transferred. Revised and absent records each gave [5 catches in 18 choices](lessons/results/selection_summary.json). |
| F4 · Major | 111 | [Final validation](lessons/experiments/quote_reader.py) lines 141–150 can suppress a response if it sees the stop. It cannot guarantee suppression after that check or retrieve [evidence already received](lessons/results/quote_inflight.json). |
| F5 · Nit | 4–6, 14, 143 | The [brief](lessons/concepts_brief.md) and [verification record](lessons/verification.md) predate the decision. Identify line 14 as the later governing decision. |
| F6 · Nit | 92, 96 | The [live reader](lessons/experiments/recipient.py) requires `ready`. The offline override admits `unchanged_inputs` in the companion. Specify a clean descendant and matching host in the [revision example](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) at lines 188–218. |
| F7 · Nit | 77, 104 | Move the [external dependency check](lessons/operator.md#data-contract-and-limits) into approval. Verify relevant service state and dependency versions separately. |
| F8 · Nit | 108 | The [routing denominator](lessons/results/routing-ten.json) is 40 questions across ten lessons. Words suggested the intended lesson 29 times, MiniLM 21 and combined ranking 27. |
| F9 · Nit | 121 | Name the destination. The [post-stop request](lessons/results/rehearsal.json) sent zero evidence bytes to the model and made zero model calls. |
| F10 · Nit | 135 | [History](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) at lines 459–473 is operator-only and rejects requests over 512 entries. Remove the unbounded promise. |
