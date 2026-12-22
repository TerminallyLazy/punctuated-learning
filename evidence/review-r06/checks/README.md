# Evidence for R06

[Return to the findings](../goldfish_review_report.md) · [Approved design](../design/2026-12-21-tree-ring-repository-lessons-design.md#verify-the-assigned-evidence) · [Measured controls](writer.json)

**The ledger can correctly report `ready` while its external evidence has changed.** The companion checks what it was designed to check. [Approval](../../Tree-Ring-Memory/crates/tree-ring-memory-cli/src/lessons/main.rs#L347-L378) reads the head proof. [The returned source](../../Tree-Ring-Memory/crates/tree-ring-memory-core/src/lessons.rs#L383-L391) carries the trial ID, proof digest and measured code. It carries neither the original report nor the digest of the instrument. The approved design requires the controller to check both independently.

## Which bytes?

The [archive audit](check_archive.py) reused the public [64-attempt export](../../lessons/results/proof_archive.json). All 64 historical proof and report hashes reconstructed with the original serializer. Compact serialization of each proof kept the parsed value and changed **64 of 64 digests**. In all 64 records the measured code differed from the human-readable observation. A new controller should hash the original bytes and interpret the fields according to their types. This reconstruction checks an old export only.

Of the 64 citations, 56 point to just eight pull requests. The remaining eight refer to source or experiment material. The catalog is useful background. A dated report for one specific measurement needs its own reference. [Archive results](archive.json)

## The same IDs in two stores

The [rehearsal](check_writer.py) calls the [R05 writer fixture](../../review-r345/checks/check_pair.py#L148-L220). In a disposable checkout it builds the original Tree Ring commit, a reviewed change to project labels, the original base again, and a fourth fresh approval build. Three assertions run twice at each stage. Only the supplied project label fails on the edit. The original Tree Ring worktree stays untouched.

We used two private ledgers. The operator filed the failed edit on its own commit and the fresh base observation on the restored checkout. Each ledger approved the base with the measured edit as its historical comparison. The two B IDs were identical across ledgers. The two E IDs were also identical across ledgers. Within a ledger B and E were distinct. A check that treats an ID as a unique storage address loses the distinction between the team and solo assignments.

The [reference check](provenance.py) fixes the store, role, ID, neutral reference, file locations and expected digests in the operator’s test process before perturbation. It checks immutable Git objects for each version, the planned probe, measured signals and times, the stored report and proof, draft and reviewed fields. It compares the observation ID reconstructed from the **filing object** to the ID returned by the ledger. The R05 harness did not archive stdin. The test reconstructs the exact object from the known draft and filing instructions. Preserving the original input bytes at filing remains an implementation requirement.

## Changing one thing at a gate

For each of two conditions, two sources and three gates we independently applied 13 changes. These were missing or swapped proof, changed probe, activation or provider record in place of proof, missing or swapped report, one extra report byte, a symlink to the same bytes, changed draft, changed filing copy, the other assignment and the other private location with identical filing bytes. The assignment tests alter the controller input. The others alter private files. No test modified the approved IDs.

| Gate disrupted | Identical `ready` rows | Extra check | Stand-in delivery |
|---|---:|---|---|
| Retrieval | 52 | Withheld all 52 | Zero calls |
| Immediately before dispatch | 52 | Withheld all 52 | Zero calls |
| After response | 52 | Suppressed all 52 | Each kept one simulated call and 860 evidence bytes |

Both valid pairs passed at all three gates before perturbation and after file restoration. A separate uncertain-delivery test retained null byte and call counts. The test also rejected the wrong physical store despite a matching trial ID, two unsafe relative or absolute paths and altered expected digests for the control record and the staged edit.

## When all hashes match

In five **additional** disposable ledgers the operator deliberately supplied an inconsistent input with fresh hashes. Each test used a new trial ID and explicit approval. These cases are distinct from the unchanged-ID perturbations above.

| Changed content | Real companion after approval | Independent check |
|---|---|---|
| Syntactically valid probe changed in report and proof | `ready` | Mismatch with planned implementation |
| Measured code changed in report and proof | `ready` | Mismatch with the assertion outcomes |
| Raw visibility flipped in one repeat | `ready` | Assertion summary does not follow from the signal |
| Source tree in the report changed to the edit | `ready` | Mismatch with assigned subject |
| Report assigned a host to the local writer | `ready` | Mismatch with the local fixture and proof |

These results illustrate the boundary of a local trusted operator. A person who can replace the trusted plan and all records can also erase the basis for checking them. No proof here authenticates the human, establishes the truth of a causal claim, proves safety under concurrent hostile writes or provides an independent deployment review.

## Reproduce

From the packet root, the standard-library check needs the saved exports only.

~~~sh
python3 -B review-r06/checks/check_archive.py
~~~

For fresh Git and writer checks, use the [historical reproduction guide](../../lessons/REPRODUCE.md#2-recover-the-exact-source-and-build-the-companion) and the [R05 setup](../../review-r345/checks/README.md). Supply the clean experimental checkout at `3ad0746213952b8d98fb5f0e093b47f9cb843025`, clean a0lite checkout at `aa2de23cd864334f21992e3c3800eb288ee7d34a`, the exact measured companion and a private, disposable Cargo target outside both checkouts. The harness checks the companion digest recorded in [the results](writer.json). A rebuild under another toolchain may produce different bytes. Use the pinned Rust environment and cached dependencies. The host serves only as a checked identity. There is no model, provider or external connection.

~~~sh
export CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_BUILD_JOBS=3
python3 -B review-r06/checks/check_archive.py --repo "$TRM"
python3 -B review-r06/checks/check_writer.py \
    --repo "$TRM" --companion "$WRITER_BIN" \
    --host "$HOST" --cache "$CACHED_BUILD" > "$WORK/r06-new.json"
python3 -B review-r06/verify_packet.py --fresh "$WORK/r06-new.json"
~~~

The rerun generates a new temporary commit ID for the same edited Git tree. The verifier compares the tree, controls, stage and outcome counts and every expected disposition. The fixture uses the writer’s existing three assertions. It does not cover the Finder or host implementation, a real post-dispatch provider, or general model improvement.
