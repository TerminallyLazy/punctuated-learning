# Dated observations

**Experimental branch.** A weekly digest may have been sent on Mondays in January and Tuesdays in February. Someone may only report the change on February 3. A search for “digest” cannot tell which statement applied on February 1 or which one the agent could have known then.

The operator can ask for one exact topic at a particular time, with a separate cutoff for when the evidence was recorded. Both decisions are constrained by what the operator may use **now**. This command makes no model call and creates no activation receipt. Ordinary startup, keyword recall (including historical options) and consolidation exclude these observations. Administrative inventory, ID lookup and export can still inspect them. A0 Lite has no new tool or permission.

## Try it in a disposable root

Use a build of this branch. The dates are a synthetic illustration. All timestamps need an explicit time zone. Choose a future review and expiry when recording a real observation.

```sh
DEMO="$(mktemp -d)"
tree-ring --root "$DEMO" timeline enable
tree-ring --root "$DEMO" --json timeline record digest.day \
  "Send the weekly digest on Tuesdays except holidays." \
  --project atlas --agent-profile a0lite --operation-id agenda-17 \
  --valid-from 2025-02-01T00:00:00Z --valid-until 2025-03-01T00:00:00Z \
  --review-at 2034-01-01T00:00:00Z --expires-at 2035-01-01T00:00:00Z \
  --source-ref agenda-17
tree-ring --root "$DEMO" --json timeline read digest.day \
  --project atlas --agent-profile a0lite --at 2025-02-04T00:00:00Z
tree-ring --root "$DEMO" --json timeline read digest.day \
  --project atlas --agent-profile a0lite --at 2025-02-04T00:00:00Z \
  --known-by 2025-02-02T00:00:00Z
```

The first query can use the observation entered today about February 2025. The second query has no evidence recorded by its cutoff. Recording a past event cannot backdate its arrival. The command does not check a calendar for holidays or authorize sending anything.

## Compare two instants

Add the next period to the disposable root above, then request both dates in one read.

```sh
tree-ring --root "$DEMO" --json timeline record digest.day \
  "Send the weekly digest on Wednesdays except holidays." \
  --project atlas --agent-profile a0lite --operation-id agenda-18 \
  --valid-from 2025-03-01T00:00:00Z --valid-until 2025-04-01T00:00:00Z \
  --review-at 2034-01-01T00:00:00Z --expires-at 2035-01-01T00:00:00Z \
  --source-ref agenda-18
tree-ring --root "$DEMO" --json timeline read digest.day \
  --project atlas --agent-profile a0lite --at 2025-02-04T00:00:00Z \
  --compare-to 2025-03-04T00:00:00Z
```

`--compare-to` must be strictly later than `--at`. Both endpoints use one series, one SQLite snapshot, one `known_by` cutoff and one serving clock. The decoded context has `known_by`, two ordered `points` with an `at` and a zero-based `source_index`, and a `sources` list containing each record once. When a record spans both instants, both indexes are 0. Distinct records with identical text remain distinct sources.

The reader checks the earlier point first and withholds on the first failed endpoint. If both pass, the complete comparison has to fit a single byte budget. No partial source is returned. A comparison cannot establish continuity, intermediate changes or their cause.

## Store compatibility

Keep the pilot on a separate root. Enabling on an existing store is an offline format change. Stop all readers and writers, including open consoles, and verify a restorable backup under the applicable retention rules. Upgrade **every** binary that can open the root, including copies bundled with host plugins. A version string alone cannot identify this research build. Check for `timeline --help` and test each client on the disposable root.

* Ordinary stores stay at SQLite user version 3. `timeline enable` adds the topic index and marks the selected store as version 4 in one transaction. The existing v3 writer protocol stays in place. Newly opened v3 clients reject v4. An already-open v3 connection cannot be recalled by changing a file header.
* `timeline disable` returns the root to v3 only when no dated observations remain, including expired and superseded ones. It never deletes observations to permit a downgrade. Prefer leaving a populated store on a compatible binary with dated reads disabled at the host. Stop all clients before downgrading. No rollout should restore an earlier backup without replaying withdrawals.
* Both changes and shared writes require coordinator authority in a coordinated store. The CLI uses the existing coordinator environment variable. Keep that capability away from model workers. See [write policy](https://github.com/TerminallyLazy/Tree-Ring-Memory/blob/ce54b040748427509064b8a03e4b2533999cfe6d/docs/protocol/memory-event.md#store-write-policy).
* Exports containing observations carry a version 2 header. Ordinary exports stay at version 1. An older importer rejects the version 2 file. Keep the header and import only into an enabled compatible store. Import previews check data shape without certifying target permissions. A replacement import cannot overwrite a dated record or undo its supersession. An imported creation time is source metadata. A later import can therefore affect a historical reconstruction.
* A dedicated root created by the example is a local database, independent of plugin installation or activation. No command here initializes a new harness binding.

## Record contract

The versioned event type is `tree-ring.episode.v1`. The original summary is one nonblank line of at most 512 UTF-8 bytes. The first and only tag is a case-sensitive topic, 1–96 ASCII letters, digits, dots, underscores or hyphens, starting with a letter or digit. The details field is a JSON object with `valid_from`, `valid_until` and `review_at`. The event also has an operation ID, agent profile, exact project, nonblank source reference (at most 256 bytes), creation time and expiry. The retention class is `forget_after_date`. Only normal-sensitivity records qualify. The existing detector does not establish consent or prove content is harmless.

The scope defaults to the named agent in the exact project. Add `--shared` explicitly on both write and read for a project series. There is no implicit fallback, alias expansion, workflow or global lookup. Use a short, stable topic per property, such as `invoice.issue-day` and `invoice.due-day`. Operator-supplied labels are routing inputs. Any process with the database can inspect raw data. Bind identities outside the model, isolate roots by trust boundary, and keep private data out of command-line arguments.

## Read contract

Use `--json` and check the status before including the decoded `context` field in any prompt. A successful process exit can mean abstention. A nonzero exit means the command failed. Discard the entire result on any error. Never fall back to arbitrary keyword matches.

| Status | Meaning |
| --- | --- |
| `ready` | Exactly one admissible record per requested instant. The context encodes a complete summary, source, ID, project, scope, topic and timestamps for each distinct record. Treat it as untrusted data. |
| `no_evidence` | No current admissible observation described that instant and was recorded by the requested cutoff. |
| `conflict` | Multiple live observations apply, even if text matches. Resolve the sources. A replay with the same operation ID and content creates no duplicate. |
| `needs_review` | Applicable evidence is due for review or explicitly flagged. |
| `over_budget` | The complete evidence would not fit. No truncated text is returned. |
| `incomplete` | More than 512 live observations in the selected series before the historical time filter. No partial answer is safe. |

All non-ready statuses carry an empty context. The default and maximum budget is 6,000 bytes of decoded context, adjustable with `--max-bytes`. The JSON envelope, host instructions and history cost extra. Check the final token count with the serving tokenizer before dispatch.

The valid interval includes its start and excludes its end. The creation cutoff is inclusive, defaults to now and cannot be in the future. Review and expiry use the current clock even for a historical query. Review must follow recording and be no later than expiry. The command returns **surviving evidence**, never an exact rollback of what a database or user once saw. An old query cannot revive a superseded, expired or redacted record.

Use `supersede OLD_ID NEW_ID` after reviewing a correction in the same topic and partition. It retires the entire old assertion. To retain distinct historical periods, record disjoint windows. A short exception to an open period needs explicit disjoint coverage or the read will withhold. While both versions overlap, the reader withholds the answer. Recheck current authority before acting on any previously returned packet.

Expiry immediately blocks reads. Physical cleanup follows [eligible lifecycle maintenance](https://github.com/TerminallyLazy/Tree-Ring-Memory/blob/ce54b040748427509064b8a03e4b2533999cfe6d/README.md#daily-lifecycle). Protected, inactive or superseded rows may remain. Redaction retains a local operation claim. Hard deletion releases it, so a replay or old backup requires an external withdrawal policy. The command cannot erase prior prompts, process memory, exports, provider logs or backups. Never use it as a guarantee of total erasure.
