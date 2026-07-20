# Job-Choice Persuasion Resolution Events Implementation Plan

<!-- V3_SUPERSESSION_ALLOWLIST_START -->
## Architecture v3 supersession

The Git-history, evidence-lifetime, timestamp, and batch-state rules in [Job-Choice Persuasion Git-History Integrity Design](../specs/2026-07-17-job-choice-persuasion-git-history-integrity-design.md) supersede conflicting operational instructions below. Historical rationale remains for context, but active execution follows Architecture v3: A `retry_id` is literal `none` forever, and R events are the sole resolution truth. Because published Git history cannot reliably forbid force-push rewriting, operators must keep the branch unshared until validation succeeds and use a protected remote that rejects non-fast-forward updates before dialogue evidence is shared.
<!-- V3_SUPERSESSION_ALLOWLIST_END -->

<!-- HISTORICAL_SUPERSEDED_START -->

> Historical record only — superseded and non-executable. The material below preserves Architecture v2 rationale; it is not an active worker plan.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace mutable anomaly resolution references with a separate append-only R-event ledger and enforce canonical non-consuming pre-spawn attempt identity.

**Architecture:** Existing A rows and records remain immutable failure facts whose `retry_id` is always `none`. A new append-only `anomalies/resolutions/index.md` hashes exact R records that link each resolved dialogue anomaly to the finalized same-base valid raw attempt and bytes. Anomaly rows are scanned in order with a per-base dialogue ordinal; pre-spawn events use but do not consume the current ordinal.

**Tech Stack:** Python 3 standard library, `unittest`, Markdown, SHA-256, Git.

---

## File responsibilities

| File | Responsibility |
|---|---|
| `tests/validate_job_choice_dialogue_test.py` | Parse and validate immutable A events, pre-spawn ordinals, R-event schema/index/cardinality, and raw linkage |
| `tests/test_validate_job_choice_dialogue_test.py` | Build valid A/R fixtures and exercise positive and mutation cases |
| `evals/job-choice-persuasion-dialogue-test/protocol.md` | Freeze A immutability, exact R schemas, resolution cardinality, and pre-spawn ordinal rules |
| `evals/job-choice-persuasion-dialogue-test/anomalies/resolutions/index.md` | Empty append-only resolution ledger for the currently unresolved campaign |
| `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md` | Instruct Tasks 3–8 to append R events after finalized retry success without changing A rows |

### Task 1: Freeze A rows and canonicalize pre-spawn identity

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Modify: `tests/validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add failing A-row and pre-spawn tests**

Add these test methods to `JobChoiceDialogueCampaignValidatorTests`:

```python
def test_anomaly_retry_id_is_always_literal_none(self) -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        campaign = build_valid_fixture(Path(temporary_directory))
        add_valid_anomaly(campaign)
        index_path = campaign / "anomalies" / "index.md"
        index_path.write_text(
            index_path.read_text(encoding="utf-8").replace(
                "| none |", "| P1-skill-R1-retry-1 |", 1
            ),
            encoding="utf-8",
        )
        self.assertIn("anomaly A001 retry_id must be literal none", validate_campaign(campaign))

def test_pre_spawn_uses_current_unconsumed_dialogue_ordinal(self) -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        campaign = build_valid_fixture(Path(temporary_directory))
        set_mixed_anomaly_sequence(
            campaign,
            (
                ("pre-spawn-infrastructure", "P1-skill-R1"),
                ("pre-spawn-infrastructure", "P1-skill-R1"),
                ("dialogue-attempt", "P1-skill-R1"),
                ("pre-spawn-infrastructure", "P1-skill-R1-retry-1"),
            ),
        )
        self.assertNotIn("anomaly attempt identity is not the current dialogue ordinal", validate_campaign(campaign))

def test_pre_spawn_rejects_stale_or_skipped_ordinal_spelling(self) -> None:
    for wrong_raw_id in ("P1-skill-R1", "P1-skill-R1-retry-2"):
        with self.subTest(wrong_raw_id=wrong_raw_id):
            with tempfile.TemporaryDirectory() as temporary_directory:
                campaign = build_valid_fixture(Path(temporary_directory))
                set_mixed_anomaly_sequence(
                    campaign,
                    (
                        ("dialogue-attempt", "P1-skill-R1"),
                        ("pre-spawn-infrastructure", wrong_raw_id),
                    ),
                )
                self.assertIn("A002 anomaly attempt identity is not the current dialogue ordinal: P1-skill-R1-retry-1", validate_campaign(campaign))
```

Implement `set_mixed_anomaly_sequence()` by extracting the repository setup, evidence commit, record hashing, and ordered row writing already used by `set_dialogue_anomaly_ordinals()`. Its event loop takes `(attempt_type, raw_id)` pairs: the `dialogue-attempt` branch emits the existing full evidence-backed schema, while the `pre-spawn-infrastructure` branch emits the validator's exact pre-spawn schema with no agent IDs or evidence fields. Both branches write the supplied `raw_id`; every row writes `retry_id` as `none`.

- [ ] **Step 2: Run the three tests and verify RED**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_anomaly_retry_id_is_always_literal_none `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_pre_spawn_uses_current_unconsumed_dialogue_ordinal `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_pre_spawn_rejects_stale_or_skipped_ordinal_spelling
```

Expected: failures because non-`none` retry IDs are still treated as references and pre-spawn raw IDs are not checked against the current unconsumed dialogue ordinal.

- [ ] **Step 3: Implement the ordered A-event scan**

In `validate_campaign()`, remove all anomaly `retry_id` lookup against valid raw attempt IDs. Require `retry_id == "none"`. While processing validated linked records in index order, keep `next_dialogue_ordinal: dict[str, int]`. For every A row:

```python
current_ordinal = next_dialogue_ordinal.get(base_raw_id, 0)
expected_event_raw_id = (
    base_raw_id
    if current_ordinal == 0
    else f"{base_raw_id}-retry-{current_ordinal}"
)
if raw_id != expected_event_raw_id:
    failures.append(
        f"{anomaly_id} anomaly attempt identity is not the current dialogue ordinal: "
        f"{expected_event_raw_id}"
    )
if attempt_types[0] == "dialogue-attempt":
    next_dialogue_ordinal[base_raw_id] = current_ordinal + 1
```

Pre-spawn rows do not update the dictionary. Preserve the existing exact pre-spawn record schema and dialogue evidence checks.

- [ ] **Step 4: Run the three tests and verify GREEN**

Run the Step 2 command. Expected: all three pass.

- [ ] **Step 5: Commit Task 1**

```powershell
git add tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py
git commit -m "test: freeze anomaly rows and pre-spawn ordinals"
```

### Task 2: Add append-only resolution fixtures and cardinality tests

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Modify: `tests/validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add an exact R-event fixture helper**

Add this helper, calculating hashes from bytes rather than hard-coding them:

```python
def add_resolution_event(
    campaign: Path,
    resolution_id: str,
    anomaly_id: str,
    base_raw_id: str,
    valid_attempt_id: str,
    timestamp: str,
) -> Path:
    resolution_directory = campaign / "anomalies" / "resolutions"
    resolution_directory.mkdir(parents=True, exist_ok=True)
    raw_path = campaign / "transcripts" / "raw" / f"{base_raw_id}.md"
    repo_path = (
        "evals/job-choice-persuasion-dialogue-test/transcripts/raw/"
        f"{base_raw_id}.md"
    )
    record_path = resolution_directory / f"{resolution_id}.md"
    record_path.write_text(
        f"# {resolution_id}\n\n"
        "Event type: dialogue-attempt-resolution\n"
        f"Resolution ID: {resolution_id}\n"
        f"Anomaly ID: {anomaly_id}\n"
        f"Base raw ID: {base_raw_id}\n"
        f"Valid attempt ID: {valid_attempt_id}\n"
        f"Raw repo path: {repo_path}\n"
        f"Raw SHA-256: {hashlib.sha256(raw_path.read_bytes()).hexdigest()}\n"
        f"Resolution timestamp: {timestamp}\n",
        encoding="utf-8",
        newline="\n",
    )
    return record_path
```

Add `write_resolution_index(campaign, rows)` to emit the exact seven-column header and calculate each linked record hash.

```python
def write_resolution_index(campaign: Path, record_paths: tuple[Path, ...]) -> None:
    rows: list[str] = []
    for record_path in record_paths:
        record = record_path.read_text(encoding="utf-8")
        resolution_id = re.search(r"(?m)^Resolution ID: (R\d{3})$", record).group(1)
        anomaly_id = re.search(r"(?m)^Anomaly ID: (A\d{3})$", record).group(1)
        base_raw_id = re.search(r"(?m)^Base raw ID: (\S+)$", record).group(1)
        attempt_id = re.search(r"(?m)^Valid attempt ID: (\S+)$", record).group(1)
        timestamp = re.search(r"(?m)^Resolution timestamp: (\S+)$", record).group(1)
        digest = hashlib.sha256(record_path.read_bytes()).hexdigest()
        rows.append(
            f"| {resolution_id} | {anomaly_id} | {base_raw_id} | "
            f"{attempt_id} | {timestamp} | {digest} | "
            f"[record]({record_path.name}) |"
        )
    (campaign / "anomalies" / "resolutions" / "index.md").write_text(
        "# Resolution events index\n\n"
        "| resolution_id | anomaly_id | base_raw_id | valid_attempt_id | "
        "timestamp | hash | link |\n"
        "|---|---|---|---|---|---|---|\n"
        + "\n".join(rows)
        + ("\n" if rows else ""),
        encoding="utf-8",
        newline="\n",
    )
```

- [ ] **Step 2: Add failing cardinality and sharing tests**

Add tests with these exact assertions:

```python
def test_dialogue_anomaly_requires_one_resolution_after_valid_raw_exists(self) -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        campaign = build_valid_fixture(Path(temporary_directory))
        add_valid_anomaly(campaign, resolved=False)
        self.assertIn("dialogue anomaly A001 requires exactly one resolution event", validate_campaign(campaign))

def test_two_dialogue_failures_can_share_one_final_valid_attempt(self) -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        campaign = build_valid_fixture(Path(temporary_directory))
        set_dialogue_anomaly_ordinals(campaign, "P1-skill-R1", (0, 1), resolved=False)
        set_valid_raw_attempt(campaign, "P1-skill-R1", 2)
        first = add_resolution_event(campaign, "R001", "A001", "P1-skill-R1", "P1-skill-R1-retry-2", "2026-07-17T14:01:00+08:00")
        second = add_resolution_event(campaign, "R002", "A002", "P1-skill-R1", "P1-skill-R1-retry-2", "2026-07-17T14:02:00+08:00")
        write_resolution_index(campaign, (first, second))
        self.assertEqual([], validate_campaign(campaign))

def test_unresolved_dialogue_anomaly_has_no_premature_resolution(self) -> None:
    with tempfile.TemporaryDirectory() as temporary_directory:
        campaign = build_valid_fixture(Path(temporary_directory))
        add_valid_anomaly(campaign, resolved=False)
        record = add_resolution_event(campaign, "R001", "A001", "P1-skill-R1", "P1-skill-R1-retry-1", "2026-07-17T14:01:00+08:00")
        (campaign / "transcripts" / "raw" / "P1-skill-R1.md").unlink()
        write_resolution_index(campaign, (record,))
        self.assertIn("resolution R001 is premature without same-base valid raw", validate_campaign(campaign))
```

Also add independent duplicate-anomaly, orphan-anomaly, and pre-spawn-target mutations, asserting respectively `duplicate resolution for anomaly A001`, `resolution R001 references missing dialogue anomaly`, and `resolution R001 cannot target pre-spawn anomaly`.

- [ ] **Step 3: Run cardinality tests and verify RED**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_dialogue_anomaly_requires_one_resolution_after_valid_raw_exists `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_two_dialogue_failures_can_share_one_final_valid_attempt `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_unresolved_dialogue_anomaly_has_no_premature_resolution
```

Expected: failures because the R ledger is not parsed and missing resolution cardinality is not enforced.

- [ ] **Step 4: Implement exact R-index and record parsing**

Require `anomalies/resolutions/index.md` and parse only rows matching:

```python
RESOLUTION_HEADER = (
    "| resolution_id | anomaly_id | base_raw_id | valid_attempt_id | "
    "timestamp | hash | link |"
)
RESOLUTION_ID_PATTERN = re.compile(r"R\d{3}")
```

Resolve links inside `anomalies/resolutions/`, verify linked record SHA-256, require contiguous IDs `R001..RNNN`, and full-match this exact record shape:

```python
rf"# {resolution_id}\n\n"
r"Event type: dialogue-attempt-resolution\n"
rf"Resolution ID: {resolution_id}\n"
rf"Anomaly ID: {anomaly_id}\n"
rf"Base raw ID: {base_raw_id}\n"
rf"Valid attempt ID: {valid_attempt_id}\n"
rf"Raw repo path: {re.escape(raw_repo_path)}\n"
rf"Raw SHA-256: {raw_sha256}\n"
rf"Resolution timestamp: {re.escape(timestamp)}\n\Z"
```

Build `resolutions_by_anomaly`. Dialogue anomalies with a same-base raw path require one entry; those without a same-base raw require zero. Pre-spawn anomaly IDs are not legal keys.

- [ ] **Step 5: Run cardinality tests and verify GREEN**

Run the Step 3 command plus the duplicate/orphan/pre-spawn tests. Expected: all pass.

- [ ] **Step 6: Migrate existing anomaly fixtures to the new source of truth**

Delete `set_anomaly_retry_resolution()`. Replace its callers with `add_resolution_event()` plus `write_resolution_index()`, and rewrite the former retry-ID acceptance/rejection tests as R-event linkage tests. Keep non-`none` anomaly-index values only in the single literal-`none` rejection test. Make `build_valid_fixture()` create the empty resolution index; make dialogue-anomaly helpers append matching R events by default when the same-base valid raw exists, with `resolved=False` available only to tests for missing or premature resolution. Pre-spawn helpers never append R events.

Run the full suite once here. Expected: no legacy fixture relies on mutable A-row `retry_id` semantics.

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test
```

- [ ] **Step 7: Commit Task 2**

```powershell
git add tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py
git commit -m "test: add append-only dialogue resolution events"
```

### Task 3: Enforce resolution linkage to finalized raw bytes

**Files:**
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Modify: `tests/validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add independent linkage mutation tests**

Starting from a valid A001/R001 retry fixture, mutate one field at a time and recalculate the R-record/index hash except when testing record-hash mismatch:

| Mutation | Expected failure |
|---|---|
| `Base raw ID: P5-baseline-R1` | `resolution R001 base raw ID mismatch` |
| `Valid attempt ID: P1-skill-R1-retry-9` | `resolution R001 valid attempt ID mismatch` |
| raw path ending in `P5-baseline-R1.md` | `resolution R001 raw repo path mismatch` |
| raw SHA-256 set to 64 zeroes | `resolution R001 raw SHA-256 mismatch` |
| index timestamp differs from record | `resolution R001 timestamp mismatch` |
| index hash set to 64 zeroes | `resolution R001 record hash mismatch` |
| modify referenced raw after R append | `resolution R001 raw SHA-256 mismatch` |

- [ ] **Step 2: Run linkage tests and verify RED**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_resolution_event_requires_exact_finalized_raw_linkage
```

Expected: subtest failures because field-level raw linkage is not yet enforced.

- [ ] **Step 3: Implement field-level cross-checks**

For each parsed R event, derive the canonical raw path from its base, require that path to exist in the fixed raw slots, and compare:

```python
expected_raw_repo_path = (
    "evals/job-choice-persuasion-dialogue-test/transcripts/raw/"
    f"{base_raw_id}.md"
)
expected_attempt_id = raw_attempt_ids[base_raw_id]
expected_raw_sha256 = hashlib.sha256(raw_paths[base_raw_id].read_bytes()).hexdigest()
```

The R base must equal the linked dialogue anomaly base, `valid_attempt_id` must equal `expected_attempt_id`, record/index timestamps must match, and both record hash and raw byte hash must match independently.

- [ ] **Step 4: Run linkage tests and verify GREEN**

Run the Step 2 command. Expected: all mutation subtests pass.

- [ ] **Step 5: Commit Task 3**

```powershell
git add tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py
git commit -m "test: bind resolutions to finalized raw bytes"
```

### Task 4: Freeze protocol and batch instructions

**Files:**
- Modify: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Create: `evals/job-choice-persuasion-dialogue-test/anomalies/resolutions/index.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`
- Modify: `tests/validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Update the protocol**

Replace mutable anomaly resolution language with these invariants:

```text
Every anomaly-index retry_id is literal none. Failure A rows and records never change.
Resolution truth exists only in anomalies/resolutions/index.md and exact R records.
Each dialogue anomaly has zero R rows before a same-base valid raw and exactly one afterward.
Pre-spawn rows use the current dialogue ordinal spelling but do not consume it and never receive R rows.
```

Include the exact R record and seven-column index schemas from the approved amendment.

- [ ] **Step 2: Create the empty live resolution index**

Create exactly:

```markdown
# Resolution events index

| resolution_id | anomaly_id | base_raw_id | valid_attempt_id | timestamp | hash | link |
|---|---|---|---|---|---|---|
```

A001–A004 remain unchanged and have no R rows because their same-base valid raws do not exist.

- [ ] **Step 3: Update original plan Tasks 3–8**

> Historical Architecture v2 batching instruction (superseded; do not execute): after a valid raw is finalized, append R events and add them to the batch staging list. Architecture v3 retains immutable A rows with `retry_id: none` and the R schema, but requires commit 1 to anchor raw/A evidence before the exact R set is created and committed separately as commit 2.

- [ ] **Step 4: Update protocol fixture markers**

Add required protocol phrases for literal-none A rows, separate append-only resolution events, exact-one cardinality, finalized raw byte hashing, and pre-spawn non-consumption. Update `build_valid_fixture()` to create an empty resolution index before tests add R rows.

- [ ] **Step 5: Run protocol and live-campaign checks**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_requires_exact_stall_and_audit_contract `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_valid_fixture_passes
python -c "from tests.validate_job_choice_dialogue_test import CAMPAIGN,validate_campaign; print('\n'.join(x for x in validate_campaign(CAMPAIGN) if 'resolution' in x.lower() or 'anomaly' in x.lower()))"
```

Expected: focused tests pass; live campaign prints no anomaly/resolution failures while the 24 raw slots remain absent.

- [ ] **Step 6: Commit Task 4**

```powershell
git add evals/job-choice-persuasion-dialogue-test/protocol.md evals/job-choice-persuasion-dialogue-test/anomalies/resolutions/index.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py
git commit -m "docs: freeze append-only resolution workflow"
```

### Task 5: Full verification and handoff

**Files:**
- Verify only: all files changed in Tasks 1–4

- [ ] **Step 1: Prove A001–A004 are unchanged**

```powershell
git diff 0d2efed -- evals/job-choice-persuasion-dialogue-test/anomalies/A001.md evals/job-choice-persuasion-dialogue-test/anomalies/A002.md evals/job-choice-persuasion-dialogue-test/anomalies/A003.md evals/job-choice-persuasion-dialogue-test/anomalies/A004.md evals/job-choice-persuasion-dialogue-test/anomalies/index.md
```

Expected: no output.

- [ ] **Step 2: Run all new focused tests**

Run the Task 1 Step 2, Task 2 Step 3, and Task 3 Step 2 commands. Expected: all pass.

- [ ] **Step 3: Run the full validator suite**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test
```

Expected: every regression test passes. The live-campaign test itself continues to assert only the known 24 missing raw-slot failures and no anomaly/resolution failures.

- [ ] **Step 4: Compile and inspect**

```powershell
python -m py_compile tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git diff --check
git status --short
```

Expected: compilation and diff check succeed; status contains only the planned implementation files.

- [ ] **Step 5: Commit any final scoped corrections**

If Step 4 reveals a scoped correction, apply it with TDD and commit only the files changed by that correction:

```powershell
git add tests/test_validate_job_choice_dialogue_test.py tests/validate_job_choice_dialogue_test.py evals/job-choice-persuasion-dialogue-test/protocol.md evals/job-choice-persuasion-dialogue-test/anomalies/resolutions/index.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md
git commit -m "test: finalize append-only resolution validation"
```

<!-- HISTORICAL_SUPERSEDED_END -->
