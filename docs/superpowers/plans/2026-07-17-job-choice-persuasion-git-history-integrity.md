# Job-Choice Persuasion Git-History Integrity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enforce Git-anchored, Windows-stable, append-only integrity for campaign anomaly records, resolution records, finalized raws, and their two ledgers before live dialogue execution resumes.

**Architecture:** A repository-root LF attribute commit is the prerequisite for all Architecture v3 evidence. A focused Git-history module exposes exact blob, ancestry, first-add, timestamp, attribute, and worktree-byte queries to the campaign validator. The validator applies the fixed `b1eeb5485773256bf9fae31b7235c28df15bc481` trust root, immutable record/index histories, finalized-raw lifetimes, strict timestamp ordering, and explicit S0/S1/S2 validation phases.

**Tech Stack:** Python 3 standard library, `unittest`, Git plumbing commands, PowerShell, Markdown, SHA-256.

---

## Approved design

Implement only the behavior frozen in:

`docs/superpowers/specs/2026-07-17-job-choice-persuasion-git-history-integrity-design.md`

Do not create or rerun dialogue agents while executing this plan. The only expected test-level RED after the implementation is complete is `test_current_live_campaign_is_complete`, until the 24 live runs and downstream artifacts exist.

## File responsibilities

| File | Responsibility |
|---|---|
| `.gitattributes` | Force every campaign artifact to checkout as LF text on Windows and other platforms |
| `tests/dialogue_git_history.py` | Focused Git/worktree query layer; no campaign schema policy |
| `tests/verify_dialogue_checkout_bytes.py` | Verify effective attributes, strict UTF-8/no-BOM/no-CR bytes, blob equality, and clean disposable checkout |
| `tests/test_dialogue_git_history.py` | Unit tests against disposable Git repositories for history and checkout helpers |
| `tests/validate_job_choice_dialogue_test.py` | Campaign-specific Architecture v3 invariants and S0/S1/S2 classification |
| `tests/test_validate_job_choice_dialogue_test.py` | Synthetic campaign histories and mutation tests |
| `evals/job-choice-persuasion-dialogue-test/anomalies/index.md` | Canonical activated A-event scaffold plus immutable rows |
| `evals/job-choice-persuasion-dialogue-test/protocol.md` | Exact scaffold fixture and operator-facing v3 protocol |
| `docs/superpowers/specs/2026-07-17-job-choice-persuasion-dialogue-test-design.md` | Correct original mutable-`retry_id` wording |
| `docs/superpowers/specs/2026-07-17-job-choice-persuasion-attempt-identity-design.md` | Point Git anchoring and commit order to Architecture v3 |
| `docs/superpowers/specs/2026-07-17-job-choice-persuasion-resolution-events-design.md` | Point R immutability and timing to Architecture v3 |
| `docs/superpowers/plans/2026-07-17-job-choice-persuasion-attempt-identity.md` | Mark mutable retry-reference tasks superseded |
| `docs/superpowers/plans/2026-07-17-job-choice-persuasion-resolution-events.md` | Mark v2 verification superseded by v3 history audit |
| `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md` | Replace Tasks 3–8 with the S0/commit-1/S1/commit-2/S2 workflow |

## Fixed interfaces

Use these names consistently throughout the implementation:

```python
LEGACY_ANCHOR = "b1eeb5485773256bf9fae31b7235c28df15bc481"
CAMPAIGN_RELATIVE = "evals/job-choice-persuasion-dialogue-test"

class ValidationPhase(str, Enum):
    PRECOMMIT = "precommit"
    FINAL = "final"

class CampaignState(str, Enum):
    S0 = "S0"
    S1 = "S1"
    S2 = "S2"

@dataclass(frozen=True)
class ValidationResult:
    state: CampaignState | None
    failures: tuple[str, ...]

def validate_campaign(
    campaign: Path,
    phase: ValidationPhase = ValidationPhase.FINAL,
    *,
    legacy_anchor: str = LEGACY_ANCHOR,
) -> list[str]:
    return list(
        _validate_campaign_state(
            campaign, phase=phase, legacy_anchor=legacy_anchor
        ).failures
    )
```

`validate_campaign()` retains its list-of-failures public return type so existing tests and scripts do not change shape. An internal `_validate_campaign_state()` returns `ValidationResult` for state-specific tests.

### Task 1: Commit the scoped LF attribute prerequisite

**Files:**
- Create: `.gitattributes`

- [ ] **Step 1: Prove the starting scope is clean**

Run from the worktree root:

```powershell
$campaignRel = 'evals/job-choice-persuasion-dialogue-test'
$repoRoot = (git rev-parse --show-toplevel).Trim()
if ((Resolve-Path '.').Path -ne (Resolve-Path $repoRoot).Path) { throw 'Run from repository root' }
if (git status --porcelain -- $campaignRel) { throw 'Campaign worktree or index is not clean' }
if (git ls-files --others --exclude-standard -- $campaignRel) { throw 'Untracked campaign files exist' }
```

Expected: no exception; `git ls-tree -r HEAD -- $campaignRel` is nonempty.

- [ ] **Step 2: Add the exact root rule with `apply_patch`**

Create `.gitattributes` with exactly:

```gitattributes
evals/job-choice-persuasion-dialogue-test/** text eol=lf
```

- [ ] **Step 3: Perform scoped renormalization without accepting blob changes**

```powershell
git add -- .gitattributes
git add --renormalize -- $campaignRel
$staged = @(git diff --cached --name-only)
if ($staged.Count -ne 1 -or $staged[0] -ne '.gitattributes') { throw "Unexpected staged paths: $($staged -join ', ')" }
if (git diff --cached -- $campaignRel) { throw 'Renormalization changed existing campaign blobs' }
```

Expected: only `.gitattributes` is staged; campaign diff is empty.

- [ ] **Step 4: Commit only the attribute**

```powershell
git commit -m "chore: force LF campaign evidence"
```

- [ ] **Step 5: Safely refresh current scoped worktree bytes**

Run only after Step 4 and only while every tracked scoped path is clean:

```powershell
$tracked = @(git ls-files -- $campaignRel)
foreach ($path in $tracked) {
    $resolved = [IO.Path]::GetFullPath((Join-Path $repoRoot $path))
    $scopeRoot = [IO.Path]::GetFullPath((Join-Path $repoRoot $campaignRel))
    if (-not $resolved.StartsWith($scopeRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw "Out-of-scope path: $path" }
    git diff --quiet -- $path
    if ($LASTEXITCODE -ne 0) { throw "Refusing to overwrite changed path: $path" }
    git restore --worktree --source=HEAD -- $path
    if ($LASTEXITCODE -ne 0) { throw "Refresh failed: $path" }
}
if (git status --porcelain) { throw 'Repository is not clean after scoped refresh' }
```

Do not use `git reset`, recursive deletion, wildcard deletion, or a repository-wide restore.

- [ ] **Step 6: Verify the attribute commit changed exactly one path**

```powershell
$changed = @(git diff-tree --no-commit-id --name-only -r HEAD)
if ($changed.Count -ne 1 -or $changed[0] -ne '.gitattributes') { throw "Unexpected attribute commit paths: $($changed -join ', ')" }
$beforeTree = @(git ls-tree -r HEAD^ -- $campaignRel)
$afterTree = @(git ls-tree -r HEAD -- $campaignRel)
if (($beforeTree -join "`n") -ne ($afterTree -join "`n")) { throw 'Campaign blob tree changed during attribute migration' }
git check-attr text eol -- evals/job-choice-persuasion-dialogue-test/anomalies/index.md
```

Expected: `text: set`, `eol: lf`, and identical campaign tree listings.

### Task 2: Add Git-history helpers and the disposable checkout proof

**Files:**
- Create: `tests/dialogue_git_history.py`
- Create: `tests/verify_dialogue_checkout_bytes.py`
- Create: `tests/test_dialogue_git_history.py`

- [ ] **Step 1: Write RED tests for repository discovery, exact blobs, attributes, and checkout bytes**

Create `DialogueGitHistoryTests` with these exact methods:

- `test_discovers_repo_and_requires_anchor_ancestor`
- `test_reads_exact_blob_and_committer_time`
- `test_lists_all_ancestry_path_versions_in_order`
- `test_ancestry_order_is_topological_with_skewed_committer_dates`
- `test_merge_dag_versions_keep_every_parent_before_its_child`
- `test_first_add_rejects_delete_and_readd`
- `test_effective_attributes_require_text_and_lf`
- `test_checkout_verifier_rejects_bom_cr_and_blob_mismatch`

Each test creates a disposable repository under `tempfile.TemporaryDirectory()`, configures local `user.name`, `user.email`, and `core.autocrlf`, and commits explicit byte fixtures. Do not mutate the real repository.

- [ ] **Step 2: Run the new test module and verify RED**

```powershell
python -m unittest tests.test_dialogue_git_history -v
```

Expected: import failure because the two new modules do not exist.

- [ ] **Step 3: Implement the focused Git interface**

In `tests/dialogue_git_history.py`, create immutable `GitRepo(root: Path)` with these methods and exact return contracts:

| Method | Return contract |
|---|---|
| `discover(path)` | `GitRepo` rooted at `git rev-parse --show-toplevel`; raises `ValueError` outside a worktree |
| `bytes(*args)` | exact stdout bytes from Git argument list |
| `text(*args)` | strict UTF-8 stdout with final command newline removed |
| `blob(commit, relative_path)` | exact blob bytes or `None` when the path is absent |
| `blob_oid(commit, relative_path)` | blob OID or `None` |
| `is_ancestor(older, newer="HEAD")` | boolean from `git merge-base --is-ancestor` |
| `ancestry_commits(anchor, head="HEAD")` | ordered tuple containing anchor then every `--topo-order --reverse --ancestry-path` descendant through head, with each parent before its child |
| `path_versions(anchor, relative_path, head="HEAD")` | `(commit, blob-or-None)` for every ancestry commit, including versions where the path did not change |
| `first_post_anchor_add(anchor, relative_path, head="HEAD")` | unique first absent-to-present descendant commit, or `None` |
| `committer_time(commit)` | timezone-aware UTC `datetime` from `%cI` |
| `attributes(relative_path)` | dictionary parsed from NUL-delimited `git check-attr` triples |
| `worktree_bytes(relative_path)` | exact filesystem bytes after containment validation |

Implementation rules:

- call Git with argument lists and `cwd=self.root`, never shell-built command strings;
- use exactly `git rev-list --topo-order --reverse --ancestry-path <anchor>..HEAD` for reachable candidates;
- include the anchor explicitly when a check begins at the anchor;
- build tests whose committer dates run backward and whose history contains a merge DAG; require every reachable parent to appear before its child regardless of date skew;
- use `git cat-file -e <commit>:<path>` before `git cat-file blob` to represent absence as `None`;
- parse `%cI` with `datetime.fromisoformat()` and normalize to UTC;
- call `git check-attr -z text eol -- <path>` and parse NUL-delimited triples;
- reject a campaign path that resolves outside the discovered root.

- [ ] **Step 4: Implement the checkout verifier**

In `tests/verify_dialogue_checkout_bytes.py`, expose:

```python
def verify_checkout(root: Path, campaign_relative: str) -> list[str]:
    """Return deterministic validation failures; return [] only for exact LF checkout bytes."""
```

For every tracked file under the campaign, require `text=set`, `eol=lf`, strict UTF-8, no BOM, no `b"\r"`, and `Path.read_bytes() == repo.blob("HEAD", path)`. Also fail on untracked campaign files or nonempty repository porcelain status. Its CLI exits 0 on `[]`, otherwise prints one failure per line and exits 1.

Use `argparse` with required `--root` and `--campaign` arguments; call `raise SystemExit(0 if not failures else 1)` after printing failures.

- [ ] **Step 5: Run GREEN tests**

```powershell
python -m unittest tests.test_dialogue_git_history -v
python -m py_compile tests/dialogue_git_history.py tests/verify_dialogue_checkout_bytes.py tests/test_dialogue_git_history.py
```

Expected: all new tests pass; compilation exits 0.

- [ ] **Step 6: Prove a fresh Windows-style checkout**

```powershell
$repoRoot = (git rev-parse --show-toplevel).Trim()
$tempBase = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$proofPath = Join-Path $tempBase ("hlpp-dialogue-proof-" + [Guid]::NewGuid().ToString('N'))
if (-not ([IO.Path]::GetFullPath($proofPath)).StartsWith($tempBase, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe proof path' }
git -c core.autocrlf=true worktree add --detach -- $proofPath HEAD
if ($LASTEXITCODE -ne 0) { throw 'Disposable worktree creation failed' }
$proofOk = $false
try {
    python (Join-Path $proofPath 'tests/verify_dialogue_checkout_bytes.py') --root $proofPath --campaign evals/job-choice-persuasion-dialogue-test
    if ($LASTEXITCODE -ne 0) { throw 'Disposable checkout byte proof failed' }
    if (git -C $proofPath status --porcelain) { throw 'Disposable checkout is dirty' }
    $proofOk = $true
} finally {
    if ($proofOk) {
        git worktree remove --force -- $proofPath
    } else {
        Write-Host "Proof failed; retained disposable worktree for inspection: $proofPath"
    }
}
```

Expected: verifier exit 0, empty status. The exact temporary path is validated before removal.

- [ ] **Step 7: Commit helper and proof files**

```powershell
git add tests/dialogue_git_history.py tests/verify_dialogue_checkout_bytes.py tests/test_dialogue_git_history.py
git commit -m "test: add deterministic campaign git queries"
```

### Task 3: Add validator phases, Git preconditions, and byte policy

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add RED tests for fixed interface and byte/attribute failures**

Add tests for missing Git worktree, missing/non-ancestor anchor, absent/wrong/overridden attributes, invalid UTF-8, BOM, CR bytes, untracked campaign files, and a clean-porcelain worktree byte mismatch. Add a synthetic Git fixture helper that returns its anchor commit; every temporary campaign call passes that anchor explicitly. The live campaign test keeps the production default anchor.

- [ ] **Step 2: Run RED tests**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_git_anchor_must_exist_and_be_ancestor `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_campaign_attributes_must_be_effective_for_every_path `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_campaign_bytes_require_utf8_no_bom_and_lf `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_final_mode_compares_raw_worktree_and_blob_bytes
```

Expected: failures because `ValidationPhase`, Git preconditions, and byte checks are absent.

- [ ] **Step 3: Implement the fixed enums and phase entry point**

Import `Enum`, `dataclass`, `datetime`, and `GitRepo`. Add the fixed interfaces from this plan. Implement `_validate_campaign_state()` so Git/encoding/attribute failures are appended before existing schema checks. `validate_campaign()` returns `list(result.failures)`.

Require the root `.gitattributes` rule to precede scaffold activation and every post-v3 evidence add. Require effective attributes for every tracked and pending campaign path. In final mode require raw worktree bytes to equal `HEAD` blobs; in precommit mode allow only canonical pending suffix files defined by later state tasks.

- [ ] **Step 4: Run GREEN tests and existing fixture tests**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_git_anchor_must_exist_and_be_ancestor tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_campaign_attributes_must_be_effective_for_every_path tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_campaign_bytes_require_utf8_no_bom_and_lf tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_final_mode_compares_raw_worktree_and_blob_bytes -v
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_valid_fixture_passes -v
```

Expected: all listed tests pass.

- [ ] **Step 5: Commit**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: require git-anchored campaign bytes"
```

### Task 4: Enforce legacy A history and canonical scaffold semantics in fixtures

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add the exact constant and RED mutations**

Define in the validator:

```python
ANOMALY_INDEX_V3_SCAFFOLD = (
    b"# Invalid runs index\n\n"
    b"This is the append-only anomaly A-event ledger. Every A row and linked failure record is immutable after its introducing commit.\n"
    b"Every `retry_id` is literal `none` forever. Resolution truth exists only in `anomalies/resolutions/index.md` and linked R records.\n"
    b"Counts are derived only from event rows. After Architecture v3 activation, only canonical event rows may be appended; snapshots and other prose are forbidden.\n\n"
    b"| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
    b"|---|---|---|---|---|---|---|\n"
)
```

Add tests for every post-anchor legacy A blob being present/equal, change-then-revert, delete/rename/re-add, changed legacy row/header, earlier scaffold mutation, missing/duplicate activation, CRLF scaffold, protocol fixture mismatch, and post-activation scaffold mutation.

- [ ] **Step 2: Run RED tests**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_legacy_a_blobs_exist_unchanged_in_every_descendant `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_legacy_rows_match_anchor_bytes `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_scaffold_has_one_clean_activation_commit `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_scaffold_fixture_matches_validator_bytes
```

Expected: failures because history/scaffold checks are absent.

- [ ] **Step 3: Implement committed-version checks**

For A001–A004, iterate every `GitRepo.ancestry_commits(legacy_anchor)` plus the anchor, require each `blob(commit, path)` equals the anchor blob, and require final worktree bytes equal it. Parse exact event-row byte slices from the anchor and require them as the first four rows in every index version.

Find the unique first commit whose index begins with `ANOMALY_INDEX_V3_SCAFFOLD`. Require every earlier post-anchor index blob to equal the anchor index blob, activation to preserve exact legacy rows, and every later scaffold to equal the constant. Extract the marked protocol fixture as bytes and compare it to the constant. Build these activation histories entirely inside disposable test repositories; do not activate the live index in this task.

- [ ] **Step 4: Run GREEN tests**

Run the Step 2 command. Expected: all four tests pass.

- [ ] **Step 5: Commit the fixture-backed history checks**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: anchor legacy anomaly history"
```

### Task 5: Enforce append-only A/R records, indexes, IDs, and exact sets

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add RED synthetic histories**

Add tests for changed-then-reverted A/R files, deletion/re-add, rename, record and index row introduced in different commits, exact linked-file set mismatch at an intermediate commit, gapped/reordered IDs, filename/heading/typed-ID disagreement, row edit/remove/insert, and divergent index-changing commits.

- [ ] **Step 2: Run RED tests**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_new_record_blob_never_changes_after_first_add `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_record_and_index_row_are_added_in_same_commit `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_linked_file_sets_match_at_every_committed_version `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_a_and_r_ids_match_row_filename_heading_and_record `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_index_versions_are_one_serialized_prefix_chain
```

Expected: all fail on missing history enforcement.

- [ ] **Step 3: Implement immutable record and index history**

For every version from anchor/activation to `HEAD`:

- parse canonical A and R rows as raw bytes;
- require each prior row tuple to be an exact prefix of the next;
- require index-changing commits to be pairwise ancestors;
- require contiguous `A001..ANN` and `R001..RNNN`;
- require row ID, link basename, heading, and typed record ID to match;
- require record first-add commit equals row first-appearance commit;
- require each record path to exist with its first-add blob in every later reachable version;
- require indexed links equal canonical record files at that same commit.

Keep existing schema, hash, base, attempt, and resolution-cardinality checks.

- [ ] **Step 4: Run GREEN tests and v2 resolution tests**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_new_record_blob_never_changes_after_first_add tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_record_and_index_row_are_added_in_same_commit tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_linked_file_sets_match_at_every_committed_version tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_a_and_r_ids_match_row_filename_heading_and_record tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_index_versions_are_one_serialized_prefix_chain tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_resolution_event_requires_exact_finalized_raw_linkage tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_two_dialogue_failures_can_share_one_final_valid_attempt -v
```

Expected: all pass.

- [ ] **Step 5: Commit**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: enforce append-only campaign ledgers"
```

### Task 6: Enforce finalized-raw lifetime and coordinated rewrite rejection

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add RED raw-history tests**

Create synthetic histories proving the old `5c73ad2` add and `f6b9aae` delete are ignored, while the first post-anchor add is selected. Mutate the post-add path through edit, edit/revert, absence, delete, rename, re-add, and coordinated raw+R rewrite.

- [ ] **Step 2: Run RED tests**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_finalized_raw_anchor_is_first_post_anchor_add `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_finalized_raw_exists_with_one_blob_in_every_descendant `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_later_readd_cannot_replace_finalized_raw_anchor `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_coordinated_raw_and_r_rewrite_is_rejected
```

Expected: failures because current validation checks only present raw bytes.

- [ ] **Step 3: Implement finalized-add lifetime checks**

For every fixed raw path present after the anchor, call `first_post_anchor_add()`. Reject no add, multiple adds, or any descendant `None`/different blob. Use that commit and blob for all R raw SHA/path/attempt checks. Do not search pre-anchor commits when selecting the finalized add.

- [ ] **Step 4: Run GREEN tests**

Run the Step 2 command. Expected: all four pass.

- [ ] **Step 5: Commit**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: freeze finalized raw lifetimes"
```

### Task 7: Enforce strict timestamp order

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add one RED subtest table for every inequality**

Use timezone-aware timestamps and test both one-second violations and same-second equality for:

```text
anomaly_time <= A_first_add_committer_time
anomaly_time <= R_time
raw_frontmatter_time <= R_time
finalized_add_committer_time <= R_time
raw_frontmatter_time <= finalized_add_committer_time
R_time <= R_first_add_committer_time
R_index_time == R_record_time
```

- [ ] **Step 2: Run RED test**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_git_and_event_timestamp_partial_order -v
```

Expected: failing subtests for commit-time boundaries.

- [ ] **Step 3: Implement strict parsing and comparisons**

Parse ISO-8601 with `datetime.fromisoformat()`, reject naive timestamps, normalize to `timezone.utc`, and compare without tolerance. Legacy A001–A004 are exempt only from the A-first-add time comparison; their existing internal timestamp equality remains required.

- [ ] **Step 4: Run GREEN test and compile**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_git_and_event_timestamp_partial_order -v
python -m py_compile tests/dialogue_git_history.py tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
```

Expected: all timestamp subtests pass; compile exits 0.

- [ ] **Step 5: Commit**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: order campaign evidence timestamps"
```

### Task 8: Implement the S0/S1/S2 validation state machine

**Files:**
- Modify: `tests/validate_job_choice_dialogue_test.py`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add RED state-transition histories**

Add tests for:

- S0 pending raw plus pending A record/row pairs;
- S0 temporary unresolved dialogue anomalies;
- S0 rejection of split record/row and any R against pending raw;
- S1 committed raw plus exactly one pending R pair for every resolvable dialogue anomaly;
- S1 missing/partial R set and final-mode rejection during the raw-to-R gap;
- S2 after R commit with exact cardinality and clean history;
- zero-R commit 1 entering S2 directly with the operator workflow skipping commit 2;
- an empty commit whose subject is exactly `test: resolve dialogue run batch N` and whose first parent subject is `test: record dialogue run batch N` being rejected, while an unrelated empty commit is ignored;
- malformed provisional commit 1 remaining reachable versus a pre-share replacement before any R.

- [ ] **Step 2: Run RED state tests**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_s0_accepts_pending_raw_and_a_pairs_only `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_s1_requires_complete_pending_r_set_and_cannot_final `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_s2_requires_committed_resolutions_and_clean_history `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_zero_r_batch_skips_resolution_commit `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_empty_resolution_batch_commit_is_rejected_without_rejecting_unrelated_empty_commit `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_bad_provisional_commit1_cannot_remain_reachable
```

Expected: failures because no state classifier exists.

- [ ] **Step 3: Implement `_validate_campaign_state()`**

Classify from committed and pending evidence:

```python
if pending_raws or pending_a_rows:
    state = CampaignState.S0
elif required_unresolved_dialogue_ids:
    state = CampaignState.S1
else:
    state = CampaignState.S2
```

Then apply state-specific invariants rather than treating the snippet as sufficient classification. PRECOMMIT accepts valid S0 or S1 and reports pending anchors. FINAL accepts only S2, clean scope, exact worktree/blob bytes, and complete committed cardinality.

Do not infer resolution intent from identical trees alone. An unrelated empty Git commit is outside campaign evidence and must not fail validation. Mechanically reject an empty commit only when all of these are true: its subject full-matches `test: resolve dialogue run batch ([1-6])`; its first parent's subject equals `test: record dialogue run batch <same N>`; and its tree equals its first parent's tree or it adds no R record/index row. The operator workflow independently forbids creating this commit for a zero-R batch.

- [ ] **Step 4: Run GREEN state tests and all Architecture v3 focused tests**

Run the Step 2 command, then:

```powershell
python -m unittest tests.test_dialogue_git_history tests.test_validate_job_choice_dialogue_test -v
```

Expected: helper and mutation tests pass except the single known live completeness failure.

- [ ] **Step 5: Commit**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: model campaign commit states"
```

### Task 9: Reconcile documents and rewrite dialogue Tasks 3–8

**Files:**
- Modify: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Modify: `evals/job-choice-persuasion-dialogue-test/anomalies/index.md`
- Modify: `docs/superpowers/specs/2026-07-17-job-choice-persuasion-dialogue-test-design.md`
- Modify: `docs/superpowers/specs/2026-07-17-job-choice-persuasion-attempt-identity-design.md`
- Modify: `docs/superpowers/specs/2026-07-17-job-choice-persuasion-resolution-events-design.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-attempt-identity.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-resolution-events.md`
- Modify: `docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md`
- Modify: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Add RED documentation-contract tests**

Require all named documents to reference the v3 design and forbid active instructions that mutate/backfill A `retry_id`. Require protocol and Tasks 3–8 to contain `.gitattributes`, PRECOMMIT/S0, commit 1, S1, commit 2, S2, zero-R, finalized-add timestamp, same-commit record/row, and exact-set requirements. Add separate tests named `test_pending_live_scaffold_bytes_and_legacy_rows_are_valid` and `test_live_scaffold_activation_is_unique_after_commit`; the first reads worktree bytes without requiring a history activation, while the second reads only committed history.

- [ ] **Step 2: Run RED documentation tests**

```powershell
python -m unittest `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_all_superseded_docs_point_to_v3 `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_freezes_two_commit_state_machine `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_batch_tasks_require_precommit_commit1_r_commit2_final `
  tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_pending_live_scaffold_bytes_and_legacy_rows_are_valid
```

Expected: failures on original design and attempt-identity plan contradictions.

- [ ] **Step 3: Re-run the Windows byte prerequisite before activation**

Repeat Task 2 Step 6 at current `HEAD`. Also run:

```powershell
git check-attr text eol -- evals/job-choice-persuasion-dialogue-test/anomalies/index.md evals/job-choice-persuasion-dialogue-test/protocol.md
```

Expected: disposable proof passes; both paths report `text: set` and `eol: lf`. Stop without editing the live index if either check fails.

- [ ] **Step 4: Activate the live scaffold and reconcile superseded prose with `apply_patch`**

Replace only the anomaly index heading/prose/header prefix with `ANOMALY_INDEX_V3_SCAFFOLD`; copy the four existing row lines without editing any byte. Add marked `ANOMALY_INDEX_V3_SCAFFOLD_START/END` fixture boundaries to protocol with the exact constant payload and state that the validator constant is authoritative.

Use explicit supersession paragraphs, not silent deletion of historical rationale. Every active rule says A `retry_id` is literal `none` forever and R events are sole resolution truth. Add the Git-force-rewrite limitation and protected-remote recommendation.

Before continuing, prove legacy record blobs remain unchanged and validate the uncommitted scaffold bytes, exact LF encoding, protocol fixture, and four anchor row bytes without asking Git history to find an activation commit:

```powershell
git diff b1eeb5485773256bf9fae31b7235c28df15bc481 -- evals/job-choice-persuasion-dialogue-test/anomalies/A001.md evals/job-choice-persuasion-dialogue-test/anomalies/A002.md evals/job-choice-persuasion-dialogue-test/anomalies/A003.md evals/job-choice-persuasion-dialogue-test/anomalies/A004.md
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_pending_live_scaffold_bytes_and_legacy_rows_are_valid tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_scaffold_fixture_matches_validator_bytes -v
```

Expected: Git diff has no output; pending byte/row and protocol fixture tests pass. Do not run the unique activation/history test before committing.

- [ ] **Step 5: Rewrite each of Tasks 3–8 completely**

Each batch task must independently list this sequence:

1. validate PRECOMMIT S0 with pending raw/A pairs;
2. commit finalized raws and same-commit A record/rows as `test: record dialogue run batch N`;
3. read finalized-add committer time;
4. create all required R record/row pairs and validate PRECOMMIT S1;
5. commit R evidence as `test: resolve dialogue run batch N`;
6. validate FINAL S2;
7. skip step 5 when the batch has zero R events and forbid an empty commit;
8. remove a malformed provisional commit 1 from final reachable history before sharing and before any R, using only exact scoped paths; never amend after R.

Retain frozen run order, transcript files, agent isolation, anomaly evidence, and no-turn-cap rules.

- [ ] **Step 6: Run GREEN documentation and pending-scaffold checks**

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_all_superseded_docs_point_to_v3 tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_freezes_two_commit_state_machine tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_batch_tasks_require_precommit_commit1_r_commit2_final -v
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_pending_live_scaffold_bytes_and_legacy_rows_are_valid tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_scaffold_fixture_matches_validator_bytes -v
rg -n "retry_id.*(backfill|reference)|backfill.*retry_id|retry_id.*valid raw" docs/superpowers evals/job-choice-persuasion-dialogue-test
```

Expected: tests pass; search matches only explicitly quoted superseded wording inside historical explanation or tests.

- [ ] **Step 7: Commit the unique live activation and documentation reconciliation**

```powershell
git add evals/job-choice-persuasion-dialogue-test/protocol.md evals/job-choice-persuasion-dialogue-test/anomalies/index.md docs/superpowers/specs/2026-07-17-job-choice-persuasion-dialogue-test-design.md docs/superpowers/specs/2026-07-17-job-choice-persuasion-attempt-identity-design.md docs/superpowers/specs/2026-07-17-job-choice-persuasion-resolution-events-design.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-attempt-identity.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-resolution-events.md docs/superpowers/plans/2026-07-17-job-choice-persuasion-dialogue-test.md tests/test_validate_job_choice_dialogue_test.py
git commit -m "docs: adopt git-anchored dialogue workflow"
```

- [ ] **Step 8: Immediately verify the committed activation history**

Only after Step 7 succeeds, run:

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_live_scaffold_activation_is_unique_after_commit tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_legacy_a_blobs_exist_unchanged_in_every_descendant tests.test_validate_job_choice_dialogue_test.JobChoiceDialogueCampaignValidatorTests.test_protocol_scaffold_fixture_matches_validator_bytes -v
git status --short --branch
```

Expected: committed history contains exactly one clean activation; all three tests pass; worktree is clean. If the activation-history test fails, do not add a corrective scaffold commit or begin dialogues. Keep the branch unshared, remove the bad activation commit from the final reachable history using an exact commit-targeted recovery reviewed under the v3 design, then repeat Steps 3–8.

### Task 10: Full mutation audit and verification checkpoint

**Files:**
- Modify if a missing mutation is discovered: `tests/test_dialogue_git_history.py`
- Modify if a missing mutation is discovered: `tests/test_validate_job_choice_dialogue_test.py`
- Modify only for a demonstrated implementation bug: `tests/dialogue_git_history.py`
- Modify only for a demonstrated implementation bug: `tests/validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Run the complete v3 mutation suites**

```powershell
python -m unittest tests.test_dialogue_git_history -v
python -m unittest tests.test_validate_job_choice_dialogue_test -v
```

Expected: Git helper suite passes. Campaign suite has exactly one failure, `test_current_live_campaign_is_complete`; every other test passes.

- [ ] **Step 2: Inspect the live failure categories**

```powershell
@'
from tests.validate_job_choice_dialogue_test import CAMPAIGN, ValidationPhase, validate_campaign
failures = validate_campaign(CAMPAIGN, ValidationPhase.FINAL)
history_failures = [item for item in failures if any(word in item.lower() for word in ("anchor", "attribute", "history", "scaffold", "resolution", "anomaly", "timestamp", "utf-8", "cr byte"))]
print(f"total={len(failures)}")
print(f"v3_history_failures={len(history_failures)}")
for item in history_failures:
    print(item)
'@ | python -
```

Expected: live incompleteness remains due absent raw/anonymous/judging artifacts; `v3_history_failures=0` for the currently unresolved A001–A004 campaign.

- [ ] **Step 3: Re-run the disposable checkout proof at current HEAD**

Repeat Task 2 Step 6 exactly. Expected: byte proof exits 0 and disposable status is empty.

- [ ] **Step 4: Run repository-wide tests and static validators**

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python tests/validate_structuring_top_down_skill.py
python tests/validate_job_choice_persuasion_skill.py
python -m py_compile tests/dialogue_git_history.py tests/verify_dialogue_checkout_bytes.py tests/validate_job_choice_dialogue_test.py tests/test_dialogue_git_history.py tests/test_validate_job_choice_dialogue_test.py
```

Expected: discovery has exactly the same one live-completeness failure; both static validators pass; compilation exits 0.

- [ ] **Step 5: Verify immutable legacy bytes and scoped history**

```powershell
$anchor='b1eeb5485773256bf9fae31b7235c28df15bc481'
$legacy=@(
  'evals/job-choice-persuasion-dialogue-test/anomalies/A001.md',
  'evals/job-choice-persuasion-dialogue-test/anomalies/A002.md',
  'evals/job-choice-persuasion-dialogue-test/anomalies/A003.md',
  'evals/job-choice-persuasion-dialogue-test/anomalies/A004.md'
)
foreach($path in $legacy) {
    $old=(git rev-parse "$anchor`:$path").Trim()
    $now=(git rev-parse "HEAD:$path").Trim()
    if($old -ne $now){throw "Legacy blob changed: $path"}
}
git diff --check
git status --short --branch
```

Expected: all blob OIDs equal, diff check exits 0, and worktree is clean.

- [ ] **Step 6: Commit only demonstrated final corrections**

If Steps 1–5 expose no implementation bug, create no commit. If a focused correction is necessary, first add a failing regression test, implement only that correction, rerun Steps 1–5, then commit only its exact files:

```powershell
git add tests/dialogue_git_history.py tests/verify_dialogue_checkout_bytes.py tests/validate_job_choice_dialogue_test.py tests/test_dialogue_git_history.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: finalize git-anchored campaign validation"
```

Do not stage files that did not change.

## Completion handoff

Report:

- the dedicated `.gitattributes` commit;
- the scaffold activation commit;
- exact focused/full test counts and the single expected live RED;
- fresh `core.autocrlf=true` disposable checkout output;
- A001–A004 anchor blob equality;
- clean worktree status;
- confirmation that no dialogue was created or rerun.

Do not resume Task 3 live dialogue execution until the user approves this implementation checkpoint.
