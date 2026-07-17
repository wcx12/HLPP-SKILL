# Job-Choice Persuasion Attempt Identity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add first-class valid-run attempt identity while preserving the fixed 24 raw file slots and making anomaly resolution references exact.

**Architecture:** Valid raws declare `attempt_id` independently of their fixed `experiment_id`/filename. The validator derives the successful ordinal from contiguous failed dialogue anomalies, validates agent task paths against that ordinal, builds the only referenceable attempt-ID map from valid raws, and resolves anomaly `retry_id` values through that map.

**Tech Stack:** Python 3 standard library, `unittest`, Markdown protocol and campaign plan files, Git.

---

### Task 1: Specify the attempt identity behavior in tests

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Test: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add `attempt_id` to the valid fixture raw frontmatter**

Set initial fixtures to `attempt_id: <raw_id>` without changing filenames or `experiment_id`.

- [ ] **Step 2: Add the six required reference-model tests**

Cover initial success, successful retry resolution, wrong-base raw reference, nonexistent retry, unrelated valid attempt, and attempt-ID/agent-ordinal mismatch. Successful retry fixtures must keep the base raw filename while setting `attempt_id: <base>-retry-N`, task basenames `_retry_N`, and anomaly `retry_id` to that exact attempt ID.

- [ ] **Step 3: Run the focused tests and verify RED**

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

- [ ] **Step 1: Parse and validate raw `attempt_id`**

Add `attempt_id` to required frontmatter. Require the base/retry syntax and uniqueness, while retaining `experiment_id == file stem`.

- [ ] **Step 2: Derive successful ordinals after anomaly parsing**

For each base raw ID, count the contiguous failed dialogue ordinals. Expected valid attempt ID is the base when the count is zero, otherwise `<base>-retry-<count>`.

- [ ] **Step 3: Validate valid-run agent basenames from `attempt_id`**

Use `_attempt_1` for ordinal zero and `_retry_N` for retry ordinal N. Do not derive successful task names directly from anomaly membership or mutate the raw filename.

- [ ] **Step 4: Build the referenceable valid-attempt map**

Collect `attempt_id -> fixed raw_id` only from valid raws. Reject duplicate attempt IDs.

- [ ] **Step 5: Resolve anomaly `retry_id` through the map**

Allow `none` while unresolved. Otherwise require the exact same-base valid raw `attempt_id`; reject anomaly IDs, arbitrary raw IDs, nonexistent retries, and unrelated attempt IDs. Preserve `Planned retry ID` and `Planned retry evidence path` checks.

- [ ] **Step 6: Run the focused tests and verify GREEN**

Run the Task 1 command. Expected: all six tests pass.

### Task 3: Update protocol and execution instructions

**Files:**
- Modify: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md`

- [ ] **Step 1: Update the raw schema and attempt semantics**

Add required `attempt_id` to protocol frontmatter and explain fixed slot versus actual execution identity, contiguous failed ordinals, successful task basenames, and pre-spawn non-consumption.

- [ ] **Step 2: Update anomaly resolution semantics**

State that `retry_id` is `none` until resolution and afterward equals the same-base valid raw's exact `attempt_id`; only collected valid attempt IDs are referenceable.

- [ ] **Step 3: Update original plan Tasks 3–8**

For each run batch, require the fixed raw slot's `attempt_id`, derive it from failed dialogue attempts, match spawn task paths to its ordinal, and backfill anomaly `retry_id` only after a valid resolution exists. Keep planned retry fields unchanged.

### Task 4: Verify and commit

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md`

- [ ] **Step 1: Run focused tests**

Run the Task 1 command. Expected: six tests pass.

- [ ] **Step 2: Run the full validator suite**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test
```

Expected: every regression test passes except the known live-campaign completeness assertion while the 24 valid raw slots remain absent.

- [ ] **Step 3: Compile and inspect the diff**

```powershell
python -m py_compile tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git diff --check
git status --short
```

Expected: compilation and diff check succeed; only scoped files are modified.

- [ ] **Step 4: Commit the implementation**

```powershell
git add tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py evals/job-choice-persuasion-dialogue-test/protocol.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-attempt-identity.md
git commit -m "test: model dialogue attempt identity explicitly"
```
