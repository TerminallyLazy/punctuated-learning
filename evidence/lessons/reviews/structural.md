# Structural brainstorm

**Role** egm-structural-Brainstormer  
**Mode** BRAINSTORM

## Files read

- `/workspace/scratch/sources/egm/agents/structural.md` — complete
- `/workspace/lessons/working_hypothesis.md` — complete, lines 1–19
- `/workspace/Tree-Ring-Memory/docs/protocol/repository-lessons.md` — complete, lines 1–109
- `/workspace/lessons/results/reader_summary.json` — complete, lines 1–118

## Findings

**Major · Long-Term Tech Debt & Maintainability**

The hypothesis treats a0lite as a dependency of every lesson. An unrelated host upgrade could suspend all eight checks and create avoidable retesting work. Declare host dependence per check in the reviewed registry. Keep exact checkout matching as the default and use watch lists to prioritize investigation. See `working_hypothesis.md` lines 5–11 and `repository-lessons.md` lines 48–59, 71–73, 81–88.

**Major · Long-Term Tech Debt & Maintainability**

A changed test can make an apparent reversal meaningless. Separate the observation history, test identity and approval decision. Bind approval to the exact latest observation, classify a changed test separately, and require matching check and probe digests for comparisons. See `working_hypothesis.md` lines 15–19 and `repository-lessons.md` lines 36–44, 63–71, 95.

**Major · Long-Term Tech Debt & Maintainability**

Requiring a contrary result for every lesson would block first observations and couple availability to older evidence expiring. Make pairing optional at review. Once selected, withhold the whole pair if either part becomes unavailable. Evaluate the presentation separately from eligibility. The balanced reader comparison recorded 26 gains and three losses, with average tokens rising from 113.4 to 287.7. See `working_hypothesis.md` lines 15–17, `repository-lessons.md` lines 44, 85–88, 96 and `reader_summary.json` lines 48–115.
