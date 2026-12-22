# Let repeated failures call the team

[Project](../README.md) · [LearningLoop](../punctuated/loop.py) · [Agent policy](../punctuated/pilot.py) · [Behavioral tests](../tests/test_loop.py)

A coding agent has time for one regression check before the full suite starts. Its usual choice works for ordinary edits but misses three changes to streaming. Each time, a different test would have caught the fault. That repeatable pattern gives the team something it can test.

[Run this coding example](coding-agents.md#watch-a-rule-fail) or try `python3 -m punctuated live` for a smaller example with two parsers. The parser exercise measures fresh results using fixed teacher choices. The [a0lite adapter](../examples/a0lite_team.py) supplies real local model turns. Neither exercise needs access to a production store.

## Connect a verifier

A trusted operator owns a private [pilot configuration](bring-your-own-task.md#1-define-the-decision). Set `require_peer` to `true` when a release must have support from a builder or challenger. Set `watch` to the files that define your measurement contract. The default `require_antt` requires the [AnTT tools](reproduce.md) to approve a change.

The following complete example runs from a source checkout or installed package. It uses the same fixed inputs as the live exercise. It stops at a review, writes only temporary state and needs no model.

~~~python
from pathlib import Path
from tempfile import TemporaryDirectory

from punctuated.live import CONFIG, TEST, TRAIN, classroom, test_row
from punctuated.loop import LearningLoop
from punctuated.pilot import Pilot

with TemporaryDirectory() as tmp:
    pilot = Pilot.init(Path(tmp) / "pilot", dict(CONFIG, require_antt=False))
    loop = LearningLoop(pilot, teach=classroom)
    for record in TRAIN:
        event = test_row(loop, record)
    candidate = event["proposal"]["candidate"]
    for record in TEST:
        test_row(loop, record)
    review = pilot.review(candidate)
    print(review["comparison"]["candidate"])
    print(pilot.status()["phase"])  # shadow
~~~

For your own work, call `loop.step(task, measure)` in place of [`test_row`](../punctuated/live.py). The task contains only a unique `id`, short `summary` and observable `signals`. Keep answers, test results and secrets out of all three. A task can come from a file, an editor, a support queue or a stream. The pilot does not require Git.

1. The pilot commits a prediction before it calls `measure(decision)`. The verifier receives the active choice and its identifiers. It cannot see the candidate’s choices through this argument.
2. The verifier returns `subject`, `verifier` and `outcomes`. A subject identifies one independently measured case. Provide a Boolean for every allowed action. Include optional `why` and `evidence` fields for later recall. Keep unmeasured alternatives in [unverified notes](portable.md).
3. The loop saves the observation. By default, three misses with the same successful alternative among five recent cases can start a review. Automated teaching waits for a parent success to protect, a viable rule and no unfinished measurements or pre-existing votes.
4. The teacher gets a version, task description, action menu and blinded task cards. It returns the [session contract](bring-your-own-task.md#3-teach-only-at-a-burst) for the builder, challenger, solo and retry roles. The pilot checks the deck again under the write lock before freezing anything. The adapter is a trusted callback. Use isolated model sessions and keep the store out of their tool access.
5. A successful proposal enters shadow testing. Keep feeding **new subjects** through the same loop. Only the current policy serves live requests. Teachers stay out of shadow cases.

For a batch verifier, commit every prediction before opening the result files, submit each result with `pilot.feedback`, then call `loop.advance()`. See [the coding example](../examples/coding/demo.py) and [importing JUnit results](coding-agents.md#import-measurements-from-your-existing-runner). With the pinned local model setup, pass a live `Team.teach` method as the teaching callback, keeping its context manager open for the batch.

## Who can change the policy?

`LearningLoop` can freeze a candidate. It has no release method. The operator reviews the candidate against its parent, the solo retry, direct feedback and indiscriminate copying. The reviewer also checks all earlier cases that support the current policy for regressions. The [approval command](bring-your-own-task.md#4-validate-then-decide) binds the decision to the exact review digest. A changed review needs another decision.

A release affects which **registered action** the [worker](../punctuated/worker.py) calls. Keep actions pure or read-only. An agent has no authority to turn a model answer into executable code. AnTT checks the rule on the supplied observations. It cannot establish that a verifier was honest or that the rule will work on new tasks.

## Handle an interruption

| What happened | Safe next step |
| --- | --- |
| Measurement failed after prediction | The prediction remains open. Inspect `status`. Supply verified feedback for that ID or withdraw the attempt. Never label an untried action as a failure. |
| `step` raised `TeachingError` | The observation is saved. Check the cause and current status. Call `advance()` only when appropriate. Refiling the same result cannot add another vote. |
| A second task arrived during teaching | Stale cards cannot authorize a proposal. Resolve open tasks before trying a new round. |
| A rule failed review | Keep the active policy. Dismiss the candidate explicitly and collect new observations. |
| A teaching or validation case was withdrawn or became due during shadow testing | Delivery pauses. Inspect the candidate ID in the operator’s `status`. If only the pending rule is affected, use `dismiss CANDIDATE --by OPERATOR`. Check status again. Dismissal cannot clear an operator stop or repair the active policy. |
| A journal has no initialization record | Keep delivery paused. Check the original private store and backups. Never create replacement events to simulate a valid history. |

## When the code changes

The runtime, configured dependencies and evidence are part of the approval. If a watched source changes, advice is withheld. Passive recall and history never extend a deadline. Use `inspect ID --history` to understand the earlier attempt while its evidence is retained. [Review the retention rules](bring-your-own-task.md#memory-and-retirement).

**Upgrading from 0.1.0 or 0.2.0 to 0.2.1 changes the runtime fingerprint.** Preserve the original directory. For a fresh pilot, initialize a new private path with the reviewed configuration. To continue in the existing directory, have the authorized operator stop the pilot and reset it after verifying the new code and dependencies. Reset starts a new measurement epoch. Earlier evidence cannot qualify the new policy.

In 0.2.0 a worker could still dispatch the parent action when a withdrawn shadow case made `status` report `withheld`. Version 0.2.1 uses one evidence check for status, live recommendations, observations and predictions. The worker suppresses a result if it sees the hold when the action returns. Historical inspection remains possible while the relevant evidence is retained. An action that already ran may have had effects. Keep handlers pure or read-only.

This is a single-operator experiment. Independent authenticated review remains a prerequisite for shared deployment. See the [state graph and hardening tests](state-management.md).
