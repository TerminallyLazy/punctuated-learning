# What a later agent should be able to verify

**Field study · Tree Ring Memory · 21 December 2026**  
[Overview](README.md) · [Interactive results](lesson_lab.html) · [Plans and reruns](REPRODUCE.md) · [Goldfish findings](reviews/index.md)

The evidence favors a limited form of self-improvement. Save a reproducible failure, use it to challenge a proposed change, and let the next worker see the evidence that still applies. A more accurate explanation alone did little for choosing a regression test. **The reusable improvement here is a better set of checks.** We have no evidence that a team should modify its own running model or deploy on a biological timetable.

## 1. The team learned three different things

| Question | Initial evidence | Stronger test and result | What remains uncertain |
|---|---|---|---|
| Why did a later workflow miss the note? | [#60](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/60) restored one path. That test supplied a project name. The omitted path changed in [#74](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/74). | With the #73 writer, adding the #74 assignment, helper and necessary visibility restored three omitted labels. Skipping the assignment on #74 lost all three. Explicit labels worked throughout. The unrelated note stayed hidden. | Explicit project scope, three names, one local layout. The earlier transplant involved more than one line. |
| Is a reply proof of memory? | In [#76](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/76), a scripted turn succeeded on a0lite 0.10.1. The same plugin failed on 0.11.3 and 0.19.0. [#77](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/77) changed field access and exception handling. | Crossed the two source versions, two ways of reading the host configuration, two exception handlers and three hosts. Sixteen combinations yielded a reply and Global proof. Four replied without it. Four failed before the provider call. | Scripted, ordinary turns in temporary homes. A receipt establishes a particular activation event. It cannot show whether the model used a memory to decide. |
| What fixed Finder metadata? | [#78](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/78) changed the scanner and receipt handling. I predicted that startup would follow the scanner. | The first four combinations contradicted that prediction. In eight further combinations, status followed the scanner and startup followed normal per-adapter invalidation in `manifest.rs`. The all-receipt path made no difference on this healthy fixture. | Linux fixtures created a regular `.DS_Store` and a link. They do not reproduce every Finder, filesystem or broken-adapter state. |

All 40 combinations ran twice with matching outputs. The four writer conditions each exercised three names with and without explicit labels. An early unscored host run stopped when it encountered a reply without Global memory. The initial probe had no category for it. The [amendment](data/intervention_plan.md) describes the new, separately hashed probe and a full restart. The Finder follow-up was designed after seeing the first result. [Controlled variations](results/interventions.json) · [Which routines matter](results/finder_paths.json)

The ten current lessons consist of six source-based explanations and four controlled ones, including the stop experiment below. Even a controlled claim names the observed conditions. A red test alone is insufficient to diagnose its cause.

## 2. When to stop trusting an earlier lesson

We built [21 commits](data/history.txt) spanning #59 through #78 and the local timeline branch. Each check started where the corresponding behavior was testable. Earlier unsupported cells are blank. A second run reproduced all 121 check results. Comparisons traverse 120 adjacent code or host changes. Nine changed the measured behavior. These are overlapping, retrospectively selected comparisons around known fixes. A stable test result does not prove that every sentence of guidance stayed correct.

| Invalidation rule | Changed outcomes withheld / 9 | Changed outcomes reused | Stable results withheld / 111 | Stable results reused |
|---|---:|---:|---:|---:|
| Repeat last answer | 0 | 9 | 0 | 111 |
| Repository commit only | 8 | 1 | 104 | 7 |
| Selected paths only | 8 | 1 | 37 | 74 |
| Selected paths plus relevant host | 9 | 0 | 44 | 67 |
| Exact revision plus relevant host | 9 | 0 | 111 | 0 |

The last row requires a new check on every edge in this panel. These are simulated decisions against actual replays. None measures prompts already delivered to an installed agent. [Checks and edges](results/replay.json) · [Repeat digest](results/repeat.json)

**The clean retrospective result was misleading.** We edited the writer to store underscores for hyphens. All the original watched reader paths matched. The shortcut would have reused the earlier recommendation. An exact check withheld it, a repeat confirmed the failure, and comparing the revisions suggested `actions/remember.rs`. Restoring the writer restored recall. The operator capture now includes that file. A changed dependency list still cannot certify a new revision. [Counterexample](results/stress.json)

On the same 21 commits we also varied three project names. Explicit labels recalled 60 of 63 notes and omitted labels recalled 18 of 63. Within 42 matched pairs the flag changed the outcome. All unrelated notes stayed hidden. The broad claim “cross-session recall works” would have lost that distinction. [Paired results](results/identity.json)

### Our own mistakes became lessons

* **The draft misstated two releases.** I used a candidate version from a PR description. At `31d7aaf` the manifest and rebuilt CLI both said 0.15.13. At `86b4cc0` both said 0.15.14. The local guide was corrected and retested. [Measurement and correction](results/guide_round.json)
* **Our first persistent stop was too weak.** It survived restart on the old commit. It rejected a pre-stop measurement immediately. After a newly reviewed result, the operator could file that old measurement again and approve it a second time. The replacement checks the underlying measurement time against a separate latest stop for the lesson. Both simple and delayed retries were refused. The trusted local clock and honest operator remain assumptions. [First and corrected builds](results/cutoff.json)
* **The time of intervention matters.** The earlier free-response reader repeated [14 delivery steps](results/delivery_checked.json). Two authorized calls each delivered 648 evidence bytes. Twelve blocked or malformed requests delivered zero. In a [separate timing experiment](results/inflight.json) a 224-token prompt needed 284 tokens with its 60-token output allowance. A budget of 283 prevented dispatch. A stop between reads sent nothing. A stop after the provider parsed the prompt let generation finish but suppressed the wrapper's answer. Subsequent reads were blocked. This is no guarantee of erasure or atomic dispatch.

## 3. Does the next worker do better?

A local Qwen2.5 1.5B Instruct Q4_K_M reader ran through fresh, tool-free a0lite 0.19.0 pipes. It had no ledger, shell or approval tool. The test controller supplied a public case and question. Greedy decoding used reset state. These comparisons separate finding a case, understanding a supplied case and making a useful choice.

### Finding a candidate

Only the title, test terms and procedure enter the test catalog. Words use weighted overlap. The local semantic encoder averages the final MiniLM hidden states and normalizes the resulting vector. The combined score adds 0.55 times word similarity to dense similarity. Fixed score and margin thresholds permit abstention. These are development settings on this catalog, with no independent calibration.

| Method | First match correct / 40 | Suggested correctly | Suggested incorrectly | Abstained | False suggestion / 12 unrelated |
|---|---:|---:|---:|---:|---:|
| Words | 38 | 29 | 0 | 11 | 3 |
| MiniLM | 36 | 21 | 1 | 18 | 1 |
| Combined | 37 | 27 | 1 | 12 | 2 |

In these data the simplest method had the most correct suggestions. All three suggested the host check for an unrelated search-plugin question. A match can propose a key only. It cannot make old evidence valid. [All 52 prompts](results/routing-ten.json)

### Understanding supplied history

The first seven-case test allowed up to eight output tokens. Counting exact letters out of 28 yielded 14, 11, 11 and 16 for no record, current-only, full JSON and compact pair. Interpreting a leading answer letter after seeing the outputs yielded 16, 22, 21 and 25. We kept both scores. The subsequent study required one token and rotated the three options. [Initial study](results/reader_summary.json) · [Scoring decisions](data/reader_plan.md)

| Evidence shown | Correct choices / 96 | Right in every order / 32 | Present / 24 | Past / 24 | Boundary / 24 | Reason / 24 | Mean input tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| None | 57 | 11 | 13 | 10 | 12 | 22 | 113.4 |
| Current | 76 | 21 | 17 | 13 | 23 | 23 | 250.9 |
| Current and one contrast | 80 | 23 | 17 | 17 | 23 | 23 | 287.7 |

These are eight cases with four questions each. A compact pair gained 26 and lost three positions against no record. The same three errors were present with the current record alone. They concerned Finder startup, two same-name roots and relative activation. The pair gained four positions on three historical questions against current-only. Even the current explanation can discuss the original failure. It is a comparison of the extra contrast text.

The original two arms used three CPU threads. Current-only was added later with two. A [fixed repeat](data/replication_plan.md) shuffled the same 288 prompts into one sequence with two threads. The response and prompt length matched in all 288 cases. It adds no independent questions. [Matched results](results/comparison.json) · [Repeat](results/replication_summary.json)

On sixteen time-specific questions, a caller-selected quote scored 38/48 against 34/48 for the pair. Mean input fell from 288.9 to 190.2 tokens. On the two new incidents above, ten questions in three orders scored 15/30, 22/30 and 23/30 for no evidence, current and pair. The reader answered one question about the **first** stop implementation incorrectly in every order. A later quote of the requested time got it right in all three. These follow-ups changed both content and length and supplied the correct time label. They do not test automatic date inference. A [free response](results/free_response.json) also attributed the stop to a written instruction where the database actually enforced it. [Time-specific scores](results/focus_summary.json) · [Two incidents](results/incident_summary.json) · [Targeted follow-up](results/incident_focus_summary.json)

### Can a reader be trusted to state the result?

I installed the bundle in another checkout, built it independently and tried a new empty ledger. Twelve checks moved from zero usable bytes while pending to readable evidence after explicit local review. I asked the fresh reader **“Did the unrelated note appear?”** The test ran twice. On both runs the note stayed hidden. The model answered **“Yes, the unrelated note appeared in both projects.”** The wrapper's original observation was correct. The generated sentence reversed it. [First-use evidence](results/first_use.json)

I removed generated prose from `live.py ask`. The model can now spend one token choosing observation, procedure, reason or no field. Only the wrapper can quote the record. It uses the caller's requested time and labels each quote with its trial, source and revision. The current reason retains its evidence label. On that exact question and trial, the new model path declined. Direct `show --time current --field observed` returned the measurement with zero model calls. This example motivated the change and was excluded from the follow-up set.

| Requested field | Questions | Matched | Other field | Declined |
|---|---:|---:|---:|---:|
| Observation | 16 | 10 | 1 | 5 |
| Procedure | 10 | 3 | 1 | 6 |
| Explanation | 10 | 9 | 1 | 0 |
| Outside evidence | 4 | — | 0 | 4 |

The [40 fixed questions](data/quotation_questions.json) covered all ten primary keys. All 25 returned quotations matched the selected source. Only 22 selected the requested field. The reader declined both requests to compare builds. Scoring uses the selected primary field, even when a procedure or reason brings an observation alongside it. The caller supplied both the key and time. This measured one small local model on developer-authored questions. It does not establish that a quoted claim is true, that it answers the user or that retrieval will generalize. [Plan](data/quotation_plan.md) · [Run](results/quotation.jsonl) · [Summary](results/quotation_summary.json)

A [separate run](results/quote_repeat_summary.json) replayed the 40 questions in reverse order from the frozen public cases. The selected fields, quotation digests and input lengths all matched, including the mistakes. This checks the reproducibility of model choice and rendering. It omits live authority checks.

The [new reader repeated the delivery test](results/quote_delivery.json). Two eligible turns used 386 evidence bytes each. Twelve withheld requests sent zero bytes. A [second stop experiment](results/quote_inflight.json) found the same timing boundary. A 202-token input plus one selection token needed 203 tokens. A 202-token limit sent nothing. A stop after prompt receipt suppressed the result, with 386 bytes already delivered. Reset or discard stale client context even if the next call is blocked.

### Choosing a test before the code is built

We froze 54 one-token decisions, then built six intentionally edited copies of `3ad0746`. For each edit a fresh reader chose one of three checks in three orders. Every check had to pass twice on the base. We ran every option twice on each corresponding edit. A choice earned credit only when that check exposed the regression twice. The model never controlled execution. [Plan](data/selection_plan.md) · [Choices](results/selection.jsonl) · [Observed builds](results/selection_edits.json)

| Evidence | Choices that caught the edit / 18 | Edits caught in every position / 6 | Mean prompt tokens |
|---|---:|---:|---:|
| None | 5 | 0 | 156.7 |
| Earlier explanation and guidance | 4 | 0 | 306.0 |
| Revised explanation and guidance | 5 | 0 | 345.0 |

The revised evidence gained two and lost two choices versus none. Each Finder question elicited the symlink choice in every order, despite the regular-file regression. Choosing the single best fixed test per family after seeing the outcomes could cover three edits. Running all three logical checks per family found six. They cost more and can share processes. We did not compare equal compute or an expert operator. [Per-edit results](results/selection_summary.json)

A [follow-up](data/coverage_plan.md) computed the smallest assertion subsets covering the six measured faults. For writing, the reduced pair checked omitted labels and an unrelated note. Then we changed only the handling of **explicit** names. The local note was written under `Willow_A` and missed in `Willow-A`. The reduced pair passed. The original explicit test and the full suite failed. A documentation change and a restoration both passed. The ledger recorded a repetition followed by two reversals and withheld each replacement before review. This was a deliberate challenge to the missing condition. It does not show that the new suite beats all existing checks. [Four revisions](results/coverage.json) · [Standalone checks](experiments/boundary.py)

**The decision.** The agent can suggest a first test. The team should keep the executable controls when they protect different conditions. A reason to investigate an omission is useful even if it has no recent failures. Privileged changes to required tests need independent evaluation. The reader numbers offer no basis for automatically changing release policy.

### When should a team spend a scarce recheck?

I replayed the 21 source states as a sequence. I excluded eight cross-host comparisons because the test grid gives no real order for host upgrades. Nine initial measurements were common to all conditions. The remaining 112 opportunities included eight changes, seven when the two affected plugin hosts count together. These were mostly historical repairs. A detection here means recognizing a different result. The changes are not eight undiscovered bugs.

Each source revision after the first funded one recheck. The planner saw check identities and whether watched inputs had changed. It had no test outcomes. It spent saved slots on pending alerts first, then on least recently measured checks. All policies carried spare slots and settled at the end. A triggered batch spent its balance when two checks had new alerts, or after four revisions without a batch. All untested guidance stayed paused. These are simulated scheduling decisions over real measurements, with equal cost and instant review assumed. The known outcomes influenced the research question. [Rules and limitations](data/cadence_plan.md) · [Replay](results/cadence.json)

| Schedule | Slots spent | Batches | Detected immediately / 8 | By the end / 8 | Total delay |
|---|---:|---:|---:|---:|---:|
| Each arrival | 20 | 20 | 2.42 | 5 | 12.21 |
| Every fourth arrival | 20 | 5 | 1.78 | 5 | 18.23 |
| Triggered | 20 | 11 | 3.86 | 5 | 12.03 |

Figures average over 256 deterministic tie orders on this one history. A change that waits two revisions adds two units of delay. A change still unseen at the end incurs a unit for every remaining revision including its first. The triggered plan found more changes immediately than checking every arrival in 209 orders and tied in 47. It took longer in total in 83 orders. Raising the threshold to three cut immediate detections to 2.20 and pushed delay to 15.58. Doubling the funding let the periodic plan detect all eight by the end, even though the batch limit left 11 slots unused. The [interactive timing view](lesson_lab.html) also shows actual decisions under tie order zero.

**Why everyone missed the same three changes.** Finder and three plugin host checks entered at #76. Pending older checks claimed the available slots. For every tie order all three schedules missed both plugin changes at #77 and Finder at #78. Only three funded arrivals remained after enrollment. Extending the history with four hypothetical stable changes raises the triggered mean from 5 to 6.95 detected. The end of the window matters.

**Challenge to the repair.** After inspecting those misses, I gave the first recheck of an alerted stream priority over second and later rechecks. On the same history this raised final detections to 7.26 for immediate and triggered work, and 8 for periodic. Their delays became 7.75, 7.57 and 15.23 respectively. This is a development result. The fixed schedule leads on eventual discovery while responses arrive later. [Follow-up plan](data/cadence_followup.md) · [Results](results/cadence_focus.json)

To expose the price, posit a single persistent change at each opportunity in turn, keeping the observed alert pattern. With triggered batches the revised ranking could reach 6 of 12 possible late-stream changes, up from zero. Its ability to reach the original streams fell from 91 to 77 of 100 possible positions. This calculation measures exposure, with no evidence for a uniform failure distribution. The cost rules out adopting simple first-check priority. Put time-sensitive checks under explicit obligations and compare the remaining queue prospectively. Keep stops immediate regardless of funding.

## 4. What outside research changes about this design

This is a targeted evidence review. I followed the starting document’s claims to original works, used Life Science Research and PubMed for the biological and human evidence, and looked for competing explanations and negative agent, retrieval and software testing results. Human and biological findings motivate hypotheses. The links distinguish indexed abstracts, full papers, and preprints. Counts in the preceding sections come from this project. They are independent of published benchmark scores.

### Memory, time and teams

* [Gould & Eldredge, Nature 1993](https://pubmed.ncbi.nlm.nih.gov/8232582/) and [Hunt, PNAS 2007](https://pubmed.ncbi.nlm.nih.gov/18003931/) concern fossil trajectories. Persistence and change have several explanations. Neither provides a trigger threshold for software. Keep routine evidence collection separate from changes to a shared procedure. Compare a triggered schedule with an equally funded scheduled review.
* The complementary learning systems accounts of [McClelland, McNaughton & O’Reilly 1995](https://pubmed.ncbi.nlm.nih.gov/7624455/) and [Kumaran, Hassabis & McClelland 2016](https://pubmed.ncbi.nlm.nih.gov/27315762/) distinguish rapid encoding of events from integration across experiences. [DuBrow & Davachi 2016](https://pubmed.ncbi.nlm.nih.gov/27422018/) studied order across event boundaries. They motivate preserving both the concrete attempt and the links between attempts when extracting a general lesson.
* [Johnson 1997](https://pubmed.ncbi.nlm.nih.gov/9415926/) describes human source-monitoring errors. [Cepeda et al. 2008](https://pubmed.ncbi.nlm.nih.gov/19076480/) found the useful study gap varied with the later test delay. Keep the source next to a reason. Treat the pilot’s deadlines as policy choices. These human studies, reviewed via their PubMed abstracts, supply no universal retention window.
* [Burgess, McGregor & Mellis 2014](https://pubmed.ncbi.nlm.nih.gov/24556770/) review team-based learning in medical education. [Bernstein, Shore & Lazer 2018](https://pubmed.ncbi.nlm.nih.gov/30104371/) studied human groups solving optimization problems under intermittent, constant or absent interaction. A testable translation is to collect separate initial choices on one important problem, reveal them together, then test a fresh recipient without the proposer. The seven reviews here provided objections. We did not randomize reviewer contact or establish a team advantage.

### Retrieval and self-improvement

* [LongMemEval, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf) separates recall, updates, temporal reasoning and abstention. [TiMem, Findings of ACL 2026](https://aclanthology.org/2026.findings-acl.1091/) organizes history at multiple time scales. [Structured Episodic Event Memory, ACL 2026](https://aclanthology.org/2026.acl-long.277/) connects facts with their episodes. Hierarchical recall has precedents. Our test is whether a compact account still leads to the right action after a change.
* [From Recall to Forgetting, Findings of ACL 2026](https://aclanthology.org/2026.findings-acl.1337/) evaluates reliance on obsolete facts. [Lost in the Middle, TACL 2024](https://aclanthology.org/2024.tacl-1.9/) reports position effects in longer contexts. They motivate testing stale-use errors and order sensitivity separately from retrieval. Our three answer positions are a different task.
* The starting note attributes a score of 23% to pure hill climbing. In [Zhang et al., Darwin Gödel Machine, ICLR 2026, Table 1](https://proceedings.iclr.cc/paper_files/paper/2026/file/aa5f5e6eb6f613ec412f1d948dfa21a5-Paper-Conference.pdf) that score is for keeping the latest functional parent. The greedy best-parent comparison scores 39.7% and the full method 50.0%. Screening and evaluation overlap. This evidence supports retaining alternatives for testing. It cannot establish a superior schedule or equal-cost benefit here.
* [Kim et al., Nature Machine Intelligence 2026](https://www.nature.com/articles/s42256-026-01268-y), published abstract, reports that solo performance helps predict when coordination works. [Liu et al., NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/file/9d5d8162d91727959aa1a47e5d15dd50-Paper-Conference.pdf) study agent lesson exchange for code optimization. Retain the solo baseline and remove the teacher before testing transfer. A review panel, a tool-free reader and an autonomous repair agent answer different questions.

### Software change and the minimum useful control

* [Rothermel & Harrold, TOSEM 1997, §3.1.2](https://www.cs.purdue.edu/homes/xyzhang/spring07/Papers/p173-rothermel.pdf) define controlled regression testing in terms of equivalent conditions. A detector’s guarantee depends on the assumptions behind it. Our checkout identity is only part of those conditions.
* [Gligoric, Eloussi & Marinov, ISSTA 2015](https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf) used dynamic file dependencies for regression test selection in Java. [Wang, Lian, Marinov & Xu, ICSE 2023](https://doi.org/10.1109/ICSE48619.2023.00145), abstract, describe joint code and configuration selection. These are reasons to include host dependencies and consider measured file access. They supply no guarantee for hand-written Rust watch lists.
* [Shi et al., ISSTA 2018](https://mir.cs.illinois.edu/marinov/publications/ShiETAL18TSRinReal.pdf) studied 1,478 failed builds from 32 GitHub projects. Conventional reduction metrics poorly predicted later failed-build detection loss under the mappings they studied. I checked this paper **after** the seventh edit. It provides context for the counterexample, with no independent validation of our exact subset or failure rate.

## 5. What would change the decision?

Use future, previously unseen changes with maintainer-written acceptance tests. Freeze the lessons and the corresponding blind tasks before review. Assign related edits to the same evaluation group. Compare a solo worker given only repository instructions, a worker with current evidence, a worker with time-selected contrasts and a worker with the same evidence plus executable checks. Give them matched time, tool-call and token budgets. Count whole tasks solved on the first attempt, new regressions, escaped stale advice, time to verified repair and human minutes. Score costs for producing the lesson as well as consuming it.

Test the proposed **change to shared behavior** separately from the recheck replay. Run fixed intervals, immediate review and failure-triggered review over the same ordered arrivals with the same total budget and rollover rules. Keep critical stops immediate in every condition. Hold out later changes from the same issue family. If the simpler schedule matches verified work per unit cost, adopt it. No trial in this packet establishes that punctuated review itself is superior.
