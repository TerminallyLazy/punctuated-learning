Status: resolved

# Goldfish Annotated Review Report

**A13 and A14 applied on 21 December 2026**  
**Before** · [Design after A01–A12](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md) · Full file, lines 1–360

[Approved 362-line design](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md) · [Inspect the four changes](tree-ring-minor.patch) · [Reproduce the checks](checks/README.md)

**Resolution.** The author accepted all four edits, E69–E72. They resolve six findings. No findings in this batch were contested, escalated, declined or left open. A13 makes the cleanup instruction match the observable behavior. A14 names the decision governing review and the one feature needed for the companion. Together they address the last six findings in the [first review](../consolidated_review_report.md#traceability-matrix). All 14 actions from that review are addressed in the design. The [independent review](../review-fresh/consolidated_review_report.md) of the exact applied text has its own R01–R14 action list.

| Action | What changes | Evidence |
|---|---|---|
| **A13** · Cleanup | Preview and verify a count. Expired text stays unavailable. | [Two previews, removal and another preview](checks/result.json) returned 2, 2, 2, 0 on a new private fixture. Both IDs survived. |
| **A14** · Authority and build | The dated decision governs. One Cargo feature enables the companion and forwards two dependency features. | [The earlier open question](../lessons/concepts_brief.md#L92), [the operator boundary](../lessons/verification.md#L37) and [the manifest](../Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml#L19-L25) show why the distinctions matter. |

One trusted operator may run the local pilot. Independent authenticated review remains a prerequisite for shared deployment. Neither correction changes access, retention periods or runtime behavior. No production data was read or pruned.

## Prioritized Findings & AI Suggestions

All six findings are **PROPOSE FIX**. One carried an individual Blocker rating and five were Nit. The [finding matrix](../review-evidence/traceability.csv) grouped them into two minor actions. None is contested, escalated or declined. The original ratings are preserved. Line references in the rationale quotations refer to the [first review](../review-evidence/original/2026-12-21-tree-ring-repository-lessons-design.md). The affected scopes refer to the preserved 360-line input. The applied line links below point to the 362-line result.

### K10 · A13 · Expired bodies cannot be previewed [`egm-codebase-details`] - Severity: Blocker

* **Affected Scope:** [195](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L195) (2. Isolate the feature and define a valid attempt) · [344](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L344) (7. Verify and roll back)
* **Discrepancy Description:** Expired bodies cannot be previewed
* **Rationale:** [SQLite](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 145–148 and 501–517 hides expired payloads and previews only a count. Verify that count before and after cleanup. The reviewer rated the documented body preview impossible as written. [Stage 9 · K10](../implementation_readiness_report.md#L64)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** An operator cannot inspect expired text through this command. Both the preview and removal paths return a count. The review grouped this under wording because exposing expired records would conflict with the evidence rules. The original Blocker rating is preserved.
* ***Proposed Edit:***
  * **Location:** [E69](#e69) · [E70](#e70)
  * **Change:** Count eligible bodies before and after cleanup · Verify the count and retained identifiers. The linked blocks give the exact text.

### P8 · A13 · Preview the expired count [`egm-implementation-readiness`] - Severity: Nit

* **Affected Scope:** [195](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L195) (2. Isolate the feature and define a valid attempt) · [344](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L344) (7. Verify and roll back)
* **Discrepancy Description:** Preview the expired count
* **Rationale:** **Line 186.** [The CLI](../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs) line 446 returns `expired_payloads` and `applied`. [SQLite](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 501–518 counts eligible rows on preview. State that the operator sees a count. [Stage 9 · P8](../implementation_readiness_report.md#L49)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The procedure needs a verifiable stop point before removal. It now names both response fields and checks the remaining count. The preview and the write use separate timestamps.
* ***Proposed Edit:***
  * **Location:** [E69](#e69) · [E70](#e70)
  * **Change:** Count eligible bodies before and after cleanup · Verify the count and retained identifiers. The linked blocks give the exact text.

### T5 · A13 · Prune preview returns a count [`egm-style`] - Severity: Nit

* **Affected Scope:** [195](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L195) (2. Isolate the feature and define a valid attempt) · [344](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L344) (7. Verify and roll back)
* **Discrepancy Description:** Prune preview returns a count
* **Rationale:** Use `prune` to count eligible bodies. `prune --apply` clears them. See [storage](../Tree-Ring-Memory/crates/tree-ring-memory-sqlite/src/lessons.rs) lines 501–518. [Stage 9 · T5](../implementation_readiness_report.md#L75)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** “Preview expired bodies” invites the operator to expect a list. The revised wording follows the observed command sequence and keeps withdrawal of a series separate from cleanup.
* ***Proposed Edit:***
  * **Location:** [E69](#e69) · [E70](#e70)
  * **Change:** Count eligible bodies before and after cleanup · Verify the count and retained identifiers. The linked blocks give the exact text.

### S3 · A14 · Label earlier brief as historical [`egm-structural`] - Severity: Nit

* **Affected Scope:** [6](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L6) (Document header)
* **Discrepancy Description:** Label earlier brief as historical
* **Rationale:** The [original brief](../lessons/concepts_brief.md) still requests an authority decision at line 92. Label it historical and keep the dated decision in the design. [Stage 7 · S3](../critic_report.md#L43)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The earlier brief ends by asking who may approve a lesson. The approved design answers that question. Marking the sources as historical makes the answer easy to find without modifying the original brief.
* ***Proposed Edit:***
  * **Location:** [E71](#e71)
  * **Change:** State which review decision governs. The linked blocks give the exact text.

### F5 · A14 · Give the dated authority decision precedence [`egm-style`] - Severity: Nit

* **Affected Scope:** [6](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L6) (Document header)
* **Discrepancy Description:** Give the dated authority decision precedence
* **Rationale:** The [brief](../lessons/concepts_brief.md) and [verification record](../lessons/verification.md) predate the decision. Identify line 14 as the later governing decision. [Stage 7 · F5](../critic_report.md#L55)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** The same operator filled two labelled roles in the pilot. The governing decision explicitly separates local operator authority from the independent, authenticated review required before sharing.
* ***Proposed Edit:***
  * **Location:** [E71](#e71)
  * **Change:** State which review decision governs. The linked blocks give the exact text.

### T6 · A14 · Name the single CLI feature flag [`egm-style`] - Severity: Nit

* **Affected Scope:** [180](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L180) (2. Isolate the feature and define a valid attempt)
* **Discrepancy Description:** Name the single CLI feature flag
* **Rationale:** The [manifest](../Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml) lines 19–25 exposes one `repository-lessons` flag. Require it for the companion and forward it to both dependency crates. [Stage 9 · T6](../implementation_readiness_report.md#L76)
* ***AI Suggestion:*** PROPOSE FIX
* ***Justification:*** Cargo reports a single feature on the CLI. That feature enables two dependency features. The companion requires the CLI feature and the default executable remains available without it.
* ***Proposed Edit:***
  * **Location:** [E72](#e72)
  * **Change:** Name the single CLI feature and the default executable. The linked blocks give the exact text.

## Applied replacement text

Each replacement appears once. Search for an E-number to compare a single change. The line links lead to the source before and after that change.

### E69

**A13** · Count eligible bodies before and after cleanup · Previous line [195](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L195) · Applied [197](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L197)

~~~markdown
- **Prune expired records.** Expired text is already unavailable. Run `prune` to see the number of eligible bodies in `expired_payloads` with `applied: false`. Only when removal is intended, run `prune --apply`. It clears the bodies eligible at execution time and returns the number removed with `applied: true`. Run `prune` again to check the remaining count. New expiries can change the count between calls. Keys, IDs and stop cutoffs remain. `withdraw` replaces the entire series with a new marker and cutoff. Any later authorized attempt must name that marker and postdate the cutoff. No background cleanup is assumed.
~~~

### E70

**A13** · Verify the count and retained identifiers · Previous line [344](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L344) · Applied [346](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L346)

~~~markdown
| Storage and time | Test fresh initialization, wrong checkout, private path aliases, concurrent successors, exact retry, review deadline, expiry, missing comparison, withdrawal and clock rollback. In every hold assert zero usable bytes. On an idle disposable ledger with two expired bodies and no new expiries, preview twice, apply once and preview again. Expect counts 2, 2, 2 and 0. Neither history nor recall may expose expired text. Verify both IDs survive and an unrelated approved result stays usable. |
~~~

### E71

**A14** · State which review decision governs · Previous line [6](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L6) · Applied [6–8](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L6-L8)

~~~markdown
**Historical evidence** [Concepts brief](../../lessons/concepts_brief.md) · [Pilot verification at `3ad0746`](../../lessons/verification.md)

**Governing decision** The [21 December 2026 review rule](#overview) below supersedes the open question in the earlier brief.
~~~

### E72

**A14** · Name the single CLI feature and the default executable · Previous line [180](../review-evidence/after-major/2026-12-21-tree-ring-repository-lessons-design.md#L180) · Applied [182](../review-evidence/after-minor/2026-12-21-tree-ring-repository-lessons-design.md#L182)

~~~markdown
| Modified | [`crates/tree-ring-memory-cli/Cargo.toml`](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/Cargo.toml) | The CLI exposes one Cargo feature, `repository-lessons`. It enables the feature of the same name in the core and SQLite crates. The `tree-ring-lessons` binary requires it. The default executable remains `tree-ring`. |
~~~

## Versions

| Document | SHA-256 |
|---|---|
| Previous 360-line design | `90a97767c784eee02a22a21fc98074d7a01d5e574f591b697fed64e8c4bf9dfe` |
| Applied patch, four replacements | `ce27dafd9eb5e80efb46125f862db71a178f13cc7d3f111e40e85402add52aa8` |
| Approved 362-line design | `2367ae3de252d7ad7ed27515083126ebd982d4ce93ef46009f3c4c2a63e9424a` |

The applied file matches the [independent review copy](../review-fresh/design/2026-12-21-tree-ring-repository-lessons-design.md) byte for byte. The four replacements apply to the preserved 360-line input. The new recommendations require separate decisions. The [original review archive](../tree-ring-fresh-review.zip) retains the approval request and the exact input files as reviewed.
