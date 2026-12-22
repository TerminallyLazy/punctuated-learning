# Implementation and verification

**Local experiment · 21 December 2026**  
[Reproduction](REPRODUCE.md) · [Branch patch](tree-ring-memory.patch) · [Git bundle](temporal-memory.bundle) · [Research results](measurements.md)

## State of the code

| Item | Verified state |
|---|---|
| Source | [TerminallyLazy/Tree-Ring-Memory](https://github.com/TerminallyLazy/Tree-Ring-Memory/tree/ce54b040748427509064b8a03e4b2533999cfe6d) at `ce54b040748427509064b8a03e4b2533999cfe6d`, identified as v0.15.18 |
| Experiment | Local branch `research/temporal-memory`, commit `c51ec74d8fd7d828456272c3b8f0214bbdb81915`, tree `7ee3857df2ca75eb156f5986f9e3af323cd00796` |
| Portability | Patch checked and applied in a separate index over the base. The resulting Git tree equals the commit tree. The verified incremental Git bundle requires the base commit. Both carry the same changes. |
| Scope | 25 files in the Rust workspace and its documentation. No dependencies added. No upstream push, PR, publication, marketplace submission, service installation or upgrade to a user store. |
| Host | [A0 Lite at aa2de23](https://github.com/agent0ai/a0lite/tree/aa2de23cd864334f21992e3c3800eb288ee7d34a), version 0.19.0 for the current-host checks. Additional probes used the two host versions named by the upstream integration. |
| Packaging | Built and verified an offline Linux x86_64 plugin ZIP in the local checkout. It carries the upstream version labels and is for isolated testing only. Its checksum here was `b3104388833ef77cf291cb59ab6982fd85ac86b3bcc7ba2838ff86cdab90603b`. The research archive omits binaries, models, downloaded benchmark messages and credentials. |

Open `docs/protocol/timeline.md` on the local branch for a runnable, disposable example. A copy accompanies this packet as [the operator guide](timeline.md). Keep the first experiment on a separate root. The CLI can expose command-line arguments to the operating system. Use fictional inputs only in examples.

## What changed

* **Core** validates the event type `tree-ring.episode.v1`. A bounded assertion uses one exact topic and source, its creation time, a validity interval, review deadline and expiry. The resolver uses one serving clock and a common information cutoff. A comparison returns two ordered points and one or two unique records. The first unanswerable endpoint withholds the entire packet. A single budget covers the whole decoded context. Ordinary consolidations exclude the event type.
* **SQLite** adds an explicit offline format opt-in, an indexed topic filter, one-snapshot point and comparison reads, bounded completeness checks, immutable observation writes and reviewed corrections. The read partitions are one agent in one project, or an explicitly requested project. The database label is supplied by the operator. Authentication and permission to disclose require an external boundary.
* **CLI** exposes `timeline enable`, `disable`, `record`, and read-only `read` with optional `--compare-to`. No timeline permission or tool has been added to the plugin. A successful exit can mean the command withheld context. Errors and all statuses other than `ready` must stop use. A timeline read does not create an activation receipt.

**Why the version change matters.** In an earlier test implementation, a newly opened unmodified upstream client surfaced a historical observation via general recall. The revised design defaults to the upstream v3 layout and fences opted-in stores as v4 with a specific index marker. The writer protocol remains v3. Newly opened old clients reject v4. Dated JSONL uses a v2 header so old importers refuse it. The [mixed-version check](results/mixed_versions.json) confirms the failure is explicit for old clients and that the patched client withholds dated rows from startup, focused and operator keyword recall. Administrative inventory, export and direct database access still see data.

Stop all clients before enabling or disabling. The version marker cannot evict already-open older connections. Refresh every embedded binary. A version label alone cannot distinguish this research build. Use a restorable, appropriately protected backup and reapply withdrawals before a restore can serve. A populated dated store cannot downgrade until no dated records remain, including inactive ones. A rollback of behavior should leave the store readable on compatible code and stop timeline use at the host. Never silently remove observations to accomplish a downgrade.

## Verification trail

| Check | Outcome |
|---|---|
| Upstream workspace | 610 passing tests on the unmodified base |
| Patched workspace | **627 passing tests** with `cargo test --workspace --locked`. The 17 additions comprise 11 CLI, 3 SQLite and 3 core tests, including a 576-case cross-product of times. |
| Formatting and package contracts | `cargo fmt --all -- --check`, Git whitespace checks and `python3 scripts/validate-plugin-packages.py` passed |
| Clippy | Exited successfully with six warnings on existing lines. One collapsible condition in SQLite search, five clone-to-slice suggestions in SQLite tests. No warning cleanup was mixed into the feature. |
| Upstream performance smoke | 1,000 ordinary inserts, approximately 8,596/s, three ordinary recall probes averaging 2.91 ms with a maximum of 7.22 ms. The repository thresholds passed on this machine. This is a different test from dated reads. |
| Dated CLI cases | [588 single reads and 1,764 comparisons](results/demo.json) matched the fixture for status, source, byte bound and absence of text when withheld. Single-date results stayed identical across the comparison change. |
| Public-corpus checks | 10,500 search observations and 7,050 cache observations. Every per-message cost bound passed. Uncapped cache controls matched the planned hybrid score for each answerable case. The 3,760 neighborhood observations reproduce both unexpanded controls. |
| Research scripts | Eleven unit tests cover ranking, budget admission, session boundaries, cache allocation, authority drift, deadlines, multi-source invalidation, lesson selection and response integrity. A second run regenerated 19 CSV and JSON outputs byte for byte from the cached vectors, saved model responses, Rust executable and scripted host fixtures. |
| Language-model controls | The 180 original prompts were identical after the store-format correction, with canonical fixture SHA-256 `8febefdf9b3edeff0a4c9bfa03243370093cf725886fb1523ee05212c3e7721a`. Follow-up model runs verify duplicate prompt completions. The initial warm prefix run is retained and its mismatches reported. The [offline check](experiments/check_results.py) validates eight aggregates and 928 completed trials. With the binary, it reconstructs all 748 hashed inputs plus the original 180-prompt schedule fixture. The warm run has no per-call prompt hash. |
| Interactive artifact | 2,352 raw packets compared, 42 search views, 21 cache views, six exception views, 24 lesson views, 14 copying views and nine viewport widths. Case links, invalid fragments, keyboard selection and absence of remote requests were checked in headless Chromium. |

### Timeline latency smoke

The [raw measurements](results/latency.json) time the bundled, locally built release executable with a separate process per command, including launch. There is one untimed invocation and 12 measured invocations per cell. Rows are records in the same exact series. The extra rows have earlier validity windows. The v4 marker is already enabled. This is a tiny warm filesystem check under varying machine load. It does not establish throughput or service-level tail latency.

| Live records | Point median / max, ms | Compare median / max, ms | Expected result |
|---:|---:|---:|---|
| 2 | 5.09 / 15.71 | 5.96 / 7.88 | Ready |
| 128 | 6.81 / 8.56 | 7.11 / 8.25 | Ready |
| 512 | 11.69 / 13.28 | 15.00 / 16.64 | Ready |
| 513 | 8.08 / 17.52 | 16.48 / 211.10 | Incomplete, no text |

The one 211 ms observation was retained. The candidate bound is deliberately conservative. Before using a long series in production, measure end-to-end costs and test a date-range index that still detects overlap. Do not simply drop the oldest candidates to fit.

## A0 Lite and the limits of forgetting

**Native adapter.** The repository’s packaged-host probe passed on 0.10.1 and 0.11.3. Each run covered two layers, 32 redacted receipts and disabled-plugin behavior after restart. The same probe **failed** on 0.19.0 at its fresh-home assertion. That probe repeatedly calls `chat.new()` within one process. The 0.19 host documents this call as startup behavior. Its Pipe interface expects another process to change chats. The older probe also assumes an earlier return convention for `chat.load()`. The original failure is preserved. Full 0.19 certification is outstanding.

**Current host, port of the package test.** [probe_019.py](experiments/probe_019.py) moves each session to its own host process. It opens a saved chat on disk before the first turn, checks the loaded ID and message history directly, and runs the actual isolated launch option. A0 Lite 0.19 [appends a message only after the chat is saved](https://github.com/agent0ai/a0lite/blob/aa2de23cd864334f21992e3c3800eb288ee7d34a/a0lite/extensions/agent.py#L83-L88). Saving only after a direct call to the turn function did not preserve earlier turns in this test. The port passed all 32 scenario processes including a resume, two memory layers, preferences, restricted modes, separate projects, lifecycle, supersession and missing stores. It verified 32 global and checkout receipts plus plugin absence after disablement. The two counts refer to different things. The provider was scripted, and the host and packaged plugin were unmodified. The [result](results/probe019.json) applies to this Linux build only. This test is outside the repository patch. No supported-host declaration changed.

**Current host, targeted check.** [host_restart.py](experiments/host_restart.py) runs the packaged plugin inside four fresh 0.19 Pipe processes and replaces the provider with a script. The script called the real project capture tool twice. The first chat saw no test decision. A new one received blue. The operator superseded blue with green and the next process saw green. After operator redaction the next process saw neither. Focused lookup also excluded a dated sentinel and an unrelated agent’s sentinel. Four receipts and the provider-boundary checks passed. See [host.json](results/host.json).

**Previously saved chats.** [withdrawal.py](experiments/withdrawal.py) uses the actual host, a scripted completion and an ordinary synthetic project decision. After redaction all new attachments excluded the fact. Previously delivered text remained visible on resume, including via an explicitly retained summary. Even a compaction initiated after redaction could read it from prior history. The small [session controller](experiments/session_gate.py) blocked affected IDs before withdrawal, and two fresh replacement runs omitted the old text. It is external to the adapter, assumes serialized writes and complete authorization snapshots, and cannot enforce policy against other clients or erase old files.

**Real inference.** The separate local Qwen runs passed controlled, verified source displays to isolated a0lite processes. They used a fixed system instruction, no memory plugin, no autonomous tool use, no external provider, and no real project data. Every response had to return through the pipe. This establishes reading behavior on the fixture only. It does not establish autonomous capture, intent classification, deletion throughout a deployed system or actual multi-agent improvement.

## Repository guidance

Updated the root, crate, core, SQLite, CLI and documentation guidance plus the README, memory event contract and new timeline protocol. The activation subtree and receipt contracts were intentionally left unchanged because the operator read does not issue a hook receipt. The adapter, A0 Lite public integration guide, packaging scripts, installers, marketplace metadata and their owning instructions remain unchanged. No new agent permission, host API, supported-host claim or published version was added. Unrelated guidance and runtime templates remain intact. No user memory root was initialized.

These notes describe a research branch. The most consequential unresolved integration work is permission enforcement outside the model and reliable handling of copied context after withdrawal.
