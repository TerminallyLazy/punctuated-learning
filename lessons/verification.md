# What was verified

**21 December 2026 · Local research pilot · Tree Ring Memory**

[Overview](README.md) · [Reproduction guide](REPRODUCE.md) · [Evidence and sources](evidence.md) · [Review boundaries](reviews/index.md)

## Source, transfer and tests

| Item | Result |
|---|---|
| Git branch | `research/repository-lessons`, clean at `3ad0746213952b8d98fb5f0e093b47f9cb843025` |
| Required upstream base | `ce54b040748427509064b8a03e4b2533999cfe6d` from [TerminallyLazy/Tree-Ring-Memory](https://github.com/TerminallyLazy/Tree-Ring-Memory/tree/ce54b040748427509064b8a03e4b2533999cfe6d) |
| Git tree | `e17ed7295ea9b7eb60be4dcf2ab58bfc8e836527` in the working checkout, the recovered bundle and both independently applied patch series |
| Transfer | Verified the incremental bundle, fetched its exact commit and checked the 64 proof manifests against the Git objects. Compared each of 441 archived source files with Git. The source ZIP has no Git history. [File count and SHA-256](results/builds.json) |
| Rust | 627 passing default tests and 649 with `repository-lessons`, zero failed or ignored. All sorted test names agreed on the development checkout and two fresh transfers. The feature run includes the default suite. [Names and difference](results/builds.json) |
| Added tests | Five domain tests, seven SQLite tests and ten CLI integration tests. They exercise refusals, exact histories, comparisons, review, expiry, changed inputs, disabled hosts, competing submissions, stale evidence after a stop, version migration and filesystem restrictions. |
| Other gates | `cargo fmt --all -- --check`, release build, `git diff --check` and the repository plugin validator passed. The locked feature build also passed from the local Cargo cache in a separate target directory. |
| Diagnostics | Clippy completed with six pre-existing SQLite warnings, one collapsible condition and five redundant clones in tests. Ruff reported six unused imports in the experimental sources across `check_causes.py`, `cutoff_probe.py` and `isolated.py`. Historical probe files were kept intact for digest checks. |
| Performance | The existing release-mode SQLite smoke test inserted 1,000 entries at 6,716/s. Three recall queries averaged 3.891 ms, max 9.908 ms. These are ordinary memory operations. The [companion timings](results/costs.json) include Git validation and are separate. |

The incremental history includes `c51ec74` for dated observations, `5074857` for the lesson companion, `2c34f6e` for the version-label correction, `f8b4fb6` for the first stop and `3ad0746` for the durable measurement cutoff. The [upstream patch](from-upstream.patch) includes those five changes. The [shorter patch](repository-lessons.patch) begins after the dated-observations work. The [operator guide](operator.md) matches the file at `docs/protocol/repository-lessons.md` in the branch.

The guide walkthrough used trusted local clones of the pinned Git objects instead of a second network download. It verified recovery, clean build, local capture, host checks and control drafts. All shell blocks were syntax checked. Fresh installations of every dependency on other operating systems were outside the test. The companion targets a local Unix account and SHA-1 Git object names.

## What another agent could use

| Check | What the evidence establishes |
|---|---|
| Primary ledger | [10 chains and 64 attempts](results/latest_index.json), 47 worked and 17 failed. Ten current heads passed the local read gate at the time of verification. [Public trial proof data](results/proof_archive.json) include the exact inputs and reports. A checked read is required again at use time. |
| Separate installation | In another recovered checkout, all 12 new examples were unavailable before explicit review and readable afterward on the correct host. These are separate from the 64. The [first-use record](results/first_use.json) includes the wrong free response, revised refusal and direct lookup for the same trial. |
| User-facing shortcut | [15 requests and one list call](results/shortcut.json) used a third disposable store. Verified a local-only read without a host, a missing reason, missing history, missing and changed hosts, a scoped stop and a different lesson remaining valid. The model executable was intentionally unavailable. |
| Full rehearsal | [A temporary four-revision writer test](results/rehearsal.json) reproduced a missed note, restored the writer and repeated the test before recording a controlled explanation. Each pending head supplied zero bytes. Direct readers received the checked fields. The optional model declined to choose a reason and the post-stop request made zero model calls. This used fixture approvals in a disposable store, outside the 64 primary attempts. |
| Delivery | [Free-response trace](results/delivery_checked.json) and [field-selector trace](results/quote_delivery.json) each admit two of 14 requests. Every withheld case sent zero evidence. [Selector timing](results/quote_inflight.json) confirms a late stop cannot undo dispatch. The wrapper discarded the returned selection. |
| Reader | A local [a0lite 0.19.0](https://github.com/agent0ai/a0lite/tree/aa2de23cd864334f21992e3c3800eb288ee7d34a) process received each prompt through the pipe plugin. A loopback Qwen provider checked the exact prompt. The wrapper disallowed tool use and charged the complete formatted input. The [288-response repeat](results/replication_summary.json) and [40 reversed field requests](results/quote_repeat_summary.json) preserved the decisions on this machine. |
| Interpretation | Some answers were wrong even when the record and its receipt were correct. The old reader [misattributed the cutoff](results/free_response.json) and in a separate trial said an unrelated note appeared. The current selector can still abstain or choose the wrong field. A new process cannot revoke a copy already given to a different process or person. |

**Operator boundary.** The pilot uses the same local Codex operator under contributor and reviewer labels. Test fixtures use explicit fixture labels. Neither names nor hashes authenticate an independent reviewer. The ledger belongs to its canonical working directory and uses owner-only storage. Do not hand its binary, database, arbitrary file access or approval rights to a model. The model-facing examples use a private controller. Models have no route to write a trial or approve a change.

The reviewed record has a maximum of 6,000 UTF-8 bytes including provenance. The reader checks its token allowance separately. The pilot's 30-day review and 90-day expiry run from observation. They are adjustable policy choices. A selected prior contrast can expire earlier than the latest head. Withdrawal and explicit pruning concern the local store. Stop times and minimal identifiers can survive the body. Separate proof files, exports, model contexts and this public engineering archive have their own retention needs. Store no private dialogue in the study archive.

## Analysis and presentation

* [Standard-library audit](experiments/audit.py) reconstructs the printed scores and saved digests. The 121 historical checks had identical results on the measured repeat. The 120 comparisons include eight cross-host comparisons. The [scheduling replay](results/cadence.json) excludes those eight, counts initial enrollment separately and tests one history under 256 tie orders. [Priority sensitivity](results/cadence_focus.json) is an exploratory follow-up designed after inspecting the misses.
* [Recipient tests](experiments/test_recipient.py) passed 12 tests using synthetic envelopes. They cover key and time selection, malformed responses, ignored earlier guidance, clock checks, field availability, quoting and host rules. They supplement the Rust checks.
* [Local browser test](experiments/verify_explorer.py) exercised all seven views at 1,366, 800, 390 and 320 CSS pixels in Chromium 156 with Playwright 1.62. It checked 171 populated revision cells, 64 saved attempts, six edited builds with three choices each, 34 reader conditions, 40 field questions and 120 schedule selections. It repeated navigation on the standalone HTML bytes with networking disabled and observed no outbound requests. The Cloud Chromium policy blocked direct `file://` navigation. The loopback and offline markup checks do not guarantee a particular host's file preview policy.
* The packet is self-contained for the numerical audit. It excludes model files, Git credentials, raw user transcripts, personal memory stores, generated agent homes, build caches and installed plugins. The result files are deliberately static. An old HTML view can show an event that a live ledger no longer serves.

## Governance and documentation

The [seven independent Goldfish contexts](reviews/index.md) reviewed the stated hypothesis, earlier protocol and aggregate reader results. They supplied objections and candidate tests. They did not independently reproduce the experiments or review the subsequent code. The reviewed material, [original synthesis](review_snapshot.md) and [updated brief](concepts_brief.md) remain distinct. Under EGM Brainstorm, the owner’s alignment on reinstatement authority is still open. There is no approved shared policy or formal handoff.

The research followed the [EGM process](https://github.com/google/elephant-goldfish-model/blob/95a088f4348798a1e0053d026d27d9b4b81ec613/skills/egm-brainstorm/SKILL.md), including native reviews, and the publisher's [AI Engineering](https://github.com/imMamdouhaboammar/matts-skills-into-chatgpt/blob/main/skills/ai-engineering/SKILL.md) and [ML Best Practices](https://github.com/imMamdouhaboammar/matts-skills-into-chatgpt/blob/main/skills/ml-best-practices/SKILL.md) instructions. The curated installation was unavailable. The publisher versions used for comparison design and verification had Git blobs `1bb62e5d5f1403304a946a2dbe1528b80d179e67` and `e88e8f88a0a0772244b22b6c772b7fd3f2389809`. Life Science Research and PubMed informed the human-memory and team interpretation. The separately tagged “ai ml skills” browser skill was inaccessible. The [evidence review](evidence.md) ties design decisions to sources and identifies uncertain generalizations.

The repository DOX updates cover the root, crate index, core, SQLite, CLI, the new lessons area, docs, scripts and capture area. Existing runtime activation, extension, installer and release instructions were intentionally unchanged. Their lifecycle and permission contracts did not change. The ordinary memory store was left alone.

| Delivery boundary | State |
|---|---|
| Source | Local branch, Git bundle, two mail patches and a source ZIP. |
| Package | Built local test binaries and checked repository package contracts. No new public or signed release. |
| Installed runtime | No installation, account setting change, real hook activation or personal database migration. |
| Hook proof | Temporary fixture receipts and measured a0lite turns only. Other harness names in these checks refer to protocol fixtures. No claim that a user's live project hook is active. |
| Publication | No push, PR, marketplace submission, public deployment or external message. |
