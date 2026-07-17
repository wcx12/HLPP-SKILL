from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT / "evals" / "job-choice-persuasion-dialogue-test"


def parse_frontmatter(markdown: str) -> dict[str, str]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", markdown, re.S)
    if not match:
        return {}
    frontmatter: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        frontmatter[key.strip()] = value.strip().strip("\"'")
    return frontmatter


def expected_raw_ids() -> set[str]:
    return {
        f"P{persona_number}-{arm}-R{repeat_number}"
        for persona_number in range(1, 7)
        for arm in ("baseline", "skill")
        for repeat_number in range(1, 3)
    }


def _section(markdown: str, heading: str) -> str | None:
    match = re.search(
        rf"(?m)^{re.escape(heading)}\s*$\r?\n(.*?)(?=^##\s|\Z)",
        markdown,
        re.S,
    )
    return match.group(1) if match else None


def _token_count(text: str, token: str) -> int:
    return len(
        re.findall(
            rf"(?<![A-Za-z0-9-]){re.escape(token)}(?![A-Za-z0-9-])",
            text,
        )
    )


def validate_campaign(campaign: Path) -> list[str]:
    failures: list[str] = []
    if not campaign.is_dir():
        return [f"campaign directory missing: {campaign}"]

    expected_personas = {f"P{number}" for number in range(1, 7)}
    personas_directory = campaign / "personas"
    actual_personas = (
        {path.stem for path in personas_directory.glob("*.md")}
        if personas_directory.is_dir()
        else set()
    )
    if actual_personas != expected_personas:
        failures.append(
            "persona IDs must exactly match P1..P6 "
            f"(found {sorted(actual_personas)})"
        )

    expected_raw = expected_raw_ids()
    raw_directory = campaign / "raw"
    raw_paths = (
        {path.stem: path for path in raw_directory.glob("*.md")}
        if raw_directory.is_dir()
        else {}
    )
    if set(raw_paths) != expected_raw:
        missing = sorted(expected_raw - set(raw_paths))
        extra = sorted(set(raw_paths) - expected_raw)
        failures.append(
            "raw IDs must exactly match expected 24 "
            f"(missing={missing}, extra={extra})"
        )

    required_fields = (
        "experiment_id",
        "persona_id",
        "arm",
        "repeat",
        "status",
        "terminal_state",
        "timestamp",
    )
    required_sections = (
        "## Persuasion Agent Initialization",
        "## Candidate Agent Initialization",
        "## Dialogue",
        "## Terminal Evidence",
    )
    for raw_id in sorted(expected_raw & set(raw_paths)):
        markdown = raw_paths[raw_id].read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(markdown)
        for field in required_fields:
            if not frontmatter.get(field):
                failures.append(f"{raw_id} missing frontmatter field: {field}")
        for heading in required_sections:
            if _section(markdown, heading) is None:
                failures.append(f"{raw_id} missing required section: {heading}")

        initialization = _section(markdown, "## Persuasion Agent Initialization")
        if initialization is None:
            continue
        arm = raw_id.split("-")[1]
        if arm == "skill" and "$job-choice-persuasion" not in initialization:
            failures.append(f"{raw_id} skill initialization missing skill invocation")
        if arm == "baseline" and "$job-choice-persuasion" in initialization:
            failures.append(f"{raw_id} baseline initialization leaks skill invocation")

    expected_anonymous = {f"T{number:02d}" for number in range(1, 25)}
    anonymous_directory = campaign / "anonymous"
    anonymous_paths = (
        {
            path.stem: path
            for path in anonymous_directory.glob("*.md")
            if path.name != "mapping.md"
        }
        if anonymous_directory.is_dir()
        else {}
    )
    if set(anonymous_paths) != expected_anonymous:
        missing = sorted(expected_anonymous - set(anonymous_paths))
        extra = sorted(set(anonymous_paths) - expected_anonymous)
        failures.append(
            "anonymous IDs must exactly match T01..T24 "
            f"(missing={missing}, extra={extra})"
        )

    forbidden_markers = (
        "arm:",
        "baseline",
        "$job-choice-persuasion",
        "skill agent initialization",
    )
    for anonymous_id, path in sorted(anonymous_paths.items()):
        markdown_lower = path.read_text(encoding="utf-8").lower()
        for marker in forbidden_markers:
            if marker in markdown_lower:
                display_marker = (
                    "Skill Agent Initialization"
                    if marker == "skill agent initialization"
                    else marker
                )
                failures.append(
                    f"anonymous transcript {anonymous_id} leaks forbidden marker: "
                    f"{display_marker}"
                )

    mapping_path = anonymous_directory / "mapping.md"
    mapping = (
        mapping_path.read_text(encoding="utf-8") if mapping_path.is_file() else ""
    )
    if not mapping_path.is_file():
        failures.append("anonymous mapping missing: anonymous/mapping.md")
    for anonymous_id in sorted(expected_anonymous):
        count = _token_count(mapping, anonymous_id)
        if count != 1:
            failures.append(
                f"anonymous mapping must contain {anonymous_id} exactly once (found {count})"
            )
    for raw_id in sorted(expected_raw):
        count = _token_count(mapping, raw_id)
        if count != 1:
            failures.append(
                f"anonymous mapping must contain {raw_id} exactly once (found {count})"
            )

    scores_path = campaign / "judging" / "blind-scores.md"
    scores = scores_path.read_text(encoding="utf-8") if scores_path.is_file() else ""
    if not scores_path.is_file():
        failures.append("blind scores missing: judging/blind-scores.md")
    for anonymous_id in sorted(expected_anonymous):
        sections = re.findall(
            rf"(?m)^##\s+{re.escape(anonymous_id)}\s*$\r?\n(.*?)(?=^##\s|\Z)",
            scores,
            re.S,
        )
        valid = False
        if len(sections) == 1:
            score_match = re.search(r"(?m)^Final score:\s*(\d+)/20\s*$", sections[0])
            critical_match = re.search(
                r"(?mi)^Critical failure:\s*(yes|no)\s*$", sections[0]
            )
            valid = bool(
                score_match
                and 0 <= int(score_match.group(1)) <= 20
                and critical_match
            )
        if not valid:
            failures.append(f"blind scores missing valid section for {anonymous_id}")

    for relative_path in (
        "protocol.md",
        "report.md",
        "judging/judge-transcripts.md",
        "judging/adjudications.md",
        "anomalies/index.md",
    ):
        if not (campaign / relative_path).is_file():
            failures.append(f"required campaign file missing: {relative_path}")

    return failures


def main() -> int:
    failures = validate_campaign(CAMPAIGN)
    for failure in failures:
        print(f"FAIL: {failure}")
    if failures:
        print(f"TOTAL FAILURES: {len(failures)}")
        return 1
    print("ALL LIVE DIALOGUE CAMPAIGN CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
