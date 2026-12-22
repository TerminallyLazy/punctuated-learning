# What should a teammate trust after a change?

**Author** Chadwick Jones · 21 December 2026 · Working hypothesis before independent review

Tree Ring Memory is the first team workload. Save each selected attempt with its observed result, explanation and source, then check that evidence against the live checkout and a0lite revision before another agent uses it. A change suspends the old advice until a test establishes what still holds and a reviewer decides what to share.

## How this can fail

An older plugin completed a turn on a0lite 0.10.1. The same code failed before the first model call on 0.11.3. Watching only the repository would have missed the change.

A second test changed only the code that writes a project name. The read path stayed identical and missed the saved note. Even a carefully chosen set of dependencies can be incomplete. Give the receiving agent no action text on an untested revision by default.

## The first experiment

Use a private ledger for this checkout. Pin the code, check and environment, keep observations separate from explanations, and carry one contrary result alongside the reviewed lesson. Give each recipient a fresh, narrow read. Store no transcript. Keep team policy fixed while the team gathers evidence. Require explicit operator review before a new lesson can replace the previous one.

Count obsolete advice that escapes, useful advice that gets blocked, how many checks must run, and whether an independent reader makes a better decision. Compare revision-only checks, a watch list, tests and a no-memory control. A behavioral reversal or a safety failure is grounds for immediate suspension. Similarity can locate an experiment but cannot establish whether it still applies.

The open decision for deployment is who is trusted to reinstate a lesson when a test changes. This pilot assigns that decision to the local operator. No model, host tool or stored instruction has approval authority.
