# Job-Choice Persuasion Resolution Events Architecture Amendment

<!-- V3_SUPERSESSION_ALLOWLIST_START -->
## Architecture v3 supersession

The Git-history, evidence-lifetime, timestamp, and batch-state rules in [Job-Choice Persuasion Git-History Integrity Design](2026-07-17-job-choice-persuasion-git-history-integrity-design.md) supersede conflicting operational instructions below. Historical rationale remains for context, but active execution follows Architecture v3: A `retry_id` is literal `none` forever, and R events are the sole resolution truth. Because published Git history cannot reliably forbid force-push rewriting, operators must keep the branch unshared until validation succeeds and use a protected remote that rejects non-fast-forward updates before dialogue evidence is shared.
<!-- V3_SUPERSESSION_ALLOWLIST_END -->

## Status and scope

<!-- HISTORICAL_SUPERSEDED_START -->
This Architecture v2 amendment supersedes the original attempt-identity design only where that design used mutable anomaly `retry_id` values as resolution references. Fixed 24 raw slots, valid-raw `attempt_id`, agent-task ordinal rules, immutable historical evidence, and planned retry fields remain unchanged. This amendment does not create or rerun dialogues.
<!-- HISTORICAL_SUPERSEDED_END -->

## Alternatives considered

1. **Separate append-only resolution events (selected).** Immutable A events record failures; immutable R events record later resolutions. This preserves temporal facts and gives each ledger one responsibility.
2. **Append amendment rows to the anomaly index.** This keeps one index but overloads A-row types, complicates ordinal scans, and weakens the one-row/one-failure meaning.
3. **Derive resolution only from valid raws.** This minimizes storage but loses explicit anomaly-to-resolution attribution, resolution timestamps, and hashed append-only audit evidence.

## Immutable failure events

Every existing and future anomaly A row and record is immutable after append. The seven-column anomaly index remains append-only, and every A-row `retry_id` must be the literal `none`; any other value is invalid. The R ledger is the sole resolution truth.

Dialogue anomaly records keep their immutable `Planned retry ID` and `Planned retry evidence path`. These fields capture failure-time intent and do not claim that the planned attempt eventually succeeded. Existing A001–A004 remain byte-for-byte unchanged.

## Append-only resolution events

Resolution records live under `anomalies/resolutions/` and use monotonically assigned IDs such as `R001`.

Each `Rxxx.md` is an exact typed record with:

- Resolution ID
- Anomaly ID
- Base raw ID
- Valid attempt ID
- canonical repo-relative raw path `evals/job-choice-persuasion-dialogue-test/transcripts/raw/<base-raw-id>.md`
- SHA-256 of the current raw file bytes
- resolution timestamp

The exact record schema is:

```markdown
# R001

Event type: dialogue-attempt-resolution
Resolution ID: R001
Anomaly ID: A001
Base raw ID: P1-skill-R1
Valid attempt ID: P1-skill-R1-retry-2
Raw repo path: evals/job-choice-persuasion-dialogue-test/transcripts/raw/P1-skill-R1.md
Raw SHA-256: <64 lowercase hex>
Resolution timestamp: <ISO-8601 timestamp>
```

`anomalies/resolutions/index.md` is an append-only seven-column ledger:

```text
resolution_id / anomaly_id / base_raw_id / valid_attempt_id / timestamp / hash / link
```

The literal Markdown header is `| resolution_id | anomaly_id | base_raw_id | valid_attempt_id | timestamp | hash | link |`. The index timestamp equals the record's resolution timestamp, the link resolves within `anomalies/resolutions/`, and the index hash equals the linked R-record bytes. Resolution IDs use unique contiguous append order `R001..RNNN`, and each dialogue anomaly ID occurs at most once in this index.

## Resolution invariants

The validator evaluates resolution cardinality against the current fixed raw slots:

- A dialogue anomaly has zero resolution events while no same-base valid raw exists.
- Once a same-base valid raw exists, that dialogue anomaly has exactly one resolution event.
- Multiple failed dialogue anomalies for one base may each resolve to the same final valid attempt.
- Pre-spawn anomalies never receive resolution events because they do not represent a consumed dialogue attempt.

Every resolution event must reference an existing dialogue anomaly, match its base raw ID, equal the same-base valid raw's exact `attempt_id`, use the canonical raw repository path, and match both the current raw path and current raw byte SHA-256. Orphan, duplicate, premature, pre-spawn, unrelated-base, nonexistent-attempt, noncanonical-path, stale-record-hash, and stale-raw-hash resolutions are invalid.

Root appends R events only after the same-base valid raw is finalized and byte-stable. A raw referenced by an R event is immutable; changing it makes the campaign invalid rather than authorizing an R-row rewrite or replacement.

## Pre-spawn ordinal identity

Anomaly rows are processed in append order per base. The current unconsumed dialogue ordinal starts at zero.

- Canonical ordinal 0 spelling is the base raw ID.
- Canonical ordinal N spelling for N greater than zero is `<base-raw-id>-retry-N`.
- A dialogue anomaly must use the current spelling and then consumes that ordinal.
- A pre-spawn anomaly must use the same current spelling but consumes nothing.

Therefore multiple pre-spawn failures may repeat the current spelling until a dialogue attempt consumes it. After one dialogue failure, a pre-spawn failure for that base must use `retry-1`; it cannot revert to the base spelling or skip to another ordinal.

## Validation order

1. Parse immutable A events in append order, require `retry_id: none`, and validate dialogue/pre-spawn canonical ordinal spelling and consumption.
2. Parse fixed valid raws and validate their first-class attempt identity and task ordinal.
3. Parse and hash-check the append-only R index and exact R records.
4. Enforce zero-or-exactly-one resolution cardinality for every dialogue anomaly based on same-base raw existence.
5. Cross-check every R event against its A event and the current valid raw path, attempt ID, and bytes.

## Later test scope

The implementation plan will include RED/GREEN cases for immutable A rows, exact-one resolution cardinality, two failures sharing one final valid attempt, orphan/duplicate/premature resolutions, wrong base/attempt/path/hash linkage, and pre-spawn canonical spelling with non-consumption. A001–A004 and all dialogue artifacts remain untouched during design and implementation planning.
