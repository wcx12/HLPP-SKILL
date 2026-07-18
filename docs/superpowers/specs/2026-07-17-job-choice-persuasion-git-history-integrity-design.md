# Job-Choice Persuasion Git-History Integrity Architecture

## Status and scope

This Architecture v3 design has been revised after design review and is pending final approval for implementation planning. It adds Git-history enforcement to the live dialogue campaign's anomaly, resolution, and finalized-raw evidence. It does not create, rerun, score, or modify any dialogue.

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

Validation must run inside a real Git worktree. The validator resolves the repository root through Git, proves that the campaign path is inside that repository, and reads committed blobs rather than checkout-normalized files. Filesystem-only final validation is invalid. Worktree-byte equality is trustworthy only when the mandatory repository-root line-ending attribute defined below is active and verified.

The full legacy anchor is:

```text
b1eeb5485773256bf9fae31b7235c28df15bc481
```

The validator requires this commit to exist and be an ancestor of `HEAD`. This is the correct migration boundary because earlier commits deliberately changed the anomaly-index schema, prose, event hashes, and legacy anomaly evidence. Those pre-anchor corrections are not treated as append-only campaign history.

All Git timestamps use committer time, not author time. All event and raw timestamps must be timezone-aware and are compared after conversion to UTC. Blob comparisons use exact Git object bytes and never apply line-ending or Unicode normalization.

## Windows byte determinism and canonical encoding

Before the Architecture v3 scaffold is activated or any new A/R event or finalized raw is committed, the repository root must contain this effective attribute rule, or a byte-for-byte equivalent rule with the same scope and effect:

```gitattributes
evals/job-choice-persuasion-dialogue-test/** text eol=lf
```

The rule is committed in a dedicated prerequisite migration commit. It applies recursively to every current and future campaign artifact. No later `.gitattributes`, nested attribute file, or more-specific rule may override `text` or `eol=lf` for a campaign path. The validator runs `git check-attr text eol -- <path>` for every tracked or pending campaign file and requires `text: set` and `eol: lf`.

Every campaign text artifact uses strict UTF-8 without a BOM and LF line endings. Schema-controlled evidence, ledgers, records, raws, protocol fixtures, and other Markdown artifacts under the campaign must decode as strict UTF-8, must not begin with UTF-8 BOM bytes, and must contain no carriage-return byte (`0x0d`). No current campaign artifact is exempt. A future non-text artifact requires a separately approved design amendment rather than an attribute override.

Git status alone is insufficient because clean/smudge filters can make CRLF worktree bytes appear clean. Wherever this design requires a worktree file to equal a Git blob, the validator compares its raw filesystem bytes directly with `HEAD:<path>` Git blob bytes after verifying the effective attributes.

### Safe attribute migration and renormalization

The attribute migration starts from a clean scoped worktree and index. Untracked campaign files are an error. Add the root rule, stage it, then run scoped renormalization only for `evals/job-choice-persuasion-dialogue-test/**`. Inspect staged paths and exact staged blobs before committing.

Because existing committed campaign blobs are already the evidence baseline, renormalization must stage no change to any existing campaign file. The prerequisite commit's changed-file set must contain only the repository-root `.gitattributes`. Any staged campaign blob change or any path outside `.gitattributes` is an unexpected migration and must abort the commit for investigation; it must never be accepted as a mass line-ending repair.

After the attribute commit, normalize the current worktree safely only after reconfirming that tracked scoped files have no user changes. Re-materialize each tracked campaign file from its unchanged index blob under the new attribute, without touching untracked files or any path outside the campaign. Then require direct raw-byte equality between every scoped filesystem file and its Git blob and require clean scoped and repository status. This refresh is a worktree normalization step, not a blob rewrite.

### Disposable Windows checkout proof

Before scaffold activation, create a fresh disposable checkout or detached worktree at the attribute commit with `core.autocrlf=true`. In that fresh checkout:

1. Run `git check-attr text eol` for every tracked campaign path and require `text: set` and `eol: lf`.
2. Compare each campaign filesystem file's raw bytes directly with its Git blob and require exact equality.
3. Require strict UTF-8, no BOM, and no CR bytes for every campaign text file.
4. Require `git status --porcelain` to be empty.

Remove the disposable checkout only after recording the successful commands and commit under test. Failure blocks scaffold activation and all new campaign events.

## Legacy evidence anchoring

The complete blobs for `A001.md` through `A004.md` must equal their blobs at the legacy anchor in every post-anchor committed version in which campaign state is evaluated. Each path must exist with that exact blob from the anchor through every reachable descendant to `HEAD`. Modification, an intermediate change followed by a revert, deletion, rename, re-addition, or absence in any reachable descendant is invalid. The final worktree copies must also equal the anchor blobs.

The anomaly-index header and exact A001 through A004 event-row bytes at the legacy anchor are also immutable. They must remain the first four event rows in the same order. Their fields, spacing, hashes, and links cannot be repaired or rewritten.

The current anomaly-index prose contains a legacy implication that `retry_id` might later name a retry artifact. Architecture v3 permits exactly one migration-only correction of non-event scaffold prose while preserving the anchored header and four legacy rows byte for byte. The canonical scaffold is this exact UTF-8, no-BOM, LF-only byte constant, including the final LF after the separator row:

```text
# Invalid runs index

This is the append-only anomaly A-event ledger. Every A row and linked failure record is immutable after its introducing commit.
Every `retry_id` is literal `none` forever. Resolution truth exists only in `anomalies/resolutions/index.md` and linked R records.
Counts are derived only from event rows. After Architecture v3 activation, only canonical event rows may be appended; snapshots and other prose are forbidden.

| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |
|---|---|---|---|---|---|---|
```

The validator exposes this payload as one named exact-byte constant. The protocol contains one marked exact-byte fixture for that constant, and a mutation test extracts the marked payload and requires byte equality with the validator constant. Neither location may use a paraphrase or platform newline conversion. There must be exactly one first post-anchor commit that activates this scaffold. No earlier post-anchor commit may mutate the anchor scaffold or index bytes. The activation commit changes only the non-event scaffold: the legacy header and A001 through A004 rows remain exact. From that activation commit onward, the scaffold bytes are immutable and every later index change may add only canonical event rows.

This migration exception never permits changing an event row. It also removes the old snapshot mechanism: event counts are derived from rows, and no mutable or append-only prose snapshots are added to either ledger.

## Immutable new A and R records

Every indexed anomaly record after A004 and every indexed resolution record must have exactly one first-add commit reachable from `HEAD` after the legacy anchor. A new record and its corresponding index row must be introduced in the same commit. Canonical record paths cannot be renamed.

For each such path, validation must reject:

- no reachable first-add commit;
- more than one add caused by deletion and re-addition;
- any deletion or rename after first addition;
- any later committed blob that differs from the first-add blob;
- a current worktree blob that differs from the first-add blob in final mode.

Checking all reachable committed versions prevents a changed record from becoming valid merely because it was later reverted to its original content.

Anomaly IDs are exactly `A001..ANN` in index append order. Resolution IDs are exactly `R001..RNNN` in index append order. For each event, the index ID, canonical filename stem, Markdown heading, and typed record ID field where present must be equal.

Index links and files form exact sets at every committed history version, not only at `HEAD`:

- indexed A links equal all canonical `anomalies/A[0-9]{3}.md` files, excluding the index, evidence directory, and resolutions directory;
- indexed R links equal all canonical `anomalies/resolutions/R[0-9]{3}.md` files, excluding the resolution index.

Unindexed, orphan, duplicate, dangling, noncanonical, or extra record files are invalid in any committed version. In precommit mode, each pending worktree record and pending row must also be introduced together: neither a row without its file nor a file without its row is a valid pending state.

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

For each fixed raw path, the finalized-raw anchor is its first add commit after `b1eeb54`, and that commit must also begin the path's single uninterrupted current lifetime through `HEAD`. A later re-add can never replace an earlier post-anchor add as the anchor: if the first post-anchor add does not survive unchanged to `HEAD`, the path has no valid finalized-raw anchor. The historical add at `5c73ad2cd9fbe63653c579c1cd8c271bfdd0e96c` and deletion at `f6b9aae60071300b78f824c309565ed51d59214e` are pre-anchor legacy history and are ignored when selecting the post-anchor finalized-add commit.

From the finalized-add commit through every reachable descendant to `HEAD`, the canonical raw path must exist with the identical finalized-add blob. Validation rejects modification, any intermediate change followed by a revert, deletion, rename, re-addition, or absence at any reachable descendant. The raw timestamp comparison uses this post-anchor finalized-add commit's committer timestamp.

An anchored R record contains the canonical raw path, exact valid `attempt_id`, and SHA-256 of those finalized-add raw bytes. The current raw must match that SHA-256.

The finalized-add lifetime check begins at commit 1, before the R exists, and continues through every reachable descendant after resolution. A coordinated raw and R rewrite fails because the raw may never differ from its finalized-add blob and the R record may never differ from its own first-add blob.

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
post-anchor finalized-add commit committer timestamp <= R timestamp
raw frontmatter timestamp <= post-anchor finalized-add commit committer timestamp
R timestamp <= R first-add commit committer timestamp
```

The R index timestamp and R record timestamp remain exactly equal.

## Validation phases and state machine

Every validation first audits all committed history through `HEAD`. Uncommitted records are pending evidence rather than immutable evidence. The validator then classifies the batch into exactly one state.

### S0: before commit 1

S0 permits a pending finalized raw together with pending A rows and records in the worktree. Each pending A record and row must appear together, form a canonical suffix over committed state, and pass structural schema, hash, identity, exact pending-set, attempt, and timestamp checks.

Pending dialogue anomalies, including same-base anomalies that the pending raw may eventually resolve, may temporarily have no R event in S0. No committed or pending R may resolve an uncommitted raw. S0 is precommit-only and can never satisfy final audit.

### S1: after commit 1 and before commit 2

In S1, the finalized raw and any new A records/rows are committed and anchored. If any unresolved dialogue A now has a same-base committed valid raw, the worktree must contain exactly one pending R record and pending R-index row for every such anomaly before commit 2. Each pending R record and row must appear together and satisfy all structural, raw-linkage, cardinality, identity, exact pending-set, and timestamp requirements.

S1 cannot pass final audit while any required R remains uncommitted. A pending R may reference only the committed, anchored finalized raw and may not resolve a pending or dirty raw.

### S2: final after commit 2, or after commit 1 only for a zero-R batch

S2 is the only final state. When dialogue anomalies require R events, it is reached only after commit 2. It requires exact zero-or-one Architecture v2 resolution cardinality, all required R records and rows committed together and first-add anchored, a clean scoped worktree equal to `HEAD`, exact committed link/file sets at every history version, and all history, identity, raw-hash, and timestamp checks.

If commit 1 introduces no dialogue anomalies and no earlier unresolved dialogue anomaly becomes resolvable through its raws, no R event is required. In that zero-R case, the post-commit audit may classify commit 1 directly as S2; an empty commit 2 is forbidden.

## Migration and event commit workflow

### Line-ending prerequisite migration

First commit the repository-root `.gitattributes` rule in its own commit using the safe renormalization procedure. Verify that this commit changes only `.gitattributes`, that all pre-existing campaign Git blobs remain unchanged, and that no path outside the attribute file changed. Normalize and byte-check the current worktree, then pass the fresh disposable checkout proof with `core.autocrlf=true`.

The attribute commit must be an ancestor of the scaffold activation commit and every post-Architecture-v3 A record, R record, index row, and finalized raw. Missing, ineffective, later-introduced, or overridden attributes invalidate activation and subsequent evidence.

### Architecture v3 migration

After the line-ending prerequisite is committed and verified, one migration commit updates the validator, tests, protocol, superseded documentation, and execution instructions. It activates the one shared exact-LF canonical anomaly-index scaffold and may canonicalize only the old non-event prose. The anchored header and A001 through A004 row bytes remain unchanged, and no earlier post-anchor commit may have changed the scaffold. No dialogue or new event is created by the migration.

### Batch commit 1: raw and anomaly evidence

During a dialogue batch, invalid attempts are preserved as immutable A records and appended A rows. After a same-base valid raw is finalized, run precommit validation and commit the finalized raw together with any new A records and A rows. New A records and the raw receive their first-add anchors in this commit.

The raw frontmatter timestamp must not be later than this commit's committer timestamp.

### Batch commit 2: resolution evidence

Read the finalized raw's post-anchor finalized-add committer timestamp from batch commit 1. Create one R event for every same-base dialogue anomaly resolved by that raw. Its timestamp must be no earlier than the anomaly timestamp, raw frontmatter timestamp, or finalized-add committer timestamp.

Run precommit validation, then commit the R records and R-index rows using the same synchronized clock. The R commit's committer timestamp must be no earlier than every R timestamp it introduces. Run final post-commit audit. Only then is the batch complete.

When commit 1 creates no required R events, skip commit 2 and run the final post-commit audit immediately. Never create an empty resolution commit.

If a provisional commit 1 is malformed, it must be removed from the final reachable history before that history is shared, and the corrected commit-1 sequence must be recreated and revalidated. A bad provisional commit cannot remain as an ancestor followed by a corrective raw commit because finalized-raw lifetime validation would preserve the bad version. Before any R exists and before sharing, this recovery may replace the provisional commit rather than treat it as anchored campaign evidence. Once an R has been created or committed, commit 1 and its raw must never be amended, rebased away, or rewritten; failures are handled through the campaign's immutable anomaly and retry process.

## Non-destructive postcommit subset recovery

Frozen order has two independent invariants: base-slot first-dispatch order and final manifest order. Dispatch each base slot for the first time in the frozen 24-run order. A later retry of an invalid slot does not move, remove, or duplicate that slot in final manifest order.

If postcommit validation invalidates only a subset of a batch, start a fresh recovery branch from the last trusted pre-batch commit. An independently valid result from the poisoned batch is a byte-exact PASS sibling: preserve its exact committed blob and provenance, and it must not be rerun. Rerunning a PASS sibling after observing which slots failed would permit outcome-dependent reselection. Retry only invalid slots with fresh agents; do not replay the whole batch. Because retries occur later while preserved siblings retain their original bytes, successful raw wall-clock timestamps need not be monotonic in frozen or final-manifest order.

For every failed dialogue attempt, retain a reachable exact-byte evidence commit and a named audit ref before abandoning its branch. The poisoned branch must never be merged into the recovery branch or main; transfer only explicitly audited byte-exact PASS sibling blobs and newly produced evidence for invalid slots.

For new anomaly records A005 and later, immutable retry evidence frontmatter keeps `experiment_id` equal to the base raw slot and sets `attempt_id` equal to the anomaly event's `raw_id`. A retry ID is never an `experiment_id`, and a missing or mismatched `attempt_id` is invalid. A001 through A004 remain compatible only as byte-exact legacy anchored evidence and may omit `attempt_id`.

## Required documentation reconciliation

Implementation must remove all contradictory operational instructions while preserving historical context:

- The original dialogue-test design must replace the rule that anomaly `retry_id` is `none` or a reference. It is literal `none` forever; the R ledger is the sole resolution truth.
- The attempt-identity implementation plan must mark its mutable retry-ID architecture, tests, and backfill instructions as superseded while retaining `attempt_id` and ordinal rules.
- The attempt-identity and resolution-event designs must reference Architecture v3 for Git anchoring, two-commit ordering, and timestamps.
- The protocol and dialogue execution Tasks 3 through 8 must require a Git worktree, both validation phases, the two batch commits, timestamp order, serialized index history, and exact record/link sets.
- The anomaly-index scaffold receives its one-time canonical correction to the exact shared LF-byte constant without changing the anchored header or legacy event rows. The protocol fixture and validator reference that same constant rather than duplicate its wording.
- Repository instructions must require the root `.gitattributes` LF rule, safe scoped renormalization with no evidence-blob rewrite, direct worktree/blob byte comparison, and the disposable `core.autocrlf=true` checkout proof before activation.

## Validation and mutation-test requirements

Implementation testing must cover at least:

- missing, unknown, or non-ancestor legacy anchor;
- missing root `.gitattributes`, absent `text`, wrong `eol`, `eol=crlf`, an over-narrow pattern that misses nested campaign files, a later or nested overriding rule, or an attribute commit that does not precede activation/evidence;
- unsafe renormalization that changes an existing campaign blob, stages a path outside `.gitattributes`, or silently rewrites evidence, plus safe renormalization that leaves all existing blobs unchanged;
- strict-UTF-8 failure, UTF-8 BOM, any CR byte, CRLF scaffold/event bytes, or a worktree file whose raw bytes differ from its Git blob despite clean porcelain status;
- a fresh disposable checkout with `core.autocrlf=true` that has wrong `git check-attr` output, filesystem/blob byte inequality, CR/BOM bytes, or dirty status, plus the passing deterministic checkout case;
- a post-anchor changed, changed-then-reverted, missing, deleted, renamed, or re-added legacy A001–A004 path, plus a changed legacy header or event row;
- a missing, duplicate, premature, or non-unique scaffold activation, an earlier post-anchor scaffold mutation, a scaffold byte/line-ending mismatch, or a post-activation scaffold change;
- a changed-then-reverted A or R record;
- record deletion and re-addition or rename, and a record/index row introduced in different commits;
- orphan, unindexed, duplicated, dangling, or noncanonical A/R files and links at an intermediate committed version as well as current state;
- duplicate, skipped, reordered, filename-mismatched, heading-mismatched, or record-mismatched A and R IDs;
- index row edit, removal, reorder, insertion, or non-row change after activation;
- divergent index-changing commits;
- S0 acceptance of a pending raw plus pending A record/row pairs, temporary unresolved dialogue anomalies, rejection of a pending file/row split, rejection of final audit, and rejection of any R against the uncommitted raw;
- S1 recognition after commit 1, mandatory pending R record/row pairs for every newly resolvable dialogue anomaly, rejection of a missing/partial pending R set, and rejection of final audit during the raw-commit-to-R gap;
- S2 acceptance only after commit 2 with exact resolution cardinality and clean anchored history;
- a zero-dialogue-anomaly/zero-R batch that passes final audit directly after commit 1 and rejects an empty commit 2;
- a provisional bad commit 1 that remains reachable, versus permitted pre-share replacement before any R exists;
- an R event that references an uncommitted raw;
- finalized-raw anchoring that ignores the legacy `5c73ad2` add/`f6b9aae` delete, plus post-finalized-add modification, intermediate change/revert, absence, delete, rename, or re-add;
- a coordinated raw and R rewrite;
- every timestamp inequality, including allowed equality;
- a dirty or untracked scoped worktree in final mode.

Existing attempt-identity, resolution-cardinality, raw-linkage, evidence, and campaign tests remain. Until the 24 live dialogues and downstream artifacts exist, the only expected test-level RED remains the live-campaign completeness assertion.

## Security and operational limitation

Architecture v3 proves integrity relative to the fixed legacy anchor and the post-anchor history currently reachable from `HEAD`. Git cannot reveal commits that an attacker has removed from every available reference. Therefore local validation alone cannot prove that a post-anchor history was never force-pushed or replaced.

For a non-adversarial local campaign, the fixed legacy anchor and reachable-history audit are sufficient. For adversarial or independently auditable publication, the final commit must also be retained by a protected remote, signed tag, CI attestation, or another external witness.
