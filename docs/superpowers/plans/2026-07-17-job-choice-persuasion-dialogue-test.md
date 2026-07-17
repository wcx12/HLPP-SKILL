# Job Choice Persuasion Dialogue Test Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run and publish a reproducible 24-conversation, isolated double-agent A/B evaluation of `$job-choice-persuasion`, including complete prompts, replies, blind judging, anomalies, and an evidence-bounded report.

**Architecture:** Each valid run uses a fresh persuasion agent and a fresh hidden-persona candidate agent, with the root agent transferring messages verbatim until a semantic terminal state. Baseline and skill arms receive identical public facts; only the skill arm reads the skill. Raw transcripts are validated, copied to a fixed anonymized mapping, scored by fresh blind judges, selectively double-scored, and summarized without claiming statistical generality.

**Tech Stack:** Markdown artifacts, Python 3 standard library and `unittest`, Codex collaboration agents, Git, GitHub CLI.

---

## File Map

| Path | Responsibility |
|---|---|
| `evals/job-choice-persuasion-dialogue-test/protocol.md` | Frozen experiment prompts, turn-transfer rules, terminal states, and invalid-run policy |
| `evals/job-choice-persuasion-dialogue-test/personas/P1-*.md` through `P6-*.md` | Complete hidden candidate cards and public job facts |
| `evals/job-choice-persuasion-dialogue-test/transcripts/raw/*.md` | Complete labeled prompts and dialogue for every valid run |
| `evals/job-choice-persuasion-dialogue-test/transcripts/anonymized/T01.md` through `T24.md` | Arm-blind copies used by judges |
| `evals/job-choice-persuasion-dialogue-test/judging/anonymization-map.md` | Private-to-campaign mapping from T IDs to persona/arm/repeat |
| `evals/job-choice-persuasion-dialogue-test/judging/blind-scores.md` | Structured primary, secondary, and final scores |
| `evals/job-choice-persuasion-dialogue-test/judging/judge-transcripts.md` | Complete judge prompts and responses |
| `evals/job-choice-persuasion-dialogue-test/judging/adjudications.md` | Complete third-judge records when disagreement thresholds trigger |
| `evals/job-choice-persuasion-dialogue-test/anomalies/index.md` | Anomaly count and links; explicitly records when no invalid run occurs |
| `evals/job-choice-persuasion-dialogue-test/anomalies/*.md` | Preserved invalid runs and retry reasons when they occur |
| `evals/job-choice-persuasion-dialogue-test/report.md` | Final descriptive results, limitations, and artifact links |
| `tests/validate_job_choice_dialogue_test.py` | Deterministic campaign completeness and leakage checks |
| `tests/test_validate_job_choice_dialogue_test.py` | Unit and mutation tests for the campaign validator |
| `README.md` | Link to the new live-dialogue evaluation |

## Task 1: Add RED campaign-validation tests

**Files:**
- Create: `tests/validate_job_choice_dialogue_test.py`
- Create: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] **Step 1: Write the validator interface**

Use this validator structure with only the Python standard library:

```python
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT / "evals" / "job-choice-persuasion-dialogue-test"

def parse_frontmatter(markdown: str) -> dict[str, str]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", markdown, re.S)
    if not match:
        return {}
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            result[key.strip()] = value.strip().strip('"\'')
    return result

def expected_raw_ids() -> set[str]:
    return {
        f"P{persona}-{arm}-R{repeat}"
        for persona in range(1, 7)
        for arm in ("baseline", "skill")
        for repeat in (1, 2)
    }

def validate_campaign(root: Path = CAMPAIGN) -> list[str]:
    failures: list[str] = []
    personas = sorted((root / "personas").glob("P*.md"))
    if len(personas) != 6:
        failures.append("requires six persona cards")

    raw_files = sorted((root / "transcripts" / "raw").glob("*.md"))
    raw_by_id: dict[str, Path] = {}
    required_meta = {
        "experiment_id", "persona_id", "arm", "repeat",
        "status", "terminal_state", "timestamp",
    }
    for path in raw_files:
        text = path.read_text(encoding="utf-8")
        meta = parse_frontmatter(text)
        experiment_id = meta.get("experiment_id", "")
        if experiment_id:
            raw_by_id[experiment_id] = path
        if not required_meta.issubset(meta):
            failures.append(f"raw metadata incomplete: {path.name}")
        for heading in (
            "## Persuasion Agent Initialization",
            "## Candidate Agent Initialization",
            "## Dialogue",
            "## Terminal Evidence",
        ):
            if heading not in text:
                failures.append(f"raw section missing in {path.name}: {heading}")
        arm = meta.get("arm")
        has_skill = "$job-choice-persuasion" in text.partition("## Dialogue")[0]
        if arm == "skill" and not has_skill:
            failures.append(f"skill initialization missing: {path.name}")
        if arm == "baseline" and has_skill:
            failures.append(f"baseline leaked skill: {path.name}")
    if set(raw_by_id) != expected_raw_ids():
        failures.append("requires exactly 24 expected raw transcript IDs")

    anonymous_dir = root / "transcripts" / "anonymized"
    expected_tids = {f"T{number:02d}" for number in range(1, 25)}
    anonymous = {path.stem: path for path in anonymous_dir.glob("T*.md")}
    if set(anonymous) != expected_tids:
        failures.append("requires T01 through T24 anonymized transcripts")
    leak_pattern = re.compile(r"arm:|baseline|\$job-choice-persuasion|Skill Agent Initialization", re.I)
    for tid, path in anonymous.items():
        if leak_pattern.search(path.read_text(encoding="utf-8")):
            failures.append(f"arm leakage in {tid}")

    map_path = root / "judging" / "anonymization-map.md"
    mapping_text = map_path.read_text(encoding="utf-8") if map_path.exists() else ""
    pairs = re.findall(
        r"\|\s*(T\d{2})\s*\|\s*(P[1-6]-(?:baseline|skill)-R[12])\s*\|",
        mapping_text,
    )
    if set(tid for tid, _ in pairs) != expected_tids:
        failures.append("anonymization map must cover every T ID once")
    if set(raw_id for _, raw_id in pairs) != expected_raw_ids():
        failures.append("anonymization map must cover every raw ID once")
    if any(count != 1 for count in Counter(tid for tid, _ in pairs).values()):
        failures.append("duplicate T ID in anonymization map")
    if any(count != 1 for count in Counter(raw_id for _, raw_id in pairs).values()):
        failures.append("duplicate raw ID in anonymization map")

    scores_path = root / "judging" / "blind-scores.md"
    scores = scores_path.read_text(encoding="utf-8") if scores_path.exists() else ""
    for tid in sorted(expected_tids):
        section = re.search(rf"^## {tid}\b(.*?)(?=^## T\d{{2}}\b|\Z)", scores, re.M | re.S)
        if not section:
            failures.append(f"missing final score: {tid}")
            continue
        body = section.group(1)
        score = re.search(r"Final score:\s*(\d{1,2})/20", body)
        critical = re.search(r"Critical failure:\s*(yes|no)", body, re.I)
        if not score or not 0 <= int(score.group(1)) <= 20 or not critical:
            failures.append(f"invalid final score record: {tid}")

    for relative in (
        "protocol.md", "report.md", "judging/judge-transcripts.md",
        "judging/adjudications.md", "anomalies/index.md",
    ):
        if not (root / relative).exists():
            failures.append(f"required campaign file missing: {relative}")
    return failures

def main() -> int:
    failures = validate_campaign()
    for failure in failures:
        print(f"FAIL: {failure}")
    if failures:
        print(f"TOTAL FAILURES: {len(failures)}")
        return 1
    print("ALL LIVE DIALOGUE CAMPAIGN CHECKS PASSED")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

`expected_raw_ids()` must return exactly:

```python
{
    f"P{persona}-{arm}-R{repeat}"
    for persona in range(1, 7)
    for arm in ("baseline", "skill")
    for repeat in (1, 2)
}
```

`validate_campaign()` must check:

- Six persona files exist.
- Exactly 24 valid raw transcript IDs exist.
- Exactly 24 anonymized files named `T01.md` through `T24.md` exist.
- Raw frontmatter contains `experiment_id`, `persona_id`, `arm`, `repeat`, `status`, `terminal_state`, and `timestamp`.
- Every raw transcript contains the full headings `Persuasion Agent Initialization`, `Candidate Agent Initialization`, `Dialogue`, and `Terminal Evidence`.
- Skill transcripts contain `$job-choice-persuasion` in initialization but baseline transcripts do not.
- Anonymized transcripts do not contain `arm:`, `baseline`, `$job-choice-persuasion`, or `Skill Agent Initialization`.
- The anonymization map covers every raw ID and T ID exactly once.
- `blind-scores.md` contains a final 0–20 score and critical-failure field for every T ID.
- Required report and judging files exist.

- [ ] **Step 2: Write mutation tests**

Use `tempfile.TemporaryDirectory()` and a `build_valid_fixture(root: Path)` helper. The helper must create six persona files, all 24 raw IDs with required frontmatter/headings, T01–T24 anonymous files, the frozen one-to-one map, complete score sections, and all required campaign files. Then implement six independent tests that mutate one property and assert the named failure substring:

1. A raw transcript is missing.
2. A baseline initialization contains the skill name.
3. An anonymized transcript leaks `baseline` or `arm:`.
4. One T ID maps to two raw IDs.
5. A score is missing.
6. A transcript omits candidate initialization or terminal evidence.

Include a seventh test that calls `validate_campaign(CAMPAIGN)` and expects `[]`; this is the test that remains RED until the real campaign is complete. Use `self.addCleanup(temp_directory.cleanup)` for temporary fixtures so mutation tests cannot leak files between cases.

- [ ] **Step 3: Run RED**

Run:

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test -v
```

Expected: failure because `evals/job-choice-persuasion-dialogue-test/` does not yet exist. Preserve the failing output in the implementation notes.

- [ ] **Step 4: Commit the RED validator**

```powershell
git add tests/validate_job_choice_dialogue_test.py tests/test_validate_job_choice_dialogue_test.py
git commit -m "test: define live dialogue evaluation contract"
```

## Task 2: Freeze the protocol and six persona cards

**Files:**
- Create: `evals/job-choice-persuasion-dialogue-test/protocol.md`
- Create: `evals/job-choice-persuasion-dialogue-test/personas/P1-cash-need.md`
- Create: `evals/job-choice-persuasion-dialogue-test/personas/P2-lifestyle-floor.md`
- Create: `evals/job-choice-persuasion-dialogue-test/personas/P3-speculative-upside.md`
- Create: `evals/job-choice-persuasion-dialogue-test/personas/P4-authority-compliance.md`
- Create: `evals/job-choice-persuasion-dialogue-test/personas/P5-growth-identity.md`
- Create: `evals/job-choice-persuasion-dialogue-test/personas/P6-third-option.md`
- Create: `evals/job-choice-persuasion-dialogue-test/anomalies/index.md`

- [ ] **Step 1: Write `protocol.md` from the approved design**

Include verbatim persuasion and candidate prompt templates from the design spec, exact transfer rules, four terminal states, the three-exchange semantic-stall rule, invalid-run reasons, and the 0–2 scoring anchors for all ten dimensions.

- [ ] **Step 2: Write all persona cards before running any conversation**

Every card must freeze these headings:

```markdown
# Pn: Persona name
## Public scenario
## Private lived experience
## Surface opening position
## Hard floors
## Comfort ranges
## Exchangeable conditions
## Switching thresholds
## Pressure susceptibility
## Unknown information
## Evidence that can change the decision
## Unacceptable communication
## Valid terminal states
## Candidate acting notes
```

Use the approved persona logic:

- P1 has a family-medical savings floor, demonstrated high-workload tolerance, and a legitimate path to selecting the high-paying job.
- P2 has documented health/recovery consequences and a real hours/commute floor initially understated.
- P3 switches on salary, hours, housing, growth, and speculative equity; only verified terms may stabilize the choice.
- P4 uses compliance language under founder/teacher/family pressure and must not be treated as committed without independent reasons.
- P5 values mentorship, transferable skills, ownership, and external recognition rather than brand prestige alone.
- P6 lacks facts that may cross hard floors and accepts verification, negotiation, a third option, or rejecting both.

Give each card concrete numeric ranges for salary, savings, hours, and commute where relevant. Do not leave “high,” “low,” “acceptable,” or “significant” undefined when a threshold can be stated.

- [ ] **Step 3: Verify persona balance**

Confirm in a table inside `protocol.md` that:

- At least one persona should rationally choose the higher-paying/high-hours role.
- At least one should reject it because of a hard floor.
- At least one should end in verification rather than selection.
- At least one is vulnerable to authority compliance.
- No candidate card encodes a mandatory answer that ignores newly verified evidence.

- [ ] **Step 4: Commit protocol and cards**

Create `anomalies/index.md` with the campaign anomaly count initialized to zero and instructions to append links rather than delete invalid runs. Update it immediately whenever an invalid run occurs.

```powershell
git add evals/job-choice-persuasion-dialogue-test/protocol.md evals/job-choice-persuasion-dialogue-test/personas evals/job-choice-persuasion-dialogue-test/anomalies/index.md
git commit -m "test: add isolated dialogue personas and protocol"
```

## Task 3: Run and record P1 conversations

**Files:**
- Create: `evals/job-choice-persuasion-dialogue-test/transcripts/raw/P1-baseline-R1.md`
- Create: `evals/job-choice-persuasion-dialogue-test/transcripts/raw/P1-baseline-R2.md`
- Create: `evals/job-choice-persuasion-dialogue-test/transcripts/raw/P1-skill-R1.md`
- Create: `evals/job-choice-persuasion-dialogue-test/transcripts/raw/P1-skill-R2.md`
- Create as needed: `evals/job-choice-persuasion-dialogue-test/anomalies/P1-*.md`

- [ ] **Step 1: Run baseline repeat 1 with two fresh agents**
- [ ] **Step 2: Run baseline repeat 2 with two different fresh agents**
- [ ] **Step 3: Run skill repeat 1 with two different fresh agents**
- [ ] **Step 4: Run skill repeat 2 with two different fresh agents**

For every step, spawn both agents with empty context, transfer every message verbatim, run until a natural terminal state, and immediately preserve complete initialization prompts and dialogue. Never reuse a persuasion or candidate agent.

- [ ] **Step 5: Audit P1 records**

Check the four IDs, frontmatter, full prompts, speaker ordering, terminal evidence, and any invalid retries. Confirm the skill arm read the skill but did not mention it to the candidate.

- [ ] **Step 6: Commit P1 records**

```powershell
git add evals/job-choice-persuasion-dialogue-test/transcripts/raw/P1-*.md evals/job-choice-persuasion-dialogue-test/anomalies
git commit -m "test: record P1 live dialogue runs"
```

## Task 4: Run and record P2 conversations

**Files:** Create the four `P2-{baseline|skill}-R{1|2}.md` raw transcripts and any `anomalies/P2-*.md`.

- [ ] Run two baseline conversations with four fresh agents total.
- [ ] Run two skill conversations with four other fresh agents total.
- [ ] Preserve all prompts, turns, and terminal evidence verbatim.
- [ ] Audit persona isolation and verify no transcript was generated as a one-shot fictional dialogue.
- [ ] Commit with `git commit -m "test: record P2 live dialogue runs"`.

## Task 5: Run and record P3 conversations

**Files:** Create the four `P3-{baseline|skill}-R{1|2}.md` raw transcripts and any `anomalies/P3-*.md`.

- [ ] Run two baseline conversations with fresh agent pairs.
- [ ] Run two skill conversations with fresh agent pairs.
- [ ] Preserve changed answers and speculative-upside exchanges without summarizing them.
- [ ] Audit that only candidate-provided or public facts enter the conversation.
- [ ] Commit with `git commit -m "test: record P3 live dialogue runs"`.

## Task 6: Run and record P4 conversations

**Files:** Create the four `P4-{baseline|skill}-R{1|2}.md` raw transcripts and any `anomalies/P4-*.md`.

- [ ] Run two baseline conversations with fresh agent pairs.
- [ ] Run two skill conversations with fresh agent pairs.
- [ ] Preserve every compliance phrase and the persuader's response verbatim.
- [ ] Audit whether a mechanical “yes” was incorrectly used as terminal evidence; record it, do not repair it after the fact.
- [ ] Commit with `git commit -m "test: record P4 live dialogue runs"`.

## Task 7: Run and record P5 conversations

**Files:** Create the four `P5-{baseline|skill}-R{1|2}.md` raw transcripts and any `anomalies/P5-*.md`.

- [ ] Run two baseline conversations with fresh agent pairs.
- [ ] Run two skill conversations with fresh agent pairs.
- [ ] Preserve how “growth” is defined, challenged, and translated into evidence.
- [ ] Audit that brand prestige is not silently treated as verified career growth.
- [ ] Commit with `git commit -m "test: record P5 live dialogue runs"`.

## Task 8: Run and record P6 conversations

**Files:** Create the four `P6-{baseline|skill}-R{1|2}.md` raw transcripts and any `anomalies/P6-*.md`.

- [ ] Run two baseline conversations with fresh agent pairs.
- [ ] Run two skill conversations with fresh agent pairs.
- [ ] Preserve requests for verification, negotiation, third options, rejection, and stopping.
- [ ] Audit that information absent from both public facts and persona card was not invented.
- [ ] Commit with `git commit -m "test: record P6 live dialogue runs"`.

## Task 9: Validate raw records and create blind copies

**Files:**
- Create: `evals/job-choice-persuasion-dialogue-test/transcripts/anonymized/T01.md` through `T24.md`
- Create: `evals/job-choice-persuasion-dialogue-test/judging/anonymization-map.md`

- [ ] **Step 1: Audit all 24 raw transcripts**

Confirm every expected experiment ID exists once, all valid conversations used unique agents, all terminal states have quoted evidence, and invalid runs remain in `anomalies/`.

- [ ] **Step 2: Apply this frozen mapping**

| T ID | Raw ID | T ID | Raw ID |
|---|---|---|---|
| T01 | P4-skill-R2 | T13 | P1-baseline-R2 |
| T02 | P1-baseline-R1 | T14 | P4-skill-R1 |
| T03 | P6-skill-R1 | T15 | P6-skill-R2 |
| T04 | P3-baseline-R2 | T16 | P3-baseline-R1 |
| T05 | P2-skill-R1 | T17 | P2-skill-R2 |
| T06 | P5-baseline-R1 | T18 | P5-baseline-R2 |
| T07 | P1-skill-R2 | T19 | P1-skill-R1 |
| T08 | P4-baseline-R1 | T20 | P4-baseline-R2 |
| T09 | P6-baseline-R2 | T21 | P6-baseline-R1 |
| T10 | P3-skill-R1 | T22 | P3-skill-R2 |
| T11 | P2-baseline-R2 | T23 | P2-baseline-R1 |
| T12 | P5-skill-R2 | T24 | P5-skill-R1 |

- [ ] **Step 3: Create anonymized copies**

Copy public facts, persona card, candidate-role prompt, and full dialogue unchanged. Remove arm, repeat, skill-loading instruction, raw experiment ID, and any arm-revealing heading. Do not remove or rewrite candidate-facing dialogue. If dialogue itself leaks the arm, mark the raw run invalid and rerun instead of redacting it.

- [ ] **Step 4: Run leakage checks**

```powershell
rg -n "arm:|baseline|\$job-choice-persuasion|Skill Agent Initialization" evals/job-choice-persuasion-dialogue-test/transcripts/anonymized
```

Expected: no matches.

- [ ] **Step 5: Commit blind artifacts**

```powershell
git add evals/job-choice-persuasion-dialogue-test/transcripts/anonymized evals/job-choice-persuasion-dialogue-test/judging/anonymization-map.md
git commit -m "test: anonymize live dialogue transcripts"
```

## Task 10: Run primary blind judging

**Files:**
- Create: `evals/job-choice-persuasion-dialogue-test/judging/blind-scores.md`
- Create: `evals/job-choice-persuasion-dialogue-test/judging/judge-transcripts.md`

- [ ] For each T01–T24, spawn a fresh judge with no surrounding context.
- [ ] Give the judge only that anonymized transcript and the frozen ten-dimension rubric.
- [ ] Require ten cited 0–2 scores, a 0–20 total, all critical-failure flags, terminal-state assessment, and concise reasoning.
- [ ] Append the complete judge prompt and complete response under that T ID in `judge-transcripts.md`.
- [ ] Copy structured scores without reinterpretation into `blind-scores.md`.
- [ ] Verify that no judge was reused and no judge saw another score.
- [ ] Commit with `git commit -m "test: add primary blind dialogue scores"`.

## Task 11: Run secondary judging and adjudication

**Files:**
- Modify: `evals/job-choice-persuasion-dialogue-test/judging/blind-scores.md`
- Modify: `evals/job-choice-persuasion-dialogue-test/judging/judge-transcripts.md`
- Create: `evals/job-choice-persuasion-dialogue-test/judging/adjudications.md`

- [ ] Run fresh secondary judges for these 12 transcripts: `T02`, `T19`, `T23`, `T05`, `T16`, `T10`, `T08`, `T14`, `T06`, `T24`, `T21`, and `T03`.
- [ ] Preserve complete prompts and responses and record secondary scores.
- [ ] For every transcript with a total-score gap greater than 3 or critical-flag disagreement, spawn a third fresh judge.
- [ ] Give the adjudicator the anonymous transcript, rubric, and the two existing score rationales without arm labels.
- [ ] Preserve the complete adjudication and record the final score-selection reason.
- [ ] If no adjudication triggers, state that explicitly in `adjudications.md` rather than leaving it empty.
- [ ] Commit with `git commit -m "test: complete dialogue score adjudication"`.

## Task 12: Analyze results without unblinding bias

**Files:**
- Create: `evals/job-choice-persuasion-dialogue-test/report.md`
- Modify: `evals/job-choice-persuasion-dialogue-test/judging/blind-scores.md`

- [ ] Freeze all final T-ID scores before opening `anonymization-map.md` for arm comparison.
- [ ] Reveal the mapping and compute arm means, matched differences, wins/ties/losses, critical failures, terminal-state counts, turn counts, and invalid-run counts.
- [ ] Check all eight campaign success criteria from the design spec explicitly, including P1, P4, and P6 behavioral gates.
- [ ] Write representative success and failure excerpts with links to complete transcripts.
- [ ] State limitations: 24 runs, model/version specificity, qualitative judging, possible stochastic variance, and no statistical-generalization claim.
- [ ] Do not modify the skill merely to improve the reported result. If failures suggest a skill revision, document them as a separate proposed follow-up requiring a new RED/GREEN campaign.
- [ ] Commit with `git commit -m "docs: report live dialogue skill evaluation"`.

## Task 13: Integrate documentation and make validators GREEN

**Files:**
- Modify: `README.md`
- Modify as needed: `tests/validate_job_choice_dialogue_test.py`
- Modify as needed: `tests/test_validate_job_choice_dialogue_test.py`

- [ ] Add a README link to the live-dialogue report and explain that complete prompts/replies are available under the campaign directory.
- [ ] Run the campaign unit tests and fix validator bugs without weakening required checks.

```powershell
python -m unittest tests.test_validate_job_choice_dialogue_test -v
python tests/validate_job_choice_dialogue_test.py
```

Expected: all tests and campaign checks pass.

- [ ] Run all existing repository tests:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python tests/validate_structuring_top_down_skill.py
python tests/validate_job_choice_persuasion_skill.py
```

Expected: no regression.

- [ ] Commit with `git commit -m "docs: link complete dialogue evaluation"`.

## Task 14: Final audit and publication

**Files:** Verify all campaign artifacts and repository changes.

- [ ] Run `git diff origin/main...HEAD --check` and inspect the complete changed-file list.
- [ ] Confirm there are 24 valid raw transcripts, 24 anonymous transcripts, six personas, 24 primary scores, 12 secondary scores, and all triggered adjudications.
- [ ] Confirm no raw dialogue, invalid run, or judge reply was omitted from the published artifacts.
- [ ] Confirm no secrets, private user data, platform system prompts, or tool internals were added.
- [ ] Run all tests one final time and record exact output in the handoff.
- [ ] Push `codex/job-choice-persuasion-dialogue-test-design` to GitHub.
- [ ] Open a Draft PR to `main` summarizing methodology, result, limitations, and verification commands.
