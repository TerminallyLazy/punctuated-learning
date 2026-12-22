# Can a team teach one worker to handle the next case alone?

**Research design in progress · 21 December 2026 · Before independent review**

The current proposal can claim a win when the worker reads the answer, when the team spends more, and when a checker accepts a different question. Fix those three problems first. Only then is the timing of change worth optimizing.

**Working hypothesis.** A worker can improve on recurring, verifiable tasks when an occasional peer supplies the smallest example that exposes a bad decision, together with a nearby case where changing that decision would cause harm. Keep using the current release while the recipient builds and tests a narrow rule. Count a benefit only when that recipient, with the peer gone, beats the best affordable solo alternative on later work.

The first workload, authority to change behavior, acceptable losses and service deadlines are open. Coding and AnTT are test cases drawn from the notes. All numbers below that describe budgets or future choices are illustrations.

[Evidence and objections](evidence.md) · [Interactive results](peer_explorer.html) · [Reproduction guide](reproduction/README.md)

## 1. Three decisions the analogy bundles together

| Decision | Initial choice | Alternative that could win |
|---|---|---|
| When to investigate | Record outcomes continuously. After reliable feedback, sample a known miss and keep a small random sample of successes. | A fixed review interval could find the same lessons for less. |
| Who should work together | Start with a single worker. Invite a second strategy only when a cheap retry, deterministic tool or existing rule leaves a plausible gap. Keep attempts separate until both commit. | An extra attempt by the same worker could be enough. |
| When to release | Hold the deployed version fixed. Evaluate candidates in isolation and release at a boundary between tasks. The change may be one line. | A continuously updated, equally constrained shadow version could recover faster when the environment changes. |

A stable release can hide active experimentation. A sudden improvement in a best-ever score can come from taking more samples. Neither observation identifies a useful schedule. Measure the three decisions separately. [Evidence 1–3](evidence.md#sources)

## 2. A concrete teaching protocol

Imagine a worker that sorts unique values. It passes the example `[a,b,a,c]`. A second approach preserves encounter order.

1. **Commit before discussion.** Give both workers the same public task, release and limits. Each commits an output, a checkable prediction and a proposed check. Use different strategies where possible. The evaluator withholds the reference answer and the other worker’s attempt.
2. **Verify the disagreement.** The evaluator tries `[b,a,b]` and confirms the expected result `[b,a]` from the specification. If the specification is ambiguous, ask its owner. A peer vote has no authority.
3. **Start with a challenge.** Show the recipient the validated counterexample and the violated property. Let it repair its own method. Only add a donor procedure if the challenge alone is insufficient. In the experiment, allocate these channels in advance so harder cases do not all get the richer treatment.
4. **Require a limit.** The recipient states the condition for use and proposes a nearby exception. For `sorted_unique`, the *same input* must yield `[a,b]`. For an unspecified order contract, the proposed rule abstains. The evaluator checks both sides. This also catches a lesson that merely memorizes the input.
5. **Remove the teacher.** Start fresh sessions. The recipient may access only its frozen candidate release, including any admitted lesson. Test on unseen families, cases that should stay unchanged and cases where the rule must abstain. Compare to a release with that specific lesson removed.
6. **Let a losing branch teach.** An unsuccessful solver may contribute a valid exception. Preserve it in the development regression suite if it falsifies a candidate. Its author earns credit only if a controlled later comparison shows it prevented harm. An example used for teaching can never serve as fresh confirmation.

In the attached reproduction, a sorted answer fails 238 of 363 small inputs. A stable library operation solves all 363. The useful outcome for this example is a test and a standard implementation. Paying for recurring agent discussion would be wasteful.

### Diagnose what the recipient is missing

A worker that sometimes solves a reversed equality needs a way to recognize when to reverse it. A worker with no usable way to reverse an equality may need a demonstrated procedure. A worker forbidden from doing so needs to abstain. More examples cannot grant authority.

Use a separate pretest to mark **procedure demonstrated**, **procedure unconfirmed** or **action prohibited**. The pretest uses earlier, authorized tasks. Failure to demonstrate an action is weak evidence of absence. For the first two groups, randomize three messages after the recipient commits a draft.

| Message | Information supplied | Rival explanation it tests |
|---|---|---|
| Own feedback | The worker’s own verified error, then another attempt | The extra chance was sufficient. |
| Peer challenge | The same feedback and a new verified practice case, with its required property | The worker already knows a method and needed to see a boundary. |
| Worked lesson | The same challenge and a short procedure with an exception | The missing ingredient was knowing how to act. |

The prediction is that the extra gain from a worked lesson over the challenge will be greater where the procedure was unconfirmed. Compare the two differences directly, with a predeclared uncertainty interval and cost. Treat this as exploratory unless the study is large enough for the interaction. If the change only helps while the message is visible and disappears after the rule is removed, credit the external skill store. The base model has remained fixed. [Closest published comparisons](evidence.md#sources)

### Different evidence calls for different work

| Verified result | First action | What would justify spending more |
|---|---|---|
| A fails, B succeeds | Compare the first observable difference that can be tested. Replay the smaller change. | The difference survives a counterexample and predicts a future task family. |
| Both fail | Check whether the task, test, tool or dependency changed. | A separately reproduced capability gap remains. Then try a genuinely different representation or tool. |
| Both succeed | Preserve the simpler path. Sample large differences in cost, latency or invariant coverage. | The cheaper route still works on difficult cases. A verified exception could improve the tests. |
| Evidence conflicts or is missing | Quarantine the case, including uncertain grader results. | An external adjudicator resolves the conflict or an infrastructure fix restores measurement. |
| A protected invariant fails | Stop affected work, preserve the evidence and use the last safe version. | Incident resolution and requalification. A learning budget never overrides a safety stop. |

**What is changing?** Version one allows a small decision table over existing actions, a scoped instruction or an approved helper reference. No live edits to the harness, evaluator, permissions, budgets, model weights or deployment machinery. If a different architecture appears worthwhile, put it through a separate engineering review. Unlimited mutation makes attribution and recovery harder.

## 3. A reason to schedule a burst

A burst is a capped offline experiment. A bad run creates an observation. It cannot itself authorize a release.

1. Match events by workload family, case lineage, tool version and difficulty estimated before seeing the result. Cap duplicate opportunities from one incident. A new task mix can lower the overall average while each group stays stable.
2. Confirm feedback quality. Split wrong answers, refusals, budget exhaustion, invalid invocations, provider incidents, missing labels and checker failures. Count user-visible failures in the service metric even when they are poor training evidence.
3. Estimate repeated future loss before the next incompatible version or policy change. Include opportunities where a peer is cheaper. Reserve some inspections for random cases so missed opportunities and selection bias remain measurable.
4. Compare available actions such as do nothing, install an existing rule, run a solo retry study, or invite a peer. Choose the smallest experiment with credible positive expected value and enough budget. Record inclusion probabilities and rejected proposals.
5. Permit one active investigation per failure family and parent release. Reserve maximum costs before starting, including verification. Stop when a cheap baseline ties, evidence conflicts, time runs out, or further exploration cannot pay back. Require new independent evidence before reopening.

A simple estimate for deciding whether to investigate, with every term measured in the same units, is

```text
expected value = N × [q × (w × V − l × H − c)] − B
```

Here N counts eligible future cases, q is the probability an investigation yields a usable release, w and l are conditional probabilities of a win and a regression against the best alternative if released, V and H are their respective values, c is added serving cost per eligible case and B is the full one-time investigation cost. Include retrieval on out-of-scope traffic separately if routing has a cost there. Use conservative scenarios when these quantities are poorly known. A budget for finding out can be justified separately from a forecast of savings.

**Illustration.** If q = 0.5, w = 0.10, l = 0.02, V = $4, H = $8, c = $0.04 and B = $60, the expected saving is $0.10 per future case. Break-even is 600 cases. With 200 cases it loses $40. With 1,000 it saves $40. Doubling H raises break-even to 3,000 cases. No price is assigned to a prohibited action.

The draft’s overlapping pass-rate rule fires at least once in 89.6% of 100-run sequences under a stable 5% independent check error assumption. A block rule can reduce noise and also delay detection. Use the [sensitivity controls](peer_explorer.html#alarm) to see the trade. Calibrate alert load and detection delay on separate stable, shifted and mixed historical periods before choosing thresholds. Shadow a periodic review at the same spend. [Evidence 4–6](evidence.md#sources)

## 4. The smallest architecture worth testing

```text
Incoming task → trusted dispatcher pins release R → single a0lite worker
                   ↓                                  ↓ candidate output
             case identity ────────────────→ external evaluator → outcome
                                                    ↓ redacted record
                                             append-only ledger
                                                    ↓ sampled training cases
                       isolated retries and peers → candidate lesson
                                                    ↓ development screen
                                frozen challenger → separate confirmation service
                                                    ↓ signed decision
                                    shadow → limited rollout → release R+1
                                                    ↘ restore R on breach
```

An unpublished candidate has no path back to a serving worker. Store one immutable manifest per release. Include worker image, model version and decoding settings, prompts, tools, permitted actions, lesson contents, routing rules, index, dependency versions and cache namespaces. A hosted model alias may drift. Record the reported version, run fixed probes and suspend cross-version comparisons when it changes. A stable configuration cannot guarantee identical stochastic outputs.

**Keep the trusted part small.** The dispatcher, external checker, budget meter, policy enforcement and release service run under identities the worker cannot assume. The teaching service gets only an authorized training view of the ledger. The confirmation service owns fresh inputs, expected results and evaluation credentials. No untrusted code executes inside the checker. For tasks that run programs, use a disposable, resource-limited execution boundary with no credentials, blocked outbound traffic, read-only dependencies and a separate process to compare outputs. A Git checkout only separates files.

| Record | Minimum fields and controls |
|---|---|
| Attempt | Random case ID, family and duplicate group, release and environment IDs, arm, input reference, attempt ID, result digest, external status, feedback availability time, price, token counts, tool calls, wall time and deadline. |
| Lesson | Parent release, authorized recipients, trigger and exclusions, named action, prediction, positive and negative development checks, dependencies, provenance, expiry and maximum added cost. |
| Decision | Experiment and selection IDs, locked parent and candidate digests, split ID, per-arm exposure and spend, paired wins and losses, safety results, approver, decision reason, rollout scope and rollback target. |

Record observable actions and artifacts. Never require private reasoning traces. Minimize and redact data before persistence, keep raw artifacts separately with short retention, enforce access and tenant boundaries on retrieval and revoke derived lessons when a source is withdrawn. Treat text from tools and peers as untrusted data. Only allow validated action names and typed arguments. If lessons conflict, abstain and log the conflict. Test combinations explicitly.

### A release is a transaction

- Freeze a candidate and compare it with its exact parent. A supplied lesson cannot set its own scope of authority or tests. Reject a mismatched version, incomplete trace, changed trust policy, stale dependencies or a test leak.
- Before promotion, run the locked candidate in shadow with side effects disabled. For a first pilot, require a human release owner. Admit a small randomized share of eligible traffic with a concurrent parent group. Pin each in-flight task to one version.
- Update the release pointer only if the parent is still current. If another update won, rebuild and retest their combination. Deduplicate event ingestion, reservations and promotions by immutable IDs. Reconcile interrupted jobs before retrying. A timed-out job still spends budget.
- On a protected violation, latency breach or confirmed regression, stop new candidate assignments, restore the parent pointer and its index, invalidate candidate caches and trace descendants. A rollback cannot undo external writes. Keep the first experiment read-only.
- Retire unused or dominated lessons. After a model, tool or task-contract change, disable dependent lessons pending requalification. A periodic replay with individual lessons removed measures whether they still contribute.

### Where a0lite fits

Use the pinned [a0lite pipe](https://github.com/agent0ai/a0lite/blob/9e1744df7e551e7b6285a642825a338b761d918b/a0lite/plugins/a0lite/pipe/extensions/pipe.py) as the sole agent harness. Run one fresh `--isolated pipe` process per independent attempt with a clean home, experiment-owned configuration, no inherited project extensions, and explicit tool denial for proposal turns. Put any real model access behind a metered gateway and an independent wall-clock kill limit. Restrict the provider endpoint. Enforce CPU, memory, file, process, request and byte limits outside the worker.

The [protocol probe](reproduction/a0_probe.py) uses the real CLI with a scripted loopback model. The permitted and forbidden turns both exited 0. Require the complete versioned stream, one acknowledgement, exactly one valid final action and terminal completion. Reject tool, error, duplicate, malformed, oversized or truncated events. The extension and `--isolated` flag are only configuration controls. The probe proves a narrow interface path. It provides no security certification or evidence about model skill.

### If the first workload is AnTT

Accept only a restricted proof body in an evaluator-owned project. Pin the statement, imports, allowed declarations, resource limits, dependency contents and checker builds. Review the intended statement independently before deriving the reference manifest. Require a matching goal even when both processes succeed.

```sh
export ANTT_CACHE_DIR="$(mktemp -d)"
antt check src &&
antt-core --show trial.reverse "$ANTT_CACHE_DIR" &&
antt-core --hashes --show trial.reverse "$ANTT_CACHE_DIR"
```

These commands illustrate the **cache path only** for the supplied fixture. The external service still needs to enforce the manifest, untrusted-input isolation and trust checks. Use a fresh empty directory per candidate. Run a clean directory check that writes objects. `--no-cache` left zero objects in our test. Allow no holes, extra axioms, external answers or interface-only checks in the release path. The supplied [probe](reproduction/antt_probe.py) compares the statement and its printed dependencies for a pinned example. A second kernel check still shares assumptions with the first.

Record elaboration, generated and kernel steps separately from model tokens and latency. Check the JSON verdict, holes, caught errors, stop reason and trust fields. Treat exit 2 as an invalid invocation. Investigate limits and internal issues under exit 3 separately. An absent metric is unknown. The project is an unmaintained research preview.

## 5. The experiment that could kill the idea

**Choose one real workflow.** Collect examples of a recurring, costly failure and a similar case that the current agent already handles. Define the business outcome and tolerance for damage before selecting a method. A task without a reliable automatic verifier can use blinded, independent human adjudication with a tie policy and a measured agreement rate. With no credible outcome measure, limit the work to observation.

### Stage A · Does teaching add anything?

- Split by source and time before deriving lessons. Keep related tickets, templates, variants, repositories with shared ancestry and generated siblings together. Use training for discovery, development for tuning, then a later sealed confirmation wave with distinct lineages. Include near transfer within the intended family, a held-out family, protected lookalikes, old capabilities and unrelated workload. Disclose which claim each supports.
- Recreate the same parent state for each condition. Isolate workers, histories, random seeds, libraries and caches across arms. Pair on the same task and environment. Randomize order, log seeds where supported and repeat independent training streams. A single learned library makes tasks within a stream dependent.
- Preselect the strongest affordable baseline on development. Fix the recipient model, tool permissions, feedback availability, wall time and total spend ceiling. Include teaching, diagnostics, retrieval, all retries, failed proposals, verification and human work. Report actual usage as well as caps. Give the solo method an opportunity to spend the saved budget on retries or better tools. Show results at common spend levels.
- Freeze each learned artifact before confirmation. No feedback from the exam enters any searchable store. Log and quarantine possible contamination. Retire a confirmation wave after any result guides another choice. Keep a separate, later wave for retention.

| Comparison on later tasks | What a positive difference would mean | If it fails |
|---|---|---|
| Frozen solo with best static tool vs solo with retries | Value of extra attempts | Keep the simpler worker. |
| Solo that learns from its own attempts vs that solo plus a peer’s validated counterexample | Value of the peer’s choice of practice case | Generate checks locally. |
| Counterexample alone vs counterexample plus scoped procedure | Value of transmitting the solution method | Share checks only. |
| Scoped procedure vs the same-length unrelated or alternative-scope lesson, and vs removal | Did the right content matter beyond extra context or routing? | Investigate retrieval, spurious cues and prompt length. |
| Recipient alone with frozen lesson vs live two-worker selection | Durability versus ongoing assistance | Describe the result as assisted performance if it needs the peer. |

Compare condition differences directly. A significant gain in one arm and an insignificant gain in another does not establish a difference between them. For a resource-limited pilot, run static, solo learning and one peer channel first. Add the other comparisons only after a credible signal.

### Stage B · Does the schedule matter?

Hold the winning intervention fixed. Randomize independent streams to continuous small updates, fixed batches, random matched batches and evidence-triggered batches. Give them identical feedback delays, eligible opportunities and total search and evaluation budgets. Allocate smaller per-event allowances to continuous search. Keep the release cadence fixed for this test. In a second comparison, vary the release cadence while replaying the same proposal stream. Test stable periods, sudden shifts, slow changes, shifts in task mix and return to earlier conditions.

**Match unused allowances.** In the [four-case schedule exercise](peer_explorer.html#schedule-lab), the triggered system identified its rule in 24 of 24 arrival orders. Periodic review did so in 20 when spare review slots expired. Carrying the first unused slot forward restored 24 of 24. These are dependent rearrangements of a toy problem. They expose a design error that can be prevented. Specify how budgets accumulate, expire and carry over. Compare both scheduled controls. Reserve enough capacity to measure any useful effect of faster recovery.

Record cumulative verified value through time, time until recovery, false investigations per stable interval, work lost before a change, cost per additional success and retained capability after a delay. Report the cost when the system takes no action. Compare a two-factor schedule × peer-access design if there are enough independent streams to estimate the interaction.

### Stage C · Decide before seeing confirmation

For a binary primary outcome, let W count tasks won by the challenger only, L tasks lost by it only and n all paired cases. The absolute gain is `(W − L) / n`. Report both counts and ties. If tasks have unequal value, specify the primary utility measure and harm weights in advance. Use a single locked contrast against the strongest baseline. Other comparisons are exploratory unless the error budget covers them.

1. Require the lower confidence bound on the primary gain to exceed the pre-agreed minimum worthwhile gain. Also require positive net value after all costs. If cost reduction is the goal, predefine a quality non-inferiority margin and a minimum saving instead.
2. Require each protected slice to meet its loss bound, zero prohibited actions, no evaluator compromise, and all latency and spend caps. Report the uncertainty even with zero observed incidents. Hard invariants also need enforcement outside the learned policy.
3. Pair comparisons within independent streams or task families. Estimate uncertainty by resampling whole independent units, preserving each arm pair. With too few units, report descriptive results and collect another wave. For repeated looks, lock sequential error spending or use a single fixed look.
4. Support three outcomes. **Release** only after all gates. **Reject** on hard violations, clear losses or dominance by a cheaper method. **Defer** if evidence cannot resolve the threshold. Retain the parent for either non-release outcome.

**Scale.** In a planning example with independent pairs and a 10% chance of winning, 5% chance of losing and 85% ties, a one-sided exact paired sign test at 0.025 against zero has 2.2% power on 30 tasks and 80.2% on 500. A nonzero minimum effect or strong clustering often needs more. Recalculate from pilot discordance and variation between streams. A dozen proof exercises can debug the machinery. They cannot establish a business gain.

### What would justify a larger system?

A peer-specific gain on later tasks earns a second-stage timing trial. A timing gain earns a comparison of release schedules. Only if both survive and the simpler system misses recurring opportunities should the team investigate a larger archive or broader changes. If a static tool wins, ship that tool through normal review and retain the failure cases. That is a successful experiment.
