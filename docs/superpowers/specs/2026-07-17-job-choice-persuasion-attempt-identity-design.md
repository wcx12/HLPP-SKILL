# Job-Choice Persuasion Attempt Identity Design

<!-- V3_SUPERSESSION_ALLOWLIST_START -->
## Architecture v3 supersession

The Git-history, evidence-lifetime, timestamp, and batch-state rules in [Job-Choice Persuasion Git-History Integrity Design](2026-07-17-job-choice-persuasion-git-history-integrity-design.md) supersede conflicting operational instructions below. Historical rationale remains for context, but active execution follows Architecture v3: A `retry_id` is literal `none` forever, and R events are the sole resolution truth. Because published Git history cannot reliably forbid force-push rewriting, operators must keep the branch unshared until validation succeeds and use a protected remote that rejects non-fast-forward updates before dialogue evidence is shared.
<!-- V3_SUPERSESSION_ALLOWLIST_END -->

## Purpose

Keep the campaign's 24 valid raw file slots stable while representing the actual dialogue attempt that produced each valid result. This removes the ambiguity between a fixed experiment slot and an initial or retried execution.

## Identity model

Each valid raw file keeps its existing filename, `experiment_id`, persona, arm, and repeat. It adds one required frontmatter field, `attempt_id`.

- Initial success: `attempt_id` equals the base raw ID, for example `P1-skill-R1`.
- Successful retry N: `attempt_id` equals `<base-raw-id>-retry-N`, for example `P1-skill-R1-retry-2`.
- Failed dialogue attempts for a base must remain unique and contiguous in anomaly-index order as ordinals `0..N-1`. The valid raw's successful ordinal is therefore exactly N.
- Pre-spawn infrastructure anomalies do not consume a dialogue attempt ordinal. If the first dialogue attempt later succeeds, its `attempt_id` remains the base raw ID.

The two valid-run Actual Agent ID task basenames are derived from `attempt_id`: ordinal 0 uses `_attempt_1`; ordinal N uses `_retry_N`. The valid raw filename never changes.

## Resolution references

This section is superseded by [Job-Choice Persuasion Resolution Events Architecture Amendment](2026-07-17-job-choice-persuasion-resolution-events-design.md). Anomaly A rows and records never change, every A-row `retry_id` remains literal `none`, and separate append-only R events are the sole resolution truth.

The anomaly record's `Planned retry ID` and `Planned retry evidence path` remain the immediate next ordinal for that failed attempt. They describe the next planned execution and are independent of the eventual resolution reference.

## Validation flow

1. Parse the fixed 24 raw slots and require one valid `attempt_id` per raw.
2. Parse dialogue anomaly ordinals and require a contiguous `0..N-1` sequence per base.
3. Derive the expected successful attempt ID for each raw from N and compare it to frontmatter.
4. Validate successful agent task basenames against the derived ordinal.
5. Build the unique valid-attempt reference map.
6. Validate append-only R events against immutable A events and the same-base valid raw's exact attempt ID, path, and bytes.

## Documentation and tests

The protocol raw schema and implementation-plan Tasks 3–8 require `attempt_id`. Architecture v2 tests and instructions use separate append-only resolution events rather than mutating anomaly `retry_id`. Existing A001–A004 remain unresolved with `retry_id: none`. No dialogue is rerun as part of this change.
