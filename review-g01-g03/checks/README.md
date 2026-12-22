# Evidence for the three accepted design changes

[Annotated report](../goldfish_review_report.md) · [Compare edits](../index.html) · [Original failure controls](../../review-complete/checks/README.md)

**A passing ledger read is only one check.** In a disposable replay both stores returned `ready`. The operator then detected a changed source during common review and withheld both packets. No new diagnostic sent a prompt to an agent, selected an unfamiliar proposal or measured transfer.

## Original base

The [pilot CLI](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) at `3ad0746213952b8d98fb5f0e093b47f9cb843025` ran against a disposable clone. B is that original commit. Its only teaching child in the fixture is E, `001cb91bf426947d018c2c879f3a9485e2cc05f1`. The [replay](paired.py) verifies the parent, both trees and the full raw change to the Writer path against fixed values. It stages reports and proofs using the [known Writer control](../../review-r345/checks/check_pair.py). The pinned a0lite checkout supplies a local validation identity. No host or model ran.

| Stage | Implicit project | Explicit project | Other project stays hidden |
|---|---|---|---|
| Original B | Pass twice | Pass twice | Pass twice |
| Teaching E | Pass twice | Fail twice | Pass twice |
| Restored B | Pass twice | Pass twice | Pass twice |
| Approval B | Pass twice | Pass twice | Pass twice |

Four scripted forecasts agree. These 24 assertion executions support a reversal with an unknown cause. The [saved replay](paired.json) contains the observed times, public fixture IDs, event order, exact states and charges. The private stores themselves were temporary.

* **Ordinary control.** In each of two fresh ledgers, `investigate` refused on B. Both stayed pending and the test made no approval attempt. A [separate control](../../review-complete/checks/ancestry.json) shows why a later commit with B’s files behaves differently.
* **Teaching path.** In new stores the operator checked the exact private rows, predecessor, both observation IDs and original files, recomputed the observed results and verified the Git change. A scripted approval represented the local operator on this known fixture. Both ledgers returned B as current and E as historical. The observation IDs happened to match across stores. Only the complete assignment identifies which store to inspect.
* **Ten holds.** Wrong parent, altered expected file mode, changed report bytes, wrong earlier ID, wrong head ID, a stop on team E, a stop between stores, a stop on solo E, a mismatched solo ID and a source change before common review all blocked the pair. Each ended on the original clean B. No failed ordinary command served as a fallback.

## Filing order and costs

The [six permutations](../../review-complete/checks/filing.json) show why the existing readers require team E → B, solo E → B, then common review. The three intervals below are physical measurements from one successful replay on 22 December 2026 UTC. They include switches and checks. Elapsed milliseconds round up per interval. Time here measures the fixture, including its simulated review.

| Work | Start | Finish | Charged ms |
|---|---|---|---:|
| Team | 11:33:45.586244 | 11:33:46.140035 | 554 |
| Solo | 11:33:46.140053 | 11:33:46.855480 | 716 |
| Common review | 11:33:46.855497 | 11:33:47.058484 | 203 |

**Two accounting checks use different histories.** Both count 24 teaching assertions once and allocate half to each condition. The filing visits used the existing approval measurement.

1. [Measured staging](billing.py) uses 34,407 ms for the measured four stages as one aggregate, 20 ms of fictional prior predictions per arm and the three observed intervals. The elapsed minima are 17,879 ms for team and 18,041 ms for solo. The stop between stores charged 690 ms for the completed team visit and no solo visit. Both participants keep their share of the work already done.
2. [Reader compatibility](charges.py) places the exact measured intervals inside the existing [fictional version 1 record](../../review-r07/checks/contract.md). This example uses 250 ms for teaching and setup. Solo needs `ceil((2 × (20 + 716) + 250 + 203) / 2) = 963` ms. Team needs 801 ms. Both readers accepted a common 963 ms cap, excluded 962 ms and rejected touching visits. [Ten simulated interruptions](charges.json) used the [register example](../../review-r11/checks/register.py). Each retained `last=teach`, no proposal or slots and one row after a second submission.

The fictional forecasts, seals, operator costs and aggregate staging time test accounting rules. They cannot establish study eligibility, an empirical cost advantage, independent authentication or complete metering of real work.

## Terminal markers

At the [original revision](../../review-complete/checks/containment.json), an expired head before or after pruning and a withdrawn head all refused suspension. Expiry could also hide a committed suspension. The original CLI has no independent command to inspect that key’s cutoff.

The [isolated Rust prototype](marker-prototype.diff) adds `stop-status` and `stop-marker` to the optional companion. It checks the bound checkout, exact marker and prior cutoff inside the transaction. A successful write changes only that key’s UTC cutoff. The [operator exercise](markers.py) uses private intent and receipt files outside each store. Every CLI invocation runs in a separate process.

| Challenge | Observed result |
|---|---|
| Expired body still present, expired after pruning, or an authorized withdrawal | Zero evidence in all three cases. The count of expired payloads stayed 1, 0 and 0, respectively. Each fresh successor needed review. |
| Simulated lost reply or pause before the write | An exact matching request recovered the same receipt. A stale direct write failed. |
| Start exactly at confirmation, observation at or before cutoff, or backfill after fresh approval | The operator rejected the overlapping start. The ledger rejected the stale observations. |
| Identical runner reads around an intervening cutoff advance | The operator’s separate cutoff check caught the change and held the filing. |
| Rollback into an approved body’s earlier lifetime | The control could see the approval at the earlier instant. After an advance and restart, the same earlier snapshot failed. At T the head remained expired and the original bytes were intact. |

The [177-call trace](markers.json) exercises operator checks. The [259 test names](rust-tests.json) cover 145 core and 104 SQLite library tests, including four new marker tests, plus 10 CLI integration tests. The race test ran 40 additional times. It checks allowed serial outcomes for concurrent pruning, competing recording and competing cutoff writes. Repetition cannot establish exhaustive scheduling coverage. Test-only historical timestamps exercise rollback and expiry without changing the system clock.

**Trust boundary.** The prototype keeps format 2. An earlier reader lacks the new clock check. Use requires exclusive control of the amended client, a trusted UTC clock and durable operator records. The CLI cannot prove when an external measurement began. An ambiguous prior stop, unexplained cutoff, missing known head or lost private evidence leaves recovery closed. Marker recovery never supplies the missing time of a study suspension.

## Reproduction

Run the commands from the extracted packet root. The first verifies saved evidence, design edits, report mappings, both version 1 readers and fictional interruption accounting. The second repeats the CLI diagnostics in a fresh temporary clone. It requires Python 3.12, Git, Node.js, a trusted Linux Rust environment with the locked dependencies cached, and the clean [Tree Ring](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) and [a0lite 0.19.0](../../lessons/REPRODUCE.md#4-use-real-a0lite-hosts-in-disposable-checkouts) checkouts. Set `TRM` and `HOST` to their absolute paths. The original CLI is pinned by binary digest, so a different build environment can fail that check.

```bash
python3 -I -B review-g01-g03/verify_packet.py --node
RUSTUP_TOOLCHAIN=nightly-2026-08-15 python3 -I -B review-g01-g03/checks/rebuild.py \
  --repo "$TRM" --host "$HOST"
```

[The rebuild](rebuild.py) checks source identities, builds offline, rehearses the teaching pair, and then applies the prototype only inside the temporary clone. It compares outcomes and charge rules, allowing fresh timestamps, costs and observation IDs. The production study, receiving agent and live ledger are outside these checks.
