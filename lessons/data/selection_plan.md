# Does a better explanation change which test an agent runs first?

Local analysis plan written on 21 December 2026 before reader choices and before the six edits below were built. This is a small, deliberately targeted transfer test. The author knows the earlier experiments and chose both edits and descriptions. This is not an external registration, a blind test or a sample of natural future commits.

## Decision

A teammate is planning a code change while still on clean base 3ad0746. The budget permits one named regression check. The reader sees the proposed change in words and three options. The choice cannot run a tool or decide a release. Once the choices are saved and hashed, execute **all** fixed checks on the base and disposable modified copies. Reader output is never used as code. Never tell an agent on a modified checkout that a lesson from the base still applies.

For each check the base must pass twice. A choice catches the regression when its exact assertion fails on the edited build twice. An invalid answer is a miss. Retain all edits, even if none of their checks detect anything or more than one does. Separate an unexpected setup failure or unstable measurement from a miss. An edit with no valid baseline, or an instrumentation failure, is unresolved. Disclose any necessary test repair, without changing the reader choices.

## Edits on the final local research code

| Location | Temporary modification | Three independent checks |
|---|---|---|
| Preflight receipt scanner | Restore the #77 scanner | Active status beside a regular Finder file, successful startup beside it, refusal of a link on startup |
| Per-adapter invalidation | Restore only the #77 routine for normal cleanup | Same three |
| Global plugin lookup | Read the legacy worker flag directly instead of permitting absence, only for Global | One reply on both hosts, active Global with proof on 0.10.1, active Global with proof on 0.19.0 |
| Global plugin lookup | Read the newer chat-local field directly instead of permitting absence, only for Global | Same three |
| Project selection | Suppress automatic assignment for an unnamed project-scoped write | Target recalled for omitted name, target recalled for explicit name, other project hidden |
| Project selection | Let the inferred local name overwrite explicit project selections on project-scoped writes | Same three |

Use the same pre-existing compatible plugin code for everything outside Global lookup. The fixtures use ordinary local sessions. For the writer use a fresh valid short name and an unrelated project in one store. Evaluate the two targets in separate fresh workflows to avoid counting a target as its own decoy.

## Comparisons fixed in advance

Use three arms on each description. Give no record, the prior reviewed current record, or the revised reviewed current record including the controlled explanation. The latter two are the frozen public snapshots of the same checkout before and after the three investigations. Only the two explanations, source references and advice change for a given case. The case is supplied for both. No search evaluated. Rotate all three options and interleave 54 one-token choices using shuffle seed 95217. Use a0lite 0.19.0 and the pinned Qwen2.5 1.5B reader with two CPU threads, fresh home and reset state on each call. The model has no tools.

Report the number of edits caught in **every** position out of six, then individual catches out of eighteen, mean prompt tokens, paired gains and losses, and per-edit choices. Also report how often the best single fixed option within each of the three families would detect the edit, as an optimistic retrospective comparator. Running all three gives the ceiling within this menu, at triple the number of logical checks. The checks need not have equal runtime. Take no statistical significance test. Do not infer independent sample size from repeated positions. No outcome, even a perfect one, grants approval or changes production behavior.
