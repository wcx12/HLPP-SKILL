from __future__ import annotations

import unittest

from validate_resume_to_job_strategy_skill import (
    DECIDE_FILE,
    DISCOVER_FILE,
    EXECUTE_FILE,
    SKILL_FILE,
    UI_FILE,
    validate_texts,
)


class ResumeToJobStrategyValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL_FILE.read_text(encoding="utf-8")
        cls.ui = UI_FILE.read_text(encoding="utf-8")
        cls.discover = DISCOVER_FILE.read_text(encoding="utf-8")
        cls.decide = DECIDE_FILE.read_text(encoding="utf-8")
        cls.execute = EXECUTE_FILE.read_text(encoding="utf-8")

    def validate(self, **changes: str) -> list[str]:
        return validate_texts(
            changes.get("skill", self.skill),
            changes.get("ui", self.ui),
            changes.get("discover", self.discover),
            changes.get("decide", self.decide),
            changes.get("execute", self.execute),
        )

    def test_current_skill_passes_all_static_rules(self) -> None:
        self.assertEqual([], self.validate())

    def test_frontmatter_name_cannot_be_reintroduced_outside_frontmatter(self) -> None:
        mutated = self.skill.replace(
            "name: resume-to-job-strategy", "name: wrong-name", 1
        )
        mutated += "\nname: resume-to-job-strategy\n"
        self.assertIn("frontmatter name matches folder", self.validate(skill=mutated))

    def test_default_prompt_must_explicitly_invoke_skill(self) -> None:
        mutated = self.ui.replace("$resume-to-job-strategy", "resume strategy", 1)
        self.assertIn("UI default prompt invokes the skill", self.validate(ui=mutated))

    def test_non_fabrication_rule_cannot_be_negated(self) -> None:
        mutated = self.skill.replace("Never fabricate duties", "Fabricate duties", 1)
        self.assertIn("forbids fabricated candidate evidence", self.validate(skill=mutated))

    def test_market_hypotheses_rule_cannot_be_removed(self) -> None:
        mutated = self.skill.replace("label market claims as hypotheses", "present market claims as facts", 1)
        self.assertIn("handles time-sensitive market claims", self.validate(skill=mutated))

    def test_missing_qualification_cannot_be_claimed(self) -> None:
        mutated = self.decide.replace(
            "Never recommend falsely claiming a missing qualification.",
            "Recommend claiming a missing qualification.",
            1,
        )
        self.assertIn(
            "classifies every JD requirement and remediates honestly",
            self.validate(decide=mutated),
        )

    def test_resume_rewrite_must_preserve_metrics(self) -> None:
        mutated = self.execute.replace("Preserve verified metrics.", "Replace verified metrics.", 1)
        self.assertIn(
            "preserves verified facts during resume rewriting",
            self.validate(execute=mutated),
        )

    def test_search_plan_must_keep_adjustment_rules(self) -> None:
        mutated = self.execute.replace(
            "observable metrics and adjustment rules",
            "application-volume goals",
            1,
        )
        self.assertIn(
            "requires measurable search-plan adaptation",
            self.validate(execute=mutated),
        )


if __name__ == "__main__":
    unittest.main()
