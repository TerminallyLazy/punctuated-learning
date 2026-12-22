# How to reproduce the A07–A12 checks

[Resolution proposals](../goldfish_review_report.md) · [Compare edits](../compare.html) · [Original research instructions](../../lessons/REPRODUCE.md)

Run from the workspace or extracted packet root with Python 3.11 or newer, assertions enabled, and Git. The scripts need only the supplied research sources for the archived calculations. The other checks require the pinned local companion, and the tokenizer check also needs the reader environment. No input points to an operator ledger.

## Archived evidence and scoring

~~~sh
python3 -B review-major/checks/check_scoring.py
(cd lessons/experiments && python3 -B -m unittest -q test_recipient)
~~~

[Calculation](check_scoring.py) · [Recorded output](scoring.json)

The historical scorer verifies the 54 saved choices and measurements against the published summary. The review calculation then pairs the six proposals. Six selections changed between revised and absent evidence. Two changes improved detection and two worsened it. The other two changed the chosen test without changing success. All three conditions missed every proposal in at least one order.

The synthetic calculation considers three possible test IDs and four kinds of non-selection in each of three positions. Seven nonempty subsets can fail. That gives 7 × 7³ = 2,401 combinations. When exactly k tests detect the change, exactly k³ combinations should catch the proposal. The additional examples cover mixed repeats, setup failure, an incomplete decision, a duplicate slot and ineligible comparisons. This checks the proposed arithmetic using small examples. It does not exercise a future study controller or validate its logs.

## Disposable ledgers and tokenization

Use the companion executable and reader described in the [baseline guide](../../lessons/REPRODUCE.md). The following example uses their locations in this workspace. The zipped review excludes executables, model weights and private ledgers. For an independent rebuild, compare its identity first. The tests pin the exact archived binary to prevent silently substituting a different subject.

~~~sh
BIN=scratch/lessons/build/debug/tree-ring-lessons
READER=scratch/memory/.reader/bin/python
MODEL=scratch/memory/models/second.gguf
python3 -B review-major/checks/check_recall.py --binary "$BIN"
python3 -B review-major/checks/check_ledger.py --binary "$BIN"
"$READER" -B review-major/checks/check_limits.py --binary "$BIN" --gguf "$MODEL"
~~~

| Item | Verified SHA-256 |
|---|---|
| Format 2 companion | `59cfe3d28e6617b29f430b1313b3630339c75d629d8a666a1defe47812fbb454` |
| Qwen2.5 1.5B Instruct GGUF | `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |

[Temporal recall and filing](check_recall.py) · [Output](recall.json)

This uses throwaway local Git repositories for both code and host identity and synthetic reports. No plugin or external service runs. One earlier observation has about five seconds left before review. The test checks a pair before that deadline and all three time modes after it. Host identities in this fixture exercise the direct reader. A model call on a real host remains subject to the pin in the approved design.

[Listing limits](check_ledger.py) · [Output](listings.json)

This runs the existing companion on temporary records and prunes only the fixture’s expired entries. The test exercises the exact-key predecessor operation manually. The existing ordinary runner still uses a full scan. Repeat with the amended runner before relying on it for large ledgers.

[Byte and token limits](check_limits.py) · [Output](limits.json)

The CLI test reconstructs the full serialized packet including JSON escaping and multibyte text. The tokenizer test isolates the formatted input budget using synthetic text with the reader template. It invokes the pinned tokenizer without generating an answer or passing the synthetic text through the ledger. Separate tests do not establish end-to-end model performance.

All four recorded JSON results were reproduced on 21 December 2026. The 12 recipient tests also passed. Neither the proposed experiment nor newly amended production code was run.
