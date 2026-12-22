# Which Tree Ring Memory lessons still apply after a change?

**Author** Chadwick Jones · 21 December 2026  
**Status** Working proposal after seven Goldfish reviews and a local trial. Wider authority remains open.

[Original hypothesis](working_hypothesis.md) · [Review as delivered](review_snapshot.md) · [Seven reports](reviews/index.md) · [Replay the evidence](lesson_lab.html) · [Operator guide](operator.md) · [Study and sources](evidence.md)

## Overview

A teammate asks why the team stopped trusting an old result. The answer should identify the attempt, the evidence that contradicted it and the version on which the new conclusion was tested.

Our first safety fix passed the interruption test. It still let an operator file an old measurement again after a new review. A second approval could make that stale answer current. We kept the failed build, ran the same check against its replacement and saved both results. In the corrected build the database checks the **measurement time** against the latest stop for that lesson. The fresh result stays current. The reader can still explain the first failure.

**Proposal for this pilot.** Give the operator the power to stop advice immediately. To reinstate it, require a new measurement on the exact checkout and relevant host, followed by explicit review of that attempt. No model gets a write or approval tool. A future shared deployment needs a named owner and authenticated permissions. The isolated demonstration used one local Codex operator for both recording and review.

The [team round](team_round.md) follows one broken writer from conflicting predictions to a controlled explanation. It shows what to store, how to share the smallest useful excerpt and where a change to shared practice needs separate evidence.

## Analysis

### What the team learned from its own code

| Question | Observation | Consequence |
|---|---|---|
| Is the code that reads a note enough to predict recall? | A controlled writer edit changed a hyphen into an underscore. The reader was identical. The old rule would have returned the wrong advice. [Edit replay](results/stress.json) | Include the writer in future checks. Use changed paths to prioritize work. Withhold advice on every untested revision by default. |
| Can the same commit change behavior? | At 65494a6 the plugin reached a scripted provider on a0lite 0.10.1. On 0.11.3 and 0.19.0 it failed before the call. [Replay](results/replay.json) | Check the host when the observation depends on it. Keep unrelated local checks independent of the reader host. |
| Does a stop survive rollback? | After a committed stop both builds returned no guidance on the original commit. Only 3ad0746 rejected a later attempt to file a pre-stop result again. [Both builds](results/cutoff.json) | Retain one cutoff per key beyond body expiry. Reject old writers. Stop delivery if the stop itself cannot be recorded. |
| What reached an actual reader? | In each of two runs, two approved requests reached the local provider. Twelve withheld or malformed requests sent zero bytes and caused zero requests. [Initial run](results/delivery.json) · [Stricter reader](results/delivery_checked.json) | Measure successful delivery separately from retrieval. Include refusals. Old chats and exported copies remain outside this control. |
| How late can an operator intervene? | A stop before dispatch blocked the request. After parsing had begun, the provider already had 648 bytes. It generated an answer. The wrapper suppressed it and the next request. [Stop timing](results/inflight.json) | Recheck before dispatch and after the call. Once a provider has received data, the wrapper cannot revoke that disclosure. |

A **change** makes an old conclusion unverified here. A **reversal** means the same check, with the same implementation digest, produced the opposite outcome. An edited check establishes a new baseline. A setup error supplies no result. An inconclusive result cannot be approved. The operator can approve a measured failure as a caution. Neither a file diff nor a model explanation establishes why something changed.

### When history helps

In eight earlier cases, a fresh local reader got 57 of 96 choices correct with no record, 76 with the current finding and 80 with a compact pair. The additional four gains were all historical questions. The same three choices regressed against the no-record baseline in both evidence conditions. The older result alone cannot explain those mistakes. Mean prompt lengths were 113, 251 and 288 tokens. [Matched choices](results/comparison.json)

A [repeat](results/replication_summary.json) interleaved the same 288 prompts and fixed the CPU thread count. No response changed. A separate free-response reader measured the complete rendered prompt and reserved 60 output tokens. In one timing test, 283 total tokens blocked the request and 284 allowed it.

The two incidents from this project gave a useful counterexample. Showing both results caused the reader to give the repaired behavior for the first build in all three answer orders. When the caller asked for the earlier observation alone, it got all three right. The second test followed the discovery of the error. It used **one question in three orders**. [New questions](results/incident_summary.json) · [Time-specific follow-up](results/incident_focus_summary.json)

Keep the complete record available for review. Give a fresh model the latest finding by default. When asked what happened before, quote the selected earlier observation and omit its instructions. A comparison requires an explicitly reviewed pair. If either half expires, withhold the pair before selecting any excerpt.

**Prefer direct quotations.** During [first use on a second checkout](results/first_use.json), the model said an unrelated note appeared. Both tests showed it stayed hidden. I removed free answers from the live shortcut. The new selector declined on that same question. Direct lookup returned the right observation. On [40 follow-ups](results/quotation_summary.json) it selected 22 of 36 requested fields, supplied three other fields and declined 11. It declined all four unsupported questions. Each returned quotation matched its source. The optional selector remains experimental. The caller can name the field directly.

The new wrapper repeated [the 14 delivery checks](results/quote_delivery.json). The [timing test](results/quote_inflight.json) admitted 202 input tokens plus one output token. A stop before dispatch blocked the turn. A stop after the provider read 386 evidence bytes could only suppress the result.

### What the next agent still gets wrong

We repeated 40 controlled combinations of writer, Finder and plugin behavior. The evidence changed three explanations even though the current measurements stayed the same. A plugin could reply without Global recall. The preflight scanner controlled Finder status while the adapter cleanup path controlled startup. Inference at write time restored omitted project labels. These claims apply to the [tested variants](results/interventions.json) and [specific Finder paths](results/finder_paths.json).

We then froze a fresh reader's first test choices before building six edited copies. With the revised explanations, the reader selected a test that caught the edit 5 times in 18 choices, level with no record. The earlier explanations scored 4. No condition caught an edit in every answer order. [Decision test](results/selection_summary.json)

**Keep the executable check with the lesson.** A smaller suite that caught every one of those six edits discarded the explicit-label test. A seventh, deliberately targeted edit broke only that path. The earlier explicit check and the [full suite](experiments/boundary.py) caught the failure. The reduced pair missed it. [Counterexample](results/coverage.json) Let a reader suggest where to start. Never let that choice remove a required control.

### Cost of keeping advice current

The 120 historical comparisons contained nine result changes. Exact revision and applicable host checks would pause all 120. A chosen list of files plus host caught all nine and would reuse 67 stable results. The controlled writer edit then broke that shortcut. These examples are retrospective and include known fixes.

In five warm runs the median checked read took 40 ms, the Finder test 0.80 s and the batch of eight checks 3.92 s. Reviewer time, cold builds, other repositories and simultaneous workers remain unmeasured. [Timings](results/costs.json)

A reasonable first response to that cost is to test on demand. Group identical requests for the same revision, host and check. Leave unrequested lessons unavailable. We have not deployed a queue or established the best grouping interval.

### A burst is only as useful as its choice of work

I [simulated three schedules](results/cadence.json) on 112 comparisons between revisions. Each had 20 rechecks. Triggered batches detected 3.86 of eight changes on the same revision on average, compared with 2.42 for immediate spending and 1.78 for every fourth arrival. All three schedules eventually detected exactly five. They missed the two affected plugin hosts and Finder in every one of 256 tie orders. The oldest pending checks took the slots. Eight comparisons between hosts were excluded from this timeline.

A [post hoc ranking](results/cadence_focus.json) gave new checks their first turn sooner. Periodic review then reached all eight changes by the end. Triggered review reached 7.26 on average and spent less time waiting. Under hypothetical faults that persist, triggered review with the new ranking gained six opportunities to find a problem in late checks and lost fourteen in established ones. These are sensitivity checks on the same history. They justify protecting required checks and keeping the ranking experimental. They provide no basis for automatic promotion of a new team procedure.

## Goals vs. Non-Goals

- **In scope** — A trusted Unix checkout, one local operator, public engineering evidence, private ledgers, fixed checks, an explicit stop and fresh a0lite readers. Preserve failures, exceptions and source labels. Keep the default Tree Ring runtime separate.
- **Out of scope** — Cross-user access, automatic reinstatement, production activation, persistent transcripts, model training and autonomous changes to prompts, permissions or tools.

## Alternatives Weighed

| Option | Disposition and reason |
|---|---|
| Carry advice when watched files match | Reject as the default. The writer edit produced a real counterexample. Keep the opt-in flag for offline comparisons only. |
| Make a file change permanently invalidate a lesson | Reject. A comment and a functional change can touch the same file. Repeating the check distinguishes them. |
| Always send full history | Reject. The model confused the two builds and longer input costs more. One selected contrast is enough for the current comparison. |
| Keep only checks that caught recent failures | Reject. The explicit-label condition mattered on the next controlled change. |
| Permit a model to approve its own recollection | Exclude. A label or a local hash cannot establish identity or truth. |
| Require two authenticated people to release every correction | Defer to a decision on deployment scope and risk. The current local implementation cannot enforce this. |
| Repeat every check on every commit | Keep as a comparison condition. The pilot withholds advice until a relevant recheck, which can be requested on demand. |

## Key Decisions & Staging for Next Steps

1. **Stable operation.** The evidence can grow as work happens. The production prompt, tools and model stay fixed. A teammate can propose a correction with an exact source and the observation that would refute it.
2. **Immediate containment.** Stop a suspect lesson before a risky recheck. One safety incident is enough. If the stop fails, disable delivery. A checkout mismatch alone is temporary.
3. **Bounded improvement.** Reproduce the contradiction on isolated builds. Keep an unchanged control. Test the competing explanation, including a way to make the proposed fix fail. Record the outcome before changing what teammates receive.
4. **Release a lesson separately from changing team policy.** Review the new ID and any historical contrast. The local operator can release that exact finding. A new dependency rule or shared procedure needs separate evidence on future changes. Preserve the failing control and an explicit rollback path.

**Decision requested.** Should the one-operator rule govern this local pilot, with independent authenticated approval required before any shared deployment? The right to change shared policy is a separate decision. This proposal has not been published or advanced to a formal design.

The Goldfishes reviewed the original hypothesis, the earlier protocol and the aggregate scores. The new tests, timing and recommendations above are follow-up work. They were not independently replicated by those reviewers.
