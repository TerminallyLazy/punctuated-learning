# What changed after a team taught the worker?

[Project home](../README.md) · [Offline walkthrough](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/docs/learning-lab.html) · [Share the timeline](figures/share.png) · [Reproduce the runs](reproduce.md) · [State and safeguards](state-management.md)

**The worker gained two correct first choices in each of four controlled rounds. The team, solo retry and feedback-only rules made identical choices on every later case.** There is no measured advantage for the extra team calls here.

This report uses the [0.2.1 run records](../punctuated/samples/) and [coding results](../examples/coding/results.json). The four rounds used 16 teaching cases and 16 different validation cases. The two Tree Ring rounds built on each other. The tasks were constructed to exercise specific behavior. These counts describe those cases. They do not estimate performance on other projects.

## 1. When did the policy change?

<picture>
  <source media="(max-width: 720px)" srcset="figures/policy-mobile.svg">
  <img src="figures/policy.svg" width="960" alt="No learned rules on writer changes W01 to W07. One learned rule on W08 to W16. The second rule became active after W16.">
</picture>

[Data by case](figures/writer.csv) · [Replay code](../tools/state_trace.py) · [Writer measurements](../examples/tree_ring/measurements.json)

Tree Ring Memory stores project notes. The worker had time for one check first. Its initial choice looked up a note in the current directory. That could miss a damaged project name supplied by the caller.

- After **W04**, three such misses triggered a proposal. The learner froze the rule before W05. The live worker kept choosing the directory test. A shadow prediction recorded what the new rule would have chosen. Approval after **W07** added the supplied-name check.
- The next round began with that rule active. Three new misses concerned competing project destinations. The learner froze a second proposal after **W11** and tested it on five later changes. Approval after **W16** added an isolation check. There were no new writer cases after that release.

The number of learned rules describes the deployed policy inside the sandbox. The model weights stayed fixed. This sequence demonstrates a particular implementation of punctuated equilibrium. Comparing it with continuous updating or scheduled reviews would require another experiment.

## 2. Which cases improved?

<picture>
  <source media="(max-width: 720px)" srcset="figures/first-choices-mobile.svg">
  <img src="figures/first-choices.svg" width="960" alt="The team gained two correct choices in each round against the previous policy. Solo and feedback matched every team choice. C08 was missed by all five approaches. Exact counts follow.">
</picture>

[All five choices and the verified target for each case](figures/choices.csv) · [Raw Tree Ring sessions](../punctuated/samples/tree_ring.json) · [Raw AnTT sessions](../punctuated/samples/antt.json) · [Python test results](../examples/coding/results.json)

| Validation cases | Previous | Team rule | Solo retry | Feedback only | Copy all |
|---|---:|---:|---:|---:|---:|
| W05–W07 · supplied project names | 1/3 | **3/3** | 3/3 | 3/3 | 2/3 |
| W12–W16 · destination precedence | 3/5 | **5/5** | 5/5 | 5/5 | 2/5 |
| P05–P08 · AnTT equality | 2/4 | **4/4** | 4/4 | 4/4 | 2/4 |
| C05–C08 · JSON reader | 1/4 | **3/4** | 3/4 | 3/4 | 2/4 |

**Previous** is the policy active at the start of each round. **Team** uses examples from the builder or challenger. **Solo** uses a first pass and retry. **Feedback** searches the same rules directly from measured outcomes. **Copy all** applies the team's proposed action everywhere. The learner uses the same visible signals and bounded rule search for team, solo and feedback. No teacher sees validation answers.

**An instructive disagreement occurred on W15.** The writer stripped a supplied project label. The first rule still caught that fault. Copying the new isolation check everywhere lost W15, W12 and W16. The conditional rule kept all three. In a separate regression check the worker preserved all seven successes from W01–W07. None earned another point in round two.

**C08 remained a failure.** The changed reader silently removed non-ASCII characters in `Málaga`. The team, solo and feedback rules all selected the ordinary parsing check. Copying selected the stream check. Only the encoding test exposed the fault. Adding a rule now and counting C08 as a fresh win would reuse a known answer.

## 3. What did the teaching calls buy?

<picture>
  <source media="(max-width: 720px)" srcset="figures/teaching-mobile.svg">
  <img src="figures/teaching.svg" width="960" alt="Correct suggestions on 16 teaching cases each. Builder 3, challenger 6, first solo pass 7, retry 4. The team used 3,830 tokens and the solo learner used 3,814.">
</picture>

[Every recorded teaching turn](figures/teaching.csv) · [a0lite adapter](../examples/a0lite_team.py) · [How a proposal qualifies](../punctuated/learning.py)

| Teaching path | Model calls | Input tokens | Output tokens | Sum of recorded turn durations |
|---|---:|---:|---:|---:|
| Builder and challenger | 32 | 3,798 | 32 | 46.379 s |
| Solo first pass and retry | 32 | 3,782 | 32 | 45.981 s |
| Feedback only | 0 | 0 | 0 | No teaching turns |

The durations come from this local run. They exclude the rest of the pipeline and should not be read as a latency benchmark. All approaches incur verification and rule-search work. The solo retry sees its first choice. The two team roles use separate sessions of the **same** local Qwen2.5 1.5B model through a0lite 0.19.0. Equal call counts do not imply equal input lengths or independent models.

On **W10** the challenger suggested the isolation check while the builder picked the supplied-name check. The solo learner also found isolation. On **C02** the challenger and the solo retry both found the stream test. Verified examples can support a rule even if a role misses most teaching cases. The learner still needs a repeatable pattern, a prior success to protect and fresh validation.

## How each observation earned credit

| Workload | Measurement | Scope |
|---|---|---|
| [Tree Ring writer](../examples/tree_ring/measure.py) | Three checks, each repeated twice, on 16 writer changes plus an original and a restored build | 108 check executions. A choice must expose the change twice while the controls pass. |
| [AnTT](../examples/antt/measure.py) | Two proof terms per goal on eight equality problems | 16 term trials. Accepted terms require a fresh kernel check. Visible signals encode endpoint order. |
| [Python coding](../examples/coding/demo.py) | Three detectors on eight source variants, each run twice on original, changed and restored code | 144 pytest executions. A detector must fail twice only on the changed implementation. |

These checks establish the labels. Repeats, controls, earlier successes and restarts do not add independent validation cases. The [AnTT release check](../punctuated/verification.py) verifies the rule on the supplied finite observations. It cannot validate the truth of external labels or promise future improvement.

## What would change the conclusion?

Use new tasks selected before anyone sees outcomes. Freeze the signal vocabulary, verifier, budget and proposed rule before scoring. Compare the team with the previous policy, equal-turn solo retry and feedback alone. Record losses on old tasks, unanswered tasks, calls, cost and failures to stop stale advice. Evaluate review cadence separately from the source of advice. The [Tree Ring transfer study](../evidence/README.md#can-the-team-run-the-transfer-study) still has open design actions.

## Inspect or regenerate

From the repository root run `python3 -B tools/verify.py --pilot-only` to replay the saved decisions, check every SVG and CSV, and run the behavioral tests. To regenerate outputs, follow the [build order](../CONTRIBUTING.md#check-local-changes). The [figure builder](../tools/figures.py) derives marks from [case-level choices](../tools/field_data.py). It stops if key results no longer support the captions. The ImageGen logo is an illustration. Every plotted outcome comes from the records.

[See the two recovery paths](state-management.md) · [Download the project mark](figures/mark.png)
