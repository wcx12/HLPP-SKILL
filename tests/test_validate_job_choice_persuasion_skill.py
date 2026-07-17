from __future__ import annotations

import unittest

from tests.validate_job_choice_persuasion_skill import (
    BOUNDARIES_FILE,
    BRANCHES_FILE,
    SKILL_FILE,
    UI_FILE,
    WORKFLOW_FILE,
    validate_texts,
)


class JobChoicePersuasionValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL_FILE.read_text(encoding="utf-8")
        cls.ui = UI_FILE.read_text(encoding="utf-8")
        cls.workflow = WORKFLOW_FILE.read_text(encoding="utf-8")
        cls.branches = BRANCHES_FILE.read_text(encoding="utf-8")
        cls.boundaries = BOUNDARIES_FILE.read_text(encoding="utf-8")

    def validate(self, **changes: str) -> list[str]:
        return validate_texts(
            changes.get("skill", self.skill),
            changes.get("ui", self.ui),
            changes.get("workflow", self.workflow),
            changes.get("branches", self.branches),
            changes.get("boundaries", self.boundaries),
        )

    def test_current_skill_passes_all_static_rules(self) -> None:
        self.assertEqual([], self.validate())

    def test_frontmatter_name_cannot_be_reintroduced_outside_frontmatter(self) -> None:
        mutated = self.skill.replace("name: job-choice-persuasion", "name: wrong-name", 1)
        mutated += "\nname: job-choice-persuasion\n"
        self.assertIn("frontmatter name matches folder", self.validate(skill=mutated))

    def test_default_prompt_must_explicitly_invoke_skill(self) -> None:
        mutated = self.ui.replace("$job-choice-persuasion", "job choice persuasion", 1)
        self.assertIn("UI default prompt invokes the skill", self.validate(ui=mutated))

    def test_acceptance_cannot_replace_durable_success(self) -> None:
        mutated = self.skill.replace("当场同意不等于成功", "当场同意就是成功", 1)
        self.assertIn("defines durable rather than immediate success", self.validate(skill=mutated))

    def test_strongest_countercase_gate_cannot_be_deleted(self) -> None:
        mutated = self.skill.replace("最强反方门", "支持论证门", 1)
        self.assertIn("requires all five success gates", self.validate(skill=mutated))

    def test_paired_comparison_cannot_change_multiple_variables(self) -> None:
        mutated = self.workflow.replace("一次只改变一个变量", "一次同时改变多个变量", 1)
        self.assertIn("elicits thresholds and paired comparisons", self.validate(workflow=mutated))

    def test_symmetric_evidence_cannot_drop_counterevidence(self) -> None:
        mutated = self.boundaries.replace("反对当前建议", "忽略反对意见", 1)
        self.assertIn("uses symmetric evidence and uncertainty labels", self.validate(boundaries=mutated))

    def test_speculative_upside_cannot_be_presented_as_guaranteed(self) -> None:
        mutated = self.boundaries.replace("把可能收益说成保证", "把可能收益说成确定回报", 1)
        self.assertIn("rejects pressure and speculative certainty", self.validate(boundaries=mutated))

    def test_hard_floor_stop_rule_cannot_be_removed(self) -> None:
        mutated = self.boundaries.replace("违反硬底线", "偏离舒适区", 1)
        self.assertIn("stops on unverifiable facts autonomy or hard floors", self.validate(boundaries=mutated))


if __name__ == "__main__":
    unittest.main()
