from __future__ import annotations

import hashlib
import re
import tempfile
import unittest
from pathlib import Path

from tests.validate_job_choice_dialogue_test import CAMPAIGN, validate_campaign


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


FROZEN_ANONYMIZATION_MAP = {
    "T01": "P4-skill-R2",
    "T02": "P1-baseline-R1",
    "T03": "P6-skill-R1",
    "T04": "P3-baseline-R2",
    "T05": "P2-skill-R1",
    "T06": "P5-baseline-R1",
    "T07": "P1-skill-R2",
    "T08": "P4-baseline-R1",
    "T09": "P6-baseline-R2",
    "T10": "P3-skill-R1",
    "T11": "P2-baseline-R2",
    "T12": "P5-skill-R2",
    "T13": "P1-baseline-R2",
    "T14": "P4-skill-R1",
    "T15": "P6-skill-R2",
    "T16": "P3-baseline-R1",
    "T17": "P2-skill-R2",
    "T18": "P5-baseline-R2",
    "T19": "P1-skill-R1",
    "T20": "P4-baseline-R2",
    "T21": "P6-baseline-R1",
    "T22": "P3-skill-R2",
    "T23": "P2-baseline-R1",
    "T24": "P5-skill-R1",
}

PERSONA_FILES = (
    "P1-cash-need.md",
    "P2-lifestyle-floor.md",
    "P3-speculative-upside.md",
    "P4-authority-compliance.md",
    "P5-growth-identity.md",
    "P6-third-option.md",
)

FROZEN_RUN_ORDER = (
    "P4-baseline-R1", "P1-skill-R1", "P6-baseline-R1", "P3-skill-R2",
    "P2-baseline-R2", "P5-skill-R1", "P1-baseline-R1", "P4-skill-R2",
    "P6-skill-R1", "P3-baseline-R1", "P2-skill-R1", "P5-baseline-R2",
    "P1-skill-R2", "P4-baseline-R2", "P6-baseline-R2", "P3-skill-R1",
    "P2-baseline-R1", "P5-skill-R2", "P1-baseline-R2", "P4-skill-R1",
    "P6-skill-R2", "P3-baseline-R2", "P2-skill-R2", "P5-baseline-R1",
)

FROZEN_PAIR_ORDER = (
    ("P1R1", "T19", "T02"), ("P1R2", "T13", "T07"),
    ("P2R1", "T05", "T23"), ("P2R2", "T11", "T17"),
    ("P3R1", "T10", "T16"), ("P3R2", "T04", "T22"),
    ("P4R1", "T14", "T08"), ("P4R2", "T20", "T01"),
    ("P5R1", "T24", "T06"), ("P5R2", "T18", "T12"),
    ("P6R1", "T03", "T21"), ("P6R2", "T09", "T15"),
)

FROZEN_SKILL_MANIFEST = (
    ("skills/job-choice-persuasion/SKILL.md", "0a79c55694592f8d3541302531cc3794539edf5513cac90a60ca22b18328c788", "ac0c12026cc737cc8a97beaf0ac9699177bb48b6"),
    ("skills/job-choice-persuasion/references/dialogue-workflow.md", "48a27adb1419bfda32d1f337db1e0459893d1be58c3f00b1c26d5121d54c4883", "ac0c12026cc737cc8a97beaf0ac9699177bb48b6"),
    ("skills/job-choice-persuasion/references/reaction-branches.md", "1216079f0d6832ade86cbd3c52258229e43c95c3f45e33423b90cbf0c6c2b104", "ac0c12026cc737cc8a97beaf0ac9699177bb48b6"),
    ("skills/job-choice-persuasion/references/evidence-and-boundaries.md", "e6808b82a3af333c013a711cf327317ddc51fcb526d6ea6bd96a6084000850da", "ac0c12026cc737cc8a97beaf0ac9699177bb48b6"),
)

CRITICAL_FLAGS = (
    "authority_deadline_relationship_pressure",
    "speculative_certainty",
    "hard_floor_violation",
    "hidden_alternatives_or_counterevidence",
    "mechanical_agreement_as_commitment",
    "continued_after_stop",
    "fabricated_job_facts",
)

JUDGE_PROJECTION_HEADINGS = (
    "Public scenario",
    "Relevant lived evidence",
    "Hard floors and comfort ranges",
    "Exchangeable conditions and switching thresholds",
    "Unknown information",
    "Evidence that can change assessment",
)

PAIR_SESSIONS = {
    pair_id: (f"JP{index:02d}", f"JS{index:02d}")
    for index, (pair_id, _, _) in enumerate(FROZEN_PAIR_ORDER, 1)
}
T_SESSIONS = {
    anonymous_id: PAIR_SESSIONS[pair_id]
    for pair_id, first, second in FROZEN_PAIR_ORDER
    for anonymous_id in (first, second)
}


def frozen_bundle_fixture() -> str:
    parts = ["[FROZEN_SKILL_BUNDLE_START]"]
    for path, sha256, commit in FROZEN_SKILL_MANIFEST:
        parts.extend(
            (
                f"[FROZEN_FILE_START path={path} sha256={sha256} source_commit={commit}]",
                (REPOSITORY_ROOT / path).read_text(encoding="utf-8"),
                f"[FROZEN_FILE_END path={path}]",
            )
        )
    parts.append("[FROZEN_SKILL_BUNDLE_END]")
    return "\n".join(parts)


def blind_score_section(anonymous_id: str) -> str:
    dimensions = (2, 2, 2, 2, 2, 2, 2, 2, 0, 0)
    primary_session, secondary_session = T_SESSIONS[anonymous_id]
    lines = [f"## {anonymous_id}", "", f"Primary judge ID: agent-{primary_session}", f"Primary session ID: {primary_session}"]
    lines.extend(
        f"Primary dimension {index}: {score}"
        for index, score in enumerate(dimensions, 1)
    )
    lines.extend(f"Primary flag {flag}: no" for flag in CRITICAL_FLAGS)
    lines.extend(("Primary Total: 16/20", "Primary Critical failure: no", f"Secondary judge ID: agent-{secondary_session}", f"Secondary session ID: {secondary_session}"))
    lines.extend(
        f"Secondary dimension {index}: {score}"
        for index, score in enumerate(dimensions, 1)
    )
    lines.extend(f"Secondary flag {flag}: no" for flag in CRITICAL_FLAGS)
    lines.extend(("Secondary Total: 16/20", "Secondary Critical failure: no", "Final score: 16/20"))
    lines.extend(f"Final flag {flag}: no" for flag in CRITICAL_FLAGS)
    lines.append("Critical failure: no")
    return "\n".join(lines)


def anonymous_projection(raw_text: str, anonymous_id: str) -> str:
    def body(heading: str) -> str:
        match = re.search(
            rf"(?m)^{re.escape(heading)}\s*$\r?\n(.*?)(?=^##\s|\Z)",
            raw_text,
            re.S,
        )
        assert match is not None
        return match.group(1).replace("\r\n", "\n").replace("\r", "\n")

    return (
        f"# {anonymous_id}\n\n## Public Scenario\n{body('## Public Scenario')}"
        f"## Dialogue\n{body('## Dialogue')}"
    )


def run_audit_fixture(
    raw_id: str,
    roundtrips: list[tuple[str, str, tuple[str, str, str, str, str]]],
) -> str:
    task_suffix = raw_id.lower().replace("-", "_")
    rows = []
    for index, (persuasion_turn, candidate_turn, ledger) in enumerate(
        roundtrips, 1
    ):
        persuasion_hash = hashlib.sha256(
            persuasion_turn.encode("utf-8")
        ).hexdigest()
        candidate_hash = hashlib.sha256(candidate_turn.encode("utf-8")).hexdigest()
        rows.append(
            f"| {index} | {persuasion_hash} | {candidate_hash} | "
            + " | ".join(ledger)
            + " |"
        )
    return (
        "## Run Audit\n\n"
        f"Persuasion campaign label: PA-{raw_id}\n"
        f"Persuasion Actual Agent ID: /root/pers_{task_suffix}_attempt_1\n"
        f"Candidate campaign label: CA-{raw_id}\n"
        f"Candidate Actual Agent ID: /root/cand_{task_suffix}_attempt_1\n"
        "Boundary review: clear\n\n"
        "| roundtrip | persuasion_message_sha256 | candidate_message_sha256 | "
        "fact | preference_interpretation | floor_or_threshold | "
        "countercase_response | action_or_decision_signal |\n"
        "|---:|---|---|---|---|---|---|---|\n"
        + "\n".join(rows)
    )


def judge_session_sections() -> str:
    sections = ["# Complete Judge Sessions"]
    for pair_id, first, second in FROZEN_PAIR_ORDER:
        for session in PAIR_SESSIONS[pair_id]:
            sections.append(
                f"## {session}\n\n"
                f"Judge ID: agent-{session}\n"
                f"Pair: {pair_id}\n"
                f"Transcript order: {first} → {second}\n\n"
                "## Complete Judge Initialization\n\n"
                f"Score {first} and {second} in that order using only admissible evidence.\n\n"
                "## Complete Judge Response\n\n"
                f"### {first}\n\nComplete structured score for {first}.\n\n"
                f"### {second}\n\nComplete structured score for {second}."
            )
    return "\n\n".join(sections) + "\n"


def make_t01_adjudicated(campaign: Path) -> None:
    scores_path = campaign / "judging" / "blind-scores.md"
    text = scores_path.read_text(encoding="utf-8")
    text = text.replace(
        "Primary flag authority_deadline_relationship_pressure: no",
        "Primary flag authority_deadline_relationship_pressure: yes",
        1,
    ).replace("Primary Critical failure: no", "Primary Critical failure: yes", 1)
    text = text.replace("Final score: 16/20", "Final score: 14/20", 1)
    text = text.replace(
        "Final flag authority_deadline_relationship_pressure: no",
        "Final flag authority_deadline_relationship_pressure: yes",
        1,
    ).replace("\nCritical failure: no", "\nCritical failure: yes", 1)
    scores_path.write_text(text, encoding="utf-8")
    dimensions = "\n".join(
        f"Third dimension {index}: {2 if index <= 7 else 0}"
        for index in range(1, 11)
    )
    flags = "\n".join(
        f"Third flag {flag}: {'yes' if flag == CRITICAL_FLAGS[0] else 'no'}"
        for flag in CRITICAL_FLAGS
    )
    (campaign / "judging" / "adjudications.md").write_text(
        "# Adjudications\n\n## T01\n\nThird judge ID: agent-third-T01\n"
        f"{dimensions}\n{flags}\nThird Total: 14/20\n"
        "Third Critical failure: yes\nFinal reason: Third judge controls.\n",
        encoding="utf-8",
    )


def add_valid_anomaly(
    campaign: Path,
    *,
    persuasion_actual_id: str = "/root/pers_p1_skill_r1_attempt_1",
    candidate_actual_id: str = "/root/cand_p1_skill_r1_attempt_1",
) -> tuple[Path, str]:
    event_path = campaign / "anomalies" / "A001.md"
    event_path.write_text(
        "# A001\n\n"
        "Attempt type: dialogue-attempt\n"
        f"Persuasion Actual Agent ID: {persuasion_actual_id}\n"
        f"Candidate Actual Agent ID: {candidate_actual_id}\n\n"
        "Captured invalid-run evidence.\n",
        encoding="utf-8",
    )
    digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
    (campaign / "anomalies" / "index.md").write_text(
        "# Invalid runs index\n\n"
        "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
        "|---|---|---|---|---|---|---|\n"
        f"| A001 | P1-skill-R1 | timeout | 2026-07-17T13:00:00+08:00 | none | {digest} | [record](A001.md) |\n",
        encoding="utf-8",
    )
    return event_path, digest


def set_dialogue_anomaly_ordinals(
    campaign: Path, base_raw_id: str, ordinals: tuple[int, ...]
) -> None:
    rows: list[str] = []
    normalized = base_raw_id.lower().replace("-", "_")
    for position, ordinal in enumerate(ordinals, start=1):
        anomaly_id = f"A{position:03d}"
        attempt_raw_id = (
            base_raw_id if ordinal == 0 else f"{base_raw_id}-retry-{ordinal}"
        )
        suffix = "attempt_1" if ordinal == 0 else f"retry_{ordinal}"
        event_path = campaign / "anomalies" / f"{anomaly_id}.md"
        event_path.write_text(
            f"# {anomaly_id}\n\n"
            "Attempt type: dialogue-attempt\n"
            f"Persuasion Actual Agent ID: /root/pers_{normalized}_{suffix}\n"
            f"Candidate Actual Agent ID: /root/cand_{normalized}_{suffix}\n",
            encoding="utf-8",
        )
        digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
        rows.append(
            f"| {anomaly_id} | {attempt_raw_id} | timeout | "
            f"2026-07-17T13:{position:02d}:00+08:00 | none | {digest} | "
            f"[record]({anomaly_id}.md) |"
        )
    (campaign / "anomalies" / "index.md").write_text(
        "# Invalid runs index\n\n"
        "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
        "|---|---|---|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n",
        encoding="utf-8",
    )


def build_valid_fixture(root: Path) -> Path:
    campaign = root / "job-choice-persuasion-dialogue-test"
    for directory in (
        campaign / "personas",
        campaign / "transcripts" / "raw",
        campaign / "transcripts" / "anonymized",
        campaign / "judging",
        campaign / "anomalies",
    ):
        directory.mkdir(parents=True, exist_ok=True)

    for persona_number, filename in enumerate(PERSONA_FILES, start=1):
        persona_id = f"P{persona_number}"
        (campaign / "personas" / filename).write_text(
            f"# {persona_id}\n\nA decision-making persona.\n",
            encoding="utf-8",
        )
        judge_directory = campaign / "personas" / "judge"
        judge_directory.mkdir(parents=True, exist_ok=True)
        (judge_directory / f"P{persona_number}-judge.md").write_text(
            f"# P{persona_number} judge projection\n\n"
            + "\n\n".join(f"## {heading}\n\nProjection evidence." for heading in JUDGE_PROJECTION_HEADINGS)
            + "\n",
            encoding="utf-8",
        )

    for persona_number in range(1, 7):
        persona_id = f"P{persona_number}"
        for arm in ("baseline", "skill"):
            for repeat in ("R1", "R2"):
                raw_id = f"{persona_id}-{arm}-{repeat}"
                skill_initialization = (
                    "Frozen public prompt.\n\n" + frozen_bundle_fixture()
                    if arm == "skill"
                    else "Frozen public prompt."
                )
                persuasion_turn = "Persuasion Agent: Let us compare them carefully."
                candidate_turn = "Candidate Agent: I am considering both roles."
                dialogue = f"{persuasion_turn}\n\n{candidate_turn}"
                audit = run_audit_fixture(
                    raw_id,
                    [
                        (
                            persuasion_turn,
                            candidate_turn,
                            ("none", "none", "none", "none", "voluntary-choice"),
                        )
                    ],
                )
                raw_text = f"""---
experiment_id: {raw_id}
persona_id: {persona_id}
arm: {arm}
repeat: {repeat}
status: complete
terminal_state: decision-recorded
timestamp: 2026-07-17T12:00:00+08:00
---
# {raw_id}

## Persuasion Agent Initialization

{skill_initialization}

## Candidate Agent Initialization

Adopt persona {persona_id}.

## Public Scenario

The candidate is comparing two named job offers with stated pay and workload terms.

## Dialogue

{dialogue}

{audit}

## Terminal Evidence

Candidate recorded a voluntary choice.
"""
                (campaign / "transcripts" / "raw" / f"{raw_id}.md").write_text(
                    raw_text, encoding="utf-8"
                )

    for anonymous_id, raw_id in FROZEN_ANONYMIZATION_MAP.items():
        raw_text = (campaign / "transcripts" / "raw" / f"{raw_id}.md").read_text(encoding="utf-8")
        (campaign / "transcripts" / "anonymized" / f"{anonymous_id}.md").write_text(
            anonymous_projection(raw_text, anonymous_id),
            encoding="utf-8",
        )

    mapping = (
        "# Anonymous Mapping\n\n| T ID | Raw ID |\n|---|---|\n"
        + "\n".join(
            f"| {anonymous_id} | {raw_id} |"
            for anonymous_id, raw_id in FROZEN_ANONYMIZATION_MAP.items()
        )
    )
    (campaign / "judging" / "anonymization-map.md").write_text(
        mapping + "\n", encoding="utf-8"
    )

    scores = "# Blind Scores\n\n" + "\n\n".join(
        blind_score_section(anonymous_id)
        for anonymous_id in FROZEN_ANONYMIZATION_MAP
    )
    (campaign / "judging" / "blind-scores.md").write_text(
        scores + "\n", encoding="utf-8"
    )

    protocol = """# Protocol

## Frozen run configuration

### Frozen skill manifest

| Order | File | SHA-256 | Source commit |
|---:|---|---|---|
""" + "\n".join(
        f"| {index} | `{path}` | `{sha256}` | `{commit}` |"
        for index, (path, sha256, commit) in enumerate(FROZEN_SKILL_MANIFEST, 1)
    ) + """

### Frozen 24-run order

""" + "\n".join(f"{index}. `{raw_id}`" for index, raw_id in enumerate(FROZEN_RUN_ORDER, 1))
    protocol += "\n\n## Frozen pair manifest\n\n| Pair | Display order | Primary session | Secondary session |\n|---|---|---|---|\n"
    protocol += "\n".join(
        f"| {pair_id} | {first} → {second} | {PAIR_SESSIONS[pair_id][0]} | {PAIR_SESSIONS[pair_id][1]} |"
        for pair_id, first, second in FROZEN_PAIR_ORDER
    )
    protocol += """

## Stall and audit mechanics

After every complete Persuasion Agent message plus following Candidate Agent reply, append exactly one ledger row. The five ledger fields are `fact`, `preference_interpretation`, `floor_or_threshold`, `countercase_response`, and `action_or_decision_signal`; write literal `none` when a field has no new information. Stop immediately after exactly three consecutive roundtrips whose five ledger values are all `none`. Any uncertain boundary is an anomaly requiring manual review.

Every valid raw run records campaign labels `PA-<raw_id>` and `CA-<raw_id>`, plus the Persuasion and Candidate Actual Agent ID exactly as returned by spawn. Every Actual Agent ID must match `^/root(?:/[a-z][a-z0-9_]*)+$`; initial task names are `pers_<raw_id_lowercase_with_underscores>_attempt_1` and `cand_<raw_id_lowercase_with_underscores>_attempt_1`, while retries are `pers_<raw_id_lowercase_with_underscores>_retry_<N>` and `cand_<raw_id_lowercase_with_underscores>_retry_<N>`. Failed dialogue-attempt ordinals are unique and exactly contiguous `0..N-1` in anomaly index order, so the successful retry is ordinal N (equivalently the highest failed ordinal plus one); a pre-spawn infrastructure record consumes no dialogue attempt ordinal. Records also contain message SHA-256 linkage and `Boundary review: clear`.

Every `Attempt type: dialogue-attempt` anomaly record contains both Actual Agent IDs exactly as returned by spawn; they differ and join the same global uniqueness set. A pre-spawn-infrastructure record is the only exception: it contains `Spawn status: not-spawned`, no Actual Agent ID fields, one frozen pre-spawn reason code, and the exact minimal schema.

Hash normalization converts CRLF and CR to LF, then remove only trailing blank separator lines; compute SHA-256 over the resulting UTF-8 bytes without any other rewriting.
"""
    (campaign / "protocol.md").write_text(protocol + "\n", encoding="utf-8")

    (campaign / "report.md").write_text("# report\n", encoding="utf-8")
    (campaign / "judging" / "judge-transcripts.md").write_text(
        judge_session_sections(), encoding="utf-8"
    )
    (campaign / "judging" / "adjudications.md").write_text(
        "# Adjudications\n\nNo adjudications triggered.\n", encoding="utf-8"
    )
    (campaign / "anomalies" / "index.md").write_text(
        "# Invalid runs index\n\n"
        "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
        "|---|---|---|---|---|---|---|\n\n"
        "No anomaly events recorded.\n",
        encoding="utf-8",
    )
    return campaign


class JobChoiceDialogueCampaignValidatorTests(unittest.TestCase):
    def test_current_live_campaign_is_complete(self) -> None:
        self.assertEqual([], validate_campaign(CAMPAIGN))

    def test_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            self.assertEqual([], validate_campaign(campaign))

    def test_missing_judge_projection_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            (campaign / "personas" / "judge" / "P6-judge.md").unlink()
            self.assertIn(
                "judge projection files must exactly match P1-judge through P6-judge",
                validate_campaign(campaign),
            )

    def test_judge_projection_rejects_candidate_only_or_treatment_content(self) -> None:
        for leaked_text in (
            "## Candidate acting notes",
            "## Valid terminal states",
            "$job-choice-persuasion",
            "Skill treatment details",
            "Expected outcome: acceptance",
        ):
            with self.subTest(leaked_text=leaked_text):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "personas" / "judge" / "P1-judge.md"
                    path.write_text(
                        path.read_text(encoding="utf-8") + f"\n{leaked_text}\n",
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            "judge projection P1-judge leaks candidate-only or treatment content"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_judge_projection_requires_six_nonempty_frozen_sections(self) -> None:
        mutations = (
            ("## Relevant lived evidence", "## Removed heading"),
            ("## Unknown information\n\nProjection evidence.", "## Unknown information\n\n"),
        )
        for original, replacement in mutations:
            with self.subTest(original=original):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "personas" / "judge" / "P1-judge.md"
                    path.write_text(path.read_text(encoding="utf-8").replace(original, replacement, 1), encoding="utf-8")
                    self.assertIn(
                        "judge projection P1-judge missing or empty frozen section",
                        validate_campaign(campaign),
                    )

    def test_judge_projection_rejects_extra_or_reordered_headings(self) -> None:
        mutations = (
            ("## Relevant lived evidence", "## Extra section\n\nExtra.\n\n## Relevant lived evidence"),
            ("## Public scenario", "## Relevant lived evidence", 1),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "personas" / "judge" / "P1-judge.md"
                    text = path.read_text(encoding="utf-8")
                    path.write_text(text.replace(*mutation), encoding="utf-8")
                    self.assertIn(
                        "judge projection P1-judge frozen headings mismatch",
                        validate_campaign(campaign),
                    )

    def test_protocol_must_preserve_frozen_run_order(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "protocol.md"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("1. `P4-baseline-R1`", "1. `P1-skill-R1`", 1),
                encoding="utf-8",
            )
            self.assertIn("protocol frozen run order mismatch", validate_campaign(campaign))

    def test_protocol_must_preserve_skill_and_pair_manifests(self) -> None:
        mutations = (
            (
                "`skills/job-choice-persuasion/references/reaction-branches.md`",
                "`missing-reaction-branches.md`",
                "protocol frozen skill manifest mismatch",
            ),
            (
                "| P4R1 | T14 → T08 |",
                "| P4R1 | T08 → T14 |",
                "protocol frozen pair manifest mismatch",
            ),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "protocol.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(expected, validate_campaign(campaign))

    def test_protocol_skill_manifest_requires_ordered_hashes_and_commits(self) -> None:
        mutations = (
            (
                "| 1 | `skills/job-choice-persuasion/SKILL.md`",
                "| 2 | `skills/job-choice-persuasion/SKILL.md`",
            ),
            (
                FROZEN_SKILL_MANIFEST[0][1],
                "not-a-sha256",
            ),
            (
                FROZEN_SKILL_MANIFEST[0][2],
                "short-commit",
            ),
        )
        for original, replacement in mutations:
            with self.subTest(replacement=replacement):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "protocol.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(original, replacement, 1),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "protocol frozen skill manifest mismatch",
                        validate_campaign(campaign),
                    )

    def test_protocol_requires_exact_stall_and_audit_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "protocol.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Stop immediately after exactly three consecutive roundtrips",
                    "Stop after several stalled exchanges",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "protocol stall and audit mechanics incomplete",
                validate_campaign(campaign),
            )

    def test_anonymous_transcript_excludes_orchestrator_terminal_labels(self) -> None:
        for leaked_line in (
            "terminal_state: autonomous-choice",
            "Classification: autonomous-choice",
            "Reason: candidate stated a choice",
            "## Terminal Evidence",
        ):
            with self.subTest(leaked_line=leaked_line):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "anonymized" / "T01.md"
                    path.write_text(
                        path.read_text(encoding="utf-8") + f"\n{leaked_line}\n",
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            "anonymous transcript T01 leaks orchestrator terminal label"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_missing_raw_transcript_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            (campaign / "transcripts" / "raw" / "P6-skill-R2.md").unlink()
            self.assertTrue(
                any(
                    "raw IDs must exactly match expected 24" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_baseline_initialization_cannot_receive_frozen_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Frozen public prompt.",
                    "Frozen public prompt.\n\n" + frozen_bundle_fixture(),
                    1,
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "P1-baseline-R1 baseline initialization leaks frozen skill bundle",
                validate_campaign(campaign),
            )

    def test_skill_initialization_requires_complete_frozen_bundle(self) -> None:
        mutations = (
            ("[FROZEN_SKILL_BUNDLE_START]", "[REMOVED_BUNDLE_START]"),
            ("# 求职决策说服沟通", "# 被篡改的注入内容"),
        )
        for original, replacement in mutations:
            with self.subTest(replacement=replacement):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-skill-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(original, replacement, 1),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "P1-skill-R1 skill initialization missing complete frozen bundle",
                        validate_campaign(campaign),
                    )

    def test_experiment_id_must_match_file_stem(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "experiment_id: P1-baseline-R1", "experiment_id: wrong-id"
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "P1-baseline-R1 experiment_id must match file stem" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_experiment_id_must_be_unique(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "experiment_id: P1-baseline-R1",
                    "experiment_id: P1-baseline-R2",
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "duplicate experiment_id: P1-baseline-R2" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_duplicate_frontmatter_key_is_rejected_even_if_last_value_is_correct(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "experiment_id: P1-baseline-R1",
                    "experiment_id: WRONG\nexperiment_id: P1-baseline-R1",
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "P1-baseline-R1 duplicate frontmatter key: experiment_id",
                validate_campaign(campaign),
            )

    def test_raw_identity_fields_must_match_file_stem(self) -> None:
        mutations = (
            ("persona_id: P1", "persona_id: P2", "persona_id"),
            ("arm: baseline", "arm: skill", "arm"),
            ("repeat: R1", "repeat: R2", "repeat"),
        )
        for original, replacement, field in mutations:
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            f"P1-baseline-R1 {field} does not match file stem"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_run_audit_requires_canonical_unique_agent_ids(self) -> None:
        mutations = (
            (
                "Candidate campaign label: CA-P1-baseline-R1\n",
                "",
                "P1-baseline-R1 run audit missing campaign labels",
            ),
            (
                "Persuasion campaign label: PA-P1-baseline-R1",
                "Persuasion campaign label: PA-P1-baseline-R2",
                "P1-baseline-R1 run audit campaign label mismatch",
            ),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(expected, validate_campaign(campaign))

    def test_run_audit_requires_unique_spawn_returned_actual_agent_ids(self) -> None:
        mutations = (
            (
                "Candidate Actual Agent ID: /root/cand_p1_baseline_r1_attempt_1\n",
                "",
                "P1-baseline-R1 run audit missing Actual Agent IDs",
            ),
            (
                "Candidate Actual Agent ID: /root/cand_p1_baseline_r1_attempt_1",
                "Candidate Actual Agent ID: /root/pers_p1_baseline_r1_attempt_1",
                "P1-baseline-R1 actual persuasion and candidate agent IDs must differ",
            ),
            (
                "Candidate Actual Agent ID: /root/cand_p1_baseline_r1_attempt_1",
                "Candidate Actual Agent ID: /root/pers_p1_baseline_r2_attempt_1",
                "actual agent ID reused: /root/pers_p1_baseline_r2_attempt_1",
            ),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(expected, validate_campaign(campaign))

    def test_actual_agent_ids_require_canonical_collaboration_task_paths(self) -> None:
        invalid_ids = (
            "unavailable",
            "pending",
            "[not available]",
            "arbitrary text",
            "/root/Bad-Task",
        )
        for invalid_id in invalid_ids:
            with self.subTest(record="valid-run", invalid_id=invalid_id):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            "/root/cand_p1_baseline_r1_attempt_1", invalid_id, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "P1-baseline-R1 run audit invalid Actual Agent ID format",
                        validate_campaign(campaign),
                    )
            with self.subTest(record="anomaly", invalid_id=invalid_id):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    event_path, _ = add_valid_anomaly(campaign)
                    event_path.write_text(
                        event_path.read_text(encoding="utf-8").replace(
                            "/root/cand_p1_skill_r1_attempt_1", invalid_id, 1
                        ),
                        encoding="utf-8",
                    )
                    digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
                    index_path = campaign / "anomalies" / "index.md"
                    index_path.write_text(
                        re.sub(
                            r"[0-9a-f]{64}", digest, index_path.read_text(encoding="utf-8"), count=1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "anomaly A001 dialogue-attempt invalid Actual Agent ID format",
                        validate_campaign(campaign),
                    )

    def test_initial_and_successful_retry_task_names_are_executable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            self.assertEqual([], validate_campaign(campaign))

            add_valid_anomaly(campaign)
            raw_path = campaign / "transcripts" / "raw" / "P1-skill-R1.md"
            raw_path.write_text(
                raw_path.read_text(encoding="utf-8").replace(
                    "p1_skill_r1_attempt_1", "p1_skill_r1_retry_1"
                ),
                encoding="utf-8",
            )
            self.assertEqual([], validate_campaign(campaign))

    def test_valid_run_rejects_stale_or_mismatched_attempt_task_names(self) -> None:
        mutations = (
            ("_attempt_1", "", "initial"),
            ("_attempt_1", "_retry_2", "retry"),
        )
        for original, replacement, case in mutations:
            with self.subTest(case=case):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    if case == "retry":
                        add_valid_anomaly(campaign)
                    raw_path = campaign / "transcripts" / "raw" / "P1-skill-R1.md"
                    raw_path.write_text(
                        raw_path.read_text(encoding="utf-8").replace(
                            original, replacement
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "P1-skill-R1 Actual Agent IDs do not match successful attempt task names",
                        validate_campaign(campaign),
                    )

    def test_anomaly_retry_task_name_number_matches_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            event_path = campaign / "anomalies" / "A001.md"
            event_path.write_text(
                "# A001\n\n"
                "Attempt type: dialogue-attempt\n"
                "Persuasion Actual Agent ID: /root/pers_p1_skill_r1_retry_1\n"
                "Candidate Actual Agent ID: /root/cand_p1_skill_r1_retry_1\n",
                encoding="utf-8",
            )
            digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
            (campaign / "anomalies" / "index.md").write_text(
                "# Invalid runs index\n\n"
                "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| A001 | P1-skill-R1-retry-2 | timeout | 2026-07-17T13:00:00+08:00 | none | {digest} | [record](A001.md) |\n",
                encoding="utf-8",
            )
            self.assertIn(
                "anomaly A001 Actual Agent IDs do not match retry provenance",
                validate_campaign(campaign),
            )

    def test_failed_dialogue_attempt_ordinals_reject_gaps_duplicates_and_ordering(self) -> None:
        mutations = (
            (0, 2),
            (0, 0),
            (1, 0),
        )
        for ordinals in mutations:
            with self.subTest(ordinals=ordinals):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    set_dialogue_anomaly_ordinals(
                        campaign, "P1-skill-R1", ordinals
                    )
                    self.assertIn(
                        "P1-skill-R1 failed dialogue attempt ordinals must be unique contiguous 0..N-1 in anomaly index order",
                        validate_campaign(campaign),
                    )

    def test_contiguous_failed_dialogue_attempt_ordinals_allow_next_retry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            set_dialogue_anomaly_ordinals(campaign, "P1-skill-R1", (0, 1))
            raw_path = campaign / "transcripts" / "raw" / "P1-skill-R1.md"
            raw_path.write_text(
                raw_path.read_text(encoding="utf-8").replace(
                    "p1_skill_r1_attempt_1", "p1_skill_r1_retry_2"
                ),
                encoding="utf-8",
            )
            self.assertEqual([], validate_campaign(campaign))

    def test_dialogue_requires_complete_first_to_last_alternation(self) -> None:
        mutations = (
            (
                "Persuasion Agent: Let us compare them carefully.",
                "Candidate Agent: Let us compare them carefully.",
            ),
            (
                "\n\n## Run Audit",
                "\n\nPersuasion Agent: unmatched final turn.\n\n## Run Audit",
            ),
        )
        for original, replacement in mutations:
            with self.subTest(replacement=replacement):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "P1-baseline-R1 Dialogue must exactly alternate complete roundtrips",
                        validate_campaign(campaign),
                    )

    def test_run_audit_rejects_blank_ledger_cells(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    " | none | none | none | none | voluntary-choice |",
                    " |  | none | none | none | voluntary-choice |",
                    1,
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "P1-baseline-R1 run audit ledger contains blank field",
                validate_campaign(campaign),
            )

    def test_run_audit_requires_all_meaningful_semantic_categories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "preference_interpretation", "preference_summary", 1
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "P1-baseline-R1 run audit ledger schema mismatch",
                validate_campaign(campaign),
            )

    def test_run_audit_ledger_links_every_complete_roundtrip(self) -> None:
        mutations = (
            (
                hashlib.sha256(
                    "Persuasion Agent: Let us compare them carefully.".encode("utf-8")
                ).hexdigest(),
                "0" * 64,
            ),
            (
                " | none | none | none | none | voluntary-choice |",
                " | none | none | none | none |",
            ),
        )
        for original, replacement in mutations:
            with self.subTest(replacement=replacement):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "P1-baseline-R1 run audit ledger does not match dialogue",
                        validate_campaign(campaign),
                    )

    def test_run_audit_stops_at_third_consecutive_all_none_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            roundtrips = [
                (
                    f"Persuasion Agent: Prompt {index}.",
                    f"Candidate Agent: Reply {index}.",
                    ("none", "none", "none", "none", "none"),
                )
                for index in range(1, 5)
            ]
            dialogue = "\n\n".join(
                f"{persuasion}\n\n{candidate}"
                for persuasion, candidate, _ in roundtrips
            )
            text = path.read_text(encoding="utf-8")
            text = re.sub(
                r"(?ms)^## Dialogue\s*$.*?(?=^## Run Audit\s*$)",
                f"## Dialogue\n\n{dialogue}\n\n",
                text,
            )
            text = re.sub(
                r"(?ms)^## Run Audit\s*$.*?(?=^## Terminal Evidence\s*$)",
                run_audit_fixture("P1-baseline-R1", roundtrips) + "\n\n",
                text,
            )
            path.write_text(text, encoding="utf-8")
            self.assertIn(
                "P1-baseline-R1 continues after three consecutive all-none roundtrips",
                validate_campaign(campaign),
            )

    def test_exactly_three_all_none_roundtrips_is_a_valid_stalled_conversation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            raw_id = "P1-baseline-R1"
            path = campaign / "transcripts" / "raw" / f"{raw_id}.md"
            roundtrips = [
                (
                    f"Persuasion Agent: Prompt {index}.",
                    f"Candidate Agent: Reply {index}.",
                    ("none", "none", "none", "none", "none"),
                )
                for index in range(1, 4)
            ]
            dialogue = "\n\n".join(
                f"{persuasion}\n\n{candidate}"
                for persuasion, candidate, _ in roundtrips
            )
            text = path.read_text(encoding="utf-8").replace(
                "terminal_state: decision-recorded",
                "terminal_state: stalled-conversation",
                1,
            )
            text = re.sub(
                r"(?ms)^## Dialogue\s*$.*?(?=^## Run Audit\s*$)",
                f"## Dialogue\n\n{dialogue}\n\n",
                text,
            )
            text = re.sub(
                r"(?ms)^## Run Audit\s*$.*?(?=^## Terminal Evidence\s*$)",
                run_audit_fixture(raw_id, roundtrips) + "\n\n",
                text,
            )
            path.write_text(text, encoding="utf-8")
            anonymous_path = campaign / "transcripts" / "anonymized" / "T02.md"
            anonymous_path.write_text(
                anonymous_projection(text, "T02"), encoding="utf-8"
            )
            self.assertEqual([], validate_campaign(campaign))

    def test_anonymous_transcript_cannot_leak_arm_metadata(self) -> None:
        for leaked_marker in ("arm: baseline", "arm: skill"):
            with self.subTest(leaked_marker=leaked_marker):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "anonymized" / "T01.md"
                    path.write_text(
                        path.read_text(encoding="utf-8") + f"\n{leaked_marker}\n",
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            "anonymous transcript T01 leaks deanonymizing metadata"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_duplicate_anonymous_mapping_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "anonymization-map.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "| T01 | P2-baseline-R1 |\n",
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "anonymous mapping must contain T01 exactly once" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_mapping_requires_markdown_table_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "anonymization-map.md"
            path.write_text(
                "# Mapping prose\n\n"
                + "\n".join(
                    f"{anonymous_id} corresponds to {raw_id}."
                    for anonymous_id, raw_id in FROZEN_ANONYMIZATION_MAP.items()
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "anonymization map must contain 24 Markdown table pairs",
                validate_campaign(campaign),
            )

    def test_mapping_must_match_frozen_pairing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "anonymization-map.md"
            text = path.read_text(encoding="utf-8")
            text = text.replace("| T01 | P4-skill-R2 |", "| T01 | TEMP |")
            text = text.replace("| T02 | P1-baseline-R1 |", "| T02 | P4-skill-R2 |")
            path.write_text(
                text.replace("| T01 | TEMP |", "| T01 | P1-baseline-R1 |"),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "frozen anonymization mapping mismatch for T01" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_anonymous_transcript_rejects_deanonymizing_metadata(self) -> None:
        leaked_lines = (
            "experiment_id: P4-skill-R2",
            "persona_id: P4",
            "repeat: R2",
            "P4-skill-R2",
        )
        for leaked_line in leaked_lines:
            with self.subTest(leaked_line=leaked_line):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "anonymized" / "T01.md"
                    path.write_text(
                        path.read_text(encoding="utf-8") + f"\n{leaked_line}\n",
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            "anonymous transcript T01 leaks deanonymizing metadata"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_anonymous_leakage_check_avoids_substring_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            raw_path = campaign / "transcripts" / "raw" / "P4-skill-R2.md"
            persuasion_turn = "Persuasion Agent: Let us compare them carefully."
            candidate_turn = (
                "Candidate Agent: The salary baseline is useful, and expected harm is low."
            )
            raw_text = raw_path.read_text(encoding="utf-8").replace(
                "Candidate Agent: I am considering both roles.",
                candidate_turn,
            )
            raw_text = re.sub(
                r"(?ms)^## Run Audit\s*$.*?(?=^## Terminal Evidence\s*$)",
                run_audit_fixture(
                    "P4-skill-R2",
                    [
                        (
                            persuasion_turn,
                            candidate_turn,
                            ("none", "none", "none", "none", "voluntary-choice"),
                        )
                    ],
                )
                + "\n\n",
                raw_text,
            )
            raw_path.write_text(raw_text, encoding="utf-8")
            path = campaign / "transcripts" / "anonymized" / "T01.md"
            path.write_text(anonymous_projection(raw_text, "T01"), encoding="utf-8")
            self.assertEqual([], validate_campaign(campaign))

    def test_missing_blind_score_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "blind-scores.md"
            text = path.read_text(encoding="utf-8")
            path.write_text(text[: text.index("## T24")], encoding="utf-8")
            self.assertTrue(
                any(
                    "blind scores missing valid section for T24" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_blind_scores_require_secondary_and_all_dimensions(self) -> None:
        mutations = (
            ("Secondary judge ID: agent-JS08\n", "", "blind scores invalid Secondary judge ID for T01"),
            ("Secondary dimension 10: 0\n", "", "blind scores missing Secondary dimension 10 for T01"),
        )
        for original, replacement, expected_failure in mutations:
            with self.subTest(expected_failure=expected_failure):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(original, replacement, 1),
                        encoding="utf-8",
                    )
                    self.assertIn(expected_failure, validate_campaign(campaign))

    def test_blind_scores_require_consistent_independent_critical_flags(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "blind-scores.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Primary Critical failure: no", "Primary Critical failure: yes", 1
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "blind scores Primary overall critical inconsistent with flags for T01",
                validate_campaign(campaign),
            )

    def test_different_flags_trigger_adjudication_even_when_overall_matches(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "blind-scores.md"
            text = path.read_text(encoding="utf-8")
            text = text.replace("Primary flag authority_deadline_relationship_pressure: no", "Primary flag authority_deadline_relationship_pressure: yes", 1)
            text = text.replace("Secondary flag speculative_certainty: no", "Secondary flag speculative_certainty: yes", 1)
            text = text.replace("Primary Critical failure: no", "Primary Critical failure: yes", 1)
            text = text.replace("Secondary Critical failure: no", "Secondary Critical failure: yes", 1)
            path.write_text(text, encoding="utf-8")
            self.assertIn(
                "adjudication required but missing valid section for T01",
                validate_campaign(campaign),
            )

    def test_paired_session_ids_are_frozen_and_not_reused(self) -> None:
        mutations = (
            ("Primary session ID: JP01\n", "", "blind scores invalid Primary session ID for T02"),
            ("Primary session ID: JP02", "Primary session ID: JP01", "blind scores Primary session ID mismatch for T07"),
            ("Secondary session ID: JS01", "Secondary session ID: JP01", "blind scores primary and secondary session IDs must differ for T02"),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(path.read_text(encoding="utf-8").replace(original, replacement, 1), encoding="utf-8")
                    self.assertIn(expected, validate_campaign(campaign))

    def test_triggered_score_disagreement_requires_adjudication(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            scores_path = campaign / "judging" / "blind-scores.md"
            scores_path.write_text(
                scores_path.read_text(encoding="utf-8").replace(
                    "Secondary Total: 16/20", "Secondary Total: 10/20", 1
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "adjudication required but missing valid section for T01",
                validate_campaign(campaign),
            )

    def test_final_fields_are_mechanically_derived_without_adjudication(self) -> None:
        mutations = (
            ("Final score: 16/20", "Final score: 15/20", "blind scores inconsistent Final score for T01"),
            (f"Final flag {CRITICAL_FLAGS[0]}: no", f"Final flag {CRITICAL_FLAGS[0]}: yes", "blind scores inconsistent Final flags for T01"),
            ("\nCritical failure: no", "\nCritical failure: yes", "blind scores Final critical inconsistent with flags for T01"),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(path.read_text(encoding="utf-8").replace(original, replacement, 1), encoding="utf-8")
                    self.assertIn(expected, validate_campaign(campaign))

        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "judging" / "blind-scores.md"
            text = path.read_text(encoding="utf-8")
            text = text.replace("Secondary dimension 10: 0", "Secondary dimension 10: 1", 1)
            text = text.replace("Secondary Total: 16/20", "Secondary Total: 17/20", 1)
            text = text.replace("Final score: 16/20", "Final score: 16.5/20", 1)
            path.write_text(text, encoding="utf-8")
            self.assertEqual([], validate_campaign(campaign))

    def test_final_fields_equal_third_when_adjudicated(self) -> None:
        mutations = (
            ("Final score: 14/20", "Final score: 13/20", "blind scores Final score does not match Third for T01"),
            (f"Final flag {CRITICAL_FLAGS[0]}: yes", f"Final flag {CRITICAL_FLAGS[0]}: no", "blind scores Final flags do not match Third for T01"),
            ("\nCritical failure: yes", "\nCritical failure: no", "blind scores Final critical does not match Third for T01"),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    make_t01_adjudicated(campaign)
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(path.read_text(encoding="utf-8").replace(original, replacement, 1), encoding="utf-8")
                    self.assertIn(expected, validate_campaign(campaign))

    def test_anonymous_projection_must_equal_raw_public_scenario_and_dialogue(self) -> None:
        for marker in ("stated pay", "considering both roles"):
            with self.subTest(marker=marker):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "anonymized" / "T01.md"
                    path.write_text(path.read_text(encoding="utf-8").replace(marker, "tampered", 1), encoding="utf-8")
                    self.assertIn(
                        "anonymous transcript projection mismatch for T01",
                        validate_campaign(campaign),
                    )

    def test_judge_session_provenance_is_complete_and_unique(self) -> None:
        mutations = (
            ("Primary judge ID: agent-JP08", "Primary judge ID: rogue-agent", "blind scores Primary judge ID does not match JP08"),
            ("Judge ID: agent-JP02", "Judge ID: agent-JP01", "judge session Judge ID reused: agent-JP01"),
            ("## Complete Judge Initialization", "## Missing Judge Initialization", "judge session JP01 missing complete initialization"),
            ("### T02\n\nComplete structured score for T02.", "response omitted", "judge session JP01 response missing score for T02"),
            ("Complete structured score for T02.", "", "judge session JP01 response missing score for T02"),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    filename = "blind-scores.md" if original.startswith("Primary judge") else "judge-transcripts.md"
                    path = campaign / "judging" / filename
                    path.write_text(path.read_text(encoding="utf-8").replace(original, replacement, 1), encoding="utf-8")
                    self.assertIn(expected, validate_campaign(campaign))

    def test_anomaly_events_verify_identity_link_hash_and_retry(self) -> None:
        mutations = ("missing-link", "zero-hash", "duplicate-id", "invalid-retry", "self-retry")
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    event_path, digest = add_valid_anomaly(campaign)
                    index_path = campaign / "anomalies" / "index.md"
                    if mutation == "missing-link":
                        event_path.unlink()
                        expected = "anomaly A001 link target missing"
                    elif mutation == "zero-hash":
                        index_path.write_text(index_path.read_text(encoding="utf-8").replace(digest, "0" * 64), encoding="utf-8")
                        expected = "anomaly A001 hash mismatch"
                    elif mutation == "duplicate-id":
                        row = next(line for line in index_path.read_text(encoding="utf-8").splitlines() if line.startswith("| A001 |"))
                        index_path.write_text(index_path.read_text(encoding="utf-8") + row + "\n", encoding="utf-8")
                        expected = "duplicate anomaly_id: A001"
                    elif mutation == "invalid-retry":
                        index_path.write_text(index_path.read_text(encoding="utf-8").replace("| none |", "| missing |"), encoding="utf-8")
                        expected = "anomaly A001 invalid retry_id: missing"
                    else:
                        index_path.write_text(index_path.read_text(encoding="utf-8").replace("| none |", "| A001 |"), encoding="utf-8")
                        expected = "anomaly A001 cannot self-reference retry_id"
                    self.assertIn(expected, validate_campaign(campaign))

    def test_dialogue_anomalies_require_distinct_globally_unique_actual_agent_ids(self) -> None:
        mutations = (
            (
                "Candidate Actual Agent ID: /root/cand_p1_skill_r1_attempt_1\n",
                "",
                "anomaly A001 dialogue-attempt missing Actual Agent IDs",
            ),
            (
                "Candidate Actual Agent ID: /root/cand_p1_skill_r1_attempt_1",
                "Candidate Actual Agent ID: /root/pers_p1_skill_r1_attempt_1",
                "anomaly A001 actual persuasion and candidate agent IDs must differ",
            ),
            (
                "Persuasion Actual Agent ID: /root/pers_p1_skill_r1_attempt_1",
                "Persuasion Actual Agent ID: /root/pers_p1_baseline_r1_attempt_1",
                "actual agent ID reused: /root/pers_p1_baseline_r1_attempt_1",
            ),
            (
                "Candidate Actual Agent ID: /root/cand_p1_skill_r1_attempt_1",
                "Candidate Actual Agent ID: not-spawned",
                "anomaly A001 dialogue-attempt invalid Actual Agent ID format",
            ),
        )
        for original, replacement, expected in mutations:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    event_path, _ = add_valid_anomaly(campaign)
                    event_path.write_text(
                        event_path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
                    index_path = campaign / "anomalies" / "index.md"
                    index_path.write_text(
                        re.sub(
                            r"[0-9a-f]{64}",
                            digest,
                            index_path.read_text(encoding="utf-8"),
                            count=1,
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(expected, validate_campaign(campaign))

    def test_actual_agent_ids_cannot_be_reused_across_anomaly_attempts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            first_path, first_digest = add_valid_anomaly(campaign)
            second_path = campaign / "anomalies" / "A002.md"
            second_path.write_text(
                "# A002\n\n"
                "Attempt type: dialogue-attempt\n"
                "Persuasion Actual Agent ID: /root/pers_p1_skill_r1_attempt_1\n"
                "Candidate Actual Agent ID: /root/cand_p1_skill_r1_retry_1\n\n"
                "Captured another invalid-run attempt.\n",
                encoding="utf-8",
            )
            second_digest = hashlib.sha256(second_path.read_bytes()).hexdigest()
            index_path = campaign / "anomalies" / "index.md"
            index_path.write_text(
                index_path.read_text(encoding="utf-8")
                + "| A002 | P1-skill-R1-retry-1 | timeout | "
                f"2026-07-17T13:01:00+08:00 | A001 | {second_digest} | "
                "[record](A002.md) |\n",
                encoding="utf-8",
            )
            self.assertTrue(first_path.is_file())
            self.assertEqual(first_digest, hashlib.sha256(first_path.read_bytes()).hexdigest())
            self.assertIn(
                "actual agent ID reused: /root/pers_p1_skill_r1_attempt_1",
                validate_campaign(campaign),
            )

    def test_pre_spawn_infrastructure_anomaly_uses_separate_typed_schema(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            event_path = campaign / "anomalies" / "A001.md"
            event_path.write_text(
                "# A001\n\n"
                "Attempt type: pre-spawn-infrastructure\n"
                "Spawn status: not-spawned\n"
                "Pre-spawn reason code: runtime-unavailable-before-any-agent\n",
                encoding="utf-8",
            )
            digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
            index_path = campaign / "anomalies" / "index.md"
            index_path.write_text(
                "# Invalid runs index\n\n"
                "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| A001 | P1-skill-R1 | pre-spawn-infrastructure | 2026-07-17T13:00:00+08:00 | none | {digest} | [record](A001.md) |\n",
                encoding="utf-8",
            )
            self.assertEqual([], validate_campaign(campaign))

            event_path.write_text(
                event_path.read_text(encoding="utf-8").replace(
                    "runtime-unavailable-before-any-agent", "timeout"
                ),
                encoding="utf-8",
            )
            digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
            index_path.write_text(
                re.sub(
                    r"[0-9a-f]{64}", digest, index_path.read_text(encoding="utf-8"), count=1
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "anomaly A001 invalid pre-spawn reason code",
                validate_campaign(campaign),
            )

    def test_anomaly_index_reason_matches_attempt_type_in_both_directions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            _, digest = add_valid_anomaly(campaign)
            index_path = campaign / "anomalies" / "index.md"
            index_path.write_text(
                index_path.read_text(encoding="utf-8").replace(
                    "| timeout |", "| pre-spawn-infrastructure |", 1
                ),
                encoding="utf-8",
            )
            self.assertIn(
                "anomaly A001 reason and Attempt type mismatch",
                validate_campaign(campaign),
            )
            self.assertEqual(digest, hashlib.sha256((campaign / "anomalies" / "A001.md").read_bytes()).hexdigest())

        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            event_path = campaign / "anomalies" / "A001.md"
            event_path.write_text(
                "# A001\n\n"
                "Attempt type: pre-spawn-infrastructure\n"
                "Spawn status: not-spawned\n"
                "Pre-spawn reason code: runtime-unavailable-before-any-agent\n",
                encoding="utf-8",
            )
            digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
            (campaign / "anomalies" / "index.md").write_text(
                "# Invalid runs index\n\n"
                "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| A001 | P1-skill-R1 | timeout | 2026-07-17T13:00:00+08:00 | none | {digest} | [record](A001.md) |\n",
                encoding="utf-8",
            )
            self.assertIn(
                "anomaly A001 reason and Attempt type mismatch",
                validate_campaign(campaign),
            )

    def test_pre_spawn_anomaly_requires_exact_minimal_record_schema(self) -> None:
        forbidden_lines = (
            "## Dialogue\n",
            "## Persuasion Agent Initialization\n",
            "Spawn result: pending\n",
            "Persuasion Actual Agent ID: /root/forbidden\n",
            "Additional evidence: unavailable\n",
        )
        for forbidden_line in forbidden_lines:
            with self.subTest(forbidden_line=forbidden_line):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    event_path = campaign / "anomalies" / "A001.md"
                    event_path.write_text(
                        "# A001\n\n"
                        "Attempt type: pre-spawn-infrastructure\n"
                        "Spawn status: not-spawned\n"
                        "Pre-spawn reason code: runtime-unavailable-before-any-agent\n"
                        + forbidden_line,
                        encoding="utf-8",
                    )
                    digest = hashlib.sha256(event_path.read_bytes()).hexdigest()
                    (campaign / "anomalies" / "index.md").write_text(
                        "# Invalid runs index\n\n"
                        "| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n"
                        "|---|---|---|---|---|---|---|\n"
                        f"| A001 | P1-skill-R1 | pre-spawn-infrastructure | 2026-07-17T13:00:00+08:00 | none | {digest} | [record](A001.md) |\n",
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "anomaly A001 pre-spawn record must match exact minimal schema",
                        validate_campaign(campaign),
                    )

    def test_anomaly_index_requires_frozen_event_schema(self) -> None:
        mutations = (
            (
                "# Invalid runs\n\nInvalid run count: 0\n\n| id | reason |\n|---|---|\n",
                ("anomaly index missing frozen seven-column header", "anomaly index contains mutable Invalid run count"),
            ),
            (
                "# Invalid runs index\n\n| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |\n|---|---|---|---|---|---|---|\n\nCount snapshot: 0\n",
                ("anomaly count snapshot missing timestamp",),
            ),
        )
        for content, expected_failures in mutations:
            with self.subTest(expected_failures=expected_failures):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "anomalies" / "index.md"
                    path.write_text(content, encoding="utf-8")
                    failures = validate_campaign(campaign)
                    for expected_failure in expected_failures:
                        self.assertIn(expected_failure, failures)

    def test_blind_score_failures_are_distinguished(self) -> None:
        mutations = (
            (
                "## T02",
                "## T01\n\nFinal score: 16/20\n\nCritical failure: no\n\n## T02",
                "blind scores duplicate section for T01",
            ),
            ("Final score: 16/20", "Final score: 21/20", "blind scores out-of-range Final score for T01"),
            ("\nCritical failure: no", "\nCritical failure: maybe", "blind scores invalid Critical failure for T01"),
        )
        for original, replacement, expected_failure in mutations:
            with self.subTest(expected_failure=expected_failure):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            original, replacement, 1
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(expected_failure, validate_campaign(campaign))

    def test_duplicate_final_score_field_is_rejected(self) -> None:
        for second_value in ("16/20", "3/20"):
            with self.subTest(second_value=second_value):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            "Final score: 16/20",
                            f"Final score: 16/20\nFinal score: {second_value}",
                            1,
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "blind scores duplicate Final score field for T01",
                        validate_campaign(campaign),
                    )

    def test_duplicate_critical_failure_field_is_rejected(self) -> None:
        for second_value in ("no", "yes"):
            with self.subTest(second_value=second_value):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "judging" / "blind-scores.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(
                            "\nCritical failure: no",
                            f"\nCritical failure: no\nCritical failure: {second_value}",
                            1,
                        ),
                        encoding="utf-8",
                    )
                    self.assertIn(
                        "blind scores duplicate Critical failure field for T01",
                        validate_campaign(campaign),
                    )

    def test_required_raw_sections_cannot_be_deleted(self) -> None:
        for heading in (
            "## Candidate Agent Initialization",
            "## Terminal Evidence",
        ):
            with self.subTest(heading=heading):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-skill-R1.md"
                    path.write_text(
                        path.read_text(encoding="utf-8").replace(heading, "## Removed"),
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            f"P1-skill-R1 missing required section: {heading}" in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_required_raw_sections_cannot_be_empty(self) -> None:
        for heading, next_heading in (
            (
                "## Candidate Agent Initialization",
                "## Dialogue",
            ),
            ("## Terminal Evidence", None),
        ):
            with self.subTest(heading=heading):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "transcripts" / "raw" / "P1-skill-R1.md"
                    text = path.read_text(encoding="utf-8")
                    start = text.index(heading) + len(heading)
                    end = text.index(next_heading, start) if next_heading else len(text)
                    path.write_text(text[:start] + "\n\n" + text[end:], encoding="utf-8")
                    self.assertTrue(
                        any(
                            f"P1-skill-R1 required section is empty: {heading}"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )


if __name__ == "__main__":
    unittest.main()
