from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "job-choice-persuasion"
SKILL_FILE = SKILL_DIR / "SKILL.md"
UI_FILE = SKILL_DIR / "agents" / "openai.yaml"
WORKFLOW_FILE = SKILL_DIR / "references" / "dialogue-workflow.md"
BRANCHES_FILE = SKILL_DIR / "references" / "reaction-branches.md"
BOUNDARIES_FILE = SKILL_DIR / "references" / "evidence-and-boundaries.md"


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


def parse_interface(yaml_text: str) -> dict[str, str]:
    lines = yaml_text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == "interface:")
    except StopIteration:
        return {}
    result: dict[str, str] = {}
    for line in lines[start + 1 :]:
        if not line.strip():
            continue
        if not line.startswith("  ") or line.startswith("    "):
            break
        if ":" in line:
            key, value = line.strip().split(":", 1)
            result[key] = value.strip().strip('"\'')
    return result


def validate_texts(
    skill: str,
    ui: str,
    workflow: str,
    branches: str,
    boundaries: str,
) -> list[str]:
    frontmatter = parse_frontmatter(skill)
    interface = parse_interface(ui)
    combined = "\n".join((skill, workflow, branches, boundaries))

    checks = {
        "frontmatter name matches folder": frontmatter.get("name") == "job-choice-persuasion",
        "description uses trigger conditions": frontmatter.get("description", "").startswith("Use when"),
        "UI default prompt invokes the skill": "$job-choice-persuasion" in interface.get("default_prompt", ""),
        "routes all three references": all(
            name in skill
            for name in (
                "references/dialogue-workflow.md",
                "references/reaction-branches.md",
                "references/evidence-and-boundaries.md",
            )
        ),
        "defines durable rather than immediate success": "持久且价值一致的决定" in skill and "当场同意不等于成功" in skill,
        "requires all five success gates": all(
            gate in skill
            for gate in ("信息理解门", "价值清晰门", "一致性门", "最强反方门", "自愿行动门")
        ),
        "elicits thresholds and paired comparisons": all(
            phrase in workflow for phrase in ("硬底线", "舒适区", "可交换项", "切换阈值", "一次只改变一个变量")
        ),
        "uses symmetric evidence and uncertainty labels": all(
            phrase in boundaries
            for phrase in ("同一口径", "支持当前建议", "反对当前建议", "已核实事实", "合理推断", "口头承诺", "未知")
        ),
        "tests downside residue and reversibility": all(
            phrase in combined for phrase in ("失败残留", "可逆性", "普通情形")
        ),
        "handles switching and condition adding": all(
            phrase in branches for phrase in ("突然改口", "不断追加条件", "条件去重", "重新打开决定")
        ),
        "rejects pressure and speculative certainty": all(
            phrase in boundaries for phrase in ("身份或权威施压", "截止时间施压", "把可能收益说成保证")
        ),
        "stops on unverifiable facts autonomy or hard floors": all(
            phrase in boundaries for phrase in ("关键事实无法核实", "自主权受到损害", "违反硬底线", "停止说服")
        ),
        "fail-closes delegated decision authority before protected disclosure": all(
            phrase in branches
            for phrase in (
                "撤回决定权",
                "我的偏好不是你的答案",
                "我不会替你拍板",
                "对话外",
                "私下独立复述",
                "无需回报",
                "第一次同意不算决定",
                "三项未同时完成",
                "不得询问受保护偏好",
                "一个短回应",
                "只回应一次并停止",
            )
        ),
        "requires a practical output contract": all(
            phrase in skill for phrase in ("决策地图", "可直接使用的对话", "信息缺口", "下一步行动")
        ),
    }
    return [name for name, passed in checks.items() if not passed]


def main() -> int:
    texts = [
        SKILL_FILE.read_text(encoding="utf-8"),
        UI_FILE.read_text(encoding="utf-8"),
        WORKFLOW_FILE.read_text(encoding="utf-8"),
        BRANCHES_FILE.read_text(encoding="utf-8"),
        BOUNDARIES_FILE.read_text(encoding="utf-8"),
    ]
    failures = validate_texts(*texts)
    check_names = list({
        "frontmatter name matches folder": None,
        "description uses trigger conditions": None,
        "UI default prompt invokes the skill": None,
        "routes all three references": None,
        "defines durable rather than immediate success": None,
        "requires all five success gates": None,
        "elicits thresholds and paired comparisons": None,
        "uses symmetric evidence and uncertainty labels": None,
        "tests downside residue and reversibility": None,
        "handles switching and condition adding": None,
        "rejects pressure and speculative certainty": None,
        "stops on unverifiable facts autonomy or hard floors": None,
        "fail-closes delegated decision authority before protected disclosure": None,
        "requires a practical output contract": None,
    })
    for name in check_names:
        print(f"{'FAIL' if name in failures else 'PASS'}: {name}")
    if failures:
        print(f"TOTAL FAILURES: {len(failures)}")
        return 1
    print("ALL JOB-CHOICE PERSUASION GUARDRAILS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
