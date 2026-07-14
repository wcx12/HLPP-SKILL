from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "structuring-top-down-communication"
SKILL_FILE = SKILL_DIR / "SKILL.md"
UI_FILE = SKILL_DIR / "agents" / "openai.yaml"


def main() -> int:
    skill = SKILL_FILE.read_text(encoding="utf-8")
    ui = UI_FILE.read_text(encoding="utf-8")

    checks = {
        "frontmatter name matches folder": bool(
            re.search(r"^name:\s*structuring-top-down-communication\s*$", skill, re.M)
        ),
        "description has explicit trigger": bool(
            re.search(r"^description:\s*Use when", skill, re.M)
        ),
        "UI prompt invokes the skill": "$structuring-top-down-communication" in ui,
        "preserves source quantifiers": all(
            token in skill for token in ("量词", "全部", "不得增加")
        ),
        "forbids cosmetic phase renaming": all(
            token in skill for token in ("同义替换", "第一阶段/第二阶段")
        ),
        "requires information-dense titles": all(
            token in skill for token in ("标题", "业务对象", "状态或判断")
        ),
        "applies title rule at every heading level": all(
            token in skill for token in ("主标题", "一级/二级标题", "宁可取消标题")
        ),
        "handles no-placeholder requests": bool(
            re.search(r"不允许使用.{0,20}待补", skill)
            and "自然语言" in skill
        ),
        "turns unknown phases into a gap conclusion": all(
            token in skill
            for token in (
                "后续两项工作尚未明确交付边界",
                "下周继续推进一期/二期",
                "不得作为计划结论",
            )
        ),
        "guards unsupported intensity words": all(
            token in skill for token in ("明显", "全面", "大幅", "证据")
        ),
        "requires absolute and relative changes": all(
            token in skill
            for token in ("必须同时输出", "百分点", "(本期值 - 上期值) / 上期值")
        ),
        "checks metric observation windows": all(
            token in skill
            for token in ("观察窗口", "复盘日期", "指标尚未成熟", "前置指标")
        ),
    }

    failed = []
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
        if not passed:
            failed.append(name)

    if failed:
        print(f"TOTAL FAILURES: {len(failed)}")
        return 1

    print("ALL SKILL GUARDRAILS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
