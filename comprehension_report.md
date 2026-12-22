## What this proposes

The team would save reproducible attempts, including failures, in a private ledger. A trusted local operator would review each finding, and a reader would check that it still applies to the current build before quoting it. A stop would persist until the operator approved a new measurement taken after the stop. The next experiment would test whether a fresh agent chooses a better regression check with lessons prepared by two agents, one agent or no record at all.

## How the existing system works, per this document

Tree Ring saves notes that another workflow can retrieve by project. Its plugin runs inside a0lite, and changing either the project name used by the writer or the host version can change what the next workflow receives. The research branch already includes an optional command that records and reviews test results separately from ordinary memory. An external reader checks the command’s response and can ask a tool-free model to select a field to quote.

## Findings

**C1 · Major · Lines 84, 92–97, 109–110, 121, 185, 235–236**  
The reader must validate both halves of a comparison, but the document never says which checkout and host checks apply to the historical half. The writer rehearsal appears to pair a restored build with an earlier broken build. A reader applying the exact live revision rule to both would reject that example. Explain what establishes the earlier result’s validity when its revision or host differs from the live one.

**C2 · Major · Lines 32, 119, 259–260**  
The goals promise to count useful advice withheld. The scoring plan counts stable results withheld and explicitly explains why that count cannot establish usefulness. A reader cannot tell whether the pilot will measure the promised outcome another way or defer it. Align the goal with the measure or describe how usefulness will be assessed.

**C3 · Major · Lines 117–119, 255–258**  
The teaching round produces a builder prediction, a challenger prediction and two solo responses. The next step refers to “the two claims” and later to one frozen record per condition. It never explains how each condition’s competing predictions become a single reviewed lesson under the same key, especially when the agents propose different tests. That decision determines which evidence the next reader sees and could introduce an operator preference into the comparison.

**C4 · Nit · Lines 108, 195–198, 204, 234, 257–259**  
The document mentions eight capture checks, ten searchable descriptions, four extra exact-key controls and three test choices. It does not explain how those sets overlap or identify the three choices by check name. A short mapping would help a new operator distinguish what to capture, what can be found through search and what gets scored.

**C5 · Nit · Lines 20, 196–198, 257, 272**  
“Finder” and “Global recall receipt” appear without an explanation of their roles in normal Tree Ring operation. The host check explicitly distinguishes provider contact from producing a receipt, yet the verification example specifies only provider contact. Define what Finder does and what observable event the receipt confirms so a newcomer can interpret those checks.

**C6 · Nit · Lines 262, 282**  
The experiment directs operators to dispose of research files under separate retention rules without identifying those rules or where to find them. The ledger’s 30- and 90-day intervals are explained elsewhere, so a newcomer could mistakenly apply them to these files. Name or link the applicable policy, or say who sets the retention period before a round begins.

Read the `egm-comprehension` persona in REVIEW mode and the full design, feature lines 1–150 and detailed implementation lines 151–286.

---

**EGM stage 6 · Comprehension test** · [Reviewed document](docs/designs/2026-12-21-tree-ring-repository-lessons-design.md) · The reviewer received the document alone. No external references or standards were supplied. All findings above are the reviewer’s words. Failed reviewers — none.
