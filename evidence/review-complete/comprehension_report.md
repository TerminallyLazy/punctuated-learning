## What this proposes

Tree Ring Memory would let a team preserve reproducible attempts, including failures, in a private ledger and retrieve reviewed evidence that still applies to the current build. A trusted local operator would check the original measurements, suspend suspect advice before risky work and approve a fresh result before restoring delivery. The next revision would remove a listing limit from the capture workflow, update the instructions and verify the handoff to a fresh a0lite reader. A separate experiment would test whether independently developed team explanations help readers choose a better first check than solo explanations or no record on unfamiliar proposals.

## How the existing system works, per this document

Tree Ring stores project notes, and its a0lite plugin also supports preferences across projects. The existing optional `tree-ring-lessons` command maintains a separate SQLite ledger of attempts, approvals and stops. Strict recall checks the latest entry against the checkout, applicable host, deadlines and any selected historical comparison, while the operator verifies the original measurements and external dependencies. A local wrapper can quote validated fields directly or ask an isolated model to select a field. Earlier studies found that records helped readers answer factual questions, but they did not establish that teammates produce better test choices.

## Comprehension · `egm-comprehension`

### C01 · Major · Selecting an unfamiliar proposal

**Design lines** [357](design/2026-12-21-tree-ring-repository-lessons-design.md#L357), [385–388](design/2026-12-21-tree-ring-repository-lessons-design.md#L385-L388), [552](design/2026-12-21-tree-ring-repository-lessons-design.md#L552), [557](design/2026-12-21-tree-ring-repository-lessons-design.md#L557)

The design directs the operator to take the “next eligible unfamiliar Tree Ring proposal in that family on B,” exclude teaching edits and known replays, and retain reasons for skipped candidates. I can reconstruct when the choice happens and what gets recorded. I cannot tell what makes a candidate next in line, whose prior exposure determines familiarity, or what relationship to B qualifies a proposal. Two operators could follow the stated sequence and choose different proposals from the same available changes. Define the source and order of candidates, the familiarity check and the meaning of “on B” before the operator sees the available choices.

### C02 · Major · What a Finder release hold stops

**Design lines** [152](design/2026-12-21-tree-ring-repository-lessons-design.md#L152), [381](design/2026-12-21-tree-ring-repository-lessons-design.md#L381), [407](design/2026-12-21-tree-ring-repository-lessons-design.md#L407), [455](design/2026-12-21-tree-ring-repository-lessons-design.md#L455), [463](design/2026-12-21-tree-ring-repository-lessons-design.md#L463), [487](design/2026-12-21-tree-ring-repository-lessons-design.md#L487), [606](design/2026-12-21-tree-ring-repository-lessons-design.md#L606)

A single accepted symbolic link immediately blocks “release,” while two matching acceptances can establish a detectable regression and earn a study catch. Elsewhere the document uses release for making a finding available and for returning a model choice. I infer from the reference to deployment at line 463 that the Finder rule may concern shipping the affected build. The instruction does not identify what the operator must close or whether a deliberately failing teaching edit can still supply its historical observation. Name the affected action and specify whether teaching, evidence delivery and scoring may continue while that hold is open.

### C03 · Major · Plugin measurement and accounting

**Design lines** [377–381](design/2026-12-21-tree-ring-repository-lessons-design.md#L377-L381), [385–386](design/2026-12-21-tree-ring-repository-lessons-design.md#L385-L386), [403](design/2026-12-21-tree-ring-repository-lessons-design.md#L403), [506–513](design/2026-12-21-tree-ring-repository-lessons-design.md#L506-L513), [555](design/2026-12-21-tree-ring-repository-lessons-design.md#L555)

The Plugin menu contains three test IDs. `reply` depends on two hosts, and each host also supplies its own activation signals. The budget specifies 24 teaching executions and 12 candidate-phase executions, which I infer counts three menu tests per repeat. I cannot reconstruct whether one repeat runs two host turns and derives three verdicts from them, or runs separate turns for the reply and activation tests. That distinction changes which signals belong together, which work is charged and how a failed host setup affects the remaining tests. Give one Plugin repeat showing the host operations, the three resulting verdicts and the execution charges.

### C04 · Nit · Unknown explanations in drafts and filings

**Design lines** [93](design/2026-12-21-tree-ring-repository-lessons-design.md#L93), [206](design/2026-12-21-tree-ring-repository-lessons-design.md#L206), [386](design/2026-12-21-tree-ring-repository-lessons-design.md#L386), [411–413](design/2026-12-21-tree-ring-repository-lessons-design.md#L411-L413), [604](design/2026-12-21-tree-ring-repository-lessons-design.md#L604)

The document says to leave `why` absent when the cause is unknown, directs the draft builder to set `why` to null, and later requires “no `why`.” I infer that null may be an internal value in the temporary check definition. It is unclear whether the saved JSON must omit the member or include `"why": null`. State the expected representation for the temporary definition, saved draft and filing copy so the acceptance test checks the intended form.

### C05 · Nit · When to restart capture

**Design lines** [235–249](design/2026-12-21-tree-ring-repository-lessons-design.md#L235-L249), [253–254](design/2026-12-21-tree-ring-repository-lessons-design.md#L253-L254)

The instruction to inspect the head and restart in a fresh directory immediately follows the statement that a measured failure with valid predecessors may produce a draft. I infer that restarting applies to a failed lookup or a changed predecessor, since the next procedure allows the operator to file a conclusive failure. Attach the restart instruction directly to the lookup failure or conflict so the operator knows when to keep a useful failed measurement.

## Read confirmation

Read the complete `comprehension.md` persona and all 621 lines of the design, including feature lines 1–179 and detailed plan lines 180–621. No reading gaps. No linked materials, standards or other files were consulted.
