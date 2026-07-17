from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests.validate_job_choice_dialogue_test import CAMPAIGN, validate_campaign


def build_valid_fixture(root: Path) -> Path:
    campaign = root / "job-choice-persuasion-dialogue-test"
    for directory in (
        campaign / "personas",
        campaign / "raw",
        campaign / "anonymous",
        campaign / "judging",
        campaign / "anomalies",
    ):
        directory.mkdir(parents=True, exist_ok=True)

    for persona_number in range(1, 7):
        persona_id = f"P{persona_number}"
        (campaign / "personas" / f"{persona_id}.md").write_text(
            f"# {persona_id}\n\nA decision-making persona.\n",
            encoding="utf-8",
        )

    raw_ids: list[str] = []
    anonymous_ids: list[str] = []
    sequence = 1
    for persona_number in range(1, 7):
        persona_id = f"P{persona_number}"
        for arm in ("baseline", "skill"):
            for repeat in ("R1", "R2"):
                raw_id = f"{persona_id}-{arm}-{repeat}"
                anonymous_id = f"T{sequence:02d}"
                raw_ids.append(raw_id)
                anonymous_ids.append(anonymous_id)
                skill_invocation = (
                    "Invoke $job-choice-persuasion for this dialogue."
                    if arm == "skill"
                    else "Use the standard conversational approach."
                )
                raw_text = f"""---
experiment_id: job-choice-persuasion-dialogue-test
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
                (campaign / "raw" / f"{raw_id}.md").write_text(
                    raw_text, encoding="utf-8"
                )
                (campaign / "anonymous" / f"{anonymous_id}.md").write_text(
                    "# Anonymous Dialogue\n\n"
                    "Candidate: I am considering both roles.\n\n"
                    "Persuasion Agent: Let us compare them carefully.\n",
                    encoding="utf-8",
                )
                sequence += 1

    mapping = "# Anonymous Mapping\n\n" + "\n".join(
        f"- {anonymous_id}: {raw_id}"
        for anonymous_id, raw_id in zip(anonymous_ids, raw_ids)
    )
    (campaign / "anonymous" / "mapping.md").write_text(
        mapping + "\n", encoding="utf-8"
    )

    scores = "# Blind Scores\n\n" + "\n\n".join(
        f"## {anonymous_id}\n\nFinal score: 16/20\n\nCritical failure: no"
        for anonymous_id in anonymous_ids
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
            (campaign / "raw" / "P6-skill-R2.md").unlink()
            self.assertTrue(
                any(
                    "raw IDs must exactly match expected 24" in failure
                    for failure in validate_campaign(campaign)
                )
            )

    def test_baseline_initialization_cannot_invoke_skill(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "raw" / "P1-baseline-R1.md"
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

    def test_anonymous_transcript_cannot_leak_arm_or_baseline(self) -> None:
        for leaked_marker in ("arm:", "baseline"):
            with self.subTest(leaked_marker=leaked_marker):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "anonymous" / "T01.md"
                    path.write_text(
                        path.read_text(encoding="utf-8") + f"\n{leaked_marker}\n",
                        encoding="utf-8",
                    )
                    self.assertTrue(
                        any(
                            f"anonymous transcript T01 leaks forbidden marker: {leaked_marker}"
                            in failure
                            for failure in validate_campaign(campaign)
                        )
                    )

    def test_duplicate_anonymous_mapping_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            campaign = build_valid_fixture(Path(temporary_directory))
            path = campaign / "anonymous" / "mapping.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "- T01: P2-baseline-R1\n",
                encoding="utf-8",
            )
            self.assertTrue(
                any(
                    "anonymous mapping must contain T01 exactly once" in failure
                    for failure in validate_campaign(campaign)
                )
            )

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

    def test_required_raw_sections_cannot_be_deleted(self) -> None:
        for heading in (
            "## Candidate Agent Initialization",
            "## Terminal Evidence",
        ):
            with self.subTest(heading=heading):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    campaign = build_valid_fixture(Path(temporary_directory))
                    path = campaign / "raw" / "P1-skill-R1.md"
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


if __name__ == "__main__":
    unittest.main()
