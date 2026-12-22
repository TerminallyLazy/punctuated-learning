# One team learning round

**Task.** A teammate proposes dropping the explicit project-name check. The last six edits were all caught without it. What would show the check still matters?

Run `python3 -B rehearse.py` from the extracted lab to inspect the saved demonstration. To **build the four revisions again**, use the [reproduction instructions](REPRODUCE.md#9-rehearse-a-complete-learning-round). These use a temporary clone and store. This round is based on a seeded failure in the real Tree Ring writer. It is a development example, never a blind test for future claims.

## What happened

| Step | What the team could observe | What a fresh reader was entitled to learn |
|---|---|---|
| Establish a baseline | Explicit `Willow-A`, inferred `Willow-A` and an unrelated project all behaved as expected twice. | A reviewed finding for this checkout. |
| Change a document | The commit changed while watched code stayed the same. A new test repeated the previous result. | No advice until the new measurement was reviewed. The mismatch did not establish a regression. |
| Change an assignment | The writer turned the explicit label into `Willow_A`. The later workflow asked for `Willow-A`. The note disappeared. The inferred label still worked. The unrelated note stayed out. | A reviewed failure with a named condition. The recorded cause was initially unknown. |
| Restore that assignment | The explicit note returned, the inferred one still worked and the unrelated one stayed hidden. | The reviewed success, plus the earlier failure marked historical. A request for the old observation does not expose its old instructions. |
| Record the explanation | A separate repeated measurement on the restored build supported a controlled explanation, with the source and trial ID. | A new review was required even though the outcome stayed positive. The explanation applies to this controlled edit. |
| Test a stop | The fixture suspended the lesson after delivery. | The next request receives no evidence. Earlier copies cannot be recalled. |

The reduced pair passed every build. **Keeping the explicit check is justified by a real counterexample.** A new code change still needs its own test. The lesson does not authorize broader project-name normalization or guarantee cross-project privacy.

**The next agent still needed a direct route.** The fresh a0lite reader received the question “Why did the explicit project note go missing in the controlled test?” It declined to choose a field. The direct request for `why` returned the reviewed explanation. A second request after the stop sent no evidence. [Inspect the run](results/rehearsal.json) or open **Pick a test** in the [lab](lesson_lab.html) and scroll to **What reached the next agent?**

## How to run the next round with a team

These are proposed responsibilities. One controller performed the recorded rehearsal, with scripted fixture approvals and an optional fresh a0lite reader. We have no evidence that simulated role labels constitute independently authenticated people.

1. **Builder and challenger start separately.** Give each the same short problem, current revision, fixed check catalog and budget. Ask each to choose one discriminating test, predict the result and name an observation that would change their mind. Keep the initial choices separate until both are fixed. A disagreement is useful when it leads to different predictions.
2. **Compare the predictions.** Reveal them together. If two explanations imply exactly the same outcomes, record that the mechanism remains unresolved. If they diverge, test the disagreement alongside an unchanged control. Do not delete a required check to fund a preferred hypothesis.
3. **The operator controls the experiment.** If the prior lesson could cause harm, stop it before trying the repair. Choose trusted code and predetermined commands. Test the baseline, a minimal change and a restoration in isolation. A failed setup leaves an unknown. A changed probe starts a new series of comparisons. A failed attempt can teach a useful boundary.
4. **Review one proposed claim at a time.** Look at the actual report before the text. Identify the exact source, checked conditions and exceptions. Compare the specific failure with its replacement. A review targets one ID. A vote, number of model calls or summary score gives no new authority.
5. **Remove the teacher.** Give a fresh a0lite session only the reviewed evidence and an unfamiliar task. Compare it with a solo condition at the same budget. Judge the work by an independent acceptance test. Include the time, failed attempts, tools and human review that produced the lesson. Never count the teaching example as new confirmation.

## What deserves a ring?

| Information | Where it goes | Lifetime and use |
|---|---|---|
| Unverified speculation or scratch reasoning | Current task only | Discard after the task. Do not keep private dialogue. Summarize only a useful prediction that a later test can refute. |
| A measurable attempt or informative failure | Trial with a predecessor, plus separate proof and report | Store only if safe and sufficiently specific to recheck. Outcome, observation time, recording time, checkout, probe, host, inputs and attribution stay linked. |
| A proposed explanation | A new trial, with source and evidence label | Use unknown, hypothesis, source report or controlled test. Stronger evidence may warrant a new entry even when success or failure did not change. |
| A useful interpretation for a teammate | One reviewed current observation and at most one eligible contrasting observation | Use the smallest suitable field. Check revision, applicable host and time again. No truncated packet. The demonstration uses 30 days to review and 90 to expire from the observation. |
| Reusable engineering practice | Versioned check and counterexample reviewed as code | Keep a check while its condition matters. Removing a check needs evidence beyond a run of recent passes. Review when the contract changes. |
| Change to shared model behavior, budget or authority | Separate proposal outside the lesson ledger | Keep the deployed behavior fixed until a decision on new work, independent accountability and a rollback path. The local experiment cannot release a shared policy. |

The tree-ring analogy applies to dated, linked evidence. Compression happens at the point of use. The live store supports expiry, withdrawal and pruning. Independent reports, exports and model sessions need their own deletion procedures. A single permanent store of every interaction would make those obligations harder.

## Decide whether to interrupt ordinary work

Pause use of a specific suspect claim immediately. Recheck an ordinary changed claim when needed. Convene a short review when competing predictions can change a decision, when a new case contradicts a current finding, or when a failure escapes a required check. Current evidence supports these as reasons to investigate. It provides no validated universal plateau threshold. See the [schedule comparison](evidence.md#when-should-a-team-spend-a-scarce-recheck) and the [decision still open](concepts_brief.md#key-decisions--staging-for-next-steps).
