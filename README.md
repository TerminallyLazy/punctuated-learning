<p align="center"><img src="docs/figures/mark.png" width="116" height="116" alt=""></p>

<h1 align="center">Punctuated Learning</h1>

**A self-improving agent that learns when to change its first choice.** It can learn which regression test to run first, which parser to use or how to route a task. You supply the available actions and a way to check the result.

Most of the time the agent keeps the same policy. Repeated mistakes open a **team learning opportunity**. A builder and a challenger suggest alternatives. The learner tests a proposed rule on later work while the old policy stays active. An operator reviews the evidence before the new policy can take over. This is how the project implements **punctuated equilibrium**.

[Run the ZIP](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/downloads/punctuated.zip) · [Read the loop](punctuated/loop.py) · [Connect a coding agent](docs/coding-agents.md) · [Use your own data](docs/bring-your-own-task.md) · [Results](docs/results.md) · [State graph](docs/state-management.md)

## Try it

Download [`punctuated.zip`](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/downloads/punctuated.zip) ([checksum](downloads/SHA256SUMS)) and run it with Python 3.11 or newer on Linux or macOS. The first command needs no installation, network, Git checkout, model or account.

~~~sh
python3 punctuated.zip live
~~~

The [live exercise](punctuated/live.py) feeds rows to two real parsers. The first splits `"Nevada, US",9` into three fields. Three mistakes trigger a review. The worker learns to use the CSV parser for quoted inputs, then recovers the city as one field after restart. Raw inputs still use the literal parser. Change the format contract and the worker withholds its action.

This exercise uses fixed teacher proposals and a temporary operator. It destroys its own state on exit. **In a real pilot, approval is a separate operator action.** The policy changes in reviewed steps. Model weights and source code stay fixed.

| What you want to do | Where to start |
| --- | --- |
| Use the learning loop on actual work | [Wire a verifier and a teacher into Python](docs/team-learning.md) or [submit JSON](docs/bring-your-own-task.md) |
| Let a coding agent get a recommendation | [Read-only MCP, pytest and JUnit](docs/coding-agents.md) · [Run the eight-change exercise](examples/coding/demo.py) |
| Replay measured a0lite decisions and AnTT proofs | `python3 punctuated.zip demo` · [Run fresh model turns and kernel checks](docs/reproduce.md) |
| Remember attempts, failures and hypotheses | [Capture notes](docs/portable.md) · [Find dated evidence](punctuated/memory.py) |
| Explore the first workload | [Tree Ring Memory design](evidence/docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · [Review decisions and remaining work](evidence/README.md#can-the-team-run-the-transfer-study) |

<picture>
  <source media="(max-width: 720px)" srcset="docs/figures/policy-mobile.svg">
  <img src="docs/figures/policy.svg" width="960" alt="In the Tree Ring replay the worker used the default policy through W07 and one learned rule through W16. The second approved rule came after the final new task.">
</picture>

**Current limit.** The worker gained two correct first choices in each of four controlled rounds. Solo retry and feedback alone matched the team on every later case. We have yet to establish a team advantage on unfamiliar tasks. [Compare outcomes and costs](docs/results.md).

## Start with an observation

You can collect useful history before you know which actions to compare. Use a fresh directory and keep private data out of shell history.

~~~sh
STATE="$HOME/.local/state/learning-notes"
python3 punctuated.zip --state "$STATE" init
python3 punctuated.zip --state "$STATE" note "A quoted city split into two fields." --tag import --outcome failed
printf '%s\n' "A quoted name broke the next row." | python3 punctuated.zip --state "$STATE" note - --tag import --outcome failed
python3 punctuated.zip --state "$STATE" questions
python3 punctuated.zip --state "$STATE" recall import
~~~

Two distinct failure reports with the same tag raise a question to investigate. Reports remain unverified and expire after seven days by default. When you have a [measurable decision](docs/bring-your-own-task.md), use `configure`. Only newly measured cases can change the policy. [See the complete example](docs/portable.md).

## Explore every decision

<picture>
  <source media="(max-width: 720px)" srcset="docs/figures/first-choices-mobile.svg">
  <img src="docs/figures/first-choices.svg" width="960" alt="All five policies on 16 later cases. The team tied solo retry and feedback alone. All missed the Unicode fault. The text table follows.">
</picture>

**[Download the offline walkthrough](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/docs/learning-lab.html)** or open `docs/learning-lab.html` from the clone. Inspect the 16 teaching cases and 16 later cases. Each round includes an AnTT receipt. The four charts include downloadable CSV files.

[Preview the walkthrough](docs/learning-lab.png) · [Read the measurement notes](docs/results.md) · [See the state transitions](docs/state-management.md) · [Share the timeline](docs/figures/share.png)

## What changed in the Tree Ring worker?

Tree Ring Memory was the first workload. We built 16 controlled changes to its writer and ran three checks twice per change, plus the original and restored builds. Each task asks which check to run **first**. A choice earns credit when it exposes the change in both runs and the controls pass.

<details>
<summary>See the complete comparison as a text table</summary>

| Later tasks | Previous policy | Learned policy | Solo retry learner | Feedback only | Copy the proposed action everywhere |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tree Ring · project names supplied by the caller | 1/3 | **3/3** | 3/3 | 3/3 | 2/3 |
| Tree Ring · conflicting project destinations | 3/5 | **5/5** | 5/5 | 5/5 | 2/5 |
| AnTT · equality goals with new functions and binders | 2/4 | **4/4** | 4/4 | 4/4 | 2/4 |
| Python · JSON reader changes | 1/4 | **3/4** | 3/4 | 3/4 | 2/4 |

</details>

The second Tree Ring round starts from the policy learned in the first. Its new rule checks for cross-project leakage when a change affects destination precedence. The pilot replayed all seven earlier cases and preserved all seven successes. They earned no extra credit in the new round.

**The team did not beat the solo or feedback-only learner.** These are small, constructed exercises with human-specified input signals and known answers available to the evaluator. They demonstrate a working learning loop. They do not establish benefits on unfamiliar repositories, prove that extra model calls pay for themselves or settle which review schedule is best.

[Writer measurements](examples/tree_ring/measurements.json) · [Tree Ring teaching and costs](punctuated/samples/tree_ring.json) · [AnTT teaching and costs](punctuated/samples/antt.json)

## How the loop works

| Phase | What the operator can inspect |
| --- | --- |
| **Stasis** | The worker commits its choice before feedback. A private journal binds the task, version, action, evidence and verifier to the attempt. Three misses involving the same successful alternative in five recent cases trigger review by default. |
| **Team learning** | An isolated [a0lite](https://github.com/agent0ai/a0lite) builder and challenger receive the tasks without the results. A solo worker gets two attempts. The student looks for one or two observable signals that separate a repeatable improvement from a counterexample. |
| **Shadow** | Freeze the rule. The current policy still serves every request. Compare it with the candidate, a solo learner, direct feedback and indiscriminate copying on later subjects. Teachers cannot join these turns. |
| **Review** | Require two wins by default, at least one preserved success, no losses and no action conflicts. [AnTT](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt) checks the finite proposition for the new validation cases. The local reviewer separately blocks losses or conflicts on earlier cases. The operator approves the exact review digest. |
| **New equilibrium** | A restarted worker uses the versioned rule. Changed watched dependencies, expired or withdrawn evidence and explicit stops block dependent advice. An operator can restore the parent. |

The [learning loop](punctuated/loop.py) calls the teacher only when a comparison is possible. The [policy engine](punctuated/pilot.py) controls transitions. The [learner](punctuated/learning.py) searches a bounded rule language. The [proof compiler](punctuated/verification.py) generates terms without inserting model text. The [memory reader](punctuated/memory.py) retrieves whole observations with timestamps and provenance under a byte budget. The [worker](punctuated/worker.py) binds action IDs to local callables.

## Repository guide

| Directory | Contents |
| --- | --- |
| [`punctuated/`](punctuated/) | Runtime, learning rules, journal, recall, proof checks, CLI and MCP server |
| [`examples/`](examples/README.md) | Coding tasks, a0lite teaching, Tree Ring probes, AnTT exercises and a Git-free importer |
| [`docs/`](docs/) | [How to use the project](docs/README.md) and the [interactive walkthrough](docs/learning-lab.html) |
| [`tests/`](tests/) and [`tools/`](tools/) | Behavioral tests, archive verification and reproducible packaging |
| [`downloads/`](downloads/) | Directly runnable Python ZIP and checksum |
| [`evidence/`](evidence/) | Design, experimental Tree Ring snapshot, measurements, review history and archived packets |

### Work from source

The full checkout includes the research archive, the [live classroom](examples/run_lab.py) and the controlled experiments. For an installed command, run `python3 -m pip install .` in a virtual environment and use `punctuated --help`.

~~~sh
git clone https://github.com/TerminallyLazy/punctuated-learning.git
cd punctuated-learning
python3 -m punctuated live
python3 -m punctuated demo
python3 -B tools/verify.py
~~~

`tools/verify.py` runs the tests, checks the portable ZIP and verifies the evidence archive. Use `--pilot-only` for just the runnable project. See [verification requirements](CONTRIBUTING.md#check-local-changes).

**Tried it on a different task?** [Share a small, sanitized result](CONTRIBUTING.md). A case where direct feedback wins or a useful lesson stops working is especially valuable.

## Trust boundary

One trusted operator controls a private local pilot. The operator supplies the action menu and owns the measurements. A receipt checks consistency. It cannot establish whether someone told the truth, or whether a new situation resembles the measured ones. The formal proof covers the supplied verdicts and rule semantics. Shared deployment requires independent authenticated review, which this prototype does not implement. Keep it local and use read-only actions.

**Upgrading to 0.2.1.** The pilot fingerprints its runtime. This release fixes a mismatch between a hold and worker dispatch. State from earlier versions, including 0.2.0, withholds live recommendations. Preserve its history and [start a fresh measurement epoch](docs/team-learning.md#when-the-code-changes) before resuming.

The bundled [Tree Ring source](evidence/Tree-Ring-Memory/) retains its [license](evidence/Tree-Ring-Memory/LICENSE). Upstream tools and model weights have their own terms.
