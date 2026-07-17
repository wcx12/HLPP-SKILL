# Job-Choice Persuasion Attempt Identity Design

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

The validator builds a first-class map from every valid raw `attempt_id` to its fixed raw slot. These valid attempt IDs are the only entities that an anomaly may reference as a completed resolution.

An anomaly index `retry_id` remains `none` while unresolved. After a valid same-base resolution exists, a non-`none` `retry_id` must exactly equal that valid raw's `attempt_id`. An existing raw ID, anomaly ID, or another base's attempt ID is not sufficient. Missing or unrelated IDs are invalid.

The anomaly record's `Planned retry ID` and `Planned retry evidence path` remain the immediate next ordinal for that failed attempt. They describe the next planned execution and are independent of the eventual resolution reference.

## Validation flow

1. Parse the fixed 24 raw slots and require one valid `attempt_id` per raw.
2. Parse dialogue anomaly ordinals and require a contiguous `0..N-1` sequence per base.
3. Derive the expected successful attempt ID for each raw from N and compare it to frontmatter.
4. Validate successful agent task basenames against the derived ordinal.
5. Build the unique valid-attempt reference map.
6. Validate each non-`none` anomaly `retry_id` against the same-base valid raw's exact `attempt_id`; reject missing, unrelated, and arbitrary existing entities.

## Documentation and tests

The protocol raw schema and implementation-plan Tasks 3–8 will require `attempt_id` and explain resolution references. Tests cover initial success, successful retry resolution, wrong-base raw references, nonexistent retry IDs, unrelated attempt IDs, and attempt-ID/agent-ordinal mismatch. Existing A001–A004 remain unresolved with `retry_id: none`. No dialogue is rerun as part of this change.
