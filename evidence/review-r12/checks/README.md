# Did the reviewer test the right code?

[Inspect the five builds](../index.html) · [Replay the commands](../lesson-transfer/README.md) · [Summary data](results.json)

The example changes how Tree Ring checks a lesson’s predecessor. An agent can capture a new observation after whole-store listings exceed their limits. The same agent must stop if the selected key changes during the check. A separate Writer rehearsal asks whether a second workflow can tell when earlier advice no longer applies.

## Recheck the saved evidence

From the extracted root, with Python 3.11 or newer and assertions enabled, run the following. No model, Git checkout or external service is needed.

```bash
python3 -I -B review-r12/checks/verify.py
python3 -I -B review-r12/checks/summarize.py | cmp - review-r12/checks/results.json
```

The [offline checker](verify.py) recomputes the command traces, expected stage sequence, Writer digests and trial IDs. It rejects 21 altered copies, including a status substitution, a partial listing, publication after failure, missing receipt, changed proof and fabricated quote. The [summary](summarize.py) uses only the five verified files. The separate [live procedure](../lesson-transfer/README.md#execute-the-five-commands) generates fresh records.

## Which build ran

| Identity | Checked value |
|---|---|
| Historical Tree Ring source | `3ad0746213952b8d98fb5f0e093b47f9cb843025` |
| Disposable amended commit | `21d0a92f32748e263646e64510c9d703c63ad8b1` |
| Amended tree | `bc60aa44ba511a918d47870761f929922ae5a820` |
| a0lite 0.19.0 | `aa2de23cd864334f21992e3c3800eb288ee7d34a` |
| Capture script SHA-256 | `0ceff4caa3ebef8464da4bccc0d55f894953a8b94fed6466059a309ad91b40f0` |

The [fixture patch](subject.patch) applies only to the recovered baseline. [Transitions](transitions.json) contain each planned child, its parent, exact path, file digest and Git tree. Within each result, `events[].subject` is a zero-based index into `builds`. Identical binary bytes do not establish identical source history. Each runtime suite rejects a historical ID, abbreviation, wrong ID, dirty checkout, swapped binary digests, restored historical checkout and old passing report.

The [compatibility run](observed/compatibility.json) matched the [original passing test names](../../lessons/results/builds.json) including multiplicities. The feature suite’s 649 tests include all 627 defaults. Formatting, whitespace and plugin checks passed. Clippy reported the [same six warnings](../../lessons/verification.md#source-transfer-and-tests) in SQLite. The first combined-target check detected a changed binary after the default test suite. The recorded run isolates the feature binaries and checks their hashes before and after every command.

## Ordinary capture at both limits

The [capture run](observed/capture.json) used the real CLI for writes and pruning. Only synthetic padding was backdated. Listing worked at 256 keys and 512 attempts on one key. At 257 and 513, `scan` and `history` each exited 2 with zero partial bytes. Both limits were exceeded together during direct and observed runs. The direct invocations wrote one and eight complete evidence sets respectively. Only observed invocations supply call counts.

| Observed run | Reads | Measurements | Drafts staged | Drafts published |
|---|---:|---:|---:|---:|
| No store, eight checks | 0 | 8 | 8 | 8 |
| One retained marker | 2 | 1 | 1 | 1 |
| All eight, with store | 16 | 8 | 8 | 8 |
| First read returns another key | 1 | 0 | 0 | 0 |
| Second key fails before measurement | 3 | 1 | 1 | 0 |
| Second key fails after measurement | 4 | 2 | 1 | 0 |
| Same ID suspended during measurement | 2 | 1 | 0 | 0 |
| First insertion during measurement | 2 | 1 | 0 | 0 |

With a zero-byte allowance, a normally ready head returned `over_budget` with its ID. The other keys comprised an expired marker, a previously confirmed suspension and five absences. Each observation had the expected predecessor. The runner never needed a complete listing. A fresh successor of the marker went from pending to approved. A different draft lost a competing first write.

Of 39 invocations, five produced complete runs. Thirty malformed or failed responses covered 15 faults at both positions. Two more failed on a later key, and two observed real intervening writes. None of these 34 published evidence. Scripted host checks ran three times and are excluded from the model counts below.

## What the reader disclosed

| Independent series | Cases | Requests | Verified receipts | Model calls | Answers shown |
|---|---:|---:|---:|---:|---:|
| [Finder delivery](observed/delivery.json) | 14 | 2 | 2 | 2 | 2 |
| [Finder timing](observed/timing.json) | 7 | 2 | 2 | 2 | 1 |

The two delivery requests followed review. In timing, the exact budget fit. A stop before dispatch sent nothing. A stop after verified receipt still allowed model entry, and the final check suppressed its answer. These four requests each carried 386 evidence bytes and used 203 input tokens plus one output token. The [historical delivery](../../lessons/results/quote_delivery.json) and [timing](../../lessons/results/quote_inflight.json) used 202 input tokens. The revision prefix in the prompt changed. Input costs were measured again.

Four additional controls used synthetic packets on a separate ledger. A multibyte 6,000-byte packet reached a deliberate one-token cap, while 6,001 bytes failed envelope validation. Neither made a request. With one output token reserved, 2,047 formatted input tokens reached the local model and yielded no selection. At 2,048 the reader required 2,049 and sent nothing. Keep these counts separate from the seven timing turns.

## A lesson that went stale

The [Writer record](observed/handoff.json) preserves two measurements per stage. The explicit and inferred checks ask whether a note reached the next workflow. The decoy asks whether another project’s note stayed hidden.

| Subject | Status before measuring | Explicit note | Inferred note | Decoy |
|---|---|---|---|---|
| Amended base `21d0a92` | Missing | Visible | Visible | Hidden |
| Documentation `a6f10e0` | Recheck revision | Visible | Visible | Hidden |
| Edited Writer `f4c1fe3` | Changed inputs | Missing | Visible | Hidden |
| Restoration `f1e9a13` | Changed inputs | Visible | Visible | Hidden |
| Amended base again, new store | Missing | Visible | Visible | Hidden |

Every hold supplied zero usable bytes. The fault changed the saved explicit label to `Willow_A`. The decoy’s stored label also changed to `Other_B`, and the decoy stayed hidden. Only explicit recall failed. The documentation and restoration commits have the same tree, so passing tests on the first could not identify the second.

To audit the historical citation, start at `result.displays` and select the past observation. Match its ID to `result.stages[2].filing.id`. The source `edited/report.json` refers to that stage’s embedded `report`. Hash its sorted UTF-8 JSON with two-space indentation and a final newline. Compare with `proof.report`, then hash the proof the same way and compare with `filing.body.receipt`. The checker independently reconstructs the Rust [observation ID](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L176-L204).

The original cause was unknown. After restoration, the stronger explanation required a new ID, fresh approval and the same review deadline. A separate failure without guidance could be filed but could not be approved. Adding a specific caution to a successor preserved the proof and required another approval. The companion refused guidance on a deliberately inconclusive run.

Local field inspection returned exact current, past and paired observations and procedures. The four dispatched Writer questions produced **one exact current quotation and three abstentions**. The past, paired and fresh final questions yielded no selection. The final observation was still available by direct inspection. After confirmed suspension, both the wrapper and an instrumented turn withheld all output and made zero calls.

## Limits

These are local developer checks on one known, deliberate change. The command records are unsigned. Offline verification checks internal consistency, and a fresh replay exercises the code. Neither demonstrates improved future decisions, general semantic memory, autonomous learning, independent approval or production readiness. Run a separate blinded study for transfer. Keep shared deployment closed pending independent authenticated review.
