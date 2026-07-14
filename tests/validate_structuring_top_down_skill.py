from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "structuring-top-down-communication"
SKILL_FILE = SKILL_DIR / "SKILL.md"
UI_FILE = SKILL_DIR / "agents" / "openai.yaml"


def parse_frontmatter(markdown: str) -> dict[str, str]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", markdown, re.S)
    if not match:
        return {}

    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip().strip('"\'')
    return result


def parse_interface(ui: str) -> dict[str, str]:
    lines = ui.splitlines()
    try:
        start = next(index for index, line in enumerate(lines) if line.strip() == "interface:")
    except StopIteration:
        return {}

    result: dict[str, str] = {}
    for line in lines[start + 1 :]:
        if not line.strip():
            continue
        if not line.startswith("  ") or line.startswith("    "):
            break
        stripped = line.strip()
        if ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        result[key.strip()] = value.strip().strip('"\'')
    return result


def parse_sections(markdown: str) -> dict[str, str]:
    matches = list(re.finditer(r"^##\s+(.+?)\s*$", markdown, re.M))
    sections: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        sections[match.group(1)] = markdown[match.end() : end]
    return sections


def validate_texts(skill: str, ui: str) -> list[str]:
    frontmatter = parse_frontmatter(skill)
    interface = parse_interface(ui)
    sections = parse_sections(skill)
    core = sections.get("核心原则", "")
    workflow = sections.get("工作流", "")
    elements = sections.get("四要素写法", "")
    momentum = sections.get("周报与向上汇报的积极态势", "")
    skeleton = sections.get("推荐输出骨架", "")
    missing = sections.get("缺失信息与指令冲突", "")
    self_check = sections.get("快速自检", "")
    forbidden = sections.get("禁止模式", "")

    checks = {
        "frontmatter name matches folder": (
            frontmatter.get("name") == "structuring-top-down-communication"
        ),
        "description has explicit trigger": frontmatter.get("description", "").startswith(
            "Use when"
        ),
        "UI default prompt invokes the skill": (
            "$structuring-top-down-communication" in interface.get("default_prompt", "")
        ),
        "preserves source quantifiers": (
            "不得增加原文没有的“全部”“均已”“显著”等判断" in core
            and "只有原文明确总数也是 7" in core
        ),
        "forbids cosmetic phase renaming": (
            "禁止仅做“第一阶段/第二阶段”等同义替换" in workflow
            and "“下周继续推进一期/二期”不得作为计划结论" in workflow
        ),
        "requires information-dense titles": (
            "业务对象 + 状态或判断" in workflow
            and "一级/二级标题" in workflow
            and "宁可取消标题" in workflow
        ),
        "allows required fixed templates": (
            "用户或组织模板要求固定栏目" in workflow
            and "保留固定栏目名" in workflow
        ),
        "handles no-placeholder requests": (
            "用户明确不允许使用 `【待补】` 标记" in missing
            and "改用自然语言披露缺口" in missing
        ),
        "guards unsupported intensity words": (
            "“明显提升”“全面提速”“大幅增长”等强度词需要" in momentum
            and "证据不足时" in momentum
        ),
        "requires valid absolute and relative changes": (
            "必须同时输出绝对变化和相对变化" in workflow
            and "(本期值 - 上期值) / 上期值" in workflow
            and "上期值小于等于 0" in workflow
            and "默认不计算相对变化" in workflow
        ),
        "table preserves comparison exceptions": (
            "仅在口径一致、基准存在且上期值大于 0 时" in elements
        ),
        "self-check preserves comparison exceptions": (
            "口径一致、基准存在且上期值大于 0 时" in self_check
            and "否则是否说明不可比原因" in self_check
            and "上期值大于 0 时" in forbidden
            and "零值或负基准默认不计算" in forbidden
        ),
        "repeated title rules preserve template exceptions": (
            "固定模板除外" in skeleton
            and "除固定模板外" in self_check
            and "用户或组织模板要求固定栏目时保留" in forbidden
        ),
        "checks metric observation windows": (
            "必须指出时间冲突" in workflow
            and "指标尚未成熟" in workflow
            and "前置指标" in workflow
        ),
        "complete example states the total": "共 7 个需求，7 个均已过审" in momentum,
    }

    return [name for name, passed in checks.items() if not passed]


def main() -> int:
    skill = SKILL_FILE.read_text(encoding="utf-8")
    ui = UI_FILE.read_text(encoding="utf-8")
    failures = set(validate_texts(skill, ui))

    all_check_names = [
        "frontmatter name matches folder",
        "description has explicit trigger",
        "UI default prompt invokes the skill",
        "preserves source quantifiers",
        "forbids cosmetic phase renaming",
        "requires information-dense titles",
        "allows required fixed templates",
        "handles no-placeholder requests",
        "guards unsupported intensity words",
        "requires valid absolute and relative changes",
        "table preserves comparison exceptions",
        "self-check preserves comparison exceptions",
        "repeated title rules preserve template exceptions",
        "checks metric observation windows",
        "complete example states the total",
    ]

    for name in all_check_names:
        print(f"{'FAIL' if name in failures else 'PASS'}: {name}")

    if failures:
        print(f"TOTAL FAILURES: {len(failures)}")
        return 1

    print("ALL STATIC SKILL GUARDRAILS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
