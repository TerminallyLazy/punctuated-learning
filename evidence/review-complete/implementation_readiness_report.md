# Stage 9 · Implementation readiness

**Revise before implementation.** The required investigation stops on the restored base. Some retained markers cannot be suspended. The two planned checkout visits also conflict with serial charges for the two stores.

Three reviewers independently inspected the [implementation plan, lines 180–621](design/2026-12-21-tree-ring-repository-lessons-design.md#L180-L621) with the [101-file context](context.txt). Their ratings remain separate here. A shared issue can carry different ratings. The [consolidated report](consolidated_review_report.md) links each observation to one proposed action. The [follow-up checks](checks/README.md) were run separately after the relevant reviewer observations.

## Implementation readiness · `egm-implementation-readiness`

### P01 · Blocker · The two checkout visits cannot be charged as written

**Design lines** [467–470](design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470), [506–513](design/2026-12-21-tree-ring-repository-lessons-design.md#L506-L513), [544](design/2026-12-21-tree-ring-repository-lessons-design.md#L544), [556](design/2026-12-21-tree-ring-repository-lessons-design.md#L556)

Each store gets one `filing_cost` with one start and finish. Both E filings must finish before either B filing. The two intervals must therefore overlap, but the charge record requires serial work and elapsed time for the full interval.

Keep version 1 by completing the team’s E→B visit, then the solo E→B visit. Restore B even on error. Record physical times, require disjoint charges and verify the costs after a stop between stores.

**Evidence** · [records.schema.json](../review-r07/checks/records.schema.json) [45–150](../review-r07/checks/records.schema.json#L45-L150), [1556–1570](../review-r07/checks/records.schema.json#L1556-L1570) · [contract.md](../review-r07/checks/contract.md) [46](../review-r07/checks/contract.md#L46), [90–97](../review-r07/checks/contract.md#L90-L97)

### P02 · Major · The acceptance harness calls an undocumented runner interface

**Design lines** [235–247](design/2026-12-21-tree-ring-repository-lessons-design.md#L235-L247), [367](design/2026-12-21-tree-ring-repository-lessons-design.md#L367), [574–584](design/2026-12-21-tree-ring-repository-lessons-design.md#L574-L584), [594–595](design/2026-12-21-tree-ring-repository-lessons-design.md#L594-L595), [602](design/2026-12-21-tree-ring-repository-lessons-design.md#L602)

The prose permits inline lookup. The handoff helper calls `capture.predecessor(reader, key)` and expects `(id_or_none, status)`. The observer recognizes specific exceptions and message fragments. Ordinary `json.loads` discards duplicate keys before a later shape check can detect them.

Specify the callable, argument and return order, duplicate-aware decoding and errors. Inject malformed data at both reads and run the Writer handoff against that same implementation.

**Evidence** · [handoff_cases.py](../review-r12/lesson-transfer/handoff_cases.py) [39–42](../review-r12/lesson-transfer/handoff_cases.py#L39-L42) · [observe_runner.py](../review-r12/lesson-transfer/observe_runner.py) [127–140](../review-r12/lesson-transfer/observe_runner.py#L127-L140) · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [78–94](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L78-L94)

### P03 · Major · The example commands bypass the new acceptance entry point

**Design lines** [357–369](design/2026-12-21-tree-ring-repository-lessons-design.md#L357-L369), [574–587](design/2026-12-21-tree-ring-repository-lessons-design.md#L574-L587)

The creation list names `lesson-transfer/test_amended.py`. The setup guide points `D` at the archived R12 suite even for another candidate. The five commands run a driver that imports and fingerprints its own sibling helpers.

Choose the archived suite or an explicit new entry point. For a new driver, name each helper path and identity check. Run that path in acceptance and identify all executed dependencies in each result.

**Evidence** · [README.md](../review-r12/lesson-transfer/README.md) [41](../review-r12/lesson-transfer/README.md#L41), [53–67](../review-r12/lesson-transfer/README.md#L53-L67) · [test_amended.py](../review-r12/lesson-transfer/test_amended.py) [16–31](../review-r12/lesson-transfer/test_amended.py#L16-L31), [324–355](../review-r12/lesson-transfer/test_amended.py#L324-L355)

### P04 · Major · The independent meter and register have no write protocol

**Design lines** [353](design/2026-12-21-tree-ring-repository-lessons-design.md#L353), [366](design/2026-12-21-tree-ring-repository-lessons-design.md#L366), [506](design/2026-12-21-tree-ring-repository-lessons-design.md#L506), [525–536](design/2026-12-21-tree-ring-repository-lessons-design.md#L525-L536), [540–548](design/2026-12-21-tree-ring-repository-lessons-design.md#L540-L548), [558](design/2026-12-21-tree-ring-repository-lessons-design.md#L558)

The four `report.py` commands enroll and close runs. They leave the provider, observer and worker without an interface for reserving costs, submitting independent receipts or checking admission atomically. The example worker records its own costs.

Specify storage, trusted writer, configuration source, event interface, uniqueness, transaction rules and the independent recovery record. Crash after verified receipt before inference and after model entry before the decision. Race admission against closure.

**Evidence** · [contract.md](../review-r11/checks/contract.md) [17–24](../review-r11/checks/contract.md#L17-L24), [38](../review-r11/checks/contract.md#L38), [54](../review-r11/checks/contract.md#L54) · [README.md](../review-r11/checks/README.md) [54](../review-r11/checks/README.md#L54)

### P05 · Major · The provenance verifier cannot reconstruct its source bytes

**Design lines** [409–413](design/2026-12-21-tree-ring-repository-lessons-design.md#L409-L413), [477–480](design/2026-12-21-tree-ring-repository-lessons-design.md#L477-L480), [542–546](design/2026-12-21-tree-ring-repository-lessons-design.md#L542-L546), [555–556](design/2026-12-21-tree-ring-repository-lessons-design.md#L555-L556)

`source.inputs` is a digest. `stage_file` binds a file. The plan does not identify the bytes of the closed manifest or the original stage file. The experiment helper embeds an input mapping in the proof and writes three files.

Name the paths, producer, serialization, closure time and sharing rules. E must be reproducible before later controls exist. Independently reconstruct E and B. Reject a reformatted original and a swapped stage member.

**Evidence** · [records.schema.json](../review-r07/checks/records.schema.json) [1345–1385](../review-r07/checks/records.schema.json#L1345-L1385) · [capture.py](../lessons/experiments/capture.py) [143–169](../lessons/experiments/capture.py#L143-L169)

### P06 · Major · Plugin repeats and source attribution have two interpretations

**Design lines** [377–381](design/2026-12-21-tree-ring-repository-lessons-design.md#L377-L381), [386–387](design/2026-12-21-tree-ring-repository-lessons-design.md#L386-L387), [409–411](design/2026-12-21-tree-ring-repository-lessons-design.md#L409-L411), [510–513](design/2026-12-21-tree-ring-repository-lessons-design.md#L510-L513), [555](design/2026-12-21-tree-ring-repository-lessons-design.md#L555)

One host turn produces reply and proof. The oracle derives three assertions from a host pair. Each Plugin trial requires both hosts’ signals. It is unclear whether to rerun both hosts for each assertion or share observations, how to charge the work or how a joint reply becomes a 0.19.0 observation.

Choose the invocation sequence, attribution, result codes and disagreement rule. Test a loss on the older host only, a failure before provider contact on the newer host and inconsistent signals across assertions. Check physical work alongside the 24 teaching and 12 candidate assertions.

**Evidence** · [selection_oracle.py](../lessons/experiments/selection_oracle.py) [131–140](../lessons/experiments/selection_oracle.py#L131-L140) · [boundary.py](../lessons/experiments/boundary.py) [70–88](../lessons/experiments/boundary.py#L70-L88), [125–141](../lessons/experiments/boundary.py#L125-L141) · [records.schema.json](../review-r07/checks/records.schema.json) [1077–1096](../review-r07/checks/records.schema.json#L1077-L1096)

### P07 · Major · Expired and withdrawn heads lack a containment procedure

**Design lines** [217](design/2026-12-21-tree-ring-repository-lessons-design.md#L217), [241–249](design/2026-12-21-tree-ring-repository-lessons-design.md#L241-L249), [258–264](design/2026-12-21-tree-ring-repository-lessons-design.md#L258-L264), [594](design/2026-12-21-tree-ring-repository-lessons-design.md#L594), [598](design/2026-12-21-tree-ring-repository-lessons-design.md#L598)

The runner accepts marker IDs but step 4 requires every existing head to confirm `suspended`. SQLite cannot suspend an entry whose lookup yields only a marker, including an unpruned expiry.

Describe how to verify each marker, resolve any earlier incident and cutoff and permit a new measurement while delivery stays closed. Test expired, pruned, withdrawn and concurrently superseded heads. None proves successful suspension.

**Evidence** · [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [126–147](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L126-L147), [348–356](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L348-L356)

### P08 · Major · A skipped assertion has two possible endings

**Design lines** [365](design/2026-12-21-tree-ring-repository-lessons-design.md#L365), [403](design/2026-12-21-tree-ring-repository-lessons-design.md#L403), [487–496](design/2026-12-21-tree-ring-repository-lessons-design.md#L487-L496), [519](design/2026-12-21-tree-ring-repository-lessons-design.md#L519), [532–536](design/2026-12-21-tree-ring-repository-lessons-design.md#L532-L536), [555](design/2026-12-21-tree-ring-repository-lessons-design.md#L555), [559–560](design/2026-12-21-tree-ring-repository-lessons-design.md#L559-L560), [606](design/2026-12-21-tree-ring-repository-lessons-design.md#L606)

A failed fixture leaves `complete=false` and no trial. The scoring command rejects incomplete records. The table still calls the case unresolved and preserves confirmed failures. The interruption contract distinguishes a partial measurement from a verified unresolved score.

Define which failures permit `06-measured` and `07-score`, which require interruption and where confirmed safety failures survive in each path. Test a missing startup fixture alongside two link acceptances. Require one terminal entry, retained costs and failures, and no paired result.

**Evidence** · [contract.md](../review-r07/checks/contract.md) [46](../review-r07/checks/contract.md#L46), [63](../review-r07/checks/contract.md#L63) · [contract.md](../review-r11/checks/contract.md) [32–36](../review-r11/checks/contract.md#L32-L36)

## Codebase details · `egm-codebase-details`

### K01 · Blocker · Investigation fails on the required original base

**Design lines** [257](design/2026-12-21-tree-ring-repository-lessons-design.md#L257), [269](design/2026-12-21-tree-ring-repository-lessons-design.md#L269), [284–289](design/2026-12-21-tree-ring-repository-lessons-design.md#L284-L289), [467–470](design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470)

The procedure requires `investigate` and a stop on error. E is a child of B. When the opposite result is filed on B with the same check and probe, the core identifies a reversal. The CLI asks Git for changes. Its history check rejects E on B. Neither store can reach approval by following the instructions.

Specify a teaching-only investigation using the verified B and E objects. Explicitly account for this ancestry refusal and require exact approval and strict recall on B. Test both the refusal and the successful pair in each store.

**Evidence** · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [221–241](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L221-L241), [345–358](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358) · [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [229–253](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L229-L253) · [checkout.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs) [222–227](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/checkout.rs#L222-L227) · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [400–410](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L400-L410)

### K02 · Blocker · Recovery requires a suspension unavailable for some heads

**Design lines** [217](design/2026-12-21-tree-ring-repository-lessons-design.md#L217), [242](design/2026-12-21-tree-ring-repository-lessons-design.md#L242), [247](design/2026-12-21-tree-ring-repository-lessons-design.md#L247), [251](design/2026-12-21-tree-ring-repository-lessons-design.md#L251), [256–264](design/2026-12-21-tree-ring-repository-lessons-design.md#L256-L264), [594](design/2026-12-21-tree-ring-repository-lessons-design.md#L594)

An expired entry, pruned expiry or withdrawn series can supply a predecessor ID. The CLI cannot confirm suspension without a retained entry. A risky retest can remain paused indefinitely despite the operator having the correct ID.

Separate retained heads, terminal markers and unexpectedly missing heads. Specify independent incident and cutoff evidence for fresh measurement, including the response to lost evidence. Test both forms of expiry, withdrawal and expiry following suspension. Keep destructive withdrawal deliberate.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [126–148](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L126-L148), [341–356](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L341-L356) · [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [434–445](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L434-L445)

### K03 · Major · The proposed capture API omits requirements in the helpers

**Design lines** [235–247](design/2026-12-21-tree-ring-repository-lessons-design.md#L235-L247), [253](design/2026-12-21-tree-ring-repository-lessons-design.md#L253), [579–584](design/2026-12-21-tree-ring-repository-lessons-design.md#L579-L584), [594–595](design/2026-12-21-tree-ring-repository-lessons-design.md#L594-L595)

Ordinary JSON decoding loses earlier duplicates. The handoff calls `w.runner.predecessor(reader, key)` directly and expects `(id_or_None, status)`. The observer depends on named arguments, exception classes and diagnostics. Capture cases check observer exits and staging cleanup.

Specify these interfaces or adopt the matching portions of the amended subject. Keep observer-specific exit handling in the harness. Verify duplicate rejection at decode time, refusal at each lookup and cleanup.

**Evidence** · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [78–94](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L78-L94) · [handoff_cases.py](../review-r12/lesson-transfer/handoff_cases.py) [33–42](../review-r12/lesson-transfer/handoff_cases.py#L33-L42) · [observe_runner.py](../review-r12/lesson-transfer/observe_runner.py) [25–34](../review-r12/lesson-transfer/observe_runner.py#L25-L34), [99–101](../review-r12/lesson-transfer/observe_runner.py#L99-L101), [125–140](../review-r12/lesson-transfer/observe_runner.py#L125-L140) · [capture_cases.py](../review-r12/lesson-transfer/capture_cases.py) [188–196](../review-r12/lesson-transfer/capture_cases.py#L188-L196), [226–252](../review-r12/lesson-transfer/capture_cases.py#L226-L252), [298–304](../review-r12/lesson-transfer/capture_cases.py#L298-L304) · [subject.patch](../review-r12/checks/subject.patch) [18–33](../review-r12/checks/subject.patch#L18-L33), [41–66](../review-r12/checks/subject.patch#L41-L66), [99–119](../review-r12/checks/subject.patch#L99-L119)

### K04 · Major · The extended handoff does not run on an arbitrary amendment

**Design lines** [184](design/2026-12-21-tree-ring-repository-lessons-design.md#L184), [367](design/2026-12-21-tree-ring-repository-lessons-design.md#L367), [570–587](design/2026-12-21-tree-ring-repository-lessons-design.md#L570-L587), [596](design/2026-12-21-tree-ring-repository-lessons-design.md#L596), [602–603](design/2026-12-21-tree-ring-repository-lessons-design.md#L602-L603)

The R12 case submits an inconclusive filing with guidance while the prior head stays ready. It misses a stopped predecessor, a pending inconclusive result without guidance, refused approval and a genuinely new successor. R13 tests additional behavior against a fixed tree. The R12 runner has no `--legacy` option.

Label the pinned example as reference. Assign the extended cases to a candidate-aware runner. Pin the candidate and legacy host separately, with a runnable invocation and expected result file. A four-suite pass alone leaves those assertions unverified.

**Evidence** · [handoff_cases.py](../review-r12/lesson-transfer/handoff_cases.py) [149–163](../review-r12/lesson-transfer/handoff_cases.py#L149-L163) · [exercise.py](../review-r13/checks/exercise.py) [308–350](../review-r13/checks/exercise.py#L308-L350), [403–423](../review-r13/checks/exercise.py#L403-L423) · [subject.py](../review-r12/lesson-transfer/subject.py) [25–26](../review-r12/lesson-transfer/subject.py#L25-L26) · [test_amended.py](../review-r12/lesson-transfer/test_amended.py) [296–322](../review-r12/lesson-transfer/test_amended.py#L296-L322)

### K05 · Major · Historical changes and pending files need separate inventories

**Design lines** [188–200](design/2026-12-21-tree-ring-repository-lessons-design.md#L188-L200), [221–231](design/2026-12-21-tree-ring-repository-lessons-design.md#L221-L231), [306–322](design/2026-12-21-tree-ring-repository-lessons-design.md#L306-L322), [359–369](design/2026-12-21-tree-ring-repository-lessons-design.md#L359-L369), [574–584](design/2026-12-21-tree-ring-repository-lessons-design.md#L574-L584)

The pilot tables describe past changes. Pending modifications sit in prose while future files have a creation table. The current driver imports siblings and resolves its repository root from a two-level location. Moving it unchanged would resolve a different root.

List the four planned Tree Ring modifications, nine proposed study files and any additional helper changes together. Specify imports or adapted copies and give separate executable paths for the new runner and the reference suite.

**Evidence** · [test_amended.py](../review-r12/lesson-transfer/test_amended.py) [16–31](../review-r12/lesson-transfer/test_amended.py#L16-L31), [323–347](../review-r12/lesson-transfer/test_amended.py#L323-L347) · [subject.py](../review-r12/lesson-transfer/subject.py) [10–24](../review-r12/lesson-transfer/subject.py#L10-L24)

### K06 · Major · The provenance writer lacks a file and result-code contract

**Design lines** [407–413](design/2026-12-21-tree-ring-repository-lessons-design.md#L407-L413), [475–480](design/2026-12-21-tree-ring-repository-lessons-design.md#L475-L480), [542–546](design/2026-12-21-tree-ring-repository-lessons-design.md#L542-L546), [554–556](design/2026-12-21-tree-ring-repository-lessons-design.md#L554-L556)

The reader requires a stage file and a digest of closed watched inputs. The triplet writer copies a supplied result code into the proof. It emits no stage file. Existing examples use different failure codes. The version 1 reader ties observation time to the last stage trial’s finish.

Specify stage members, manifest bytes, digest, observation instant, family-specific codes and report fields. Close E before later controls. Let B bind the completed controls. Require an independent reader to reproduce each binding.

**Evidence** · [records.schema.json](../review-r07/checks/records.schema.json) [1292–1387](../review-r07/checks/records.schema.json#L1292-L1387) · [contract.md](../review-r07/checks/contract.md) [59](../review-r07/checks/contract.md#L59) · [capture.py](../lessons/experiments/capture.py) [140–168](../lessons/experiments/capture.py#L140-L168) · [boundary.py](../lessons/experiments/boundary.py) [144–190](../lessons/experiments/boundary.py#L144-L190) · [provenance.py](../review-r06/checks/provenance.py) [112–129](../review-r06/checks/provenance.py#L112-L129), [163](../review-r06/checks/provenance.py#L163), [181–190](../review-r06/checks/provenance.py#L181-L190) · [read.py](../review-r07/checks/read.py) [370–378](../review-r07/checks/read.py#L370-L378)

### K07 · Major · Plugin measurement lacks a unit of execution

**Design lines** [375–381](design/2026-12-21-tree-ring-repository-lessons-design.md#L375-L381), [403](design/2026-12-21-tree-ring-repository-lessons-design.md#L403), [409–411](design/2026-12-21-tree-ring-repository-lessons-design.md#L409-L411), [510–513](design/2026-12-21-tree-ring-repository-lessons-design.md#L510-L513), [555](design/2026-12-21-tree-ring-repository-lessons-design.md#L555)

One helper observes one host. Another turns a host pair into three menu assertions. The schema requires both hosts’ signals. Each assertion is timed, yet only 0.19.0 supplies lesson evidence. The existing host probe also raises before returning disagreement between the layer and receipt.

Choose whether assertions share observations. Charge each launch once, preserve disagreement and derive the 0.19.0 observation from that host’s signals. Test old-host-only, new-host-only and mixed losses.

**Evidence** · [boundary.py](../lessons/experiments/boundary.py) [70–88](../lessons/experiments/boundary.py#L70-L88), [112–141](../lessons/experiments/boundary.py#L112-L141) · [selection_oracle.py](../lessons/experiments/selection_oracle.py) [131–140](../lessons/experiments/selection_oracle.py#L131-L140) · [records.schema.json](../review-r07/checks/records.schema.json) [921–972](../review-r07/checks/records.schema.json#L921-L972), [1078–1095](../review-r07/checks/records.schema.json#L1078-L1095), [1099–1161](../review-r07/checks/records.schema.json#L1099-L1161) · [intervention_host.py](../lessons/experiments/intervention_host.py) [35–51](../lessons/experiments/intervention_host.py#L35-L51)

### K08 · Major · A receipt file alone cannot identify the activation

**Design lines** [377–379](design/2026-12-21-tree-ring-repository-lessons-design.md#L377-L379), [480](design/2026-12-21-tree-ring-repository-lessons-design.md#L480), [555](design/2026-12-21-tree-ring-repository-lessons-design.md#L555)

Both probes look for receipt files. Neither establishes that a file belongs to this run and store. An active layer plus an unrelated or stale matching filename can satisfy this test. The protocol calls for fresh matching proof.

Preserve the historical test’s limited meaning. For new measurements verify identity, freshness, store and qualifying activation or limit the claim to file presence. Test stale, malformed and mismatched receipts.

**Evidence** · [intervention_host.py](../lessons/experiments/intervention_host.py) [45–51](../lessons/experiments/intervention_host.py#L45-L51) · [host_turn.py](../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) [47–54](../Tree-Ring-Memory/scripts/repository_lessons/host_turn.py#L47-L54) · [harness-activation.md](../Tree-Ring-Memory/docs/protocol/harness-activation.md) [84–101](../Tree-Ring-Memory/docs/protocol/harness-activation.md#L84-L101)

### K09 · Major · The two checkout visits conflict with the filing intervals

**Design lines** [467–470](design/2026-12-21-tree-ring-repository-lessons-design.md#L467-L470), [506–513](design/2026-12-21-tree-ring-repository-lessons-design.md#L506-L513), [544](design/2026-12-21-tree-ring-repository-lessons-design.md#L544), [556](design/2026-12-21-tree-ring-repository-lessons-design.md#L556)

Each condition pays for its own filing. With both E filings first and both B filings second, a single timed interval per condition will overlap the other interval. The existing reader charges team then solo before common review.

Use contiguous filing per condition or version the format and reader to accept separate E and B charges. Check the physical schedule and both caps with a complete two-store example.

**Evidence** · [records.schema.json](../review-r07/checks/records.schema.json) [45–57](../review-r07/checks/records.schema.json#L45-L57), [1556–1570](../review-r07/checks/records.schema.json#L1556-L1570) · [contract.md](../review-r07/checks/contract.md) [46](../review-r07/checks/contract.md#L46), [92–97](../review-r07/checks/contract.md#L92-L97) · [read.py](../review-r07/checks/read.py) [193–202](../review-r07/checks/read.py#L193-L202), [360](../review-r07/checks/read.py#L360), [408–414](../review-r07/checks/read.py#L408-L414)

### K10 · Major · Missing Finder setup cannot produce the specified result

**Design lines** [447](design/2026-12-21-tree-ring-repository-lessons-design.md#L447), [461](design/2026-12-21-tree-ring-repository-lessons-design.md#L461), [487–494](design/2026-12-21-tree-ring-repository-lessons-design.md#L487-L494), [555](design/2026-12-21-tree-ring-repository-lessons-design.md#L555), [559–560](design/2026-12-21-tree-ring-repository-lessons-design.md#L559-L560), [606](design/2026-12-21-tree-ring-repository-lessons-design.md#L606)

A missing fixture must leave the case unresolved, retain confirmed link failures and hold release. The plan omits the skipped trial. The schema represents setup as costs. One reader requires complete trials. Another supplies `prepared=false` and expects all six slots.

Specify how a missing slot binds to setup evidence without inventing an execution. Choose an interrupted record or an excluded score. Run the missing-startup and confirmed-link case with retained costs.

**Evidence** · [records.schema.json](../review-r07/checks/records.schema.json) [1943–2022](../review-r07/checks/records.schema.json#L1943-L2022) · [read.py](../review-r07/checks/read.py) [255–272](../review-r07/checks/read.py#L255-L272) · [replay.py](../review-r08/checks/replay.py) [128–159](../review-r08/checks/replay.py#L128-L159) · [finder.py](../review-r08/checks/finder.py) [153–171](../review-r08/checks/finder.py#L153-L171), [185–190](../review-r08/checks/finder.py#L185-L190)

### K11 · Major · Independent receipt and closure writes need a persistence protocol

**Design lines** [366](design/2026-12-21-tree-ring-repository-lessons-design.md#L366), [506](design/2026-12-21-tree-ring-repository-lessons-design.md#L506), [525–536](design/2026-12-21-tree-ring-repository-lessons-design.md#L525-L536), [540–548](design/2026-12-21-tree-ring-repository-lessons-design.md#L540-L548), [558](design/2026-12-21-tree-ring-repository-lessons-design.md#L558), [609](design/2026-12-21-tree-ring-repository-lessons-design.md#L609)

The register covers roster and terminal records. The live worker writes after the model returns. It can disappear after work begins and before a durable decision. The four planned commands do not describe reservations, independent dispatch, exposure and model entry, or settlement after a worker exits.

Define the authoritative records, independent producer, persistence and acknowledgement boundary, atomic admission and closure, recovery digest and replay behavior. Crash after receipt or entry but before the worker’s meter. Include concurrent interruption.

**Evidence** · [register.py](../review-r11/checks/register.py) [1–3](../review-r11/checks/register.py#L1-L3), [103–109](../review-r11/checks/register.py#L103-L109), [121–137](../review-r11/checks/register.py#L121-L137) · [live.py](../review-r11/checks/live.py) [51–54](../review-r11/checks/live.py#L51-L54), [79–108](../review-r11/checks/live.py#L79-L108) · [README.md](../review-r11/checks/README.md) [54](../review-r11/checks/README.md#L54) · [contract.md](../review-r11/checks/contract.md) [17–24](../review-r11/checks/contract.md#L17-L24), [38](../review-r11/checks/contract.md#L38), [54](../review-r11/checks/contract.md#L54)

### K12 · Major · A disputed historical source can be selected again

**Design lines** [214–216](design/2026-12-21-tree-ring-repository-lessons-design.md#L214-L216), [256–264](design/2026-12-21-tree-ring-repository-lessons-design.md#L256-L264), [598](design/2026-12-21-tree-ring-repository-lessons-design.md#L598)

The stop example suspends B and approves C without disputed A. The ledger checks the cutoff against the new head and separately tests the chosen older observation. Suspending B leaves A eligible if its own status, identity, time and opposite result qualify.

Carry the disputed source’s identity and measurement bindings across restarts, refilings and later selections. Check the incident record before approval and release. Try reattaching A to a fresh eligible head and compare with an unrelated, valid source.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [400–410](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L400-L410) · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [345–358](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358)

## Implementation style · `egm-style`

### T01 · Major · Say which digest checks the CLI actually performs

**Design lines** [207](design/2026-12-21-tree-ring-repository-lessons-design.md#L207)

The pilot fingerprints two named scripts. “Probe identifies the check implementation and material dependencies” can imply complete coverage. “Compares the proof bytes to `trial.receipt`” omits the hash operation.

State that the CLI compares SHA-256 of the exact proof bytes with `trial.receipt` and checks the syntax of the `probe` and `report` digests. Assign verification of the intended probe and dependencies to the operator. Keep the proposed broader fingerprint at line 364 distinct.

**Evidence** · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [44–48](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L44-L48), [162–176](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L162-L176) · [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [158–177](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L177)

### T02 · Nit · Put the restart instruction with the failed lookup

**Design lines** [247](design/2026-12-21-tree-ring-repository-lessons-design.md#L247)

“Inspect the current head and restart in a fresh directory” follows a valid measured failure. A conclusive failed test still produces a draft. Move the instruction to the failed or inconsistent lookup branch.

**Evidence** · [README.md](../review-r12/checks/README.md) [34–49](../review-r12/checks/README.md#L34-L49) · [capture.py](../Tree-Ring-Memory/scripts/repository_lessons/capture.py) [153–189](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L153-L189), [273–284](../Tree-Ring-Memory/scripts/repository_lessons/capture.py#L273-L284)

### T03 · Nit · Name the preparation stop case

**Design lines** [368](design/2026-12-21-tree-ring-repository-lessons-design.md#L368)

“Test no eligible edit failure” permits several readings. Use “When E has no repeatable failure on the designated key, verify that preparation ends before proposal selection.” Check that wording against lines 381, 387 and 604.

**Evidence** · [contract.md](../review-r07/checks/contract.md) [57](../review-r07/checks/contract.md#L57)

### T04 · Major · Move draft creation into teaching

**Design lines** [403–413](design/2026-12-21-tree-ring-repository-lessons-design.md#L403-L413)

The instructions for staging E, deriving both B drafts and verifying them occur under candidate measurement after decisions. Steps 2 and 3 already need these outputs. Move lines 407–413 to teaching, link them from steps 2–3 and say that candidate measurement writes no drafts. Compare lines 386–387, 554–556 and 559.

**Evidence** · [contract.md](../review-r07/checks/contract.md) [34–40](../review-r07/checks/contract.md#L34-L40), [57](../review-r07/checks/contract.md#L57)

### T05 · Major · Limit the JSON-success rule to the successful Finder branch

**Design lines** [453–459](design/2026-12-21-tree-ring-repository-lessons-design.md#L453-L459)

“Require an unambiguous JSON success response, exit 0 and no error output” reads as a prerequisite for the whole table. The exact exit-2 refusal is also conclusive. Classify it before applying the table. The same diagnostic is a failure for the regular file and a pass for the link test.

**Evidence** · [README.md](../review-r08/checks/README.md) [9–17](../review-r08/checks/README.md#L9-L17), [31–34](../review-r08/checks/README.md#L31-L34)

### T06 · Major · Keep measured usage when delivery is uncertain

**Design lines** [481](design/2026-12-21-tree-ring-repository-lessons-design.md#L481)

“If delivery is uncertain retain `unknown` and null counts” can erase observed charges. Set `receipt=unknown` and evidence bytes to null. Preserve measured calls, tokens and other costs. Leave only unobserved counts null, consistent with line 353.

**Evidence** · [contract.md](../review-r09/checks/contract.md) [86–96](../review-r09/checks/contract.md#L86-L96) · [contract.md](../review-r10/checks/contract.md) [65–68](../review-r10/checks/contract.md#L65-L68)

### T07 · Nit · Give the budget outcomes an order of precedence

**Design lines** [513–519](design/2026-12-21-tree-ring-repository-lessons-design.md#L513-L519)

A known breach can coincide with a missing required upper bound. Say which label wins. The contract uses `unbounded` first for any missing upper, then `over` for a breach, `bounded` for an unknown actual when all uppers fit and `exact` when all actuals are known and fit. Label the formula inputs as upper totals.

**Evidence** · [contract.md](../review-r07/checks/contract.md) [99–101](../review-r07/checks/contract.md#L99-L101), [117–122](../review-r07/checks/contract.md#L117-L122)

### T08 · Nit · State the unit of the zero score

**Design lines** [611](design/2026-12-21-tree-ring-repository-lessons-design.md#L611)

“Caught 0/6 proposals across every order” can suggest zero individual hits. The none, prior and revised conditions made five, four and five successful individual choices respectively. At lines 496–498 the unit is the entire proposal.

Say that no condition selected a failing test in all three rotations for any of the six proposals. Each scored 0/6 with no proposal-level gains or losses. The two gains and two losses belong to individual rotations.

**Evidence** · [selection_summary.json](../lessons/results/selection_summary.json) [4–19](../lessons/results/selection_summary.json#L4-L19), [240–254](../lessons/results/selection_summary.json#L240-L254)

## Coverage

The readiness and codebase reviewers used the implementation-readiness standard. The style reviewer used the style persona without a separate standard. Each read the assigned plan and could access all 101 context paths. They inspected the relevant sources, records, fixtures and checks without running builds, opening a study, editing the project or reading one another’s findings.

The codebase review verified Tree Ring commit `3ad0746213952b8d98fb5f0e093b47f9cb843025`, tree `e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527` and the pilot’s 14 additions, 13 modifications and zero deletions since `c51ec74`. It covered the Cargo features, core, SQLite, CLI, checkout, capture, operator guidance, test support, probes, drafts, selectors, scoring, delivery, record readers and amended helpers. Proposed files were assessed as planned work.

Three reviewers returned 28 findings. Two individual blockers concern the operator procedure and one concerns charge order. [Trace the overlap](traceability.csv) across stages.
