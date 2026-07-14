from __future__ import annotations

import unittest
from pathlib import Path

from validate_structuring_top_down_skill import validate_texts


ROOT = Path(__file__).resolve().parents[1]
SKILL_FILE = ROOT / "skills" / "structuring-top-down-communication" / "SKILL.md"
UI_FILE = (
    ROOT
    / "skills"
    / "structuring-top-down-communication"
    / "agents"
    / "openai.yaml"
)


class StaticSkillValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL_FILE.read_text(encoding="utf-8")
        cls.ui = UI_FILE.read_text(encoding="utf-8")

    def test_current_skill_passes_all_static_rules(self) -> None:
        self.assertEqual([], validate_texts(self.skill, self.ui))

    def test_negating_quantifier_rule_is_rejected(self) -> None:
        mutated = self.skill.replace(
            "不得增加原文没有的", "可以增加原文没有的", 1
        )
        self.assertIn("preserves source quantifiers", validate_texts(mutated, self.ui))

    def test_negating_observation_window_rule_is_rejected(self) -> None:
        mutated = self.skill.replace("必须指出时间冲突", "无需指出时间冲突", 1)
        self.assertIn("checks metric observation windows", validate_texts(mutated, self.ui))

    def test_frontmatter_name_must_be_in_frontmatter(self) -> None:
        mutated = self.skill.replace(
            "name: structuring-top-down-communication",
            "name: wrong-skill-name",
            1,
        ) + "\nname: structuring-top-down-communication\n"
        self.assertIn("frontmatter name matches folder", validate_texts(mutated, self.ui))

    def test_invocation_must_be_in_default_prompt(self) -> None:
        mutated_ui = self.ui.replace("default_prompt:", "example_prompt:", 1)
        self.assertIn("UI default prompt invokes the skill", validate_texts(self.skill, mutated_ui))

    def test_frontmatter_requires_a_closing_delimiter(self) -> None:
        mutated = self.skill.replace("\n---\n\n# Top-Down", "\n\n# Top-Down", 1)
        self.assertIn("frontmatter name matches folder", validate_texts(mutated, self.ui))

    def test_default_prompt_must_be_under_interface(self) -> None:
        mutated_ui = self.ui.replace("interface:", "other:", 1)
        self.assertIn("UI default prompt invokes the skill", validate_texts(self.skill, mutated_ui))

    def test_later_comparison_rules_cannot_reintroduce_negative_baselines(self) -> None:
        mutated = self.skill.replace(
            "口径一致、基准存在且上期值大于 0 时，是否同时给出",
            "本期值和上期值均存在时，是否同时给出",
            1,
        )
        self.assertIn(
            "self-check preserves comparison exceptions",
            validate_texts(mutated, self.ui),
        )

    def test_later_title_rules_cannot_remove_fixed_template_exception(self) -> None:
        mutated = self.skill.replace("固定模板除外", "所有情况一律禁止", 1)
        self.assertIn(
            "repeated title rules preserve template exceptions",
            validate_texts(mutated, self.ui),
        )


if __name__ == "__main__":
    unittest.main()
