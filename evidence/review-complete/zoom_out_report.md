# Stage 5 · Initial architecture review

Two independent reviewers read [all 621 lines](design/2026-12-21-tree-ring-repository-lessons-design.md#L1-L621). Both identified a recovery path that can stall and a risk of attributing old-host results to the new host. The inventive review also identified an unnecessary dependency on an available host during a stop.

[Assigned inputs](context.txt) · [Input digests](inputs.sha256) · [Reviewed design](design/2026-12-21-tree-ring-repository-lessons-design.md)

## Architecture · `egm-zoom-out`

The objective and motivation are clear. The separate, opt-in ledger fits Tree Ring’s local-first design.

### Z01 · Major · Recovery can demand an impossible suspension

**Design lines** [123–125](design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125), [217](design/2026-12-21-tree-ring-repository-lessons-design.md#L217), [242](design/2026-12-21-tree-ring-repository-lessons-design.md#L242), [247](design/2026-12-21-tree-ring-repository-lessons-design.md#L247), [258–264](design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264), [597–598](design/2026-12-21-tree-ring-repository-lessons-design.md#L597-L598)

Step 4 requires a confirmed `suspended` result for every existing head before a risky recheck. An expired or withdrawn head still has an ID, but the store returns no entry, even before an expired body is pruned. Suspension requires that entry. Retrying cannot satisfy the procedure. This can also strand an incident if a previously suspended entry expires while work is paused.

Use the existing distinction between a retained attempt and a marker. Require confirmed suspension for retained attempts. For a verified expired or withdrawn marker, keep delivery closed, reconcile the marker and any existing cutoff against the incident record, then permit only a fresh authorized measurement naming that marker. An unexpected disappearance or unverifiable stop stays closed. Test a risky recheck starting from each marker and a restart after a suspended body expires.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [126–148](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L126-L148), [299–316](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L299-L316), [353–356](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L356), [476–507](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L476-L507) · CLI [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [188–225](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L188-L225)

### Z02 · Major · The Plugin menu and the evidence have different host scopes

**Design lines** [81](design/2026-12-21-tree-ring-repository-lessons-design.md#L81), [334](design/2026-12-21-tree-ring-repository-lessons-design.md#L334), [377–381](design/2026-12-21-tree-ring-repository-lessons-design.md#L377-L381), [390–394](design/2026-12-21-tree-ring-repository-lessons-design.md#L390-L394), [409–411](design/2026-12-21-tree-ring-repository-lessons-design.md#L409-L411), [470](design/2026-12-21-tree-ring-repository-lessons-design.md#L470)

The Plugin menu includes an old-host result and a reply assertion spanning both hosts. The draft instruction requires every fixed test ID and verdict in the observation. The same design limits `plugin_0190` to its own measurement and forbids sending `plugin_0101` to the model. Each quoted observation has only one host field. Following the generic draft instruction can put an old-host result under a 0.19.0 attribution, even when eligibility relied on the new host.

Keep the three menu descriptions and both hosts’ measurements for independent scoring. For the model-facing observation, reuse the existing per-host reply and Global-proof facts, explicitly scoped to 0.19.0. Check the final excerpt on a mixed-host case where the new host fails and the old host passes, as well as the existing old-host-only rejection.

**Evidence** · [boundary.py](../lessons/experiments/boundary.py) [70–88](../lessons/experiments/boundary.py#L70-L88), [125–141](../lessons/experiments/boundary.py#L125-L141) · [profile.json](../review-r09/checks/profile.json) [21–25](../review-r09/checks/profile.json#L21-L25) · [contract.md](../review-r09/checks/contract.md) [47–50](../review-r09/checks/contract.md#L47-L50) · R13 [README.md](../review-r13/checks/README.md) [36–39](../review-r13/checks/README.md#L36-L39)

### Z03 · Nit · Reuse one amended acceptance suite

**Design lines** [357–367](design/2026-12-21-tree-ring-repository-lessons-design.md#L357-L367), [574–591](design/2026-12-21-tree-ring-repository-lessons-design.md#L574-L591)

The proposed file inventory calls for creating `lesson-transfer/test_amended.py`, while the executable instructions already use a driver that accepts a separately reviewed candidate. That driver imports sibling modules, and its handoff suite expects a particular predecessor helper. A second standalone copy could drift from the actual acceptance commands or fail to run.

Identify the existing suite as the acceptance implementation and document any required adaptation in one place. Keep the study commands separate. Call out the reference suite’s dependence on its module layout, helper interface and pinned test inventory.

**Evidence** · R12 [README.md](../review-r12/lesson-transfer/README.md) [51–67](../review-r12/lesson-transfer/README.md#L51-L67) · [test_amended.py](../review-r12/lesson-transfer/test_amended.py) [16–38](../review-r12/lesson-transfer/test_amended.py#L16-L38), [324–348](../review-r12/lesson-transfer/test_amended.py#L324-L348) · [handoff_cases.py](../review-r12/lesson-transfer/handoff_cases.py) [33–42](../review-r12/lesson-transfer/handoff_cases.py#L33-L42) · [compatibility.py](../review-r12/lesson-transfer/compatibility.py) [60–71](../review-r12/lesson-transfer/compatibility.py#L60-L71)

### Z04 · Nit · Reject duplicate fields at the shared response boundary

**Design lines** [235–247](design/2026-12-21-tree-ring-repository-lessons-design.md#L235-L247), [326](design/2026-12-21-tree-ring-repository-lessons-design.md#L326), [595](design/2026-12-21-tree-ring-repository-lessons-design.md#L595)

The plan calls `Reader.run` and validates its returned object. The current decoder has already discarded duplicate names by then. The acceptance observer deliberately prepends a conflicting `lesson` field that the default decoder silently overwrites. Specify strict decoding once at the amended reader boundary so every consumer of its parsed response benefits. The standard-library pattern already exists locally and needs no cross-project dependency.

**Evidence** · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [78–94](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L78-L94) · [observe_runner.py](../review-r12/lesson-transfer/observe_runner.py) [99–101](../review-r12/lesson-transfer/observe_runner.py#L99-L101) · Punctuated Learning [contracts.py](references/punctuated/contracts.py) [37–45](references/punctuated/contracts.py#L37-L45)

### Z05 · Nit · Keep draft and provenance mechanics behind existing interfaces

**Design lines** [362–365](design/2026-12-21-tree-ring-repository-lessons-design.md#L362-L365), [411](design/2026-12-21-tree-ring-repository-lessons-design.md#L411), [475–481](design/2026-12-21-tree-ring-repository-lessons-design.md#L475-L481)

The design specifies individual global registry mutations and cleanup while leaving useful existing verification routines unnamed. State the draft’s required inputs, outputs and isolation boundary. Use the existing registration pattern in one study adapter. For provenance, adapt the existing observation-ID reconstruction and historical Git checks, with the Rust serializer as the authority. Preserve the new requirements to hash original bytes, verify the assigned store and recompute raw outcomes. The archive’s reserialization and fixed demonstration identities cannot establish those facts.

**Evidence** · [boundary.py](../lessons/experiments/boundary.py) [193–212](../lessons/experiments/boundary.py#L193-L212) · [capture.py](../lessons/experiments/capture.py) [129–190](../lessons/experiments/capture.py#L129-L190) · [proof_archive.py](../lessons/experiments/proof_archive.py) [23–55](../lessons/experiments/proof_archive.py#L23-L55), [74–98](../lessons/experiments/proof_archive.py#L74-L98), [118–150](../lessons/experiments/proof_archive.py#L118-L150) · [test_amended.py](../review-r12/lesson-transfer/test_amended.py) [223–258](../review-r12/lesson-transfer/test_amended.py#L223-L258) · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [167–204](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L167-L204)

## Inventive catalyst · `egm-inventive-catalyst`

### I01 · Major · Containment and recovery depend on a retained evidence body

**Design lines** [123–125](design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L125), [217](design/2026-12-21-tree-ring-repository-lessons-design.md#L217), [242](design/2026-12-21-tree-ring-repository-lessons-design.md#L242), [258–264](design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264)

**False compromise.** The procedure requires `suspended` for every existing head before a risky retest. Expired and withdrawn heads remain valid predecessors, yet neither can reach that status. SQLite returns no entry for either, even before pruning an expired body, and `suspend` requires a retained entry. Expiry also takes precedence over suspension. A head that expires between suspension and confirmation can stall recovery indefinitely.

**Proposed resolution.** Separate verification of a durable stop from access to the evidence body. Define a terminal-marker branch that verifies the exact store, key, ID, state and zero bytes. Where an incident requires a new cutoff, advance and verify it transactionally against that marker without restoring evidence or withdrawing the whole history. Require a fresh measurement after confirmation and explicit approval. Test expiry before suspension, expiry during confirmation, pruning, withdrawal and a competing successor.

**Secondary liabilities.** A separate cutoff operation needs retry and clock-rollback rules, an operator receipt and tests for races with pruning and recording. It must prevent an expired but unpruned body from becoming usable after a clock correction.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [132–148](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L132-L148), [353–356](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L356) · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [329–343](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L329-L343)

### I02 · Major · A missing a0lite checkout can prevent containment

**Design lines** [233](design/2026-12-21-tree-ring-repository-lessons-design.md#L233), [258–264](design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264), [597](design/2026-12-21-tree-ring-repository-lessons-design.md#L597)

**False compromise.** The stop instructions carry the common host option into suspension and confirmation. If the a0lite checkout disappears, the CLI opens the supplied host before opening the ledger and fails before issuing the stop. This makes the unavailable dependency a prerequisite for containing its own failure. The operator can pause delivery, but the documented route cannot persist the stop while the host is absent.

**Proposed resolution.** Extract the stop procedure from host validation. Use the verified Tree Ring checkout and private store, omit `--a0lite` for `suspend` and the confirming zero-byte `recall`, and require the exact `suspended` result. The existing CLI already supports this path. Restore the host requirement for measurement, approval and delivery. Exercise host disappearance, restart and restoration in the containment test.

**Secondary liabilities.** Operators must maintain distinct command options for containment and delivery. Tests must reject `missing_host` as stop confirmation and prove host-free access cannot release plugin evidence.

**Evidence** · CLI [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [190–195](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L190-L195), [290–325](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L290-L325), [434–441](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L434-L441) · [checkout.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) [57–69](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L57-L69)

### I03 · Nit · Plugin evidence and study scoring use different predicates

**Design lines** [334](design/2026-12-21-tree-ring-repository-lessons-design.md#L334), [377–381](design/2026-12-21-tree-ring-repository-lessons-design.md#L377-L381), [390](design/2026-12-21-tree-ring-repository-lessons-design.md#L390), [409–411](design/2026-12-21-tree-ring-repository-lessons-design.md#L409-L411)

**False compromise.** The draft rule asks for each menu test ID and its verdict. For Plugin, `old` measures 0.10.1 and `reply` combines both hosts, while the model-facing trial is attributed solely to 0.19.0. The original per-host probe uses `reply` and `proof`. The combined menu derives different predicates. Copying the menu verdicts into that trial could attribute an old-host failure to the new host or disclose old-host results through the new key.

**Proposed resolution.** Separate the per-host evidence from the scoring menu. Specify exactly how the 0.19.0 reply and proof signals populate the reviewed observation and `derived_from`. Keep both hosts’ raw signals and the three combined menu verdicts in the private controls. Test a successful 0.19.0 reply alongside a failed 0.10.1 reply and a failed 0.19.0 proof.

**Secondary liabilities.** The controller and scorer must maintain and independently check the mapping between host-specific signals and menu assertions. The model receives less diagnostic detail about the other host.

**Evidence** · [boundary.py](../lessons/experiments/boundary.py) [70–88](../lessons/experiments/boundary.py#L70-L88), [125–141](../lessons/experiments/boundary.py#L125-L141) · [selection_oracle.py](../lessons/experiments/selection_oracle.py) [131–140](../lessons/experiments/selection_oracle.py#L131-L140)

## Scope of the review

Both reviewers read their assigned personas, the full design and the context inventory. The architecture reviewer read the zoom-out standard, checked access to all 101 listed inputs, checked the listed research digests and inspected the bundle head. The reviewer searched Tree Ring, the lesson experiments and the Punctuated Learning source and tests for reusable components. Some prototype checks appeared only through their contracts in the reading list. No complete transfer controller was found in the permitted search.

The inventive reviewer consulted the brief, operating guidance, pilot verification, repository contracts, ledger, CLI, capture and reader code, study contracts, schemas and fixtures. Both reviews were static. The reports preserve separate ratings where the two readers overlap.
