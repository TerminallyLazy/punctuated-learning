# Research and evidence

[Back to the agent](../README.md) · [Run the experiments](../docs/reproduce.md) · [Downloadable research packets](archives/README.md)

The files in this directory keep their original relative paths so each historical verification script can still find its inputs. For commands in older research notes, treat this directory as the research root. Use the project root for the current guides and `tools/verify.py`. The executable agent is in [`punctuated/`](../punctuated/).

**When the code changes, which team lessons can an agent still use?**

In one [controlled test](lessons/team_round.md), a writer stored a note under `Willow_A`. The next workflow looked under `Willow-A`. The note disappeared from recall even though two other checks still passed. Restoring the writer brought it back. A smaller suite chosen because it caught every earlier fault missed this one.

The useful memory includes the failed attempt, the competing explanations, the test that distinguished them and the exact code it ran against. **Tree Ring Memory is the first workload.** The team uses its memory system to investigate changes to the memory system itself.

[Approved design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · [Pilot results](lessons/evidence.md) · [Complete design review](review-complete/consolidated_review_report.md) · [Earlier decisions](review-fresh/consolidated_review_report.md) · [Reproduction guide](lessons/REPRODUCE.md)

## Can the team run the transfer study?

**The local pilot runs. The study on unfamiliar tasks is on hold.** The [runnable demo](../README.md#try-it) improved on its previous choices in controlled examples. A solo learner and a learner using only feedback did just as well. We still need to test when a teammate adds value.

The [complete review](review-complete/README.md) grouped 53 findings into 21 actions. The author [accepted G01–G03](review-g01-g03/goldfish_review_report.md) on 22 December 2026. The 30 edits close nine findings and all three design blockers. They explain how to verify the teaching change, keep the two conditions’ costs separate and confirm a durable stop when advice is withdrawn. The [Rust prototype](review-g01-g03/checks/README.md) ran in an isolated copy. The shipped companion still uses the original code.

| Remaining work | How to tell when it is done |
| --- | --- |
| Resolve [15 major actions and three minor corrections](review-complete/consolidated_review_report.md#reading-the-priorities) | Each finding has a recorded decision and a check. [G04](review-complete/consolidated_review_report.md#g04) asks how to stop advice when a0lite disappears. |
| Implement and exercise the amended companion and study runner | A local operator can reproduce the protocol, including interruptions, fresh starts, stop confirmation and cost limits. |
| Measure transfer to unfamiliar tasks | Publish the results against solo learning and the other controls, including ties, failures and costs. |
| Consider shared deployment separately | Authenticate independent review and enforce the separation of roles. The pilot assumes one trusted local operator. |

[Compare the accepted changes](review-g01-g03/index.html) · [Trace all 53 findings](review-complete/traceability.csv) · [Download the accepted packet](archives/tree-ring-resolved-g01-g03.zip)

## Try the failure offline

From a clone on Linux with Git and Python 3.12, run the following commands. They read saved, public examples and need no model, account or private database.

~~~sh
git clone https://github.com/TerminallyLazy/punctuated-learning.git
cd punctuated-learning
python3 -B evidence/lessons/rehearse.py
python3 -B tools/verify.py
~~~

The rehearsal walks through the lost note, the failed shortcut and the correction. The verifier checks the saved files, recomputes study results, audits the attempts and tests the design patches in temporary copies. The [full reproduction guide](lessons/REPRODUCE.md) covers builds and fresh measurements.

For an interactive version, open [lessons/lesson_lab.html](lessons/lesson_lab.html) **locally** in a browser. Choose **Finder · scanner**, try the status check, then try the same check under **Finder · cleanup**. Both failures involve Finder metadata. They need different tests. GitHub displays the HTML source.

## What changes, and when

1. **Record during ordinary work.** Keep the attempt, outcome, reason or explicit uncertainty, time, source, test and relevant repository and host versions. Recording a failure leaves the agents' working rules alone.
2. **Pause advice as soon as its evidence fails.** Recheck the actual inputs on read. A changed path can direct the investigation. The test determines whether behavior changed. A deliberate operator stop persists across rollback.
3. **Compare explanations in a short review.** Reproduce the failure and restoration. Give a fresh [a0lite](https://github.com/agent0ai/a0lite) reader the evidence without the teacher. Keep the counterexample as a regression test.
4. **Review before reuse.** After a stop, a new measurement and explicit approval are required. One trusted operator can conduct the local pilot. Shared deployment requires independent authenticated review. No model weights, agent defaults or shared permissions change automatically.

The [operator guide](lessons/operator.md) covers the implemented local companion. The [design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) also describes work still to build and evaluate. The author closed R01–R14, covering all 41 findings in the [review of the 362-line design](review-fresh/consolidated_review_report.md#priorities). The [R14 snapshot](review-complete/design/2026-12-21-tree-ring-repository-lessons-design.md) has 621 lines. The [G01–G03 revision](review-g01-g03/design/2026-12-21-tree-ring-repository-lessons-design.md) has 665.

In the [R06 rehearsal](review-r06/checks/README.md), all 156 changes to external evidence or assignments left the ledger response unchanged. The additional checks withheld 104 simulated sends and suppressed 52 simulated answers. The design now requires verification of both assigned observations, including the historical failure. Implementation and shared deployment remain separate decisions.

In the [R07 diagnostic](review-r07/checks/README.md), one of four local model calls deliberately lost its usage counts. The approved study records preserve the unknown amount. A comparison can count only if verified ceilings put all conditions within their limits. Python and Node readers agreed on 130 synthetic record cases. The [offline example](review-r07/index.html) lets you change the limit or remove the evidence. With Node 20 or newer on the path, `tools/verify.py` also runs both readers. The [record guide](review-r07/checks/contract.md) describes the study protocol.

The [R08 Finder replay](review-r08/checks/README.md) reproduced an easy mistake. Agents chose `link` on all 18 recorded turns for two known changes. They missed a loss of active status and a failed startup beside a regular file. A refusal beside a symbolic link was the expected result. The [interactive comparison](review-r08/index.html) separates 72 measured checks from deliberate faults and simulated link acceptance. The approved design requires two matching observations for a score. One verified link acceptance blocks release, even when a team identifies the failure correctly.

In the [R09 replay](review-r09/index.html), every archived choice mapped to the correct test. Moving the lookup one position in a simulation produced 54 wrong IDs that still belonged to their menus. Three apparent successes across all orders came from a single familiar change. In a separate [local a0lite control](review-r09/checks/README.md#where-the-wrong-message-stopped), the provider received the wrong public excerpt. An independent check blocked inference. The [approved decision rules](review-r09/checks/contract.md) require the study to verify delivery and recover each released test from its original position. These diagnostics cannot establish a learning benefit.

In the [R10 timing controls](review-r10/index.html), two local requests each delivered 386 evidence bytes. Neither ran the model or returned an answer. In one case Tree Ring confirmed the stop before the provider checked the message. In the other the stop began after verification. When the operations overlapped, the observer could see identical events even though the actual order was reversed. The [approved timing rules](review-r10/checks/contract.md) keep those cases unresolved. The [11 controls](review-r10/checks/README.md) test what the observer can establish. They cannot estimate how often a team would receive stale evidence.

In the [R11 interruption controls](review-r11/index.html), two a0lite workers saved eight decisions each. One had already made another call, spending 408 more tokens and exposing 828 more evidence bytes. The [reporting rules](review-r11/checks/contract.md) preserve both attempts and their costs while excluding them from paired scores. Only the worker with nine verified pairs reached two builds and 12 checks. The [reproduction guide](review-r11/checks/README.md) separates the live calls and Writer checks from simulated study preparation. These controls exercise a familiar edit.

The [R12 example](review-r12/README.md) checks the actual capture command on a disposable Tree Ring commit. With 257 keys and 513 attempts on one key, capture still worked when listing stopped. The [Writer handoff](review-r12/checks/README.md#a-lesson-that-went-stale) reproduced a project-name regression, kept the failure available as history and required a fresh review after restoration. Direct inspection could show the final observation. The local model abstained on three of four Writer questions. [Repeat the five suites](review-r12/lesson-transfer/README.md) to inspect the results on a fresh copy.

The [R13 operator checks](review-r13/README.md) follow a failure that needs a caution and an inconclusive run that needs a new measurement. The [delivery traces](review-r13/index.html) show why an error alone cannot tell the team whether evidence reached a model. Ten local displays made zero model calls. In two interrupted requests the model selected a field, then the wrapper withheld the quote. [Replay the checks](review-r13/checks/README.md) in disposable stores.

The [R14 examples](review-r14/index.html) compare two scripted a0lite replies. Both returned “done”, but only one configuration activated Global memory. A separate Writer test checks whether a later workflow can find the actual project note. The lesson reader then asks whether a teammate can still use a reviewed result. [Verify the evidence and repeat 22 Rust tests](review-r14/checks/README.md).

## How far the evidence goes

The pilot saved **64 attempts across 10 lessons, including 17 failures**. In one reader experiment, 32 questions appeared in three answer orders. Each column below counts 96 selections on those same questions.

| Evidence available to the reader | Correct choices |
| --- | ---: |
| No record | 57 / 96 |
| Current record | 76 / 96 |
| Current and earlier records | 80 / 96 |

The four extra successes came on questions about the past. In a separate [six-edit test](lessons/evidence.md), the revised evidence and the no-record condition each scored **5/18**. No condition found the right check for any edit in all three orders. Remembering what happened improved on this fixture. Choosing a test for a new fault remains an open problem.

## Explore the project

| Question | Read | Try locally |
| --- | --- | --- |
| When should a team teach a change? | [Research report](research/field_report.pdf) and [evidence ledger](research/evidence.md) | [Peer comparisons](research/peer_explorer.html) · [Recompute](research/reproduction/README.md) |
| How should an agent retrieve, compress and retire dated evidence? | [Memory field note](tree-ring/field_note.pdf) and [measurements](tree-ring/measurements.md) | [Memory lab](tree-ring/memory_lab.html) · [Recompute](tree-ring/REPRODUCE.md) |
| Can the team tell when its own advice has gone stale? | [Workload](lessons/README.md) and [operator guide](lessons/operator.md) | [Lesson lab](lessons/lesson_lab.html) · [Inspect the Rust companion](Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) |
| Which issues changed the design? | [First review](consolidated_review_report.md), [fresh review](review-fresh/consolidated_review_report.md), [R01–R02](review-r/README.md), [R03–R05](review-r345/README.md), [R06](review-r06/README.md), [R07](review-r07/README.md), [R08](review-r08/README.md), [R09](review-r09/README.md), [R10](review-r10/README.md), [R11](review-r11/README.md), [R12](review-r12/README.md), [R13](review-r13/README.md), [R14](review-r14/README.md) and [G01–G03](review-g01-g03/README.md) | [Review explorer](review-fresh/index.html) · [Archive guide](archives/README.md) |

### Source and scope

[Tree-Ring-Memory/](Tree-Ring-Memory/) is a source snapshot of experimental commit `3ad0746213952b8d98fb5f0e093b47f9cb843025`. This repository has its own history. For a test that checks commit identity, restore the separate checkout with the [Git bundle and pinned public base](lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion). Keep the [Tree Ring license](Tree-Ring-Memory/LICENSE) with its source.

Archived packets preserve their original status, paths and dates. References to `/workspace` inside those packets describe the research machine. Start with the approved design above for current decisions. The public files omit private stores, raw session material, local credentials, model weights and build caches. The recorded experiments do not authorize deployment.
