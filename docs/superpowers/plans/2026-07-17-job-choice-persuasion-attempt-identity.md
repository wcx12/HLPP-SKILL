# Job-Choice Persuasion Attempt Identity Implementation Plan

<!-- V3_SUPERSESSION_ALLOWLIST_START -->
## Architecture v3 supersession

The Git-history, evidence-lifetime, timestamp, and batch-state rules in [Job-Choice Persuasion Git-History Integrity Design](../specs/2026-07-17-job-choice-persuasion-git-history-integrity-design.md) supersede conflicting operational instructions below. The historical mutable retry-reference architecture and its fixtures, tests, protocol mutation, and backfill steps must not be executed; only its fixed `attempt_id`, ordinal, and planned-retry concepts remain applicable. Historical rationale remains for context, but active execution follows Architecture v3: A `retry_id` is literal `none` forever, and R events are the sole resolution truth. Because published Git history cannot reliably forbid force-push rewriting, operators must keep the branch unshared until validation succeeds and use a protected remote that rejects non-fast-forward updates before dialogue evidence is shared.
<!-- V3_SUPERSESSION_ALLOWLIST_END -->

<!-- HISTORICAL_SUPERSEDED_START -->

> Historical record only — superseded and non-executable. The material below preserves the rationale and commands of the abandoned mutable-A design. It is not a worker plan, must not be tracked as work, and must not be executed.

**Goal:** Add first-class valid-run attempt identity while preserving the fixed 24 raw file slots and making anomaly resolution references exact.

**Architecture:** Valid raws declare `attempt_id` independently of their fixed `experiment_id`/filename. The validator derives the successful ordinal from contiguous failed dialogue anomalies, validates agent task paths against that ordinal, builds the only referenceable attempt-ID map from valid raws, and resolves anomaly `retry_id` values through that map.

**Tech Stack:** Python 3 standard library, `unittest`, Markdown protocol and campaign plan files, Git.

---

### Task 1: Specify the attempt identity behavior in tests

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Test: `tests/test_validate_job_choice_dialogue_test.py`

- Historical step — **Step 1: Add `attempt_id` to the valid fixture raw frontmatter**

Set initial fixtures to `attempt_id: <raw_id>` without changing filenames or `experiment_id`.

- Historical step — **Step 2: Add the six required reference-model tests**

Cover initial success, successful retry resolution, wrong-base raw reference, nonexistent retry, unrelated valid attempt, and attempt-ID/agent-ordinal mismatch. Successful retry fixtures must keep the base raw filename while setting `attempt_id: <base>-retry-N`, task basenames `_retry_N`, and anomaly `retry_id` to that exact attempt ID.

- Historical step — **Step 3: Run the focused tests and verify RED**

Run:

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_initial_success_attempt_id_is_the_referenceable_base_id `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_successful_retry_attempt_id_resolves_same_base_anomalies `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_anomaly_retry_id_rejects_wrong_base_raw_reference `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_anomaly_retry_id_rejects_nonexistent_retry `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_anomaly_retry_id_rejects_unrelated_valid_attempt `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_attempt_id_and_agent_ordinal_must_match
```

Expected: failures showing `attempt_id` is not required/validated and retry references are not resolved through valid attempt IDs.

### Task 2: Implement first-class valid attempt identity

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Test: `tests/test_validate_job_choice_dialogue_test.py`

- Historical step — **Step 1: Parse and validate raw `attempt_id`**

Add `attempt_id` to required frontmatter. Require the base/retry syntax and uniqueness, while retaining `experiment_id == file stem`.

- Historical step — **Step 2: Derive successful ordinals after anomaly parsing**

For each base raw ID, count the contiguous failed dialogue ordinals. Expected valid attempt ID is the base when the count is zero, otherwise `<base>-retry-<count>`.

- Historical step — **Step 3: Validate valid-run agent basenames from `attempt_id`**

Use `_attempt_1` for ordinal zero and `_retry_N` for retry ordinal N. Do not derive successful task names directly from anomaly membership or mutate the raw filename.

- Historical step — **Step 4: Build the referenceable valid-attempt map**

Collect `attempt_id -> fixed raw_id` only from valid raws. Reject duplicate attempt IDs.

- Historical step — **Step 5: Resolve anomaly `retry_id` through the map**

Allow `none` while unresolved. Otherwise require the exact same-base valid raw `attempt_id`; reject anomaly IDs, arbitrary raw IDs, nonexistent retries, and unrelated attempt IDs. Preserve `Planned retry ID` and `Planned retry evidence path` checks.

- Historical step — **Step 6: Run the focused tests and verify GREEN**

Run the Task 1 command. Expected: all six tests pass.

### Task 3: Update protocol and execution instructions

**Files:**
- Modify: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md`

- Historical step — **Step 1: Update the raw schema and attempt semantics**

Add required `attempt_id` to protocol frontmatter and explain fixed slot versus actual execution identity, contiguous failed ordinals, successful task basenames, and pre-spawn non-consumption.

- Historical step — **Step 2: Update anomaly resolution semantics**

> Historical pre-v3 instruction (superseded; do not execute): state that `retry_id` is `none` until resolution and afterward equals the same-base valid raw's exact `attempt_id`; only collected valid attempt IDs are referenceable.

- Historical step — **Step 3: Update original plan Tasks 3–8**

> Historical pre-v3 instruction (superseded; do not execute): for each run batch, derive the fixed raw slot's `attempt_id` and backfill anomaly `retry_id` after a valid resolution. Architecture v3 retains the fixed attempt identity and planned retry fields but forbids the backfill.

### Task 4: Verify and commit

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md`

- Historical step — **Step 1: Run focused tests**

Run the Task 1 command. Expected: six tests pass.

- Historical step — **Step 2: Run the full validator suite**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test
```

Expected: every regression test passes except the known live-campaign completeness assertion while the 24 valid raw slots remain absent.

- Historical step — **Step 3: Compile and inspect the diff**

```powershell
python -m py_compile tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git diff --check
git status --short
```

Expected: compilation and diff check succeed; only scoped files are modified.

- Historical step — **Step 4: Commit the implementation**

```powershell
git add tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py evals/job-choice-persuasion-dialogue-test/protocol.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-attempt-identity.md
git commit -m "test: model dialogue attempt identity explicitly"
```

<!-- HISTORICAL_SUPERSEDED_END -->
