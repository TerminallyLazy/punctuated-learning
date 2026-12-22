# State management and hardening

[Project home](../README.md) · [Evidence](results.md) · [Run a local pilot](team-learning.md) · [Transition trace](figures/transitions.csv)

**Keep one authoritative SQLite journal. Derive the state graph from its events and the evidence that still checks out.** The agent chooses actions. Only the trusted operator can approve, dismiss, roll back, stop or reset the pilot. Today that boundary depends on private filesystem access. Shared deployment still needs authenticated, independent review.

## What actually ran

<picture>
  <source media="(max-width: 720px)" srcset="figures/state-mobile.svg">
  <img src="figures/state.svg" width="960" alt="Both runs served the literal parser during review. Approval enabled CSV. A format change withheld both the learned and rolled-back policies. In the other run a withdrawn case blocked dispatch and stale approval. Dismissal recovered a valid parent.">
</picture>

Run `python3 -B tools/state_trace.py` from a checkout to repeat both paths. The [trace](../tools/state_trace.py) uses two disposable stores, real parsers, fixed teacher suggestions and a simulated operator. It reopens the store after each step and submits the same quoted input to the [worker](../punctuated/worker.py). The resulting 20 records describe two controlled scenarios. No live journal, model or credentials are needed.

| Phase from `status` | What can happen | What changes it |
|---|---|---|
| `observing` | Save and find unverified notes. No worker action. | Configure a measurable decision to start stasis. |
| `stasis` | Use the current policy. Commit each prediction before feedback. | Repeated verified misses on a shared alternative can open a burst. |
| `burst` | The same policy serves. The team may propose a conditional rule. | Freeze an eligible proposal to enter shadow. An opportunity may disappear if later measurements change the window. |
| `shadow` | The parent serves. New cases compare five approaches. Review alone releases nothing. | Approve the exact reviewed candidate or dismiss it. Both paths can return to stasis with different active versions. |
| `withheld` | The worker returns no new result. Historical inspection remains possible if the journal and requested evidence are intact. | Resolve the cause. Dismissal can remove an invalid pending candidate. A persistent stop needs a deliberate reset. |

### The graph is a view of a decision

Two variables matter even when the phase label is the same. **Which policy is active? Which evidence is still valid?** Going from `shadow` to `stasis` could mean that a new rule was approved or that the operator kept the old rule. A version change alone cannot make a changed dependency valid.

~~~mermaid
stateDiagram-v2
    [*] --> observing
    observing --> stasis : configure
    stasis --> burst : repeated misses
    burst --> shadow : freeze
    shadow --> stasis : approve or dismiss
    stasis --> withheld : dependency changes
    shadow --> withheld : withdraw a case
    withheld --> stasis : stop then reset
~~~

This diagram follows a notes pilot through configuration and shows selected recovery paths. A configured pilot can start in stasis. The operator can stop any phase. Phase is computed at read time. It is never a second writable record. A request can still fail because conflicting rules match its signals or no handler is registered. A missing database, unreadable journal or broken event chain can prevent `status` itself from loading. Treat any such failure as a hold.

## Why a graph helps

The [journal](../punctuated/journal.py) serializes writers with SQLite transactions. The [policy view](../punctuated/pilot.py) rebuilds the active version, pending candidate, parent links and revoked sources. `View.ready()` checks the live scope, approved lineage, current evidence and frozen training and validation sets before live use. The same check protects status, recommendations, predictions and current measured recall. Operator recovery commands have separate checks so a hold cannot lock the operator out of recovery.

For **memory**, the useful next graph is a read-only index from each observation to its task, verifier, dependencies and proof, then onward to the proposals and releases it supports. That could answer which lessons need retesting after one file changes. Today one pilot binds a complete set of watched dependencies. A change can pause the entire pilot. Per-lesson dependency tracking would need complete links and an explicit fallback to withholding whenever those links are missing. A graph database would only be worth considering after measuring query volume, fan-out and rebuild cost.

For **workflow**, the journal already contains the facts needed for recovery. A coding-agent framework can suggest the next step from a snapshot. The policy engine must still check the live journal inside its transaction. Keep model tools [read-only](coding-agents.md). Never use a model response, graph node or orchestration checkpoint as release authority.

## What changed in 0.2.1

On 0.2.0, withdrawing a teaching or validation case during shadow testing could produce `phase=withheld` while the worker continued to dispatch the parent. An empty journal could also raise an unexpected error. The [regression tests](../tests/test_learning.py) now check the following.

- Withdrawing either type of case, reaching a teaching deadline or losing a current proof blocks new live choices. A withdrawal observed during dispatch suppresses the returned result.
- A stale review cannot approve the damaged candidate. Dismissing that exact proposal can restore an otherwise healthy parent. Dismissal cannot override a stop.
- A journal missing initialization refuses normal reads and writes. The worker dispatches zero actions.
- Killing a test writer after the release insert and before commit leaves the old policy active and the proposal in shadow. Fresh review and approval produce one committed release. Competing approvals cannot both win.

Use [the upgrade procedure](team-learning.md#when-the-code-changes) before reusing an earlier state directory. The changed runtime invalidates its live approvals.

## What still needs hardening?

| Priority | Remaining risk | Acceptance test before relying on it |
|---|---|---|
| Before shared deployment | `--by` is an audit label. One local account can operate the store. | Bind approvals to authenticated identities and the exact review digest. Require a different authorized reviewer from the proposer. Reject self-approval, stale reviews, revoked identities and repeated requests. |
| Before shared deployment | Restoring a valid old database can discard a newer stop. Local event links cannot establish freshness against a full rollback. | Keep an independently protected record of the latest accepted journal position and stop state. Restore an older backup, restart and verify zero live responses until an operator reconciles it. |
| Before shared deployment | The local clock, verifier and registered handlers are trusted. Command access through a separate agent can exceed read-only MCP permissions. | Isolate the writer, reviewer, verifier and agent accounts. Deny direct access to private state. Test clock rollback, changed dependencies, lost storage and interrupted recovery. Restrict dispatch to pure or read-only actions. |
| Before unattended operation | A crash may leave a prediction open or an expensive teaching call unfinished. Full journal replay grows with history. | Inject failures at each boundary, resume by stable operation ID and verify no duplicate observations or promotions. Measure restart time, disk use and recall cost as the journal grows. |
| Before sharing memories | Notes can contain private text. Removing a local artifact cannot erase exported copies. | Exercise retention, withdrawal and redaction across every index, export and backup. Verify stale indexes cannot return removed text. |
| Before claiming better team performance | Solo retry and measured feedback matched the team on every later case. | Score on preselected unfamiliar tasks with cost-matched baselines, including losses, withheld choices, failure recovery and review cadence. |

**Operating rule for the local pilot.** If advice may be stale, pause downstream use. Persist a stop in the assigned store, verify the result after reopening it, preserve the evidence and investigate the affected dependencies. A changed runtime requires new measurements. A worker can suppress output after a read-only handler runs. It cannot undo a payment, write, message or deployment.

The Python pilot and the [Tree Ring research companion](../evidence/README.md) have separate stores, commands and release criteria. The parser traces here establish behavior of the Python pilot only.
