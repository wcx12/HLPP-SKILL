# Job-Choice Persuasion Git-History Integrity Architecture

## Status and scope

This Architecture v3 design is approved for implementation planning. It adds Git-history enforcement to the live dialogue campaign's anomaly, resolution, and finalized-raw evidence. It does not create, rerun, score, or modify any dialogue.

This design supersedes earlier documents only where they describe anomaly or resolution mutability, append-only enforcement without Git history, record anchoring, resolution timing, or batch commit order:

- [Job Choice Persuasion Dialogue Test Design](2026-07-17-job-choice-persuasion-dialogue-test-design.md)
- [Job-Choice Persuasion Attempt Identity Design](2026-07-17-job-choice-persuasion-attempt-identity-design.md)
- [Job-Choice Persuasion Resolution Events Architecture Amendment](2026-07-17-job-choice-persuasion-resolution-events-design.md)
- the corresponding attempt-identity and dialogue-test implementation plans

Architecture v2 remains authoritative for fixed raw slots, `attempt_id`, contiguous dialogue-attempt ordinals, pre-spawn non-consumption, literal-`none` anomaly `retry_id` values, separate R events, and zero-or-exactly-one resolution cardinality except where this design adds stricter Git-history and commit-order requirements.

## Alternatives considered

### 1. Git-native anchored ledger with serialized history and two-commit resolution workflow

This is the selected design. It uses a fixed legacy commit as the trust root, compares every committed ledger version, anchors each new record to its first-add blob, and commits finalized raws before their R events.

It detects ordinary record edits, edit-then-revert histories, deletion and re-addition, coordinated raw/R rewrites, row mutation, missing or orphan records, and divergent ledger appends. It requires no external service.

Its trust boundary is the current reachable Git history. A force-push or rebase that erases all post-anchor commits cannot be detected from the rewritten repository alone. Publishing the final commit to a protected or independently retained remote is required when adversarial history-rewrite detection matters.

### 2. Checkpoint manifest only

A manifest could list the latest event count and record hashes. This is simpler and faster, but the manifest has the same anchoring problem as the evidence it protects, does not prove that intermediate committed versions were immutable, and requires another trust root. It is rejected.

### 3. Signed tags or an external transparency ledger

Signed tags, protected-branch attestations, or a CI transparency service can resist repository history rewriting. This is stronger than local Git validation but adds credentials, remote policy, and operational dependencies outside the campaign. It is optional future hardening rather than an Architecture v3 requirement.

## Git preconditions and trust root

Validation must run inside a real Git worktree. The validator resolves the repository root through Git, proves that the campaign path is inside that repository, and reads committed blobs rather than checkout-normalized files. Filesystem-only final validation is invalid.

The full legacy anchor is:

```text
b1eeb5485773256bf9fae31b7235c28df15bc481
```

The validator requires this commit to exist and be an ancestor of `HEAD`. This is the correct migration boundary because earlier commits deliberately changed the anomaly-index schema, prose, event hashes, and legacy anomaly evidence. Those pre-anchor corrections are not treated as append-only campaign history.

All Git timestamps use committer time, not author time. All event and raw timestamps must be timezone-aware and are compared after conversion to UTC. Blob comparisons use exact Git object bytes and never apply line-ending or Unicode normalization.

## Legacy evidence anchoring

The complete current blobs for `A001.md` through `A004.md` must equal their blobs at the legacy anchor forever.

The anomaly-index header and exact A001 through A004 event-row bytes at the legacy anchor are also immutable. They must remain the first four event rows in the same order. Their fields, spacing, hashes, and links cannot be repaired or rewritten.

The current anomaly-index prose contains a legacy implication that `retry_id` might later name a retry artifact. Architecture v3 permits exactly one migration-only correction of non-event scaffold prose while preserving the anchored header and four legacy rows byte for byte. The first committed version containing the canonical Architecture v3 scaffold becomes the scaffold activation version. From that version onward, non-event scaffold bytes are immutable and every later index change may add only canonical event rows.

This migration exception never permits changing an event row. It also removes the old snapshot mechanism: event counts are derived from rows, and no mutable or append-only prose snapshots are added to either ledger.

## Immutable new A and R records

Every indexed anomaly record after A004 and every indexed resolution record must have exactly one first-add commit reachable from `HEAD` after the legacy anchor. Canonical record paths cannot be renamed.

For each such path, validation must reject:

- no reachable first-add commit;
- more than one add caused by deletion and re-addition;
- any deletion or rename after first addition;
- any later committed blob that differs from the first-add blob;
- a current worktree blob that differs from the first-add blob in final mode.

Checking all reachable committed versions prevents a changed record from becoming valid merely because it was later reverted to its original content.

Anomaly IDs are exactly `A001..ANN` in index append order. Resolution IDs are exactly `R001..RNNN` in index append order. For each event, the index ID, canonical filename stem, Markdown heading, and typed record ID field where present must be equal.

Index links and files form exact sets:

- indexed A links equal all canonical `anomalies/A[0-9]{3}.md` files, excluding the index, evidence directory, and resolutions directory;
- indexed R links equal all canonical `anomalies/resolutions/R[0-9]{3}.md` files, excluding the resolution index.

Unindexed, orphan, duplicate, dangling, noncanonical, or extra record files are invalid.

## Append-only index history

The validator extracts every committed blob version of both indexes from the applicable anchor through `HEAD`.

Index-changing commits must form one strict ancestor chain. If two branches append ledger rows independently, the resulting history is invalid until the work is rebased or otherwise serialized into one append order. A merge does not choose an order on behalf of the campaign.

Event rows are parsed independently from prose. For every consecutive committed version, all prior event rows must be an exact byte-for-byte prefix of the next version's rows. After scaffold activation, a commit that changes an index must append at least one canonical row and may not:

- edit an earlier field or byte;
- remove or reorder a row;
- insert a row before an existing row;
- change the header or non-event scaffold;
- add snapshots or unrelated prose.

The anomaly ledger begins with the exact four legacy rows at the fixed anchor. The resolution ledger begins with the exact empty resolution-index blob introduced at the same anchor. The resolution index has no scaffold-migration exception.

In precommit mode, committed `HEAD` rows must be an exact prefix of worktree rows. In final mode, the scoped worktree must equal `HEAD`.

## Finalized raw and resolution immutability

An anchored R record contains the canonical raw path, exact valid `attempt_id`, and SHA-256 of the finalized raw bytes. The current raw must match that SHA-256.

From the R record's first-add commit through `HEAD`, every reachable committed version of the referenced raw must have the same bytes. A raw cannot be edited and then reverted after resolution. A coordinated raw and R rewrite also fails because the R record itself may never differ from its first-add blob.

All Architecture v2 cross-checks remain: an R event references an existing dialogue anomaly, matches its base raw ID, matches the same-base valid raw's exact `attempt_id`, uses the canonical repository path, and is forbidden for pre-spawn anomalies.

## Timestamp invariants

The campaign assumes that Git and event generation use the same correctly synchronized clock. Comparisons are strict, with equality allowed at the same second and no clock-skew tolerance. Clock rollback or inconsistent clocks cause validation failure and are not auto-corrected.

For a new A record:

```text
anomaly timestamp <= A first-add commit committer timestamp
```

Legacy A001 through A004 use fixed-anchor blob equality and their existing internal timestamp consistency rather than their pre-Architecture-v3 first-add commits.

For a resolution:

```text
anomaly timestamp <= R timestamp
raw frontmatter timestamp <= R timestamp
raw first-add commit committer timestamp <= R timestamp
raw frontmatter timestamp <= raw first-add commit committer timestamp
R timestamp <= R first-add commit committer timestamp
```

The R index timestamp and R record timestamp remain exactly equal.

## Validation phases

### Precommit structural validation

Precommit mode validates all committed history through `HEAD` and may accept an uncommitted canonical suffix of new A or R rows with new linked records. It checks schemas, hashes, IDs, exact link/file sets, attempt semantics, and timestamp relationships.

Uncommitted new records are reported as pending Git anchors and are not yet immutable evidence. An uncommitted R may reference only a finalized raw that is already committed and byte-identical to `HEAD`. It cannot resolve an uncommitted raw.

### Final post-commit audit

Final mode requires:

- no pending A or R events;
- no untracked scoped A, R, or raw files;
- all scoped worktree files equal `HEAD`;
- every indexed new record has a valid first-add anchor;
- all committed history, link-set, identity, raw-hash, and timestamp checks pass.

A batch or campaign may be declared complete only after final mode succeeds.

## Migration and event commit workflow

### Architecture v3 migration

One migration commit updates the validator, tests, protocol, superseded documentation, and execution instructions. It may canonicalize only the anomaly index's non-event prose. The anchored header and A001 through A004 row bytes remain unchanged. No dialogue or new event is created by the migration.

### Batch commit 1: raw and anomaly evidence

During a dialogue batch, invalid attempts are preserved as immutable A records and appended A rows. After a same-base valid raw is finalized, run precommit validation and commit the finalized raw together with any new A records and A rows. New A records and the raw receive their first-add anchors in this commit.

The raw frontmatter timestamp must not be later than this commit's committer timestamp.

### Batch commit 2: resolution evidence

Read the finalized raw's first-add committer timestamp from batch commit 1. Create one R event for every same-base dialogue anomaly resolved by that raw. Its timestamp must be no earlier than the anomaly timestamp, raw frontmatter timestamp, or raw first-add committer timestamp.

Run precommit validation, then commit the R records and R-index rows using the same synchronized clock. The R commit's committer timestamp must be no earlier than every R timestamp it introduces. Run final post-commit audit. Only then is the batch complete.

If history or timestamp validation fails, anchored A or R evidence is never amended. Before an R exists, an invalid raw outcome is handled through the campaign's anomaly and retry rules. Once an R is committed, its raw is immutable.

## Required documentation reconciliation

Implementation must remove all contradictory operational instructions while preserving historical context:

- The original dialogue-test design must replace the rule that anomaly `retry_id` is `none` or a reference. It is literal `none` forever; the R ledger is the sole resolution truth.
- The attempt-identity implementation plan must mark its mutable retry-ID architecture, tests, and backfill instructions as superseded while retaining `attempt_id` and ordinal rules.
- The attempt-identity and resolution-event designs must reference Architecture v3 for Git anchoring, two-commit ordering, and timestamps.
- The protocol and dialogue execution Tasks 3 through 8 must require a Git worktree, both validation phases, the two batch commits, timestamp order, serialized index history, and exact record/link sets.
- The anomaly-index scaffold receives its one-time canonical correction without changing the anchored header or legacy event rows. It must state that every A `retry_id` remains `none`, resolution truth exists only in R events, counts come from event rows, and future changes append rows only.

## Validation and mutation-test requirements

Implementation testing must cover at least:

- missing, unknown, or non-ancestor legacy anchor;
- changed legacy A blob, header, or event row;
- a changed-then-reverted A or R record;
- record deletion and re-addition or rename;
- orphan, unindexed, duplicated, dangling, or noncanonical A/R files and links;
- duplicate, skipped, reordered, filename-mismatched, heading-mismatched, or record-mismatched A and R IDs;
- index row edit, removal, reorder, insertion, or non-row change after activation;
- divergent index-changing commits;
- precommit acceptance and final rejection of pending uncommitted events;
- an R event that references an uncommitted raw;
- a coordinated raw and R rewrite;
- every timestamp inequality, including allowed equality;
- a dirty or untracked scoped worktree in final mode.

Existing attempt-identity, resolution-cardinality, raw-linkage, evidence, and campaign tests remain. Until the 24 live dialogues and downstream artifacts exist, the only expected test-level RED remains the live-campaign completeness assertion.

## Security and operational limitation

Architecture v3 proves integrity relative to the fixed legacy anchor and the post-anchor history currently reachable from `HEAD`. Git cannot reveal commits that an attacker has removed from every available reference. Therefore local validation alone cannot prove that a post-anchor history was never force-pushed or replaced.

For a non-adversarial local campaign, the fixed legacy anchor and reachable-history audit are sufficient. For adversarial or independently auditable publication, the final commit must also be retained by a protected remote, signed tag, CI attestation, or another external witness.
