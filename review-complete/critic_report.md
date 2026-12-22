# Stage 7 · Feature review

Three independent reviewers assessed [lines 1–179](design/2026-12-21-tree-ring-repository-lessons-design.md#L1-L179). Design and style produced four Major findings and five Nits in total. The structural review returned no findings.

## Design · `egm-design`

### D01 · Major · A late filing can displace a newer measurement

**Design lines** [36–39](design/2026-12-21-tree-ring-repository-lessons-design.md#L36-L39), [97–98](design/2026-12-21-tree-ring-repository-lessons-design.md#L97-L98), [125–131](design/2026-12-21-tree-ring-repository-lessons-design.md#L125-L131)

The predecessor rule orders filings. It leaves the operator without a rule for an older measurement that arrives after a newer one. Consider two captures on the same build and host after a stop. The newer result is filed and approved first. The older draft can then be filed against the new ID and approved within its original deadlines. The reader will present the older measurement as current. An opposite outcome can also appear as a reversal in the wrong chronological direction.

The store selects the head by insertion order. Record and approval check the predecessor and stop cutoff but impose no ordering against the previous observation time. The SQLite test demonstrates an older measurement becoming the head. The adjacent comparison omits observation order. The chronology check applies only to a selected contrast.

Define the treatment of out-of-order drafts. For live guidance, require the operator to compare measurement times after a conflict and keep older runs in the evidence archive. Allow a same-measurement correction with its original dates. Test two post-stop captures submitted in reverse order and confirm that the newer measurement remains current.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [160–175](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L160-L175), [291–324](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L291-L324), [393–410](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L393-L410), [603–619](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L603-L619) · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [221–245](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L221-L245), [345–358](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L345-L358)

### D02 · Major · Mandatory suspension has no recovery path for an expired head

**Design lines** [37–38](design/2026-12-21-tree-ring-repository-lessons-design.md#L37-L38), [109](design/2026-12-21-tree-ring-repository-lessons-design.md#L109), [123–127](design/2026-12-21-tree-ring-repository-lessons-design.md#L123-L127), [142](design/2026-12-21-tree-ring-repository-lessons-design.md#L142)

The procedure requires a fresh read showing `suspended` on the expected ID before changing a check or running a risky retest. Once the head expires, the ledger cannot produce that confirmation, even before pruning. A trusted operator following the instructions must either leave the pause in force indefinitely or improvise a way around the gate. Expiry by itself also creates no new stop cutoff.

Distinguish retained heads from expired and withdrawn markers. Specify what the operator must confirm before proceeding when suspension is impossible, how the new measurement must postdate containment, and which predecessor to use. Make the data loss from withdrawal explicit. Exercise expiry both before and after pruning.

**Evidence** · SQLite [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) [132–148](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L132-L148), [353–356](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L353-L356), [476–496](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs#L476-L496) · [operator.md](../lessons/operator.md) [114–116](../lessons/operator.md#L114-L116)

### D03 · Nit · A paired request exposes an explanation the selector cannot return

**Design lines** [81](design/2026-12-21-tree-ring-repository-lessons-design.md#L81), [137–138](design/2026-12-21-tree-ring-repository-lessons-design.md#L137-L138)

The feature describes sending eligible fields to the model. For `ask --time both`, the wrapper includes the current explanation and offers it as choice C even though the extractor refuses C for a pair. The model can spend its only selection on an unusable answer and receive unnecessary text.

Limit choice C and its text to a current-only request with an explanation. Verify the rendered paired prompt and confirm that a paired response can return only two attributed observations, two procedures or a refusal.

**Evidence** · [quote_reader.py](../lessons/experiments/quote_reader.py) [25–36](../lessons/experiments/quote_reader.py#L25-L36), [39–55](../lessons/experiments/quote_reader.py#L39-L55), [62–70](../lessons/experiments/quote_reader.py#L62-L70)

## Structure · `egm-structural`

**No findings.** The single H1 at line 1 leads to six H2 sections at lines 10, 24, 32, 42, 49 and 154. Architecture and alternatives use H3s without skipping levels. The standard requires risk coverage and leaves the heading to the author. Lines 77–81, 100–131 and 135–138 cover security, scale, failure modes and mitigations. Lines 154–178 account for the seven alternatives in the [concepts brief](../lessons/concepts_brief.md#L73-L83).

All four tables have consistent columns. The diagram fence closes at line 69. All 59 relative file links resolve to 38 inventory files. The reviewer verified 17 source-line ranges, two external Markdown headings and four internal links within the assigned range. Eleven internal links point to eight anchors outside it. Those destinations were outside this reviewer’s assignment.

## Feature style · `egm-style`

### F01 · Major · Make the operator responsible for preserving the original deadlines

**Design lines** [97](design/2026-12-21-tree-ring-repository-lessons-design.md#L97), [102–104](design/2026-12-21-tree-ring-repository-lessons-design.md#L102-L104), [109](design/2026-12-21-tree-ring-repository-lessons-design.md#L109)

**CALIBRATE.** “A read, import, new ID, rewording or approval cannot restart either clock” reads as a software guarantee. The ledger calculates both deadlines from the day counts on the filed trial. A successor can change those counts while retaining the same proof. Lines 97 and 109 assign the original schedule check to the operator. Make that responsibility explicit where the rule is stated.

Suggested wording · “The operator must preserve the original deadlines on every filing of the same measurement. Before approval, compare both dates with the private run record.”

**Evidence** · Core [lessons.rs](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) [107–108](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L107-L108), [278–283](../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L278-L283) · CLI [main.rs](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) [130–144](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L130-L144), [158–177](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L158-L177)

### F02 · Major · Identify the teaching command as planned

**Design lines** [140–146](design/2026-12-21-tree-ring-repository-lessons-design.md#L140-L146)

**CALIBRATE.** “The operator runs `measure.py teach`” presents a proposed study command as an available pilot instruction. The cited team round identifies the roles as proposed. The recorded rehearsal uses `rehearse.py`. The separate R11 checks document a `measure.py` build driver with a different interface. Label steps 1–3 as the proposed transfer study and identify `measure.py teach` as its planned interface. Name the team and solo conditions before “either condition” and “Both.”

**Evidence** · [team_round.md](../lessons/team_round.md) [24–30](../lessons/team_round.md#L24-L30) · [Rehearsal](../lessons/rehearse.py) · R11 [README.md](../review-r11/checks/README.md) [22](../review-r11/checks/README.md#L22), [89–94](../review-r11/checks/README.md#L89-L94)

### F03 · Nit · Name the role behind each result

**Design lines** [20](design/2026-12-21-tree-ring-repository-lessons-design.md#L20), [30](design/2026-12-21-tree-ring-repository-lessons-design.md#L30), [51](design/2026-12-21-tree-ring-repository-lessons-design.md#L51), [81](design/2026-12-21-tree-ring-repository-lessons-design.md#L81), [138](design/2026-12-21-tree-ring-repository-lessons-design.md#L138)

**CALIBRATE.** “The reader” alternately denotes the program checking applicability, the model answering experimental questions and the wrapper copying quotes. The distinction matters when interpreting the scores. Name the checked recall command at line 20, the experimental model at line 30 and the selector and wrapper at line 138.

Suggested wording · “On 36 supported requests, the model selected the requested field 22 times, selected another field three times and declined 11 times. The wrapper copied the selected text.”

**Evidence** · [quote_reader.py](../lessons/experiments/quote_reader.py) [62–90](../lessons/experiments/quote_reader.py#L62-L90), [141–151](../lessons/experiments/quote_reader.py#L141-L151)

### F04 · Nit · Distinguish the stored project label from the lookup label

**Design lines** [26](design/2026-12-21-tree-ring-repository-lessons-design.md#L26), [150](design/2026-12-21-tree-ring-repository-lessons-design.md#L150)

**CALIBRATE.** “Missing `Willow_A` note” can be read as a failed lookup for `Willow_A`. That was the stored label. The lookup used `Willow-A`. Preserve the distinction established at line 26.

Suggested wording · “The controlled edit and its checks show why the `Willow-A` workflow missed the note stored under `Willow_A`.”

**Evidence** · [rehearsal.json](../lessons/results/rehearsal.json) [47](../lessons/results/rehearsal.json#L47), [60](../lessons/results/rehearsal.json#L60)

### F05 · Nit · Report the observed answers and the supplied time label

**Design lines** [164](design/2026-12-21-tree-ring-repository-lessons-design.md#L164)

**CALIBRATE.** “Even two results confused the reader” infers an internal state and emphasizes the number of results. The follow-up also changed how the requested period was presented. State the observed difference directly.

Suggested wording · “On the question about the first stop implementation, the reader answered incorrectly in all three orders with the pair and correctly in all three with the requested period alone.” Retain the supplied-time-label qualification.

**Evidence** · [Follow-up counts](../lessons/results/incident_focus_summary.json)

### F06 · Nit · Define the trigger that the replay actually tested

**Design lines** [176–178](design/2026-12-21-tree-ring-repository-lessons-design.md#L176-L178)

**CALIBRATE.** “Triggered batches” leaves the tested trigger undefined just before the text proposes reviews after team disagreements, contradictions or missed failures. Readers could mistake those events for the replay’s inputs. Define the tested rule alongside the averages.

Suggested wording · “The replay batched rechecks when at least two streams had newly changed inputs or four revisions had elapsed since the last batch.” Identify team events as proposed triggers for a future study.

**Evidence** · [cadence_plan.md](../lessons/data/cadence_plan.md) [19–23](../lessons/data/cadence_plan.md#L19-L23)

## Coverage

All three reviewers read their personas, the assigned feature range and the [inventory](context.txt). Each confirmed access to all 101 entries. Design and structure read the feature specification standard. Style used its own rubric. They consulted the relevant sources and evidence without running builds or experiments. The design reviewer found the objectives, scope, architecture and required alternatives present. The style reviewer found no implementation of the proposed `measure.py teach` interface in the supplied references.
