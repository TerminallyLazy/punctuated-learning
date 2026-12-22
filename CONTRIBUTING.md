# Try a decision that matters to you

The most useful contribution is a case where the learner **fails** or a simpler method works just as well. A short report can be useful even if you cannot share your data.

## Start small

1. Pick a recurring decision. For example, which check would have caught a problem first, or which parser preserves the intended fields?
2. Write down the current default and at least one case where it is right. Specify what success means before collecting answers.
3. Use [notes](docs/portable.md) for leads. Record [measured observations](docs/bring-your-own-task.md) separately. If you only know what happened to one option, leave it as a report.
4. Keep later subjects separate. Freeze the candidate before testing it on them. Compare against the previous policy, direct feedback, a solo retry and copying the proposal.
5. Check a restart, change one watched input in a disposable pilot and verify that advice is withheld. Test rollback. Report the losses alongside any gains.

## What to share

Use a [GitHub issue](https://github.com/TerminallyLazy/punctuated-learning/issues) for non-sensitive results. Replace any identifiers, examples and excerpts with safe, synthetic equivalents. Public reports must be yours to share.

~~~text
Decision and actions
Where the tasks came from
What the worker knew before each choice
How each outcome was checked
Trigger, teaching count and number of new subjects
Correct first choices for each approach, with denominators
Earlier successes lost, conflicts and withheld recommendations
Model calls, elapsed time and any other cost
Smallest reproducible surprise
Python version, OS and project revision
~~~

Leave out private journals, raw model prompts, credentials, customer data, proprietary code and live reports. For a sensitive problem, use a private channel agreed with the maintainer.

## Check local changes

From the full checkout, run the following with Python 3.12. Keep the research snapshots unchanged unless your work explicitly updates their evidence and provenance.

~~~sh
python3 -B tools/figures.py
python3 -B tools/field_notes.py
python3 -B tools/portable.py
python3 -B tools/verify.py --pilot-only
python3 -B tools/verify.py
~~~

The first three commands regenerate the figures and CSVs, embed them in the walkthrough, then build the downloadable application and checksum. Inspect those changes. The pilot check compares them to the source and runs the test suite. The last command also verifies the [evidence archive](evidence/README.md). Use a full Git checkout with Node.js 20 or newer for all cross-checks. The optional kernel test needs [AnTT](docs/reproduce.md).

When a result changes, reconcile the [case table](docs/results.md), scope, sample sizes and costs with the new run. Check the [walkthrough](docs/learning-lab.html) offline at phone and desktop widths. Verify that case details and proof receipts open by keyboard, every chart has a text equivalent and downloaded CSVs contain the same rows as the repository. The [preview](docs/learning-lab.png) and [sharing graphic](docs/figures/share.png) are fixed PNGs. Refresh them if their inputs change. Keep the fixtures distinct from live operator data.

If you change a measured instrument, repeat the measurement. If you change learning or evidence rules, show a failing case that should stay blocked. Verify the portable ZIP contains only the allowlisted project files. Keep private stores, model files and real user data outside the checkout. Preserve third-party notices and permissions.
