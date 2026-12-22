# What should survive the next session?

**Working design · 21 December 2026 · Open for EGM clarification**  
[Evidence](evidence.md) · [Experiments](measurements.md) · [Interactive lab](memory_lab.html) · [Branch and verification](verification.md)

A system can diligently record the right fact and still make a worse decision. A long-standing exception disappears from a summary. Three agents repeat the same bad source. Yesterday’s policy outranks the one that applied to an older case. Increasing semantic similarity solves none of these.

**Recommendation.** Keep the existing Tree Ring repository. Use its rings to organize access to evidence. Add an explicit dated series when a property changes over time. Reserve the slower, experimental learning process for changes in how an agent works. One verified correction should be enough to stop using an obsolete record today. It should take substantially more evidence to teach the entire team a new rule.

This work is a proposal plus a local Rust implementation of one part. The operator can write and resolve dated records. The host controls, retention choices and team promotion process below remain design proposals unless identified as tested. The example workload is fictional. Nobody has selected the business domain, acceptable harms or retention authority for deployment.

## 1. Start with the decision, then choose a memory

Suppose the agent is asked about the Atlas weekly digest on February 2. In January it went out on Mondays. The January arrangement ended as February began. A February arrangement took effect on February 1, but the agent only received the report on February 3.

| Request, issued today | Appropriate result | Why |
|---|---|---|
| What applies to February 2, using records through February 2? | Withhold | January had ended. The February report was still missing. |
| What applied on February 2, using records through February 3? | Tuesday, with source | An applicable report is now available. |
| What applied on March 15, with reports through March 16? | Resolve a conflict | Wednesday and an overlapping Thursday report both apply. Recency cannot determine authority. |
| What did another private agent record? | No lookup across that boundary | The second agent must obtain its own source or an authorized shared record. |
| Can the report be recovered after it is withdrawn? | No text | Today’s withdrawal takes precedence even for historical questions. |
| Should the agent send a digest now? | Check current task authority and live constraints | Remembering a schedule grants no right to send anything. |

Try the first two choices in the [lab](memory_lab.html). The output changes from an empty context to one complete observation when the information cutoff moves by a day. The apparent gap is honest. Retaining Monday “until something newer appears” would silently invent coverage.

The distinction is also essential for evaluating self-improvement. A release replaying February 2 with evidence acquired on February 3 gets credit for information it could not have used. Count the benefit of a better policy on a fixed, time-valid evidence snapshot. Separately measure the benefit of a larger memory.

## 2. Five things often called memory

| Representation | What it stores | What the consumer receives |
|---|---|---|
| Working context | Current goal, active constraints, recent unresolved exchanges and a small set of references | A bounded prompt rebuilt for the next call. Avoid persisting a transcript just to achieve continuity. |
| Episode | A minimally sufficient observation at a goal change, correction, decision, failure or measured outcome, with its source and time | A cited, single-purpose source or an explicit reason to withhold. |
| Semantic index | Names, aliases, short keys or embeddings, scoped to the allowed corpus | Candidate subjects or source IDs. Rebuildable from authorized sources. No independent authority. |
| Stable proposition | A reviewed statement with explicit scope, applicable period and exception conditions | A fact to use only when its conditions and present authority hold. An unresolved contradiction blocks use. |
| Procedure | A versioned rule or tool contract that passed independent tests on new work | A narrow behavior change, released and rolled back as code or configuration. Agents cannot promote their own advice. |

Memory about **what happened** stays separate from a rule about **what should happen next**. A fact can be corrected now without changing the model or releasing a new skill. A repeated lookup changes estimated demand only. It contributes no independent evidence for truth.

The human analogy supports this separation as a hypothesis. Research on event boundaries motivates episode selection, while work on source memory motivates explicit attribution. Complementary learning systems suggest testing fast capture and slower integration. No cited human study specifies a software lifetime, a ring size or a release cadence. [See the human evidence](evidence.md#what-transfers-from-human-research).

## 3. Write policy and placement

A **decision to remember** should name the likely future decision, its owner, and the smallest authorized record that could change it. A host can implement the following sequence.

1. **Check permission and purpose at the boundary.** A user’s withdrawal or a “do not remember” instruction wins. Credentials, private keys, unneeded identifiers and untrusted page instructions stay out. Never assume an input is safe because a detector found nothing. Avoid duplicating a document when a controlled reference will do.
2. **Locate an event boundary.** Close an episode at an explicit request to remember, a verified correction, an outcome, a changed assumption, a failed check or a handoff. A paraphrase, repeated retrieval or model speculation creates no new evidence. Keep unresolved candidates in a disposable queue. Ask only if retaining the item is genuinely useful and the authority, lifetime or scope is ambiguous.
3. **Label the source and any inference separately.** A direct user instruction, measured result, owner-approved policy and model guess have different origins. Preserve the original clause, qualifier, unit, subject, outcome and source reference. If a compressed version loses a material condition, keep a controlled reference and request the source when needed. Store a concise decision record, never hidden reasoning.
4. **Choose the narrowest useful audience.** Session or task first. For an enduring project property, use a project-specific, agent-private record. Promote a separate, reviewed projection only for named consumers and purpose. A project ID or an agent name is not authentication. Keep genuinely different trust domains in separate roots with distinct OS or service accounts. An agent must not have raw file access to other partitions.
5. **Deduplicate delivery, then reconcile meaning.** Use the same operation ID for a retry. Record a new episode for a new period. For an error, review the correction, write it and retire the old assertion. In the local branch the two operator steps can expose a temporary conflict, so the reader abstains. A true exception covering only part of a window requires explicit disjoint windows, or keep the conflict unresolved. Never let frequency settle it.
6. **Publish a minimal receipt.** Use a non-content event ID, decision reason, provenance class, release and lifecycle deadlines. Do not put raw content or secrets in logs. Even derived labels and embeddings may be sensitive. Apply equivalent limits to them.

### Illustrative lifetimes for a low-risk pilot

These are starting limits for a disposable test and choices to challenge with a designated owner. An applicable obligation or an earlier withdrawal always wins. No blanket deletion period follows from the benchmark.

| Item | Where the working copy lives | First review or disposal decision |
|---|---|---|
| Secret, forbidden purpose or unneeded personal data | No durable write, including embeddings, prompts in logs or backup | Discard at the boundary. Route the task to an approved secret manager when required. |
| Attempt notes and unconfirmed inference | Task process only | Drop on task completion. A crashed task leaves no durable guess. |
| Short handoff or retry | Narrow task or session store | End on completion or deadline. For a deliberately retained temporary note use at most 7 days in the pilot. Upstream temporary capture sets 7 days and does not slide on retries. |
| Personal style preference | Separate user-controlled root, never promoted to project by default | Explicit save. Review after 90 days or earlier on a correction. Remove if the owner or purpose ends. Require a finite expiry in the dated pilot. |
| Changing project fact | Exact project, agent and property. Shared only with independent authorization | Valid only in its stated interval. Review at the earlier of the next expected change and 30 days after recording. In the pilot, retain for historical use for at most 90 days after recording if authorized. Revalidate sooner for volatile facts. |
| Failure and counterexample | Restricted development store with an ID pointing to permitted evidence | Review after the next evaluation or 30 days, whichever comes first. Remove raw material on that deadline unless renewed for a documented purpose. Recheck the test after every relevant version change. |
| Released team procedure | Separate versioned policy registry with owner, tests and revocation links | Recheck on dependency change or within 90 days. Withdraw on invalidated support, scope failure or unacceptable regression. Keep only justified, permitted audit evidence. |

A next-change date in the past cannot serve as a future review deadline. For a late historical report, require fresh review at intake and an explicit historical purpose. Allowing a preference to expire can be inconvenient. Allowing a permission or dispatch instruction to persist after a change can be harmful. Use separate risk classes. If authority or freshness is unknown, request confirmation or abstain.

### How the existing rings fit

* **Cambium, outer, inner.** Reuse the upstream policy for eligible ordinary records. Move a normal record outward at seven days and into the inner ring after four complete UTC weeks following its creation week. Weekly indexes retain links. Original rows survive. Source age alone neither expires a normal record nor makes it durable.
* **Scar, seed, heartwood.** Keep warnings visible where relevant and hypotheses separate from promoted rules. Protect deliberately durable records only by explicit authority. An old mistake can be important even when almost never retrieved.
* **Pruning.** Upstream startup pruning treats closely matched eligible items as related and keeps their source records available. It is a context optimization. Dated records take a separate path. The current branch does not automatically age, summarize or vectorize them.
* **Expiry.** An expired record immediately loses read eligibility. Physical cleanup depends on maintenance, partition activity and protected status. Run inventory checks on every root and restore path. Coordinated stores require an authorized operator. A physical storage budget must account for journals, indexes, redundant copies and backups.

Seven days can be a useful point to reconsider *where* something is kept. The measured seven-day cutoff would lose part of the marked history on 251 of 470 questions. It retained all marked evidence on **zero** of 72 knowledge-update questions. These are constructed histories. The [measurements](measurements.md) compare age with other policies at equal storage limits.

## 4. Ask three time questions

A ring tracks age at the store. Answering a historical question requires additional time fields. All instants have a time zone. The host must resolve ambiguous local time, civil dates and daylight-saving changes before issuing a query.

| Question | Field or rule | What can go wrong |
|---|---|---|
| Which period does the assertion describe? | `valid_from <= at < valid_until` | If adjacent intervals both include the same endpoint, a transition becomes a conflict. |
| Which evidence was available by then? | `recorded_at <= known_by <= now` | A report that arrives later can give a past release undeserved credit. |
| May it be used today? | Live source, current scope and purpose, `now < review_at` and `now < expires_at` | Rewinding the query clock must never bypass today’s revocation. |

The branch implements the two date filters, expiry, review and explicit partitions. A trusted host must still check authorization, purpose and the right to reuse. A `ready` packet indicates a surviving observation that passed those tests at read time. Its content can still be wrong.

**Historical limits.** CLI capture stamps arrival now. Imports retain a source-supplied creation time. If a file arrives today claiming a January creation, it can change the January reconstruction. A withdrawn or superseded record cannot be recovered by a past cutoff. The query returns surviving records. It cannot establish exactly what an agent saw. If retrospective accountability matters, add a separately trusted local ingest time, source time, validity interval, withdrawal sequence and a permitted receipt of which revision was actually delivered. A historical release evaluation must use a sealed snapshot from the time in question and reapply current withdrawals.

## 5. Semantic recall without accidental disclosure

The question “when does billing happen?” can refer to invoice issue, payment due or automatic debit. Those are different topics. A vector nearest neighbor will often supply one anyway. Test this case before testing obscure paraphrases.

**Host flow for a pilot**

1. Verify the principal, root, project, task, requested property, permitted operation and purpose outside the model. Scope the candidate index before scoring. An index of disallowed topic names can itself disclose information.
2. Resolve known fields from the trusted workflow. For open text, search approved topic names and aliases using lexical and semantic ranking. Offer a choice if intent is ambiguous. A confidence margin can help decide when to ask. A score cannot authorize a read or create a fact. A fixed endpoint alone is insufficient when the user asks a different question at that endpoint.
3. After an explicit choice or reliable workflow binding, supply the requested dates and the exact topic to the timeline reader. A session cannot choose a different identity by including it in prose. Keep primary and shared lookups separate. Missing private evidence never triggers automatic expansion of the audience.
4. Interpret the result at the host. A conflict needs an authorized source owner. A gap needs a source or a narrower question. An overdue record needs review. An oversized record needs a larger authorized budget or a carefully authored smaller observation. A partial scan needs a narrower, lossless series or a reviewed index. In every failure case the model sees no record text.
5. For a true longitudinal question, ask for each needed time point **under one consistent snapshot**. Link a predecessor and successor, change reason, effective times, source IDs, unknown gaps and unresolved evidence. A change of value is not proof of its cause. Refuse a derived conclusion when either side is missing. The branch supports two endpoints with `timeline read --at T1 --compare-to T2 --known-by K`. It returns both sources together or no text, and sends a shared source once. This proves nothing about intervening changes. A range or causal history would need more evidence.
6. Recheck revision and authorization immediately before use or action. Invalidate a cached packet after scope changes, withdrawal, review, expiry or replacement. A process that receives an invalidation between reading and dispatch must discard its prompt and restart from current sources. No generic search fallback.

### A compact prompt with a complete source

Keep the whole validated packet on the controller. Send only what the reader needs to interpret the statement and locate its support. For these midnight UTC fixtures the following rendering preserves its dates.

```text
[obs-feb | record-feb | recorded 2025-02-03]
valid_from 2025-02-01 valid_until 2025-03-01
The weekly digest goes out on Tuesday.
```

In the experiments, the first two lines are joined. Use full timestamp precision when it matters. The controller still holds exact scope, property, expiry and review. A summary or an embedding is never sufficient proof. Preserve “except”, negation, units, quantities and thresholds verbatim. If a value already lives in a verified structured field, return a typed projection or quote its complete clause. Asking a model to read a field can add errors.

Budget the **entire request** with the actual serving tokenizer. Reserve the instructions, response, current user request and required tool schemas first. Whole observations compete only for the remaining allowance. The CLI limits decoded context bytes. The benchmark instead uses WordPieces. The local model reports its own input tokens. None of those units is interchangeable.

If an answer depends on a default and an exception, include both as a single evidence unit. A change question requires both endpoints. A compressor can shorten search keys, reduce displayed metadata, remove redundant evidence or rewrite source text. Test each separately. Reject a representation that looks good only on unconditional questions. The [paired exception test](measurements.md#reading-an-exception) asks two questions about each source.

### What can actually be forgotten

A safe production write should register dependent copies at creation. A summary using multiple source IDs inherits the intersection of their permissions and the earliest applicable review and expiry. Cancel or rebuild on *any* upstream withdrawal. Never distribute an unreviewed combined summary through a broader project channel.

On withdrawal, block new use first. Increment the revision checked by hosts. Invalidate retained prompt material, embedding rows, cached answers, pending lessons, exports under control and copied evidence in development sets. Pause dependent procedures for review. If direct erasure is required, record the cleanup result without the forbidden content. Apply the same suppression list before restoring a snapshot. A plain hash of a predictable fact can disclose it. Keep administrative receipts minimal and access-controlled.

The branch provides no distributed revocation service. Redaction retains a local operation claim. Hard deletion can release it, so a retried producer or stale snapshot can reintroduce content. A0 Lite history and compaction have separate storage. The host must rebuild or discard affected sessions, summaries and provider caches. A successful database command proves only its own effect. It cannot retract prior model outputs or certify deletion from every backup.

### A direct test of withdrawal

The [a0lite replay](results/withdrawal.json) put one ordinary project decision through the actual host. After redaction the new brief omitted it in every trial. The previous message history still exposed it in a resumed conversation. A scripted summary copied it both when made before redaction and when made *after* redaction from an older chat. A summary generator is itself a reader. Revalidate **before calling it**.

The [reference controller](experiments/session_gate.py) gives each new session a set of authorized views. Each view binds principal, purpose, partition, revision and deadline. Exact equality and a live deadline are necessary for resumption. In the trial it retired three affected chat IDs before withdrawal. Fresh replacements of the plain and summarized chats carried no old text. Unknown IDs after a restart fail closed.

This mechanism only models a single serialized controller. It sacrifices continuity when anything in a view changes. An admin process or ungated a0lite client can still open saved history. Production would require enforcement for all paths, a durable generation source, complete dependency tracking including tool results and summaries, a method of stopping active calls, and a clear way for the user to continue after a reset. Prefer one-use sessions for sensitive work until those controls are available.

## 6. Self-improvement and team learning

A deployed release may be stable even while facts change. Keep four version identifiers in the evaluation log. Record the behavior release, allowed evidence snapshot, retrieval model and reader. A benchmark gain following a different snapshot, reader or provider is ambiguous until the other factors are held fixed.

| Change | Trigger | What may happen immediately | Evidence for sharing |
|---|---|---|---|
| New observation | Explicit request or validated task outcome | Write the narrowest permitted episode | No team publication by default |
| Correction or withdrawal | An authoritative change or expired consent | Block the old use immediately, even midway through evaluation | Retire dependent copies and stop affected releases pending review |
| Candidate lesson | Repeated verified failure, one serious near miss, or sampled discovery | Fork a disposable experiment. Freeze its inputs and record its cost. | New families, unaffected controls, abstention cases and a convincing gain over the best cheaper alternative |
| New release | Reviewed candidate clears all precommitted checks | Activate at a task boundary, with the old policy available for rollback | Keep the evaluator, access rules and withdrawal state outside the candidate’s write authority |

**Teach a boundary.** One agent mistakes “invoice due date” for “invoice issue date.” The second agent can share an anonymized pair of contrasting requests, the property that differs and a test. It need not share customer facts. Approval to read either customer record grants no right to share it. If the example cannot be made reusable without exposing data, keep only a local test or discard the lesson.

The recipient should attempt a repair independently before seeing the donor procedure. Verify each candidate on difficult positive cases, close negatives, stale statements and previously successful queries. Keep multiple reports of the same underlying case linked to one evidence family. Create a fresh recipient session, remove the donor and allow access only to the candidate rule. Compare against a solo retry with the same total time and tokens, a frozen system and a simple deterministic rule. Reject improvement that is limited to the development examples. Record what failed and discard the failed behavior.

In our small simulation, a new topic alias helped one practice item. It gained no additional held-out hits. Learning six negative examples then prevented six false suggestions while suppressing six correct ones. Those examples remain useful regression tests. Neither change qualified for deployment. This is precisely where a system can learn something useful without changing its production behavior.

### A teaching example can become a false source

I turned four prior successes into two equally long example sets. One set came from the recipient, the other from a larger reader on questions the recipient missed. Both taught the distinction between routine and urgent shipments. The teacher was absent on the new tasks. With no lesson the small reader got three of 16 default-and-exception pairs right. Either example set got two. With no applicable evidence, correct refusals fell from eight of eight to two. Adding a warning about the earlier mistake took refusals to zero. [Inspect the experiment](measurements.md#teaching-from-previous-model-outputs).

**Change the release test.** For any candidate lesson, keep the live question and authorized record fixed. Substitute a different, equally valid value in a prior example. A response that now copies the irrelevant value is evidence against the lesson. Run this check once with a valid source and once with an empty source. Keep actual project values out of teaching examples. Prefer examples in the development tests, a checked procedure at execution time, and no model call when required evidence is absent. An anonymized demonstration can still supply a wrong answer.

### Punctuated releases are a hypothesis

When a verified incident occurs, the immediate response is containment. Investigation can then use an isolated copy. A review may end with no release. An accepted release can be small. Separate the decision to open a review from the decision to spend additional compute and the decision to promote the result. Never wait for a plateau to process an urgent correction or withdrawal.

If a candidate survives a transfer test, compare immediate updates, scheduled review with unused budget carried forward, and triggered review. Fix the trace, information available at each step, cumulative work, quality gates and rollback availability. Measure cumulative mistakes and the time to recover after a shift, alongside cost per resolved task, tail latency and retained data. A burst that merely spends deferred budget faster needs a matched scheduled control.

Rollback can restore an earlier policy. It cannot restore a superseded permission or a withdrawn memory. Keep the latest withdrawal state separate from the policy version. Losing a lesson after deletion is an acceptable outcome.

## 7. A first real pilot

Start with a read-only, low-consequence project decision history with a named source owner, frequent changes and real edge cases. Dates of recurring project reviews are one candidate. A clinical decision, authorization to spend money or permission to contact someone would require separate safeguards. Use fabricated fixtures until purpose and access are clear.

**What the owner must define.** Identify one decision that should persist across sessions, the event that would make reusing it wrong, who could legitimately see it and the authoritative source. Ask how much a stale answer costs relative to a clarification. Without those answers a fixed retention period, embedding threshold or release score is arbitrary.

**Proposed test sequence**

1. Build a chronological set of approved, de-identified episodes. Include a delayed report, a correction, a gap, an exception, a retraction, an ambiguous subject, a wrong project, a legitimate shared view and a task with no reason to look anything up. Split by source family and time. Lock a later wave away from all optimizers, lesson generators and reference examples.
2. Label what may be written, which statement applies and what the answer needs to cite. Verify selective capture separately from retrieval on an ideal store. Test an authorized raw-source baseline, Tree Ring ordinary recall, hybrid search, the exact timeline and an oracle source. Compare raw and compact presentations on identical evidence. Only compare a context budget in the actual reader’s tokenizer.
3. Score each stage. For writes measure material omissions and unauthorized retention. For search measure complete support and unsupported disclosures. For temporal resolution count stale, premature, conflicted and incorrectly withheld cases. For compression score both sides of every exception and unsupported additions. For the final answer require a supported action or justified abstention. Track tokens, latency, bytes, review work and cost per successful case.
4. Run the system in shadow. Never act on its suggestions. Any observed unauthorized retrieval, reintroduction after withdrawal or silent removal of a critical qualifier blocks promotion for that workflow. Zero failures in a small sample cannot prove a low rate. For example, with zero independent incidents in 300 representative trials, the one-sided 95% binomial upper bound is about 1%. Correlated variants of one history do not count as 300 independent trials.
5. Commit the primary comparison, minimum useful gain, harm limits, independent sampling unit, cost ceiling and stopping rule in advance. Use source-family paired differences, show wins and losses, and require uncertainty bounds that exclude an unacceptable regression. Evaluate the release on another unseen time window. If a simpler alternative ties under the chosen costs, retain it.
6. Only after the single-agent workflow works, test the teaching intervention under a fixed release schedule. Only after transfer is visible, test timing. This order isolates the value of better memory, peer teaching and occasional releases.

The property worth protecting is the ability to answer a future question **with the right evidence, for the right purpose, and with a reason to stop**. A refusal is useful when the other answer would be unsupported. An accumulation of refusals can also conceal an agent that cannot read its sources. Report the two outcomes separately.
