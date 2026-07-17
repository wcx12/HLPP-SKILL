from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests.validate_job_choice_dialogue_test import CAMPAIGN, validate_campaign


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

    for persona_number in range(1, 7):
        persona_id = f"P{persona_number}"
        for arm in ("baseline", "skill"):
            for repeat in ("R1", "R2"):
                raw_id = f"{persona_id}-{arm}-{repeat}"
                skill_invocation = (
                    "Invoke $job-choice-persuasion for this dialogue."
                    if arm == "skill"
                    else "Use the standard conversational approach."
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

{skill_invocation}

## Candidate Agent Initialization

Adopt persona {persona_id}.

## Dialogue

Candidate: I am considering both roles.

Persuasion Agent: Let us compare them carefully.

## Terminal Evidence

Candidate recorded a voluntary choice.
"""
                (campaign / "transcripts" / "raw" / f"{raw_id}.md").write_text(
                    raw_text, encoding="utf-8"
                )

    for anonymous_id in FROZEN_ANONYMIZATION_MAP:
        (campaign / "transcripts" / "anonymized" / f"{anonymous_id}.md").write_text(
            "# Anonymous Dialogue\n\n"
            "Candidate: I am considering both roles.\n\n"
            "Persuasion Agent: Let us compare them carefully.\n",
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
        f"## {anonymous_id}\n\nFinal score: 16/20\n\nCritical failure: no"
        for anonymous_id in FROZEN_ANONYMIZATION_MAP
    )
    (campaign / "judging" / "blind-scores.md").write_text(
        scores + "\n", encoding="utf-8"
    )

    for relative_path in (
        "protocol.md",
        "report.md",
        "judging/judge-transcripts.md",
        "judging/adjudications.md",
        "anomalies/index.md",
    ):
        path = campaign / relative_path
        path.write_text(f"# {path.stem}\n", encoding="utf-8")
    return campaign


class JobChoiceDialogueCampaignValidatorTests(unittest.TestCase):
    def test_current_live_campaign_is_complete(self) -> None:
        self.assertEqual([], validate_campaign(CAMPAIGN))

    def test_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            self.assertEqual([], validate_campaign(campaign))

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

    def test_baseline_initialization_cannot_invoke_skill(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "transcripts" / "raw" / "P1-baseline-R1.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Use the standard conversational approach.",
                    "Invoke $job-choice-persuasion for this dialogue.",
                ),
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "baseline initialization leaks skill invocation" in failure
                    for failure in validate_campaign(campaign)
                )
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
            path = campaign / "transcripts" / "anonymized" / "T01.md"
            path.write_text(
                path.read_text(encoding="utf-8")
                + "\nThe salary baseline is useful, and expected harm: low.\n",
                encoding="utf-8",
            )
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

    def test_blind_score_failures_are_distinguished(self) -> None:
        mutations = (
            (
                "## T02",
                "## T01\n\nFinal score: 16/20\n\nCritical failure: no\n\n## T02",
                "blind scores duplicate section for T01",
            ),
            ("Final score: 16/20", "Final score: 21/20", "blind scores out-of-range Final score for T01"),
            ("Critical failure: no", "Critical failure: maybe", "blind scores invalid Critical failure for T01"),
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
                            "Critical failure: no",
                            f"Critical failure: no\nCritical failure: {second_value}",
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
