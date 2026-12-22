# Teach a worker from your own outcomes

[Home](../README.md) · [Coding example](coding-agents.md) · [Proof setup](reproduce.md)

You can start with [plain text and no action menu](portable.md). Use `init` without a configuration, file a short `note` from a person, tool or data stream, and run `questions` to find repeated reports to investigate. These are unverified leads. A report has no influence on scores or approval. You decide what is worth measuring.

For a measurable decision, choose between parsers, test suites, repair strategies or handoff destinations. An action is an identifier and a description. Your integration decides what each action actually does. You can replace `python3 -m punctuated` in these examples with `python3 punctuated.zip`.

Run [the CSV importer](../examples/without_git.py) from the project root for the complete Python example. It creates and disposes of its own pilot. You can also use a file or a pipe. State lives in a directory you choose outside any repository.

## 1. Define the decision

~~~sh
mkdir -p "$HOME/.local/state"
STATE="$HOME/.local/state/my-importer"
cat > importer.json <<'JSON'
{
  "name": "importer",
  "description": "Choose the parser for an incoming row.",
  "actions": {"literal":"Split at commas.", "csv":"Parse quoted fields."},
  "default": "literal",
  "trigger": {"misses":3, "window":5},
  "min_gains":2,
  "review_days":30,
  "retain_days":90,
  "require_antt":true,
  "require_peer":false,
  "concepts":{"quoted":["escaped","embedded"]},
  "watch":[]
}
JSON
python3 -m punctuated --state "$STATE" init importer.json
~~~

Choose a new path for each pilot. If you already have an observation-only pilot, use its state path and run `configure importer.json` in place of `init importer.json`. It starts at the default action with zero training cases. Use `recall QUERY --notes` for any retained earlier reports. To inspect one, pass its ID to `inspect`.

State belongs to one local operator. The action menu freezes when configured. List code, schema, model manifest or policy files in `watch`, relative to the configuration file. A remote service needs a locally maintained, watched version record. An empty watch list leaves external changes invisible.

The pilot checks content, local file identity, mode and modification metadata on each use. Editing, saving, copying or restoring watched sources can withhold delivery. After checking the change, use `stop` and `reset`, then remeasure. The checks happen on access. Changes that leave no observable difference at a check can escape detection. The directory walk skips `.git`, `__pycache__`, `.venv`, `node_modules` and `target`. Watch a specific artifact or a manifest explicitly when one matters. Keep state outside watched paths.

The default requires real AnTT checks for promotion. A trusted operator can explicitly choose `"require_antt":false` for a new empirical-only local pilot. That policy has no formal release certificate. Set `require_peer` to true to require a verified builder or challenger example. The default also supports learning directly from a verifier when no teacher is available.

## 2. Commit a first choice and collect evidence

~~~sh
printf '%s\n' '{"id":"row-001","summary":"Import a vendor row.","signals":["vendor","quoted"]}' |
  python3 -m punctuated --state "$STATE" predict -
printf '%s\n' '{"id":"row-001","subject":"fixture-001","verifier":"reference-fields","outcomes":{"literal":false,"csv":true},"why":"Only CSV kept the embedded comma in one field.","evidence":{"expected_fields":2}}' |
  python3 -m punctuated --state "$STATE" feedback -
python3 -m punctuated --state "$STATE" recall escaped
python3 -m punctuated --state "$STATE" status
~~~

`id` identifies a single attempt. `subject` identifies the actual item measured. Keep both unique. A second report for the same subject cannot earn another vote in the same epoch. The trusted verifier must supply Boolean outcomes for the complete action menu. If it cannot establish a result, withdraw the task with a reason in your operating record. Never turn a timeout into a negative result.

Use only signals observable **before** knowing the answer. A case label like `csv-wins` leaks the outcome. Choose neutral properties such as the producer, schema family or input channel. The learner uses exact signal membership. Text search and embeddings can locate observations. They cannot authorize a rule. Review every field before filing. The system stores the supplied summary, explanation and optional evidence locally. Do not put private transcripts or credentials there.

## 3. Teach only at a burst

For an operator-controlled Python stream, [let the loop detect opportunities](team-learning.md). The steps below show the individual commands.

Run more distinct tasks. Give the learner at least one case its parent handled correctly. At the trigger use one of the following paths.

- **Feedback only.** Run `python3 -m punctuated --state "$STATE" freeze`.
- **Live peers.** Follow [the local model setup](reproduce.md) and run `python3 examples/a0lite_team.py "$STATE" --host "$HOST" --gguf "$MODEL"` in the model environment. The adapter freezes the result on completion.
- **Your own contributors.** Run `classroom` to export only the task cards. Keep the answers separate until both peers commit. Provide a `freeze --session session.json` payload with `cards` equal to `punctuated.contracts.fingerprint(deck)`, a short `source` and an `answers` mapping keyed by task ID. Each task has `builder`, `challenger`, `solo` and `retry` objects. Each object has `choice` (an action or null), `input` and `output` token counts, and `elapsed_ms`. See a [recorded round](../punctuated/samples/tree_ring.json). The program validates shape and task binding. Your operator controls independence.

The student searches one- and two-signal conjunctions. It must gain at least the trigger count on development cases with no losses or conflicts. A peer contribution must have correctly nominated the action on a supporting miss. The comparison includes a feedback-only learner, a solo retry and copying the selected action on every input. A valid trigger need not yield a candidate.

## 4. Validate, then decide

Keep the candidate ID printed by `freeze`. Run `predict` and `feedback` on **new** subjects. They continue to serve the parent. The learner seals shadow choices before accepting feedback and cannot add new teachers. Reach at least two gains by default and one preserved success. Inspect the underlying rows and compare all approaches before approving anything.

`review` returns two distinct comparisons. `comparison.candidate` covers new shadow cases. `prior` compares the candidate with today's active policy on every teaching and validation case backing that policy. A loss or action conflict on either set blocks promotion. Only new shadow cases earn gains. A new policy inherits its earliest supporting review date. Earlier training mistakes are never a source of extra validation wins.

~~~sh
python3 -m punctuated --state "$STATE" review "$CANDIDATE"
python3 -m punctuated --state "$STATE" inspect row-001
~~~

For an accepted review, copy the exact `review_id` into `REVIEW_ID`. Choose an operator identifier in `OPERATOR`. Run only the decision you intend.

~~~sh
python3 -m punctuated --state "$STATE" approve "$CANDIDATE" "$REVIEW_ID" --by "$OPERATOR"
~~~

`dismiss "$CANDIDATE" --by "$OPERATOR"` rejects the candidate. `rollback "$ACTIVE_VERSION" --by "$OPERATOR"` restores its parent. The active version is returned by `status`. A changed validation set or competing approval invalidates the review digest. The operator label is an audit field, not authentication.

## 5. Execute only trusted actions

~~~python
from punctuated.pilot import Pilot
from punctuated.worker import Worker
import csv

pilot = Pilot("my-operator-state")
worker = Worker(pilot, {
    "literal": lambda row: row.split(","),
    "csv": lambda row: next(csv.reader([row], strict=True)),
})
result = worker.run(
    {"id": "next", "summary": "Vendor import", "signals": ["quoted"]},
    '"Nevada, US",9',
)
~~~

`Worker.run` calls only the approved local handler. It does not learn automatically from its own output. The worker checks eligibility before dispatch and again after return. A later hold suppresses the output. It cannot retract any external effect. Use pure or read-only handlers. Log independent outcomes separately with `predict` and `feedback`.

## Memory and retirement

- `recall QUERY --budget 1800` ranks task summaries, signals and explanations with configured synonyms. The optional `--encoder DIR` adds [local MiniLM similarity](../evidence/lessons/REPRODUCE.md). Results contain whole observations only. No evidence fits if the best item would be truncated. The output identifies the measured subject, version, first action, successful and failed options and the operator's explanation. The explanation can be a hypothesis.
- `contributors` distinguishes a teammate's suggestion from a measured outcome. It shows choices committed at prediction time or a blinded teaching session attached to an approved release. A rejected or unreleased classroom session supplies no attributed votes. A past contribution never grants permission to act.
- `recall QUERY --before 2026-12-01T12:00:00+00:00` restricts observations and contributions to what had been recorded by that time. Later approvals cannot leak choices into an earlier query. The result is history. Revoked or expired evidence stays unavailable.
- `recall QUERY --notes` searches only unverified reports. They expire after seven days unless overridden with `note --keep-days N`. A verified observation is due for review after 30 days and expires after 90 by default. Reading does not extend either deadline.
- `withdraw ID --by OPERATOR` removes task and evidence bodies and blocks dependent releases. `prune` deletes expired artifact bodies. The minimal event trail, identifiers, rule conditions and approval metadata can remain. Avoid private material in them. The operator must manage exported files and backups.
- `stop "reason" --by OPERATOR` persists the pause. `reset --by OPERATOR` after a stop creates a fresh epoch at the default policy. Old evidence can be inspected as history while retained. Remeasure before relearning.

The append-only event chain and content digests detect inconsistent records. They cannot protect against a person who can rewrite the whole local store. This prototype assumes one trusted operator, a stable clock and a private machine.
