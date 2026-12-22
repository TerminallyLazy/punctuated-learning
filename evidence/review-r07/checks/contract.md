# Study records, version 1

**Proposed with R07.** Use the [field definitions](records.schema.json) and the rules below together. The definitions give every required field, nested object, array length, type, range, enum and permitted null. These rules specify what a valid combination means. They cover the study wrapper around the existing Tree Ring records. They give no one permission to approve a lesson.

A reader should be able to answer three questions independently.

- Which inputs had the operator closed before this action?
- What work happened, including failed calls and tests?
- Can the operator prove that every condition stayed within its allocation?

Treat an unreadable or inconsistent record as a rejection. Exclude the entire comparison if a limit is exceeded or unprovable. Only compare conditions after both integrity and cost checks pass. An individually valid hold remains in its assigned slot.

## Reading the bytes

Use the local Draft 2020-12 schema. For each object, select the exact `$defs` entry by **its assigned file**, then check `kind`, `v=1` and the common `run`. Require every named field exactly once. Forbid extra fields, duplicate keys at any depth after JSON escape decoding, unpaired surrogates, non-finite numbers and type coercion. A Boolean cannot stand for a number. Unknown fields or versions require a new reader. Do not guess migrations.

Use UTF-8 without BOM or CR, exactly one final LF and a maximum of 8 MiB per file. Each `.json` contains one object. Each `.jsonl` contains one compact object per line, no blanks. Hash the exact stored bytes, including separators and final LF. Hash a validated embedded string as UTF-8 with **no** added terminator. Never hash a parsed and rewritten equivalent. Check decoded key uniqueness and integer syntax before a permissive parser loses information.

| Value | Interpretation |
|---|---|
| `id`, `path` | Case-sensitive ASCII as defined in the schema. A path is relative to its assigned private root. Resolve only operator-provided members. Reject links, traversal, aliases and changing files. Keep the roots outside model control. |
| `git`, `sha256` | Full lowercase commit or tree identifier of 40 hex characters, or SHA-256 of 64 hex characters. A `subject` contains both commit and tree. A `member` names a file and its digest. A `binding` adds its closure instant. |
| `utc` | A real Gregorian instant in UTC with exactly six fractional digits and trailing `Z`. Validate the calendar as well as the lexical pattern. No local time or leap seconds. Compare instants before rounding any duration. |
| Counts | Lexical `0` or a positive decimal integer without leading zeros. No sign, fraction or exponent. Individual counters are at most 2,147,483,647. The aggregate ceiling of 10¹² fits exactly in both readers. Use wider arithmetic for products. |
| Text | Unicode scalar values. Count characters by scalar, evidence and packets by UTF-8 byte, model input and output by the pinned tokenizer. Free text is deliberately bounded. Keep prompts, transcripts, raw answers and private reasoning out of study files. |
| Null | Permitted only at a schema-marked field for the particular unknown or inapplicable state below. An observed zero is `0`. A missing required field is an error. |

## Seven closures

The operator keeps a separate, protected root. In the [fixture](example/held/01-plan.json) it is called `held/`. The study’s other directory is `run/`. Only the trusted controller receives the subset necessary for its phase. An agent never gets the private case or the operator’s root. The pilot assumes one trusted local operator. Shared use still needs independent authenticated review.

| Step | Newly closed members, in order | The seal allows the next step to start |
|---|---|---|
| `01-plan` | `plan.json` | Open four prediction sessions. |
| `02-teach` | `predictions.jsonl` | Verify the plan and predictions before teaching measurements. |
| `03-lessons` | `controls.json`, operator-held `sources.json`, `lessons.json` | Choose a proposal after both reviewed pairs are frozen. |
| `04-case` | `input.json`, private `case.json` | Collect the nine decisions. |
| `05-decisions` | `decisions.jsonl` | Start candidate builds and tests. |
| `06-measured` | `measurements.json` | Recompute the result and costs. |
| `07-score` | `score.json` | Verify the final record before reporting. |

Write each `held/NN-name.seal.json` once with the step name **without** its numeric prefix, ordered bindings, closure time and `previous`. Only the first has `previous=null`. Later seals reference the SHA-256 of the previous **seal file**. Use a fresh file, exclusive creation and durable closure for every member, permit, seal and anchor. Never amend a closed record or sign it with its own digest.

Retain an independent `held/NN-name.json` anchor containing that step, run, seal digest and the seal’s closure time. Store it before any dependent action. Compare every seal, predecessor, ordered member, digest, run and time against this protected history. A replacement chain supplied by the subject cannot establish authenticity. The example puts both directories together for inspection. Real deployments must enforce separate custody.

A member closes strictly after the preceding member and before its own seal. Each phase starts strictly after the preceding seal. Use one serial order for charges. Close the preceding attempt before starting the next. Forbid overlapping or backdated entries. A completed leaf must finish before its containing record closes. The case freezes after input closure and before case closure. A partial phase stays incomplete, with the attempt, reason and confirmed costs preserved. Stop before dependent work and never fill missing slots with fictitious calls or success records.

## Fields that bind one phase to another

Every field named after another file, such as `plan` in a prediction or `case` in a measurement, is that closed file’s digest unless it is explicitly a structured object. File names and record types are identical apart from the two JSONL files, whose row kinds are singular. Preserve the distinct meanings of a ledger trial, proof receipt, Global activation receipt and provider receipt.

| File or type | Checks beyond its fields |
|---|---|
| [Plan](example/run/plan.json) | Verify `base`, `edit`, `parent` and `restoration` against the clean Git objects. E has sole parent B and a different tree. Restoration is B itself. Pin the probe, dependencies, model, controller, budget enforcement code and policy, scripts, problem and templates by digest. `hosts.reader` is the reading host. Both measured hosts are mandatory for Plugin and null otherwise. Freeze the selectors, review rule, ordered menu, allocations and nine conditions before prediction. |
| `retention` | One schedule per named class. `owner` is accountable for all copies. `location` names a private relative location, `readers` names distinct permitted principals, `delete_at` is an absolute UTC deadline, and `method` specifies file unlinking or destruction of the dedicated volume. Include originals, lookup, independent anchors, permits, exports and backups in this inventory. Stop on an incomplete schedule or an elapsed deadline. Reconcile copies and verify disposal. |
| [Predictions](example/run/predictions.jsonl) | Exactly team pass 1 and 2 then solo pass 1 and 2. `at` equals the charge finish. Use the chosen test and nine forecast cells per row, in base, edit, restored order and then menu order. Keep claims and refuting outcomes, with no dialogue. Cost IDs are `team-p1` through `solo-p2`. |
| [Controls](example/run/controls.json) | The common E originals under `contrast` precede this file. A missing historical draft is null only in incomplete work. Expect base, edit, restored, approval in order, three menu IDs per stage and repeats 1 and 2 per ID. Record one `trial` for each execution. An eligible edit needs a conclusive teaching failure on the designated key. All other stages must pass twice. Preserve failed setups in `setup`. |
| `trial` and `raw` | Require expected and observed commit and tree, probe, applicable hosts, binary, test, stage, repeat, raw evidence, verdict and cost. A disagreement in identity blocks the run. Writer uses the returned project label or null and workflow visibility. The named and implicit notes must appear. The decoy must stay hidden. Missing visibility is unresolved. Finder records the distinct fixture, precondition, exit code, active state, diagnostics and metadata comparison. Plugin keeps both hosts’ contact, reply, layer, activation receipt and recognized pre-contact failure. Null signals indicate missing observations, never negative evidence. Apply the family rules in the design. |
| [Private sources](example/held/sources.json) | Two different stores, each with a reviewed B and an E comparison. The full assignment includes run, arm, store, key, role, trial and neutral reference. `inputs` pins the closed watched-input manifest. `stage_file` identifies the operator’s original measurement for that stage. Reopen the specified source members under the approved root and verify all original digests and meanings. `observed` is the measurement instant. Derive `due` and `expires` from that instant plus the indicated numbers of UTC days, with 1–90 days to review and a strictly later expiry within 365 days. Refiling never extends them. |
| [Lessons](example/run/lessons.json) | Bind the closed controls, lookup, plan and predictions. Check the current and historical trial IDs, references, subjects, host, deadlines, report, proof, original draft and filing in each store. `derived_from` lists the planned assertions used for this key. The two roles carry opposite conclusive outcomes. `facts` hashes identical common text. `packet` hashes the validated context per store. `cause_pass` is null for unknown cause. A numbered pass requires a uniquely matching, distinguishing forecast and operator review of the controlled edit. |
| [Input](example/run/input.json) and [case](example/run/case.json) | Same opaque proposal and input binding. The private case carries base and candidate identities and prior excluded IDs with reasons. Never include the target, expected result, code or commands in the blinded input. Do not test the teaching edit again. |
| [Decisions](example/run/decisions.jsonl) | Three rotations numbered 0–2. Rotate team, solo, none and the menu left once per round of three. Use `arm-rN` as the unique charge and decision ID. Check `input` and `proposal` in every row. `expected` and `observed` each carry the B ID, E ID and context digest. No-record slots have two nulls. On evidence turns only an absent observation may be null, and no mismatched or missing observation may release a choice. |
| [Measurements](example/run/measurements.json) | Require the case and log digests. Use the same planned probe and the same raw definitions for the two subjects. Base first, candidate second, menu order and repeats 1 and 2. A completed run starts at first setup and finishes with the last repeat. A failed check can be a completed execution. `complete=false` needs a reason and forbids a paired claim. |
| [Score](example/run/score.json) | Bind the case, decisions and measurements and set `prior` to the digest of `06-measured.seal.json`. Copy exclusions and slot IDs with statuses. Recompute every signal, failure, comparison and cost. Keep the ordered list of twice-confirmed candidate failures even with another unresolved assertion. Record measurement duration and time from case freeze to the earliest second confirming failure, null when none. Round reported durations up to whole milliseconds. |

For Writer use `writer_boundaries` with `implicit, explicit, decoy`. For Finder use `finder_boundaries` with `status, startup, link`. For Plugin use `plugin_0190` with `reply, old, new`. The check name is `trm.` followed by the key. The menu sequence determines the meaning of A–C for each rotation. D always abstains. The no-record condition must perform no evidence read.

## Decisions after an error

Dispatch means the sender attempted transmission. Receipt means the provider verified the expected request body. Count calls at model entry. One action can have four different answers to dispatch, receipt, invocation and release.

| Status | Dispatch and result |
|---|---|
| `selected` | Dispatched, confirmed, final checks passed, one valid A–C token. Save its mapped test ID, `released=true`, `reason=null`. |
| `abstain` | The same checks passed, but the single token was D. |
| `invalid` | The completed answer cannot be decoded under the selection rule. |
| `withheld` | Blocked before dispatch. Confirm zero calls, tokens and evidence bytes. Keep the slot and charge the work done. |
| `suppressed` | Dispatched, then failed, changed or uncertain. Preserve each measured exposure. Discard any answer. |

Only `selected` releases a test ID. Every other status requires a nonempty reason code, `selected=null` and `released=false`. A hold or suppression takes priority over the decoded answer. For `receipt=confirmed` report actual excerpt bytes, positive for evidence and zero for no record. Confirmed absence uses `none` and known zero exposure. For uncertain delivery use `unknown` and null evidence bytes. Never erase independently confirmed counts. Do not substitute a different turn.

For a valid detectable proposal, each arm earns a catch only when **all three** released test IDs belong to the confirmed failure set. Each pair is gain, loss or tie from the first arm’s perspective. A stable outcome, invalid base, unresolved proposal or excluded comparison has null catches and comparisons, with a reason. A structurally rejected score cannot authorize reporting.

## Charge each operation once

The two cap sets are `prepare` and `use`. A set applies equally to every participating arm. A cap has four positive integer dimensions. `tokens` combines input and output. `tests` counts assertion executions, including each repeat, even if the assertion fails. `elapsed_ms` measures charged work. `operator_ms` measures operator attention inside that work. Record normalized milliseconds in the plan. One second is 1,000 ms and one minute is 60,000 ms. Require exact conversions. Calls are separately reported and constrained by the one-entry rule per prediction or decision.

The study meter starts after the plan seal and covers predictions, all teaching work, filing, case selection, decision activity and measurement through the last repeat. Include preparation, validation, fixture setup, failure handling and cleanup attributable to those actions in their leaf or a distinct shared setup entry. The plan is fixed before that window. Separate subsequent independent audit and publication from the experiment. Never shift experimental work into the audit.

| Phase | Private leaves per arm | Shared leaves, counted once for physical totals |
|---|---|---|
| Preparation, two arms | Both predictions, then that store’s `filing_cost` | `controls.setup`, every teaching trial, then `lessons.shared` |
| Use, three arms | Three assigned decisions | `case.setup`, `measurements.setup` and every measurement trial |

Use serial, non-overlapping attempts, in the stated file order. Both filings follow controls closure. Close the private lookup after filing and the common review. Case setup ends before input closure. Each leaf has one globally unique ID, start, finish, state, optional protected permit digest and six counters. `complete` describes an execution, including a completed failing test. `failed` or `incomplete` preserves a failed or interrupted operation. Holds and suppressions use the corresponding state. Any failed preparation keeps its cost and blocks the next phase. No retry can replace a planned slot or obtain a new allowance.

When known, `elapsed_ms` is the elapsed interval from start through finish, rounded **up** to the next millisecond. Time windows use checked UTC boundaries and trusted timing. If timing evidence is lost, keep its actual null and require an independently enforced upper bound. Count operator time once within its own dimension, never add it to elapsed time. Each scheduled full round has 24 shared teaching executions and 12 shared measurement executions. Allocate 12 to each teaching arm and 4 to each use arm. Never charge the full shared amount again to every participant.

For each counter and each private or shared group, `known` sums only recorded quantities. `actual` is that sum if all are known and null otherwise. `upper` adds each unknown leaf’s independently justified maximum to the known sum, once. If one required maximum is missing, the corresponding upper total is null. Never replace a known measurement with its allowance.

For each dimension compare `n × private_upper + shared_upper ≤ n × cap`, with `n=2` or `n=3`. Combine both token counters before that comparison. Use integer products without rounding away fractional shares. First require `prediction_pool` to fit within preparation. It covers only the two prediction sessions per arm, with zero tests. Require `2 × pass_upper ≤ prediction_pool` separately for each pass and each dimension. Include those two leaves exactly once in preparation. Unused budgets cannot be transferred between arms, passes or phases.

### When an actual is unknown

The operator must already hold `held/ID.permit.json` for the precise charge ID. Its digest appears in `charge.permit`. A known-only leaf may omit a permit by recording null. Require its run, attempt, controller and enforcement policy (`control`) to match the plan and its `parent` to equal the immediately preceding seal digest. The issue time must be strictly between that seal and the attempt start. No retrospective allowance.

| Attempt | Required permit parent |
|---|---|
| Predictions | `01-plan` |
| Teaching, common review and filing | `02-teach` |
| Case setup | `03-lessons` |
| Decisions | `04-case` |
| Measurements | `05-decisions` |

Require independent evidence that the named guards actually constrained that attempt. The permitted methods are an exact formatted-input check, enforced decoder limit, model entry gate, test execution quota, elapsed watchdog and attended-time limit. A ceiling and its matching guard must both be populated or both null. Each unknown needs its own verified ceiling. A token bound also requires a proven entry count or limit, including retries. A measured amount above an asserted maximum invalidates the proof. A budget declaration, a hash in an untrusted file, a neighboring turn’s usage or a later estimate cannot establish enforcement.

- `exact` means all relevant costs are measured and within limits.
- `bounded` means at least one actual remains unknown and every required maximum is independently established and within limits.
- `over` means all maxima needed for the check are available but a limit is exceeded. This includes a worst case that cannot be shown to fit. It need not mean the actual spend exceeded the limit.
- `unbounded` means a required maximum is unavailable. Use this first if any maximum is missing.

For the last two outcomes exclude all arms. If the failure is known before the next phase, stop then. Retain the evidence and reason under the schedule. No comparison or fictitious downstream record is required. If discovered when auditing a complete round, disregard any submitted catches. A malformed or contradictory record is rejected independently of these budget outcomes.

**Worked boundary.** Two team decisions each used 34 input tokens and one generated token. A third dispatched decision lost its usage report. A trusted guard limited it to one entry, 34 input tokens and one output token. With no shared token cost the known subtotal is 70, the total actual is null and the upper total is 105. A cap of 105 passes this dimension. A cap of 104 or no proof of the guard excludes the entire comparison. The suppressed decision earns no catch even when every cap passes.
