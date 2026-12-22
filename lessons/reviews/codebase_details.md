# Codebase details · Brainstorm

Read in full, with paths relative to `/workspace`

- `scratch/sources/egm/agents/codebase_details.md` (1–69)
- `lessons/working_hypothesis.md` (1–19)
- `Tree-Ring-Memory/docs/protocol/repository-lessons.md` (1–109)
- `lessons/results/reader_summary.json` (1–118)

## Observability & Operational SRE Debuggability

- **Major — Trace what reached the reader.** The hypothesis (5, 9–11, 15–17) leaves no specified way to tell whether the current read delivered stale advice. For each local read, link the reviewed trial ID, checked code and host revisions, check digest, policy, recall status and delivered context byte count to a fresh run ID. Record errors and empty deliveries too. Flag any nonempty delivery after a refusal. Retained copies outside the pilot remain unobservable. Keep text and transcripts out of this trace. See repository-lessons.md 77–88, 95.
- **Major — Separate failed setup from reversal.** A nonzero exit alone cannot justify the suspension decision in the hypothesis (17–19). Record the failed stage, whether usable evidence exists, and the comparison result. Preserve the last reviewed and new attempt IDs so the operator can inspect history and run `investigate`. Track setup errors, inconclusive checks, changed tests and behavioral reversals separately. See repository-lessons.md 26–28, 61–73.
- **Major — Count harms separately.** For each policy in the hypothesis (17), report stale deliveries per obsolete opportunity, useful refusals per valid opportunity, unknown outcomes and checks run. Use independent rechecks to label withheld cases. Pair reader decisions by question, case and variant. The balanced run shows 26 gains and 3 losses, with 2 questions worse overall. Keep those losses visible alongside token cost and define which errors require suspension. See reader_summary.json 48–116.
