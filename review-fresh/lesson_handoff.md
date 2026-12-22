# What a new teammate actually learns

The design can preserve a failed experiment and still leave it out of the next agent’s question. [The study](design/2026-12-21-tree-ring-repository-lessons-design.md#L283-L287) selects current fields after restoring the clean base. Whether those fields mention the failure depends on what the operator can write. That variation can change the comparison between team and solo preparation.

## The writer example

The [recorded Tree Ring rehearsal](../lessons/team_round.md#L10-L16) used three checks. The writer saved a note with a supplied project name, a note with an inferred name and an unrelated note. These are excerpts from the recorded answers.

| Source | Observation | What the reader can conclude |
|---|---|---|
| [Edited writer, `880f0d5c`](../lessons/results/rehearsal.json#L23-L31) | “The note with an explicit label was missing.” | The supplied-name check detected a failure on that edit. The inferred-name check and isolation control passed. |
| [Restored writer, `7eeb0ee3`](../lessons/results/rehearsal.json#L13-L21) | “The note with an explicit label returned.” | The check passed on the restored build. This sentence alone does not identify which earlier build failed. |
| [Reviewed explanation for the controlled comparison](../lessons/results/rehearsal.json#L53-L63) | “In this experiment the edited writer stored the explicit label as Willow_A. The next workflow looked for Willow-A.” | The explanation identifies the particular edit. It supplies no verdict on a new proposal. |

The archived earlier record cites a background pull request. Use the controlled edit and its report as evidence of what failed. The archived example is a rehearsal and cannot serve as an unfamiliar evaluation case.

## The same decision with an unknown cause

This is a counterfactual illustration. The original rehearsal did have an explanation. Suppose both predictors now make the same forecast about the edited build. The study then requires `basis=unknown` and no `why`. The result of the earlier experiment is still measurable even when neither predictor can explain it.

| Evidence the new reader receives | Earlier failure visible? | Cause available? |
|---|---|---|
| Current observation and procedure in the archived example, plus its reviewed explanation | Yes, through the explanation | Yes, limited to this edit |
| Same current observation and procedure, with the explanation omitted | No explicit report of the earlier failure | No |
| Current observation, procedure and the separately attributed earlier observation, with no explanation | Yes, from the failed edit itself | No |

The [independent fixture](checks/README.md#can-the-reader-see-a-teaching-failure-after-restoration) illustrates that second case using a real validated pair and synthetic records. It does not measure how a model would respond. The [existing field selector](../lessons/experiments/quote_reader.py#L25-L49) supports an earlier observation or procedure and a current explanation. No old advice or earlier causal claim needs to be revived.

## Recommended decision before collecting predictions

Use **the same two attributed observations in both evidence conditions when a valid comparison exists**. Include the current procedure. Let only a supported, reviewed explanation differ by condition. Bind the edit’s identity and control outcomes to both approvals. Clearly label any explanation as limited to that measured edit. Use the unchanged no-record comparison. Do not show authors, condition labels, hidden targets or future results.

This choice tests the **incremental value of how the team interprets the same observations**. It deliberately holds raw evidence constant. If the team and solo lessons coincide, keep that pair. If the eventual goal is to test who discovers better evidence, that requires a different comparison.

- **Current build** supplies live applicability and all advice. The historical failure can explain why a test is worth keeping.
- **No eligible contrast at preparation** means there is no paired teaching example. Record the reason before selecting a future case. Avoid inventing an opposite outcome.
- **A selected source later becomes unavailable** means the affected reader receives no evidence. Keep the assigned decision slot and the exposure record. Follow the [existing hold and suppression rules](design/2026-12-21-tree-ring-repository-lessons-design.md#L287-L291).
- **Compression** means selecting the agreed fields after the full record passes validation. Respect the [6,000-byte evidence bound](design/2026-12-21-tree-ring-repository-lessons-design.md#L120) and the [2,048-token decision bound](design/2026-12-21-tree-ring-repository-lessons-design.md#L285). Withhold when the required pair cannot fit.

This proposal would change the current-only study instruction and needs a separate decision. The [A13 and A14 patch](../review-minor/tree-ring-minor.patch) leaves that instruction untouched.
