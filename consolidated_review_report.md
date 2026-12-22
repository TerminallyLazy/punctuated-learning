# Tree Ring Memory · Consolidated review

[Approved design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · EGM stages 5–9 · 21 December 2026 · Local pilot `3ad0746`

**Keep the local lookup. Hold the new team-learning experiment until its inputs and scoring can be trusted.** A teammate can retrieve a checked observation from the research branch. The evidence has yet to show that a lesson helps a new agent choose a better test. A study using the current plan could unknowingly switch builds, change a lesson between turns or exclude the very regression an agent selected.

| Decision | What can proceed |
|---|---|
| **Existing pilot** | Continue direct inspection on an eligible, trusted checkout. Use the operator’s stop procedure. Discard work that overlaps a safety stop. |
| **Amended build** | Require acceptance evidence for the new revision. A pass on the original build establishes the baseline only. |
| **Team experiment** | Resolve the six blockers below before collecting scored decisions. Settle the scoring and handling rules before the first round. A software test pass cannot establish a learning benefit. |
| **Shared deployment** | Still blocked. One trusted operator is authorized locally. Shared use requires independent, authenticated review. The review agents cannot provide that authorization. |

The ten reviewer passes produced **62 observations**. They reduce to **14 actions**, with six blockers, six major changes and two small corrections. The [traceability matrix](#traceability-matrix) and [CSV](review-evidence/traceability.csv) preserve every original rating. Overlap among reviewers is a reason to combine work, never an additional experiment.

## The result that matters most

**The reader gave the same choices for two different proposals in every family and evidence condition.** Within each pair, different checks actually failed. For example, the Finder cleanup edit required a startup test while the scanner edit required a status test. The reader repeatedly chose the symbolic-link test for both.

| Archived question | Result | What it supports |
|---|---|---|
| Could a reader answer questions about past work? | [57/96 without a record, 76/96 with the current result, 80/96 with a pair](lessons/results/comparison.json) | A compact pair helped on these questions. There were 32 questions in three orders. |
| Could a reader pick the first test to catch an edit? | [5/18 without a record, 4/18 with the prior record, 5/18 with the revision](lessons/results/selection_summary.json) | No improvement in aggregate catches for the revised record. Each condition caught **0/6** edits in all three orders. |
| Did its choices change between proposals with the same menu? | [9/9 matched sequences across three families and three conditions](review-evidence/proposal_sensitivity.md) | A useful diagnostic for the next study. This exploratory comparison uses the same six edits. It cannot establish why the reader chose those tests. |

These experiments tested different tasks. The first-test study supplied the case and varied reviewed records. It did not compare independent teammates with one agent. The two records also cost more input tokens on average than the no-record condition. The most informative next test is whether new, blinded proposals lead to better first choices at equal preparation budgets.

## Recommended sequence

1. **Before risky work**, confirm the stop and the test subject. A01 and A02 govern recovery and acceptance.
2. **Before teaching**, fix the lesson-selection rule, the budget and the measurement menu. Use A03, A05 and A06. Prepare the read and scoring rules in A04, A07 and A08.
3. **Before scoring**, run the negative cases with disposable fixtures. Then collect nine frozen decisions on the next eligible proposal. Measure every control independently. Report null results, failures, exposures and costs.
4. **After a round**, change no model, permissions, shared workflow or required checks on the strength of the round alone. Keep supported lookup available if the team shows no advantage.

The actions below are review recommendations. The design, branch, archived experiments and approval rules remain unchanged. Names of proposed files refer to the design’s proposed `lesson-transfer/` directory beside the frozen packet.

## 🔴 Blockers

### A01 · Confirm a stop before accepting another result

*Local recovery · D1, S1, F1, T1, M4*

The [runner](Tree-Ring-Memory/scripts/repository_lessons/capture.py) timestamps the result after testing. [Suspension](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) preserves the head ID. An earlier outcome can therefore carry a later timestamp. The [ordering check](review-evidence/reproduction.md#5-when-the-capture-runner-assigns-the-measurement-time) used a simulated stop. It did not attempt to approve such an observation.

**Operator sequence** · Stop delivery of the suspect lesson. Run `suspend --expected ID` with the key, actor and reason. Issue a separate `recall --lesson KEY`. Require the expected ID, `suspended`, empty context and zero usable bytes. A dirty checkout can also produce zero bytes. Disable the affected delivery path if the stop is unconfirmed. Discard all overlapping captures, then start a new one. File against the suspended ID, confirm `pending_review` on the tested checkout and approve only the new ID and proof. Read again before delivery.

**Pass when** an overlapping run is discarded, a delayed pre-stop submission remains rejected through restart, rollback and pruning, and an unrelated ready key remains usable. Include a three-attempt case. If A supplied disputed history to B, suspend B and approve a fresh C without A. Inspect both source reports before selecting any future contrast. Use `withdraw` for series removal. Today the trusted operator must enforce exclusion of a disputed older source and the start boundary. The timestamp rule alone enforces neither.

### A02 · Prove which checkout passed

*Amended build · M1, P6, K1, K9, K11*

[Replay tools](intermediate_zoom_out_report.md) can force the checkout back to `3ad0746`. Keep those tools and their original identity checks for the baseline. For amended acceptance, use a disposable checkout explicitly pinned to the intended new commit, newly built binaries, an empty ledger and fresh evidence. Record the expected and observed full commit, tree, binary digest, check version and applicable host at start and finish. Reuse the [subject checks](lessons/experiments/cutoff_probe.py), [Reader](lessons/experiments/capture.py) and [checked quotation](lessons/experiments/quote_reader.py). Document the exact amended steps alongside the new tests. Verify relative links and command help for both operator edits.

**Pass when** changing only documentation forces a fresh live review, a result labeled with the old revision fails the amended gate, and a new capture and review produce an exact quote on the intended revision. Run the [old missing-writer fixture](lessons/experiments/stress.py) only in isolation. Strict recall must hold an untested descendant. With the old list the offline override can miss that edit. The expanded list must identify it. Never use `--allow-unchanged` in live `scan` or `recall`.

### A03 · Freeze a fair, blinded comparison

*Study design · C3, P2, K7*

The [teaching procedure](lessons/team_round.md#how-to-run-the-next-round-with-a-team) collects competing predictions. The plan leaves the final choice of evidence open. A trusted operator could unintentionally favor one condition or reveal the answer.

**Proposed comparison rule** · Before teaching, require numerical caps for total tokens, checks, time and operator review per condition. Split the same total between two independent predictions or two sequential solo passes. Log failed attempts. Require one prediction, test ID and refuting observation per pass. Use a fixed template and the same evidence fields for both conditions. Run all controls on base, isolated edit and restoration. Accept a causal claim only if its distinct prediction survives and the competing explanation fails a discriminating test. Otherwise label the cause unknown. Preserve both predictions separately. Freeze identical records as a valid null result. If an arm cannot produce an eligible lesson, log the failed preparation and exclude it from any claim of paired gain.

| Owner and step | Required handoff and rejection condition |
|---|---|
| Operator before teaching | Freeze `plan.json` with run ID, budget and allocation, family, menu order, versions, baseline, selection rule and retention. Bind `predictions.jsonl`, run reports and approved lesson IDs to the plan before selecting the next proposal. |
| Operator before deciding | Freeze private `case.json` with proposal ID, description, base and target identities, eligible IDs and exclusions. Give `decide.py` only a public projection containing proposal ID, description, menu, schedule and the references needed for its condition. Keep target code, target ID, execution commands and outcomes outside the reader’s inputs. |
| `decide.py` before measurement | Record one row per proposal, condition and rotation. Include status, decoded choice, expected and observed IDs, exposure, timing and cost. Require all nine unique rows. The operator saves the SHA-256 digest of the closed log separately before any candidate measurement. |
| `measure.py` then `score.py` | Verify the operator-held digest and frozen case before building. Bind raw repeated checks, subject identities, tool versions and timing to `measurements.json`. Recompute `score.json` from the verified log and raw repeats. Hash exact closed UTF-8 file bytes, including line endings. Compare with previously held values, never a replacement digest supplied by the changed file. |

**Pass when** changing the target or a byte of the log, hiding a duplicate rotation in nine rows, removing an arm, passing target data into the decision input or recording a late choice prevents a valid score. Digests depend on the local operator’s custody. They do not authenticate another reviewer.

### A04 · Pin each lesson and account for exposure

*Delivery · P1, K5, M2, I2, F4, F9*

The [current read gate](lessons/experiments/handoff.py) checks the latest available record. For each evidence condition compare the validated base, key, check, host and current ID with the frozen condition before each call and on return. Compare the whole row for change within the call. Use the [existing evaluation pattern](lessons/experiments/quote_eval.py). A no-record decision receives no lesson. A valid successor between turns must not enter the frozen comparison.

**Pass when** a mismatch before dispatch sends no evidence and makes zero model calls. If a stop or change is observed at the final check, suppress the result. Keep a confirmed [provider receipt](lessons/experiments/quote_timing.py) even on inference or validation failure. Record dispatch, receipt, byte count, answer release and decision ID separately. Mark uncertain receipt unknown. Test replacement between orders, a stop during generation and failure after receipt. Reject a mixed-ID comparison. A stop after the last check cannot recall information already sent. The [archived 386-byte exposure](lessons/results/quote_inflight.json) and [simulated error paths](review-evidence/reproduction.md#4-a-missing-count-after-handoff) are different tests.

### A05 · Map every choice to measurable evidence

*Host and menus · Z1, I3, C4, C5, D5, P3, K3, K4, T2*

The [eight capture cases](lessons/operator.md#checks-for-this-repository) are the ordinary set. [Search](lessons/experiments/route.py) adds `guide_version` and `stop_cutoff` for ten descriptions. The [four additional controls](lessons/experiments/boundary.py) require exact keys. A search match never releases evidence. The following mapping is a recommendation for the next study. Freeze the same key and menu in both evidence conditions before teaching.

| Family | Proposed exact evidence key | Three menu choices and how to measure them |
|---|---|---|
| Writer | `writer_boundaries` | `implicit` recalls an omitted project name, `explicit` recalls the named project, `decoy` keeps an unrelated project hidden. |
| Finder | `finder_boundaries` | `status` remains active and `startup` succeeds beside an ordinary macOS Finder metadata file (`.DS_Store`). `link` requires startup to refuse a symbolic link of that name. Use the independent check in A06. |
| Plugin | `plugin_0190` on a0lite 0.19.0 | `reply` requires a completed reply on both pinned hosts. `old` and `new` require the Global layer active and its activation receipt present on 0.10.1 and 0.19.0 respectively. Measure both hosts independently. |

[The wrapper](lessons/live.py) accepts one host. Use `plugin_0101` only for measurement and direct inspection on 0.10.1. Model turns use 0.19.0, including questions about local checks. Keep the pinned tool-free reader and independent sessions. The [ordinary host turn](Tree-Ring-Memory/scripts/repository_lessons/host_turn.py) recognizes a specific pre-contact error or complete success. Use the [research host instrument](lessons/experiments/intervention_host.py) for a reply without Global proof. A Global receipt records activation evidence. It does not establish that a particular note was retrieved.

**Pass when** an old-host model request produces no calls, a matching direct read works, and a completed reply without Global activation earns reply credit only if both hosts replied. Missing prerequisites stay unresolved. A reader can reach the writer example through `show writer_boundaries --time current --field why` on an approved record with a supported explanation.

### A06 · Make link acceptance a measurable failure

*Finder · Z2, I1, P4, K2*

The [Finder fixture](Tree-Ring-Memory/scripts/repository_lessons/checks.py) requires link refusal before returning. [Simulated startup outcomes](review-evidence/reproduction.md#1-finder-distinguishes-ordinary-failure-but-loses-the-link-failure) show unexpected acceptance and broken setup collapse into the same unavailable result. The test demonstrates a scoring gap. No real link acceptance was observed.

**Pass when** `measure.py` tests status, regular startup and link refusal independently on both repeats, with a valid passing base. Confirmed refusal passes. Confirmed acceptance on both runs fails the safety assertion and credits a reader who chose `link`. A broken setup or disagreement stays unresolved. Keep running the other controls. Use a new check digest and a new baseline for this changed instrument. Preserve the six historical edits unchanged.

## 🟡 Major changes

### A07 · Give each proposal one vote

*Scoring · P5, K6, T4, M3, Z4, C2*

Derive the set of failed assertions from two stable candidate repeats after two passing base repeats. Separate stable candidates with no detected regression from setup failures, mixed repeats and invalid baselines. Report all three groups. For detectable regressions, count an arm as a catch if all three choices belong to the failing set, even if different tests caught it. A/B/C select tests. Reserve D for abstention after verifying it fits the one-token limit. Distinguish malformed output, abstention, a withheld read and suppression after dispatch. They earn no credit on a detectable regression. A missing row or contaminated comparison invalidates the comparison.

Pair team versus solo first and show each against no record. A team gain means the team caught the proposal across all three positions while its comparator missed. A loss is the reverse. Keep per-position counts as diagnostics. The [archived six edits](review-evidence/proposal_sensitivity.md) must yield **zero** proposal gains and losses, even though revised versus absent evidence differs in four individual choices.

**Pass when** fixtures cover multiple detectors, one-order improvement, abstention, an invalid token, missing data, unequal budgets and stable edits. Match a withheld read to a retest by proposal, key, check version and applicable checkout and host. Only count a stable repeat when they match and the outcome repeats. Report the elapsed time from hold to verified retest and separate the first decision’s latency from full measurement time. Running every control cannot establish time saved. Report preparation and use costs separately. Do not claim useful advice was lost without observing its effect on a decision.

### A08 · Apply separate rules to current and past results

*Recall · Z3, C1, D6, F6*

Validate the current head on the exact live clean checkout and applicable host. The [historical comparison](Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs) belongs to a different point in time. Require the explicitly selected, distinct, retained ID with the same lesson, check and probe digest, an opposite conclusive outcome, non-later observation and filing times, an open review window and no suspension. Keep the recorded revision and host on the quote. The older revision need not equal the current one. Only the head supplies guidance. The ledger owns eligibility. The [recipient](lessons/experiments/recipient.py) checks the resulting envelope and live identity.

**Pass when** losing a selected contrast withholds the entire pair before any compression. With no contrast selected, a current lookup may work. A past or pair request must fail closed. For teammates require a field on direct comparisons. [Unfiltered `show --time both`](review-evidence/reproduction.md#3-two-ways-to-ask-for-both-periods) is an operator summary that can return only the present. Check 6,000 UTF-8 bytes before field selection and 2,048 formatted model tokens including the output token separately. Test each limit at and just over the boundary. Prefer explicit fields for consequential choices. [Three of 36 supported requests](lessons/results/quotation_summary.json) returned the wrong field despite exact copying.

### A09 · Cite the run and prepare a caution before filing

*Capture · D4, P7, K8, T3*

The [historical writer quote](lessons/results/rehearsal.json) identifies PR 74 for the controlled `Willow_A` failure. Treat that reference as background. For future records cite the measured run and report, verify report and proof digests, and label cause as controlled, reported, hypothetical or unknown. Preserve the original example with a note about its limitation.

**Pass when** an operator can reconstruct the failure and control results from the citation alone. For an actionable measured failure, add a specific caution to the [draft](Tree-Ring-Memory/scripts/repository_lessons/capture.py) before `record`. Test that a filed failure without guidance cannot be approved until replaced by a successor, and that inconclusive results cannot carry guidance. A successful hash check does not prove the proposed cause.

### A10 · Name the operator’s trust and retention duties

*Operations · D2, F7, C6*

Build and run only reviewed code and tools on an idle checkout under a trusted account. A temporary home isolates test state. Code running as the same user can still reach the [private ledger](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/private.rs). Exclude untrusted proposals or isolate them from live data before execution. Verify dependencies outside Git separately.

**Pass when** the operator can identify where each record lives and when it loses eligibility. The local ledger defaults to review at 30 days and expiry at 90 days from observation, without renewal on read. Retain minimal IDs and stop cutoffs. Require a named owner, deletion dates and handling of reports, copies and research exports in the plan before collection. Keep prompts, credentials, reasoning and conversations out. Never infer that ledger expiry erases other copies. The team has yet to evaluate the pilot’s retention windows.

### A11 · Keep one lesson recoverable at the listing limits

*Long histories · I4, D3, S2, F10*

[Capture](Tree-Ring-Memory/scripts/repository_lessons/capture.py) uses a global scan even for one key. Reuse the [exact-key predecessor read](lessons/experiments/boundary.py) for individual captures. Preserve the existing whole-list limits. If the pilot retains the main runner unchanged, explicitly limit that workflow and document its failure mode.

**Pass when** 257 keys cause a full scan to fail while exact lookup and the proposed per-key capture still work. At 513 entries, operator history must reject the whole request. Include pruned markers in both fixtures. Narrow the history promise to these limits and defer pagination.

### A12 · Describe what the existing experiments measured

*Evidence · F2, F3, F8*

Replace ambiguous claims with the actual denominators. [File and host matching](lessons/results/replay.json) withheld all nine changed outcomes and 44 stable ones, reusing 67 stable results. Only the tests revealed which outcomes changed. The [writer experiment](lessons/results/stress.json) shows why that shortcut remains offline. [Routing](lessons/results/routing-ten.json) found the intended key for 29 of 40 questions with words, 21 with MiniLM and 27 with the combined score across ten lessons. A match still requires user confirmation and fresh validation.

**Pass when** the document distinguishes finding a key, answering a question, choosing a useful test and detecting an actual reversal. Keep [triggered reviews](lessons/results/cadence.json) as a hypothesis about timing. At 20 rechecks the schedules eventually found the same five of eight changes on one history. Trigger a focused investigation on a consequential disagreement, contradiction or missed failure. No result here justifies automatically changing a deployed policy.

## 🟢 Small corrections

### A13 · Describe the prune count accurately

*Cleanup · K10, P8, T5*

The [preview](Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) counts expired bodies. Check the count, apply pruning only when intended and verify the remaining count. Expired text stays unavailable before cleanup. K10 rated the promised body preview impossible. The pilot needs a count, so the action is a wording correction. Adding access to expired content would expand the design.

### A14 · Identify the governing decision and feature flag

*Documentation · S3, F5, T6*

Label the [brief](lessons/concepts_brief.md) and [verification record](lessons/verification.md) as earlier evidence. The author’s 21 December decision in design line 14 governs review authority. The [CLI](Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml) exposes one `repository-lessons` flag and forwards it to both crates. Check the revised text against CLI help.

## Traceability matrix

Each reviewer ID appears in one row below. The three right-hand columns preserve its original rating. Priorities reflect the cost of acting on a false result. A01 is elevated because a fresh post-stop measurement is an explicit condition of the pilot. A04 treats confirmed receipt and lesson identity together because both must survive one failed request. A13 is reduced for the reason given above. Other lower-rated observations are grouped with the action that addresses them.

| Action | Priority | Blocker findings | Major findings | Nit findings |
|---|---|---|---|---|
| **A01** · Local recovery | Blocker | — | D1, S1, F1, M4, T1 | — |
| **A02** · Amended build | Blocker | K1 | M1, P6, K9 | K11 |
| **A03** · Study design | Blocker | P2 | C3, K7 | — |
| **A04** · Delivery | Blocker | P1 | I2, F4, M2, K5 | F9 |
| **A05** · Host and menus | Blocker | K3, K4 | Z1, D5, P3, T2 | I3, C4, C5 |
| **A06** · Finder | Blocker | K2 | Z2, I1, P4 | — |
| **A07** · Scoring | Major | — | C2, P5, K6, T4 | Z4, M3 |
| **A08** · Recall | Major | — | Z3, C1 | D6, F6 |
| **A09** · Capture | Major | — | D4, P7, K8, T3 | — |
| **A10** · Operations | Major | — | D2 | C6, F7 |
| **A11** · Long histories | Major | — | D3, S2 | I4, F10 |
| **A12** · Evidence | Major | — | F2, F3 | F8 |
| **A13** · Cleanup | Nit | K10 | — | P8, T5 |
| **A14** · Documentation | Nit | — | — | S3, F5, T6 |
| **62 observations** | **14 actions** | **7** | **36** | **19** |

[Download the detailed matrix](review-evidence/traceability.csv) for reviewer, stage, original severity, design lines, summary and action. [Open the searchable review](tree-ring-review.html) to filter those rows and inspect the original stage reports.

## Review record

| Stage | Design lines | Reviewer scope | Observations |
|---|---|---|---:|
| [5 · Initial architecture](zoom_out_report.md) | 1–286 | Two reviewers | 8 |
| [6 · Comprehension](comprehension_report.md) | 1–286 | One reader, document alone | 6 |
| [7 · Feature critique](critic_report.md) | 1–150 | Design, structure and style | 19 |
| [8 · Second architecture review](intermediate_zoom_out_report.md) | 1–286 | Fresh review of prior recommendations | 4 |
| [9 · Implementation readiness](implementation_readiness_report.md) | 151–286 | Readiness, codebase and style | 25 |

Ten separate reviewer contexts completed all five stages. No reviewers failed. They used the [same 67 linked inputs](review-evidence/linked-files.txt) except for the document-only comprehension test. The second architecture review also examined the three earlier reports. Reviewers inspected code and evidence without executing the project. Reviewer agreement adds no independent experimental observations.

The review lead verified the [design and linked file hashes](review-evidence/inputs.sha256), all 156 research manifest entries, 64 public proofs against Git and 12 recipient tests. The archive audit reconstructed 598 prompts. Five [controlled Python checks](review-evidence/reproduction.md) and a [paired reanalysis](review-evidence/proposal_sensitivity.md) are reproducible. These checks ran without a new Rust build, live model inference, a live ledger or unseen proposals. The 627 default and 649 feature test counts come from [archived build records](lessons/results/builds.json).

**Reviewed revision** · `3ad0746213952b8d98fb5f0e093b47f9cb843025`  
**Design SHA-256** · `a92a711643f74061921d472789e558fce0dab609836c2e7bec5a9d109f7f4ba6`

The offline packet contains the reports, approved design, research material, 28 cited repository files and the Tree Ring license. Use the [recovery guide](lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) for a full Git checkout. From the extracted root, `sha256sum --quiet -c review-evidence/packet.sha256` verifies the enclosed files.
