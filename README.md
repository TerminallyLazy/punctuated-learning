# Punctuated Learning

**Let an agent remember what the team tried, test a better choice and keep the lessons that still work.**

A worker picks the wrong test three times. A teammate spots the pattern. The worker learns a rule, tries it on later tasks without its teacher and checks whether the change breaks anything it used to get right. The old policy stays active until a local operator reviews the evidence.

This is a local **punctuated equilibrium** experiment for agents. Start with notes from a conversation, a support queue, a test runner or a data feed. Once you can measure outcomes, teach the worker to choose among actions you supply. The policy changes in reviewed steps. Model weights and application source stay untouched.

[Download the runnable ZIP](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/downloads/punctuated.zip) · [Collect notes](docs/portable.md) · [Teach your own task](docs/bring-your-own-task.md) · [Coding agents and MCP](docs/coding-agents.md) · [a0lite and AnTT](docs/reproduce.md) · [Research archive](RESEARCH.md)

## Try it

Download [`punctuated.zip`](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/downloads/punctuated.zip) and run it with Python 3.11 or newer on Linux or macOS. No installation, Git, model download or API key is needed. You can unzip it to read every line of code.

~~~sh
python3 punctuated.zip demo
~~~

The demo rebuilds three proposed policies from recorded a0lite turns and measured outcomes. It compares the choices, restarts the recipient, then rolls every change back inside a temporary directory. **The demo replays saved proof evidence.** Add `--cold` with [AnTT installed](docs/reproduce.md) to regenerate the release proofs.

To see a learned action run, unzip the file and execute `python3 examples/without_git.py` from the extracted directory. The worker initially splits `"Nevada, US",9` into three fields. After seeing several bad imports it chooses a CSV parser for quoted rows, even after restart. It preserves the literal parser for a second data source that needs the original quotation marks.

**Working with a coding agent?** In an environment with pytest, try `python3 examples/coding/demo.py`. It runs 144 checks against eight controlled JSON reader changes in a temporary folder. The worker learns to test streaming first, still misses a Unicode regression, then withholds advice when its test contract changes. [Inspect the miss and reproduce it](docs/coding-agents.md#watch-a-rule-fail).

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

[![Correct first choices for the previous, learned, solo, feedback-only and copy-everywhere policies in three exercises. Full figures follow.](docs/learning-lab.png)](docs/learning-lab.html)

**[Download the offline walkthrough](https://raw.githubusercontent.com/TerminallyLazy/punctuated-learning/main/docs/learning-lab.html)** or open `docs/learning-lab.html` from the clone. Select any of the 24 cases to compare what the agents proposed with the actual observation. Expand a kernel receipt to inspect the generated AnTT proof.

## What changed in the Tree Ring worker?

Tree Ring Memory was the first workload. We built 16 controlled changes to its writer and ran three checks twice per change, plus the original and restored builds. Each task asks which check to run **first**. A choice earns credit when it exposes the change in both runs and the controls pass.

<details>
<summary>See the complete comparison as a text table</summary>

| Later tasks | Previous policy | Learned policy | Solo retry learner | Feedback only | Copy the proposed action everywhere |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tree Ring · project names supplied by the caller | 1/3 | **3/3** | 3/3 | 3/3 | 2/3 |
| Tree Ring · conflicting project destinations | 3/5 | **5/5** | 5/5 | 5/5 | 2/5 |
| AnTT · equality goals with new functions and binders | 2/4 | **4/4** | 4/4 | 4/4 | 2/4 |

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

The [policy engine](punctuated/pilot.py) controls transitions. The [learner](punctuated/learning.py) searches a bounded rule language. The [proof compiler](punctuated/verification.py) generates terms without inserting model text. The [memory reader](punctuated/memory.py) retrieves whole observations with timestamps and provenance under a byte budget. The [worker](punctuated/worker.py) binds action IDs to local callables.

## Use it in real work

- **Coding agents** can ask a [read-only MCP server](docs/coding-agents.md) for a recommendation and the history behind it. An operator can [import repeatable JUnit outcomes](examples/coding/junit.py) from an existing test runner.
- **Other workflows** can use [JSON or Python](docs/bring-your-own-task.md). Start with a small action menu, observable signals and a verifier independent of the actor. A [complete example](examples/without_git.py) uses neither version control nor an LLM.
- **Researchers** can [rerun the measurements and model turns](docs/reproduce.md), inspect [the original studies](RESEARCH.md), or read the [Tree Ring design](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md). See [what changed in the design](review-g01-g03/README.md) and [what remains before testing team learning on unfamiliar tasks](RESEARCH.md#can-the-team-run-the-transfer-study). The general Python pilot runs independently of the archived Rust companion.

### Work from source

The full checkout includes the research archive, the [live classroom](examples/run_lab.py) and the controlled experiments. For an installed command, run `python3 -m pip install .` in a virtual environment and use `punctuated --help`.

~~~sh
git clone https://github.com/TerminallyLazy/punctuated-learning.git
cd punctuated-learning
python3 -m punctuated demo
python3 -m unittest discover -s tests -v
python3 -B tools/portable.py --check
python3 -B tools/verify.py
~~~

The last two commands compare the portable ZIP with its sources and audit the historical research archive.

**Tried it on a different task?** [Share a small, sanitized result](CONTRIBUTING.md). A case where direct feedback wins or a useful lesson stops working is especially valuable.

## Trust boundary

One trusted operator controls a private local pilot. The operator supplies the action menu and owns the measurements. A receipt checks consistency. It cannot establish whether someone told the truth, or whether a new situation resembles the measured ones. The formal proof covers the supplied verdicts and rule semantics. Shared deployment requires independent authenticated review, which this prototype does not implement. Keep it local and use read-only actions.

The bundled [Tree Ring source](Tree-Ring-Memory/) retains its [license](Tree-Ring-Memory/LICENSE). Upstream tools and model weights have their own terms.
