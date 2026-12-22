# Tree Ring Memory as its own first workload

**21 December 2026 · Local research branch `3ad0746` · 10 lessons · 64 saved attempts · 17 failures**

[Explore the tests](lesson_lab.html) · [Run one team round](team_round.md) · [Read the proposal](concepts_brief.md) · [Use the companion](operator.md) · [Examine the evidence](evidence.md) · [Reproduce the work](REPRODUCE.md) · [Check the build](verification.md)

**Keep a test with the lesson.** A fresh a0lite reader could describe earlier events more accurately with memory. It still picked the wrong test for both Finder regressions in all three answer orders. The team can keep what it learned as an executable check even when its next reader misunderstands the explanation.

## Try it in two minutes

For the short version, run `python3 -B rehearse.py` from the extracted lab. It checks the saved example, shows when the team lost a note and explains why the note returned. It reads public files only. To rebuild the four versions yourself, see the [fresh rehearsal](REPRODUCE.md#9-rehearse-a-complete-learning-round).

1. Open [the offline lab](lesson_lab.html). Under **Pick a test**, choose **Finder · scanner**. Pick the symlink check. It passes on the broken build. Try status instead, then switch to **Finder · cleanup**. The same status check now misses the regression.
2. Under **Evidence**, choose **Plugin and host** at #76. Switch between a0lite 0.10.1 and 0.11.3. The Tree Ring commit stays fixed. Below the grid, select different saved attempts to see when the team changed its explanation.
3. Under **Safety stop**, follow the same sequence on two builds. The first build accepts stale evidence after a fresh successor. The corrected one refuses it. Under **Reader tests**, switch from **Both results** to **Requested time** on the first question. Inspect the exact evidence and the three answers.
4. In **Review timing**, inspect #77. Change the priority to **First recheck priority**, then switch schedules. The fixed schedule finds all eight changes by the end while making people wait longer. Inspect which established checks it displaced.

The lab contains a frozen copy of public experiments. Its displayed historical findings have no authority over a live checkout. The browser needs JavaScript. The page loads no external assets.

## Use the prepared Cloud workspace

Run these read-only commands while the workspace and the reviewed evidence remain available. The first four need no model or provider.

~~~sh
python3 -B /workspace/lessons/live.py list
python3 -B /workspace/lessons/live.py show host
python3 -B /workspace/lessons/live.py show stop_cutoff --time past --field observed
python3 -B /workspace/lessons/live.py show inferred_project --time current --field why
echo "Finder metadata beside receipts" | python3 -B /workspace/lessons/live.py find --semantic
echo "What prevented another import of the old measurement?" | python3 -B /workspace/lessons/live.py ask stop_cutoff
~~~

`find` searches a public catalog and can abstain. Choose the exact key. `show` rechecks the ledger. Its default is the full current finding and any reviewed historical contrast. For an agent, use `--field observed` or `--field tried` to get exact text, time, revision, source and trial ID. Use `--time current --field why` to get an explanation with its evidence label. Historical explanations and advice are withheld. A missing field never falls back to a guess.

`ask` is an optional experiment. A fresh tool-free a0lite session using local Qwen2.5 1.5B weights may select a field or decline. The wrapper only quotes the stored text. The model can choose the wrong field. Prefer `show` when you know what you need. No question becomes a new lesson automatically.

The operator tool is a separate, opt-in Rust executable. The [guide](operator.md) covers `init`, capture, `record`, `approve`, `recall`, `suspend`, `investigate`, `history`, `withdraw` and `prune`. The [reproduction guide](REPRODUCE.md) also covers a different machine and the [additional checks](experiments/boundary.py) developed after the reader failed.

## What the system learns

| Situation | What changes |
|---|---|
| A teammate tries something | The operator records a short attempt, outcome, test version, code and relevant host revision, source, explanation or explicit unknown, and time. No transcript is required. |
| The repository changes | The next checked read withholds advice. A changed path helps choose what to inspect. It cannot prove a behavioral change. A return to the tested inputs can clear a mismatch. |
| Someone suspects the old advice is harmful | An explicit stop persists across restart and rollback. A trustworthy replacement requires a measurement taken after the stop and review of its exact ID. If the stop fails, disable delivery. |
| A test disagrees | Keep the failed observation. A reversal requires a comparable probe. Changing the test starts a new comparison. A setup failure gives no diagnosis. |
| A mechanism becomes clearer | Save a new attempt and review its reason even when the outcome stays the same. Three lessons moved from source reports to controlled explanations. |
| The team changes its practice | Preserve the old result and challenge the proposed change on other work. The pilot produced a new suite and rejected a shortcut. No model weights, instructions, permissions or shared defaults changed automatically. |

**How long to keep it.** This demonstration uses 30 days to review and 90 days to expire, measured from observation. The first paired examples reach review on 20 January 2027 and expiry on 21 March 2027 UTC. Either half can end eligibility sooner. Reads never extend the clock. Local pruning is explicit. The download, evidence files and previous conversations are separate copies with independent retention obligations.

## What held up

| Question | Measured result |
|---|---|
| Can a successful message hide missing memory? | Yes. Four of 24 deliberately varied plugin configurations replied without Global recall proof. Each was repeated. This says nothing about the frequency in real sessions. |
| Does old evidence improve recall? | On 32 questions in three orders the reader scored 57/96 without a record, 76/96 with the current record and 80/96 with both. The four gains over current-only were historical choices. A shuffled repeat reproduced all 288 responses. |
| Does better memory choose the right test? | In the separate six-edit exercise, the revised result scored 5/18, equal to no record. The prior result scored 4/18. No condition caught any edit in every order. |
| Can the team keep only recent detectors? | A subset covering all six edits missed a seventh, targeted change. The existing explicit-label test and the full writer suite caught it. |
| Can the operator stop delivery? | All 12 withheld or malformed requests in each 14-step run produced zero calls. In a separate timing test a stop after receipt could suppress the answer, but the provider already had the evidence. |
| Can the agent relay the result faithfully? | A free answer said a hidden note appeared. We removed free answers from `ask`. On 36 answerable follow-ups the selector chose 22 requested fields, 3 other fields and declined 11. All 25 quotations matched the original. [Inspect the failure](results/first_use.json) · [See the breakdown](results/quotation_summary.json) |

## Scope and decision

This is one trusted local operator using public engineering fixtures. The demonstration labels `codex-local` and `codex-local-review` refer to the same operator. The [seven Goldfish reviewers](reviews/index.md) assessed the original hypothesis, protocol and aggregate results. They did not approve individual lessons or validate the later implementation.

The [brief](concepts_brief.md) proposes a single operator for local use and independent authenticated review before shared use. This proposal is awaiting alignment. Nothing was installed into an existing runtime, published, pushed upstream or submitted to a marketplace.

The [Git bundle](repository-lessons.bundle) preserves the original research IDs over the upstream base. For code review there are mail patches [from upstream](from-upstream.patch) and [from the timeline branch](repository-lessons.patch). The [MIT license](LICENSE-Tree-Ring.txt) accompanies Tree Ring code. This packet excludes private databases, model weights, installed plugins and running services.
