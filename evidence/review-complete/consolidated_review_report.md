# Tree Ring Memory · Complete Goldfish review

**G01–G03 resolved in the design on 22 December 2026.** The author approved [30 edits](../review-g01-g03/goldfish_review_report.md) covering all three blocker actions. The [approved copy](../review-g01-g03/design/2026-12-21-tree-ring-repository-lessons-design.md) has 665 lines. The original findings below describe the reviewed 621-line input. Keep the transfer study on hold until the remaining design, implementation and acceptance work is complete.

[Offline explorer](index.html) · [Reviewed design](design/2026-12-21-tree-ring-repository-lessons-design.md) · [Evidence and reproduction](checks/README.md) · [Traceability matrix](#traceability-matrix) · [CSV](traceability.csv)

## Decision for the operator

| Priority | What breaks | What would let work proceed |
|---|---|---|
| [G01](#g01) · Both study stores | On the original base B, Git cannot find child edit E in B’s ancestry. The required investigation stops before approval. | Verify the reversal and the exact B–E change through a reviewed teaching procedure on B. |
| [G02](#g02) · Study charges | Filing both stores on E before either on B overlaps their private charges. | Complete the team pair, then the solo pair, and verify interruption costs. |
| [G03](#g03) · Local recovery | Expired and withdrawn IDs can be predecessors, yet those states cannot confirm suspension. | Distinguish a known terminal marker from a retained head and from lost incident evidence. Keep advice closed while uncertain. |

**Why this matters to a coding team.** A programmer can reject a bad comparison today and see it again next week. In the [dispute replay](checks/README.md#can-a-disputed-source-reappear), approval of a fresh result removed A from the current answer. A subsequent explicit approval brought A back. A team memory needs to preserve the reason a source was disputed for as long as that source can influence a later decision. The current operator must supply that judgment.

**What the evidence supports.** On one history, [triggered rechecks](design/2026-12-21-tree-ring-repository-lessons-design.md#L176-L178) detected changes sooner under an equal budget. All schedules eventually found the same five of eight changes. In the [selection replay](../lessons/results/selection_summary.json#L4-L19), none, prior and revised evidence yielded five, four and five individual hits. Each caught **0 of 6** proposals in all three rotations. These observations motivate a prospective test. They establish no transferable team advantage or basis for autonomous promotion.

**What to keep.** Continue to separate a project-note hit, plugin activation and applicable team advice. Preserve failed attempts and unknown causes. Keep independent controls, receipts, byte checks, fresh recall and explicit operator approval. Shared deployment still requires independent authenticated review.

## Reading the priorities

Ten fresh reviewer sessions examined the [621-line snapshot](design/2026-12-21-tree-ring-repository-lessons-design.md) across five stages. The [previous 41 findings](../review-r14/goldfish_review_report.md) were resolved through R14. This review starts a new set of IDs. Each observation appears once in the matrix. A task takes the highest severity among its source observations. Reviewer agreement does not raise the rating.

| Priority | Observations | Actions | Treatment |
|---|---:|---:|---|
| 🔴 Blocker | 4 | 3 | The author approved all three design corrections. Implementation and acceptance remain. |
| 🟡 Major | 33 | 15 | Resolve before relying on the affected decision or measurement. |
| 🟢 Nit | 16 | 3 | Tighten the remaining prompts, labels and result descriptions. |
| **Total** | **53** | **21** | **3 resolved in the design · 18 open** |

The three blocker actions are resolved in the design. Protect live advice and attribution in G04–G09. Fix enrollment, safety outcomes and accounting in G10–G14 before data collection. Pin the artifacts, actual candidate and phase order in G15–G18. Finish the reader and evidence wording in G19–G21.

The five stage reports retain the reviewers’ critiques and citations. The following checks are acceptance criteria for proposed changes. The [reproductions](checks/README.md) report what was actually observed.

## 🔴 Blockers

### G01

**Resolved in the design.** [Decision and tests](../review-g01-g03/checks/README.md#original-base)

**Investigate a reversal on the original base**

The study records a failure on teaching edit E, then a success on its parent B. The required `investigate` command rejects E outside B’s history. Both stores remained pending with zero bytes. A later commit with B’s exact files passed because E was in its history.

**Proposal** · Define a narrow teaching procedure before approval. On the original B, verify the pending reversal, both IDs, proofs, clocks, common check and probe, the one-parent relationship and the exact reviewed B–E change independently. Require the operator’s explicit contrast approval and a clean, exact read of the pair. Keep the existing stop rule for errors.

**Acceptance check** · Exercise both stores on B itself. Show that the old investigation refuses, the revised procedure verifies every binding, and a wrong parent, altered diff, stale report or wrong ID withholds both packets. A descendant with matching files is a control only.

[29-call CLI replay](checks/README.md#why-the-study-stops-at-the-restored-base) · [M01](intermediate_zoom_out_report.md#L9) (Blocker) · [K01](implementation_readiness_report.md#L91) (Blocker)

### G02

**Resolved in the design.** [Decision and tests](../review-g01-g03/checks/README.md#filing-order-and-costs)

**Give each store one uninterrupted filing interval**

Both E filings currently precede both B filings. A single charge from each store’s E start to its B finish then overlaps the other charge. Both version 1 readers rejected every such order in the fictional examples.

**Proposal** · Retain version 1. At one clean worktree path, finish team E→B and then solo E→B. Keep original evidence, deadlines and the shared review separate. Keep readers closed until both pairs pass. Restore B on error and record all work already incurred.

**Acceptance check** · Replay all six legal event orders. Require exactly the team-first contiguous schedule. Then interrupt between stores, verify physical times, both caps and the partial charges, and show that no proposal was chosen. Check G01 on each visit.

[Six schedules in two readers](checks/README.md#which-filing-order-can-be-charged) · [P01](implementation_readiness_report.md#L9) (Blocker) · [K09](implementation_readiness_report.md#L171) (Major)

### G03

**Resolved in the design.** [Decision and tests](../review-g01-g03/checks/README.md#terminal-markers)

**Recover when the evidence body is gone**

An expired or withdrawn head can still be the required predecessor. Suspension requires a retained entry. An expiry during confirmation can also hide an already committed cutoff. Repeating the command cannot establish which event happened.

**Proposal** · Distinguish a retained head, a verified terminal marker and unexpected loss. For a marker require a fresh zero-byte read bound to store, key and ID, then reconcile the incident and cutoff independently. Keep delivery paused on missing, stale or ambiguous evidence. If a new durable cutoff is required, specify how to commit and verify it against the marker before remeasurement.

**Acceptance check** · Cover expiry before and after pruning, expiry during confirmation, withdrawal, competing successor, restart and clock rollback. Preserve prior stops. Permit only a fresh authorized measurement naming the marker, followed by review. Never use deletion as a routine stop.

[Expiry and withdrawal replay](checks/README.md#what-can-the-operator-confirm) · [K02](implementation_readiness_report.md#L101) (Blocker) · [Z01](zoom_out_report.md#L11) (Major) · [I01](zoom_out_report.md#L59) (Major) · [D02](critic_report.md#L19) (Major) · [P07](implementation_readiness_report.md#L69) (Major)

## 🟡 Major actions

### G04

**Keep containment available when a0lite is missing**

With an unavailable host path the CLI failed before issuing the stop. Restoring the host exposed the still-ready head. The general recovery instructions also send one failed key through a demonstration requiring unrelated checks.

**Proposal** · Specify host-free containment using the verified repository and store. Omit `--a0lite` only for the stop and its diagnostic confirmation. Require the exact suspended ID, empty context and zero bytes. Recover one key at a time. Restore every applicable host requirement before measurement, approval and delivery.

**Acceptance check** · Remove the host checkout, confirm that `missing_host` alone proves no stop, persist the stop and restore the host after restart. Check a local-only recovery with the host absent and show that no host evidence escapes.

[Missing checkout control](checks/README.md#what-can-the-operator-confirm) · [I02](zoom_out_report.md#L71) (Major) · [M03](intermediate_zoom_out_report.md#L29) (Nit)

### G05

**Keep older tests and renewed deadlines out of live advice**

A stale predecessor was refused. After deliberate refiling and ordinary approval, an older result could still displace a newer one in either direction. Separate deadline tests also show that changing the day counts can extend reuse of the same proof.

**Proposal** · Make the operator check observation time and the original review and expiry dates before filing and approving. Archive late measurements separately. Permit a wording correction only with the same measurement and unchanged deadlines. Hold conflicting measurements with indistinguishable times for review.

**Acceptance check** · Take two post-stop measurements on one checkout and reverse their filing order. Repeat with success and failure swapped, a same-proof correction and longer day counts. Require the newest admissible result and the original clocks.

[Three filing orders](checks/README.md#which-result-is-current) · [D01](critic_report.md#L7) (Major) · [F01](critic_report.md#L47) (Major)

### G06

**Keep disputed historical evidence out of future pairs**

Suspending B stopped the current pair. After approval of a fresh C alone, explicit approval of D with the disputed historical source A returned A again. The ledger evaluates the new head and the proposed comparison separately.

**Proposal** · Retain a private incident decision keyed to the source and measurement bindings for as long as that evidence could be reused. Check it at selection, approval and delivery, including after restart or refiling. Close the dispute explicitly. Keep the retention and deletion rules for the underlying content.

**Acceptance check** · Reject disputed A by ID and under a new filing of the same measurement. Accept an independently eligible earlier failure F. Verify that a session opened before the stop cannot release a late answer.

[56-call CLI replay](checks/README.md#can-a-disputed-source-reappear) · [K12](implementation_readiness_report.md#L201) (Major)

### G07

**Preserve the signals behind an ordinary verdict**

All 21 archived continuity rows saved the same control despite one miss. The host probe checks activation and presence but omits them as separate report fields. The CLI checks a proof digest and digest syntax. Capture fingerprints two scripts.

**Proposal** · Retain target visibility and decoy isolation, or reply, layer and receipt signals, as appropriate. Separate byte checks from operator verification of the probe and dependencies. Preserve what historical records actually say. Keep transcripts out of the new reports.

**Acceptance check** · Recompute each new result independently. Reject a self-consistent digest chain whose declared verdict contradicts the raw observations. Show that an old record lacking a field cannot supply that missing fact.

[Four scripted captures and archive](checks/README.md#what-the-ordinary-reports-preserve) · [M02](intermediate_zoom_out_report.md#L19) (Major) · [T01](implementation_readiness_report.md#L213) (Major)

### G08

**Bind a receipt to the activation it claims**

With an active layer and simulated host, both original probes accepted a malformed file or unrelated JSON in the receipt directory. The historical probes establish file presence. A claim of verified activation requires a matching receipt.

**Proposal** · For new claims check freshness, host, store, expected session and qualifying recall with the existing verifier. Preserve a separate file-presence signal for historical reproduction. A qualifying receipt with zero matches does not prove that a note was retrieved.

**Acceptance check** · Test absent, stale, malformed, wrong-store and wrong-session receipts, disagreement with the layer and a valid receipt with zero matches. Report which check failed and withhold unsupported claims.

[Simulated receipt controls](checks/README.md#what-can-the-probes-establish) · [K08](implementation_readiness_report.md#L161) (Major)

### G09

**Separate per-host facts from Plugin menu scores**

Three menu tests combine two hosts. The joint reply can fail while 0.19.0 replied. The 24 teaching and 12 candidate assertions also permit different numbers of physical launches. The saved eight host pairs do not exercise every difference.

**Proposal** · Define one invocation schedule and result-code table. Prefer sharing one fresh turn per host per repeat if the charge format can represent it. Bind the shared observations to each assertion and charge each launch once. Keep both hosts in private controls. Derive the 0.19.0 observation strictly from its own reply and activation signals.

**Acceptance check** · Test an older-host-only failure, a newer-host pre-contact failure, mixed loss and layer/receipt disagreement. Reconcile 24 and 12 assertions with the chosen physical counts. Inspect the final excerpt and its attribution. Reject disclosure of the older host through the newer key.

[Matched pairs and counterexamples](checks/README.md#which-host-supplied-the-evidence) · [Z02](zoom_out_report.md#L21) (Major) · [I03](zoom_out_report.md#L83) (Nit) · [C03](comprehension_report.md#L23) (Major) · [P06](implementation_readiness_report.md#L59) (Major) · [K07](implementation_readiness_report.md#L151) (Major)

### G10

**Choose unfamiliar work by a rule set in advance**

With identical teaching closure and exclusions, creation order selected P17 and arrival order selected P18. Both examples passed both readers. An operator can therefore change the study sample while satisfying the visible record checks.

**Proposal** · Freeze an intake source, eligibility relationship to B, ordering field, tie-breaker and whose exposure counts as prior familiarity. Bind the queue snapshot and exclusions before scoring. Permit a local change bundle as an input if it can establish the required base and change identities.

**Acceptance check** · Have two operators independently apply the same rule to reversed arrival order, tied timestamps, duplicates, known replays and a changed base. Require the same selected work and the same exclusion reasons, or an explicit stop.

[Two synthetic proposal queues](checks/README.md#could-two-operators-choose-different-work) · [C01](comprehension_report.md#L11) (Major)

### G11

**Say exactly what a Finder safety hold blocks**

An exact exit-2 storage refusal is conclusive. It fails ordinary startup and passes the link test. An accepted link can block release even if a test choice correctly predicts it. Several different actions are described as release.

**Proposal** · Classify exact refusals separately from JSON success. Name the affected build and explicitly state what the deployment hold means for teaching, isolated measurements, evidence delivery and scoring. Keep the safety decision independent of any catch.

**Acceptance check** · Check ordinary startup and link startup with the same refusal, an unrecognized error, one acceptance, two acceptances and two verified refusals. Record what remains on hold in each case, including a deliberately failing teaching edit.

[Finder refusal controls](checks/README.md#what-can-the-probes-establish) · [C02](comprehension_report.md#L17) (Major) · [T05](implementation_readiness_report.md#L247) (Major)

### G12

**Close incomplete measurements once and retain confirmed failures**

With missing startup setup, the six-slot Finder example kept a confirmed link failure and an unresolved status. Dropping the two unprepared slots made the classifier reject it. The study also requires a stop for an incomplete phase.

**Proposal** · Distinguish scheduled slots from actual trials. Bind missing slots to setup evidence without charging a test. Prefer an interruption for an incomplete phase. Reserve a verified unresolved score for a complete but inconclusive measurement. Name the terminal record and last valid seal for each.

**Acceptance check** · Skip startup while both link checks fail. Require a single terminal entry, setup costs, no invented executions, retained link failure and hold, null catches and no paired estimate. Contrast a fully executed round with inconsistent repeats.

[Six slots versus four executions](checks/README.md#what-can-the-probes-establish) · [P08](implementation_readiness_report.md#L79) (Major) · [K10](implementation_readiness_report.md#L181) (Major)

### G13

**Make reservations and receipts survive worker loss**

A worker can disappear after paid work starts and before it writes a decision. The register can track enrollment and terminal outcomes. The planned commands do not identify the durable source for in-flight costs.

**Proposal** · Specify the independent writer and configuration, reservation schema, unique attempt IDs, durable acknowledgement of dispatch, exposure and model entry, and an admission transaction that cannot race closure. Bind the recovery record and settle outstanding work once, including lost acknowledgements.

**Acceptance check** · Crash between verified receipt and inference and again after model entry. Race interruption with admission. Repeat every acknowledgement. Require one settlement per incurred charge, no new work after closure and a verifiable recovery record.

[Independent receipt rules](../review-r11/checks/contract.md#preserve-work-as-it-happens) · [P04](implementation_readiness_report.md#L39) (Major) · [K11](implementation_readiness_report.md#L191) (Major)

### G14

**Preserve known costs when exposure is uncertain**

An uncertain delivery can coexist with measured tokens or calls. A measured breach and a missing upper bound can also occur together. Nulling the entire row loses paid work.

**Proposal** · Keep verified usage. If receipt is unknown, mark receipt unknown and evidence bytes null. Leave only unobserved counters null. Compare upper totals in order of precedence, first unbounded, then over, bounded and exact. Retain every known breach in the supporting evidence.

**Acceptance check** · Test measured tokens with uncertain receipt, a breach with a missing upper bound, a bounded unknown exactly at cap, and a fully measured pass. Verify independent recovery totals after a lost response.

[Budget precedence](../review-r07/checks/contract.md#when-an-actual-is-unknown) · [T06](implementation_readiness_report.md#L255) (Major) · [T07](implementation_readiness_report.md#L263) (Nit)

### G15

**Define the bytes that identify each source**

Two files can yield one ledger ID but have different bytes. The version 1 fields require an input digest and a stage file. The triplet writer alone does not emit them or settle each family’s result codes.

**Proposal** · Specify paths, writer, serialization, normalized result codes, observation time and closure order. Freeze E independently of later controls and bind B to the completed controls. Keep registration in one adapter. Define unknown cause at each step, preserving the existing explicit null in saved drafts. Use the original bytes and authoritative ID reconstruction.

**Acceptance check** · Rebuild each binding independently for both stores. Reject a swapped stage, other-store selection, missing input and byte-only reformat even when a typed ID matches. Verify null versus absent and the final stage timestamp.

[Draft and filing comparison](checks/README.md#what-do-the-draft-and-the-reader-actually-say) · [P05](implementation_readiness_report.md#L49) (Major) · [K06](implementation_readiness_report.md#L141) (Major) · [Z05](zoom_out_report.md#L49) (Nit) · [C04](comprehension_report.md#L29) (Nit)

### G16

**Match the capture helper to its callers**

A default decoder silently keeps the last duplicate field. The handoff expects a named callable, an ordered return pair, particular diagnostics and cleanup. The restart sentence can also discard a valid failed measurement.

**Proposal** · Specify `predecessor(reader, key)` returning `(id_or_none, status)`. Reject duplicate fields at decode time, pin the error and cleanup behavior, and keep observer exits in the harness. Restart on lookup failure or changed predecessor. Preserve a conclusive failed test when both lookups agree.

**Acceptance check** · Inject malformed and duplicate responses at each lookup. Check cleanup and a clean-directory retry. Run Writer through the same helper and keep the measured-failure draft on the valid path.

[Decoder and draft controls](checks/README.md#what-do-the-draft-and-the-reader-actually-say) · [P02](implementation_readiness_report.md#L19) (Major) · [K03](implementation_readiness_report.md#L111) (Major) · [Z04](zoom_out_report.md#L41) (Nit) · [C05](comprehension_report.md#L35) (Nit) · [T02](implementation_readiness_report.md#L223) (Nit)

### G17

**Run acceptance against the intended candidate**

The setup commands run the archived driver. Its helpers depend on the directory layout. The R13 example pins a particular tree. The proposed driver, arbitrary candidate and legacy host are not jointly exercised by those examples.

**Proposal** · Publish a single pending change list for the four Tree Ring modifications, nine planned files and any justified helper changes. Name one candidate-aware entry point with explicit imports, pinned helpers, host identities, commands and result paths. Keep the archived examples reproducible.

**Acceptance check** · Use an independently pinned amendment and both hosts. Record what executed. Cover the stopped predecessor, pending inconclusive filing without guidance, refusal and a genuine fresh successor. Make an unintended fallback to the archive fail acceptance.

[Reference driver commands](../review-r12/lesson-transfer/README.md#execute-the-five-commands) · [P03](implementation_readiness_report.md#L29) (Major) · [K04](implementation_readiness_report.md#L121) (Major) · [K05](implementation_readiness_report.md#L131) (Major) · [Z03](zoom_out_report.md#L31) (Nit)

### G18

**Create drafts during teaching and label the planned commands**

A planned teaching command reads as available. Instructions for E and B drafts appear after decisions, even though approval and selection need the drafts first.

**Proposal** · Label the proposed study and identify team and solo up front. Put draft creation and checks beside teaching steps 2 and 3. Give the candidate command only measurement duties. State that preparation ends before selecting a proposal if E lacks a repeatable failure on the designated key.

**Acceptance check** · Start without a selected proposal. Complete teaching and both approvals before revealing a case. Confirm zero candidate drafts and no selection after a nonqualifying edit. Distinguish the actual rehearsal command from the future teaching command.

[Required stage order](../review-r07/checks/contract.md#seven-closures) · [F02](critic_report.md#L57) (Major) · [T04](implementation_readiness_report.md#L239) (Major) · [T03](implementation_readiness_report.md#L231) (Nit)

## 🟢 Nits

### G19

**Show only choices the selector can return**

A paired request exposes the current explanation and option C even though extraction returns no C quotation. The text also calls the checked command, model and copying wrapper the reader.

**Proposal** · Give the model option C and its text only for a current-only request with an explanation. Name the command that verifies, the model that chooses and the wrapper that copies in every account of the results.

**Acceptance check** · Inspect prompts and outputs for current, past and both. A paired answer must return two attributed observations, two procedures or a refusal. Retain the 22 requested, three other and 11 declined choices over 36 supported requests.

[Rendered prompt and extraction](checks/README.md#what-do-the-draft-and-the-reader-actually-say) · [D03](critic_report.md#L29) (Nit) · [F03](critic_report.md#L65) (Nit)

### G20

**Describe the actual lookup and temporal observations**

The missed-note example can reverse the stored and queried labels. The temporal example infers confusion even though the follow-up also supplied the requested period.

**Proposal** · Identify `Willow_A` as the stored label and `Willow-A` as the lookup. Report the first-stop question’s answers in each order. Keep the supplied time label and the change in available evidence visible.

**Acceptance check** · Check the names against the controlled edit. Check the three wrong answers with the pair and three correct answers with the requested period alone. Avoid assigning a mental state or isolating a causal effect from that comparison.

[Feature wording and citations](critic_report.md#L75-L93) · [F04](critic_report.md#L75) (Nit) · [F05](critic_report.md#L85) (Nit)

### G21

**Report the trigger and the scoring unit that were tested**

The replay’s trigger differs from future team events. Individual rotation hits can also be mistaken for complete proposal catches. Neither result establishes a general learning advantage.

**Proposal** · State the replay rule of at least two streams with changed inputs or four revisions since the last batch. Label disagreement and missed-failure triggers as proposed. Report the three-rotation requirement alongside the proposal denominator.

**Acceptance check** · Reconcile five, four and five individual hits for none, prior and revised with 0/6 proposals for each. Keep two gains and two losses at the rotation level. Preserve the equal budget and single-history limit on timing results.

[Archived choices](../lessons/results/selection_summary.json#L4-L19) · [F06](critic_report.md#L95) (Nit) · [T08](implementation_readiness_report.md#L271) (Nit)

## Traceability matrix

Each finding ID opens the corresponding stage observation. Each action ID opens the proposed change and its acceptance check. Design lines refer to the [frozen snapshot](design/2026-12-21-tree-ring-repository-lessons-design.md). The [CSV](traceability.csv) includes reviewer roles, the full titles and source report locations.

| Finding | Stage | Reviewer severity | Observation | Action | Action severity |
|---|---:|---|---|---|---|
| [Z01](zoom_out_report.md#L11) | 5 | Major | Recovery can demand an impossible suspension | [G03](#g03) | Blocker |
| [Z02](zoom_out_report.md#L21) | 5 | Major | The Plugin menu and the evidence have different host scopes | [G09](#g09) | Major |
| [Z03](zoom_out_report.md#L31) | 5 | Nit | Reuse one amended acceptance suite | [G17](#g17) | Major |
| [Z04](zoom_out_report.md#L41) | 5 | Nit | Reject duplicate fields at the shared response boundary | [G16](#g16) | Major |
| [Z05](zoom_out_report.md#L49) | 5 | Nit | Keep draft and provenance mechanics behind existing interfaces | [G15](#g15) | Major |
| [I01](zoom_out_report.md#L59) | 5 | Major | Containment and recovery depend on a retained evidence body | [G03](#g03) | Blocker |
| [I02](zoom_out_report.md#L71) | 5 | Major | A missing a0lite checkout can prevent containment | [G04](#g04) | Major |
| [I03](zoom_out_report.md#L83) | 5 | Nit | Plugin evidence and study scoring use different predicates | [G09](#g09) | Major |
| [C01](comprehension_report.md#L11) | 6 | Major | Selecting an unfamiliar proposal | [G10](#g10) | Major |
| [C02](comprehension_report.md#L17) | 6 | Major | What a Finder release hold stops | [G11](#g11) | Major |
| [C03](comprehension_report.md#L23) | 6 | Major | Plugin measurement and accounting | [G09](#g09) | Major |
| [C04](comprehension_report.md#L29) | 6 | Nit | Unknown explanations in drafts and filings | [G15](#g15) | Major |
| [C05](comprehension_report.md#L35) | 6 | Nit | When to restart capture | [G16](#g16) | Major |
| [D01](critic_report.md#L7) | 7 | Major | A late filing can displace a newer measurement | [G05](#g05) | Major |
| [D02](critic_report.md#L19) | 7 | Major | Mandatory suspension has no recovery path for an expired head | [G03](#g03) | Blocker |
| [D03](critic_report.md#L29) | 7 | Nit | A paired request exposes an explanation the selector cannot return | [G19](#g19) | Nit |
| [F01](critic_report.md#L47) | 7 | Major | Make the operator responsible for preserving the original deadlines | [G05](#g05) | Major |
| [F02](critic_report.md#L57) | 7 | Major | Identify the teaching command as planned | [G18](#g18) | Major |
| [F03](critic_report.md#L65) | 7 | Nit | Name the role behind each result | [G19](#g19) | Nit |
| [F04](critic_report.md#L75) | 7 | Nit | Distinguish the stored project label from the lookup label | [G20](#g20) | Nit |
| [F05](critic_report.md#L85) | 7 | Nit | Report the observed answers and the supplied time label | [G20](#g20) | Nit |
| [F06](critic_report.md#L95) | 7 | Nit | Define the trigger that the replay actually tested | [G21](#g21) | Nit |
| [M01](intermediate_zoom_out_report.md#L9) | 8 | Blocker | The required investigation fails on the study’s restored base | [G01](#g01) | Blocker |
| [M02](intermediate_zoom_out_report.md#L19) | 8 | Major | Ordinary reports omit evidence needed to recompute the verdict | [G07](#g07) | Major |
| [M03](intermediate_zoom_out_report.md#L29) | 8 | Nit | Separate the full demonstration from single-key recovery | [G04](#g04) | Major |
| [P01](implementation_readiness_report.md#L9) | 9 | Blocker | The two checkout visits cannot be charged as written | [G02](#g02) | Blocker |
| [P02](implementation_readiness_report.md#L19) | 9 | Major | The acceptance harness calls an undocumented runner interface | [G16](#g16) | Major |
| [P03](implementation_readiness_report.md#L29) | 9 | Major | The example commands bypass the new acceptance entry point | [G17](#g17) | Major |
| [P04](implementation_readiness_report.md#L39) | 9 | Major | The independent meter and register have no write protocol | [G13](#g13) | Major |
| [P05](implementation_readiness_report.md#L49) | 9 | Major | The provenance verifier cannot reconstruct its source bytes | [G15](#g15) | Major |
| [P06](implementation_readiness_report.md#L59) | 9 | Major | Plugin repeats and source attribution have two interpretations | [G09](#g09) | Major |
| [P07](implementation_readiness_report.md#L69) | 9 | Major | Expired and withdrawn heads lack a containment procedure | [G03](#g03) | Blocker |
| [P08](implementation_readiness_report.md#L79) | 9 | Major | A skipped assertion has two possible endings | [G12](#g12) | Major |
| [K01](implementation_readiness_report.md#L91) | 9 | Blocker | Investigation fails on the required original base | [G01](#g01) | Blocker |
| [K02](implementation_readiness_report.md#L101) | 9 | Blocker | Recovery requires a suspension unavailable for some heads | [G03](#g03) | Blocker |
| [K03](implementation_readiness_report.md#L111) | 9 | Major | The proposed capture API omits requirements in the helpers | [G16](#g16) | Major |
| [K04](implementation_readiness_report.md#L121) | 9 | Major | The extended handoff does not run on an arbitrary amendment | [G17](#g17) | Major |
| [K05](implementation_readiness_report.md#L131) | 9 | Major | Historical changes and pending files need separate inventories | [G17](#g17) | Major |
| [K06](implementation_readiness_report.md#L141) | 9 | Major | The provenance writer lacks a file and result-code contract | [G15](#g15) | Major |
| [K07](implementation_readiness_report.md#L151) | 9 | Major | Plugin measurement lacks a unit of execution | [G09](#g09) | Major |
| [K08](implementation_readiness_report.md#L161) | 9 | Major | A receipt file alone cannot identify the activation | [G08](#g08) | Major |
| [K09](implementation_readiness_report.md#L171) | 9 | Major | The two checkout visits conflict with the filing intervals | [G02](#g02) | Blocker |
| [K10](implementation_readiness_report.md#L181) | 9 | Major | Missing Finder setup cannot produce the specified result | [G12](#g12) | Major |
| [K11](implementation_readiness_report.md#L191) | 9 | Major | Independent receipt and closure writes need a persistence protocol | [G13](#g13) | Major |
| [K12](implementation_readiness_report.md#L201) | 9 | Major | A disputed historical source can be selected again | [G06](#g06) | Major |
| [T01](implementation_readiness_report.md#L213) | 9 | Major | Say which digest checks the CLI actually performs | [G07](#g07) | Major |
| [T02](implementation_readiness_report.md#L223) | 9 | Nit | Put the restart instruction with the failed lookup | [G16](#g16) | Major |
| [T03](implementation_readiness_report.md#L231) | 9 | Nit | Name the preparation stop case | [G18](#g18) | Major |
| [T04](implementation_readiness_report.md#L239) | 9 | Major | Move draft creation into teaching | [G18](#g18) | Major |
| [T05](implementation_readiness_report.md#L247) | 9 | Major | Limit the JSON-success rule to the successful Finder branch | [G11](#g11) | Major |
| [T06](implementation_readiness_report.md#L255) | 9 | Major | Keep measured usage when delivery is uncertain | [G14](#g14) | Major |
| [T07](implementation_readiness_report.md#L263) | 9 | Nit | Give the budget outcomes an order of precedence | [G14](#g14) | Major |
| [T08](implementation_readiness_report.md#L271) | 9 | Nit | State the unit of the zero score | [G21](#g21) | Nit |

## Scope and independence

[5 · Initial architecture review](zoom_out_report.md) · [6 · Comprehension test](comprehension_report.md) · [7 · Feature review](critic_report.md) · [8 · Second architecture review](intermediate_zoom_out_report.md) · [9 · Implementation readiness](implementation_readiness_report.md)

The structural reviewer recorded no findings. Stage 8 saw the initial report as required. Its confirmations retain their original IDs. No other stage used the new reports as inputs. These are separate AI review contexts using the same model and a shared workspace. They do not constitute independent authenticated deployment review.

The [method](README.md) distinguishes static review, real CLI exercises on synthetic records, ordinary scripted captures, record-reader checks and simulations. No team transfer trial ran. No policy, ledger, production code or approved design changed in response to these new findings. The [two R14 edits](../review-r14/goldfish_review_report.md) remain accepted.
