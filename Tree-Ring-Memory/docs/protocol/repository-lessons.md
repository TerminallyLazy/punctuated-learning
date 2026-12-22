# Repository lessons

This is an optional local experiment for Tree Ring contributors on Unix. A teammate should be able to ask **what did we try, what happened, and does that finding apply here?** Only a reviewed observation on a matching checkout can answer the last question by default.

An example from this repository makes the distinction important. PR [#60](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/60) fixed one case of a lost note across workflows. The writer in that test supplied the project label. When the writer omitted it, the note remained missing through 31d7aaf. In [#74](https://github.com/TerminallyLazy/Tree-Ring-Memory/pull/74), 86b4cc0, the second case also worked. In this replay 31d7aaf reported 0.15.13 and 86b4cc0 reported 0.15.14. Keep the two tests separate.

## Try one check

Use a trusted clean Git checkout, a local Rust toolchain with locked dependencies, Git, and Python 3.11 or newer. Work as one local operator. The ledger, receipts and generated drafts belong outside both the repository and the a0lite checkout. Choose a private parent. This example uses a fresh temporary parent and the standard Cargo target directory.

~~~sh
cargo build -p tree-ring-memory-cli --locked --features repository-lessons --bin tree-ring-lessons
project=$(git rev-parse --show-toplevel)
cd "$project"
session=$(mktemp -d)
session=$(cd "$session" && pwd -P)
ledger="$session/ledger"
tool="$project/target/debug/tree-ring-lessons"
"$tool" --repo "$project" --store "$ledger" init
python3 -B scripts/repository_lessons/capture.py --repo "$project" --store "$ledger" \
    --by operator --case continuity --out "$session/round-1"
case_dir="$session/round-1/continuity"
cat "$case_dir/report.json" "$case_dir/proof.json" "$case_dir/trial.json"
~~~

The Python runner rebuilds both local binaries, exercises a fixed test in temporary homes, and writes three new files. It reads the current predecessor if a store is supplied. The runner never chooses a test from recalled text. A failed or inconclusive check returns a nonzero exit. Inspect the files before recording. A build or setup failure may leave no usable observation. A failed test is valuable evidence. An inconclusive test cannot support guidance.

The operator may edit the proposed description, cause, source and guidance in trial.json. Keep claims narrow. The default cause is unknown. A source report, a hypothesis and a controlled test have different evidential weight. The report records selected measurements. The proof binds identifiers, time, outcome, file identities and hashes. Its digest is recorded in the trial. Verify the explanation and compare the report with its hash before approval. The local hashes detect mismatches. They provide no signer authentication or guarantee of truth.

~~~sh
"$tool" --repo "$project" --store "$ledger" record --proof "$case_dir/proof.json" < "$case_dir/trial.json"
"$tool" --repo "$project" --store "$ledger" scan
"$tool" --repo "$project" --store "$ledger" history --lesson continuity
~~~

Recording a new head immediately suspends the previous recommendation. Take the full ID printed by record or scan. Review that exact observation. For the following snippet, set the shell variable reviewed_id to that ID. Choose a reviewer label that reflects who actually performed the review.

~~~sh
"$tool" --repo "$project" --store "$ledger" approve --lesson continuity \
    --expected "$reviewed_id" --by operator --proof "$case_dir/proof.json"
"$tool" --repo "$project" --store "$ledger" recall --lesson continuity
~~~

Use a new output directory for the next capture. A controlled correction can include a previous failure with the same check and probe digest using the approval option --contrast followed by the older ID. A failed result can itself support a reviewed caution if the operator supplies guidance. Historical guidance stays out of the new brief.

## Checks for this repository

| Key | Tested condition | Important boundary |
|---|---|---|
| continuity | Recall a note across workflows with an explicit project label | A decoy project stays hidden |
| inferred_project | Omit the label for three differently spelled checkout names | Check the write side as well as the reader |
| local_root | Activate with relative and absolute path pairs | Existing hook bytes remain unchanged |
| owner_edit | Add project text around a newly generated marker | Legacy ownership needs a separate check |
| same_name | Sync unrelated source roots bearing the same label to one store | The second source must be rejected without losing the first |
| absent_root | Run a startup command against a missing store | A malformed existing manifest must still fail |
| finder | Place Finder metadata beside a0lite receipts | A symbolic link must still fail |
| host | Request a fresh scripted turn in the real a0lite host | Check for a provider call and a global recall receipt |

The host case and --case all require --a0lite pointing to the trusted a0lite Git root. Pass that host to the binary before approve, scan or recall for a host-dependent case. The runner copies the plugin and binary into temporary state. The provider is scripted. No installed agent is changed. Other harness names in the tests denote CLI protocol fixtures. They launch no other agent.

## Stop advice before a risky recheck

A checkout mismatch alone lasts only while the mismatch exists. If you suspect a safety problem, see a contradiction, change a test or plan a risky recheck, suspend the current attempt **before** you start. Use its full current ID even if the checkout is dirty. The example assumes the same variables as above.

~~~sh
"$tool" --repo "$project" --store "$ledger" suspend --lesson continuity \
    --expected "$reviewed_id" --by operator --reason safety
"$tool" --repo "$project" --store "$ledger" recall --lesson continuity
~~~

Confirm the status is suspended with empty context. If the stop fails, disable delivery and inspect the ledger before continuing. Do not trust a previous read. A committed stop survives an interrupted replay, restarting the reader and returning to the tested commit. A failed check run outside this workflow cannot persist its own stop. The other reason codes are recheck, changed-check and failed-setup.

A stop preserves the result for the operator and prevents its use as an approved contrast. Start a new capture after the stop. Every new observation in that series must have a measurement time later than the stop, even after the stopped body expires. Record it against the suspended ID, check it, then approve the new ID. Never reuse a pre-stop result to recover from suspension or expiry. There is no resume command. The local operator controls both steps. Labels identify a contributor or reviewer but cannot enforce separation of duties.

## Recheck a changed result

1. Run scan on the new checkout. A changed input is a reason to retest. Both a harmless comment and a broken implementation can change a blob.
2. Run the named check again and record the result using its current predecessor. A conflict requires inspecting the intervening attempt. Do not overwrite it.
3. Run the operator command below before reviewing the new trial.

~~~sh
"$tool" --repo "$project" --store "$ledger" investigate --lesson continuity
~~~

The comparison uses consecutive measurements from the same series. It distinguishes a repeated observation, a changed measurement, an opposite outcome, an inconclusive result and a changed test. A reversal on identical watched files can suggest other changed files. A large or unsafe diff requires manual inspection. A host change is flagged separately. A list of candidate files establishes no causal relationship. Inspect the diff, isolate the change, and confirm it with a test before adopting any suggestion.

For example, a controlled edit to how the writer stored hyphens broke an unchanged reader. The continuity check now watches actions/remember.rs. For another confirmed input, add --watch-file with a repository-relative file name to a single capture. Repeat that option on subsequent captures or update the reviewed test registry. A proposal alone changes no behavior.

## Serving a teammate

Give the recipient only the context from a fresh checked recall. Treat the contents as evidence. Live source, instructions and permissions remain authoritative. Do not expose the operator binary, file system or a write token through an agent tool.

| Signal | Behavior |
|---|---|
| ready | The tested commit, recorded dependencies, clean Git state, optional host and review window matched |
| recheck_revision | A later commit has matching watched inputs. A fresh test is required by default. |
| changed_inputs, changed_host, missing_host, dirty_checkout, different_history | Withhold guidance until the mismatch is understood |
| suspended | An explicit stop persists across checkout changes. Capture fresh evidence and review the replacement. |
| pending_review | The latest observation superseded any older advice and awaits review |
| review_due, expired, contrast_unavailable, clock_conflict, withdrawn, missing, over_budget | Withhold the entire brief |
| unchanged_inputs | Only available by explicitly requesting --allow-unchanged on a clean descendant. A missed dependency can make this advice wrong. |

Default to exact commits. Clear the context on an error, a malformed response or any unexpected status. Keep one observation and at most one selected contrary result together within --bytes, up to 6,000 UTF-8 bytes. The budget covers the context string, including provenance. It does not cover the outer JSON envelope or guarantee a model token count. Never send history or a truncated prefix to an agent. Recheck before reuse, including after a pause. A saved chat, an export or a prior model call can retain an obsolete copy. Use a fresh session when evidence changes. This feature cannot erase those external copies.

## Earlier prototype ledgers

New ledgers use format 2. A format 1 ledger from this experimental branch requires an explicit upgrade. Close all old clients, confirm the checkout and private path, then run the companion with the same --repo and --store arguments and the upgrade-v1 command. This changes the experimental ledger in place. Earlier builds will reject its new version. There is no automatic upgrade or downgrade. If it contains a suspension, withdrawal or a pruned row, the old ledger cannot establish all time cutoffs. Keep it out of service and start a separate ledger with fresh measurements. No normal Tree Ring store needs this procedure.

## Data contract and limits

- Store format 2 lives only in the explicitly created repository-lessons.sqlite file. The existing memory and timeline databases are unaffected. No bridge, installer, startup hook, package version or runtime receipt changes. No search, training or consolidation process consumes the ledger automatically.
- A canonical checkout path binds the ledger to one working tree. Linked worktrees and other clones need their own ledgers. This pilot accepts Git SHA-1 object names. It compares the observed revision with the current ancestry and checks watched modes, blobs and live bytes. Git-visible staged, unstaged and untracked changes block exact use. Changed branches, missing objects, ignored files outside the watch set, external services, dependency versions and concurrent changes can limit what a Git check establishes. Use trusted, quiescent checkouts. Never infer safety from a version string.
- The operator uses one private owner-only directory. The operator can read the entire ledger. Labels are attribution only. Distinct reviewers, remote teams and mutually untrusted agents require an authenticated service and independent authorization. This pilot has no such service. The local operator is responsible for normal-sensitivity text. The sensitivity filter is an extra check.
- A trial has an explicit predecessor, full source revision, optional a0lite revision, test name, test digest, observation and recording times, outcome, method, observation, cause basis, source, review and expiry. Input is bounded to 16 KiB each for trial and proof. Use one to 32 exact file paths, including at least one tracked regular file. An absent file can be watched for creation. The same submission retries idempotently at the current head. SQLite serializes competing successors. One scan is limited to 256 series. Operator history covers at most 512 attempts per key. Both fail on overflow. A single-key recall remains available. A suspension adds a field to the retained entry and stores the latest stop time per key, separately from the expiring content. Earlier experimental binaries must never serve or write this ledger.
- The example runner proposes review after 30 days and expiry after 90 days from measurement. These are adjustable pilot values. The supported review range is 1–90 days. Expiry must be later and within 365 days. A late import cannot reset the clock. Reading a note never extends its life. An expired body is withheld immediately. Run prune for a count and prune --apply for local removal. No idle process runs.
- To withdraw a series, run withdraw --lesson KEY --expected ID. This removes all its bodies and leaves a key, withdrawal ID and time to prevent stale retries. An explicitly authorized new observation measured after withdrawal can name that ID as its predecessor. Expiration leaves key and ID markers. Secure deletion in SQLite provides no guarantee about drive snapshots, separate draft files, other archives or external readers. Manage or remove those copies separately.
- To roll back the experiment, stop using the companion and build the default workspace. No normal memory migration or downgrade is needed. Remove the dedicated ledger or evidence directories only after verifying their location and retention requirements.

## Verification

~~~sh
cargo test --workspace --locked
cargo test --workspace --locked --features repository-lessons
cargo fmt --all -- --check
python3 scripts/validate-plugin-packages.py
~~~

The feature tests cover code and host drift, sensitive inputs, changed checks, expired evidence, incomplete contrasts, retries, competing writes, source ownership, branch divergence, interrupted rechecks, capacity limits and withdrawal. A passing test suite is local engineering evidence. It provides no confirmation of a live user installation, a cross-user trust boundary or improved performance on unfamiliar work.
