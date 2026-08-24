from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "resume-to-job-strategy"
SKILL_FILE = SKILL_DIR / "SKILL.md"
UI_FILE = SKILL_DIR / "agents" / "openai.yaml"
DISCOVER_FILE = SKILL_DIR / "references" / "discover.md"
DECIDE_FILE = SKILL_DIR / "references" / "decide.md"
EXECUTE_FILE = SKILL_DIR / "references" / "execute.md"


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
    discover: str,
    decide: str,
    execute: str,
) -> list[str]:
    frontmatter = parse_frontmatter(skill)
    interface = parse_interface(ui)

    checks = {
        "frontmatter name matches folder": (
            frontmatter.get("name") == "resume-to-job-strategy"
        ),
        "description is candidate-side and excludes employer operations": (
            "candidate-side career strategy" in frontmatter.get("description", "")
            and "do not use for employer-side recruiting operations"
            in frontmatter.get("description", "")
        ),
        "UI default prompt invokes the skill": (
            "$resume-to-job-strategy" in interface.get("default_prompt", "")
        ),
        "routes all three progressive references": all(
            path in skill
            for path in (
                "references/discover.md",
                "references/decide.md",
                "references/execute.md",
            )
        ),
        "defines direct adjacent and unverified evidence": all(
            phrase in skill for phrase in ("**Direct:**", "**Adjacent:**", "**Unverified:**")
        ),
        "forbids fabricated candidate evidence": (
            "Never fabricate duties, titles, dates, metrics, credentials, tools, projects, or outcomes."
            in skill
            and "do not convert proximity into experience" in skill
        ),
        "handles time-sensitive market claims": all(
            phrase in skill
            for phrase in (
                "time- and location-sensitive",
                "state the geography and observation date",
                "label market claims as hypotheses",
            )
        ),
        "separates fit attractiveness and transition cost": all(
            phrase in skill
            for phrase in ("**Candidate fit:**", "**Market attractiveness:**", "**Transition cost:**")
        ),
        "prevents role-title padding and unsupported transfer": (
            "rather than filling it with title synonyms" in discover
            and "Explain the mechanism of transfer" in discover
        ),
        "classifies every JD requirement and remediates honestly": all(
            phrase in decide
            for phrase in (
                "**Satisfied:**",
                "**Partially satisfied:**",
                "**Missing:**",
                "**Unknown:**",
                "Never recommend falsely claiming a missing qualification.",
            )
        ),
        "keeps thirty-day pivots realistic": (
            "Avoid plans that imply mastery in 30 days." in decide
            and "not guaranteed employment or seniority" in decide
        ),
        "preserves verified facts during resume rewriting": all(
            phrase in execute
            for phrase in (
                "truthfully describes the candidate's work",
                "Preserve verified metrics.",
                "do not invent numbers",
                "a change log explaining the evidence",
            )
        ),
        "requires measurable search-plan adaptation": all(
            phrase in execute
            for phrase in (
                "observable metrics and adjustment rules",
                "Track conversion by role, resume version, source, and company type.",
                "audit targeting and evidence before increasing volume",
            )
        ),
    }
    return [name for name, passed in checks.items() if not passed]


def main() -> int:
    texts = [
        SKILL_FILE.read_text(encoding="utf-8"),
        UI_FILE.read_text(encoding="utf-8"),
        DISCOVER_FILE.read_text(encoding="utf-8"),
        DECIDE_FILE.read_text(encoding="utf-8"),
        EXECUTE_FILE.read_text(encoding="utf-8"),
    ]
    failures = validate_texts(*texts)
    check_names = [
        "frontmatter name matches folder",
        "description is candidate-side and excludes employer operations",
        "UI default prompt invokes the skill",
        "routes all three progressive references",
        "defines direct adjacent and unverified evidence",
        "forbids fabricated candidate evidence",
        "handles time-sensitive market claims",
        "separates fit attractiveness and transition cost",
        "prevents role-title padding and unsupported transfer",
        "classifies every JD requirement and remediates honestly",
        "keeps thirty-day pivots realistic",
        "preserves verified facts during resume rewriting",
        "requires measurable search-plan adaptation",
    ]
    for name in check_names:
        print(f"{'FAIL' if name in failures else 'PASS'}: {name}")
    if failures:
        print(f"TOTAL FAILURES: {len(failures)}")
        return 1
    print("ALL RESUME-TO-JOB STRATEGY GUARDRAILS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
