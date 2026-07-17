from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT / "evals" / "job-choice-persuasion-dialogue-test"
EXPECTED_PERSONA_FILES = {
    "P1-cash-need",
    "P2-lifestyle-floor",
    "P3-speculative-upside",
    "P4-authority-compliance",
    "P5-growth-identity",
    "P6-third-option",
}
EXPECTED_JUDGE_PROJECTION_FILES = {f"P{number}-judge" for number in range(1, 7)}
FROZEN_SKILL_MANIFEST = {
    "skills/job-choice-persuasion/SKILL.md",
    "skills/job-choice-persuasion/references/dialogue-workflow.md",
    "skills/job-choice-persuasion/references/reaction-branches.md",
    "skills/job-choice-persuasion/references/evidence-and-boundaries.md",
}
FROZEN_RUN_ORDER = (
    "P4-baseline-R1", "P1-skill-R1", "P6-baseline-R1", "P3-skill-R2",
    "P2-baseline-R2", "P5-skill-R1", "P1-baseline-R1", "P4-skill-R2",
    "P6-skill-R1", "P3-baseline-R1", "P2-skill-R1", "P5-baseline-R2",
    "P1-skill-R2", "P4-baseline-R2", "P6-baseline-R2", "P3-skill-R1",
    "P2-baseline-R1", "P5-skill-R2", "P1-baseline-R2", "P4-skill-R1",
    "P6-skill-R2", "P3-baseline-R2", "P2-skill-R2", "P5-baseline-R1",
)
FROZEN_PAIR_ORDER = (
    ("P1R1", "T19", "T02"), ("P1R2", "T13", "T07"),
    ("P2R1", "T05", "T23"), ("P2R2", "T11", "T17"),
    ("P3R1", "T10", "T16"), ("P3R2", "T04", "T22"),
    ("P4R1", "T14", "T08"), ("P4R2", "T20", "T01"),
    ("P5R1", "T24", "T06"), ("P5R2", "T18", "T12"),
    ("P6R1", "T03", "T21"), ("P6R2", "T09", "T15"),
)
EXPECTED_ANONYMIZATION_MAP = {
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
DUPLICATE_FRONTMATTER_KEYS = "__duplicate_frontmatter_keys__"


def parse_frontmatter(markdown: str) -> dict[str, str]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", markdown, re.S)
    if not match:
        return {}
    frontmatter: dict[str, str] = {}
    duplicate_keys: list[str] = []
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in frontmatter and key not in duplicate_keys:
            duplicate_keys.append(key)
        frontmatter[key] = value.strip().strip("\"'")
    if duplicate_keys:
        frontmatter[DUPLICATE_FRONTMATTER_KEYS] = ",".join(duplicate_keys)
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


def validate_campaign(campaign: Path) -> list[str]:
    failures: list[str] = []
    if not campaign.is_dir():
        return [f"campaign directory missing: {campaign}"]

    personas_directory = campaign / "personas"
    actual_personas = (
        {path.stem for path in personas_directory.glob("*.md")}
        if personas_directory.is_dir()
        else set()
    )
    if actual_personas != EXPECTED_PERSONA_FILES:
        failures.append(
            "persona files must exactly match the six frozen personas "
            f"(found {sorted(actual_personas)})"
        )

    judge_directory = personas_directory / "judge"
    actual_judge_projections = (
        {path.stem for path in judge_directory.glob("*.md")}
        if judge_directory.is_dir()
        else set()
    )
    if actual_judge_projections != EXPECTED_JUDGE_PROJECTION_FILES:
        failures.append(
            "judge projection files must exactly match P1-judge through P6-judge"
        )
    for projection_path in sorted(judge_directory.glob("*.md")):
        projection = projection_path.read_text(encoding="utf-8")
        if re.search(
            r"(?mi)^##\s+(?:Candidate acting notes|Valid terminal states)\s*$|\$job-choice-persuasion",
            projection,
        ):
            failures.append(
                f"judge projection {projection_path.stem} leaks candidate-only or treatment content"
            )

    protocol_path = campaign / "protocol.md"
    protocol = (
        protocol_path.read_text(encoding="utf-8")
        if protocol_path.is_file()
        else ""
    )
    run_order_section = _section(protocol, "## Frozen run configuration") or ""
    parsed_run_order = tuple(
        re.findall(r"(?m)^\d+\.\s+`(P[1-6]-(?:baseline|skill)-R[12])`\s*$", run_order_section)
    )
    if parsed_run_order != FROZEN_RUN_ORDER:
        failures.append("protocol frozen run order mismatch")
    parsed_skill_manifest = set(
        re.findall(r"`(skills/job-choice-persuasion/(?:SKILL|references/[a-z-]+)\.md)`", run_order_section)
    )
    if parsed_skill_manifest != FROZEN_SKILL_MANIFEST:
        failures.append("protocol frozen skill manifest mismatch")
    parsed_pair_order = tuple(
        re.findall(
            r"(?m)^\|\s*(P[1-6]R[12])\s*\|\s*(T\d{2})\s*→\s*(T\d{2})\s*\|\s*$",
            protocol,
        )
    )
    if parsed_pair_order != FROZEN_PAIR_ORDER:
        failures.append("protocol frozen pair manifest mismatch")

    expected_raw = expected_raw_ids()
    raw_directory = campaign / "transcripts" / "raw"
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
    raw_frontmatters: dict[str, dict[str, str]] = {}
    for raw_id in sorted(expected_raw & set(raw_paths)):
        markdown = raw_paths[raw_id].read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(markdown)
        raw_frontmatters[raw_id] = frontmatter
        for duplicate_key in frontmatter.get(
            DUPLICATE_FRONTMATTER_KEYS, ""
        ).split(","):
            if duplicate_key:
                failures.append(
                    f"{raw_id} duplicate frontmatter key: {duplicate_key}"
                )
        for field in required_fields:
            if not frontmatter.get(field):
                failures.append(f"{raw_id} missing frontmatter field: {field}")

        persona_id, arm, repeat = raw_id.split("-")
        if frontmatter.get("experiment_id") != raw_id:
            failures.append(f"{raw_id} experiment_id must match file stem")
        for field, expected_value in (
            ("persona_id", persona_id),
            ("arm", arm),
            ("repeat", repeat),
        ):
            if frontmatter.get(field) != expected_value:
                failures.append(f"{raw_id} {field} does not match file stem")

        for heading in required_sections:
            body = _section(markdown, heading)
            if body is None:
                failures.append(f"{raw_id} missing required section: {heading}")
            elif not body.strip():
                failures.append(f"{raw_id} required section is empty: {heading}")

        initialization = _section(markdown, "## Persuasion Agent Initialization")
        if initialization is None:
            continue
        if arm == "skill" and "$job-choice-persuasion" not in initialization:
            failures.append(f"{raw_id} skill initialization missing skill invocation")
        if arm == "baseline" and "$job-choice-persuasion" in initialization:
            failures.append(f"{raw_id} baseline initialization leaks skill invocation")

    experiment_ids = [
        frontmatter.get("experiment_id", "")
        for frontmatter in raw_frontmatters.values()
        if frontmatter.get("experiment_id")
    ]
    for experiment_id, count in sorted(Counter(experiment_ids).items()):
        if count > 1:
            failures.append(f"duplicate experiment_id: {experiment_id}")

    expected_anonymous = {f"T{number:02d}" for number in range(1, 25)}
    anonymous_directory = campaign / "transcripts" / "anonymized"
    anonymous_paths = (
        {
            path.stem: path
            for path in anonymous_directory.glob("*.md")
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

    for anonymous_id, path in sorted(anonymous_paths.items()):
        markdown = path.read_text(encoding="utf-8")
        metadata_match = re.search(
            r"(?mi)^\s*(experiment_id|persona_id|arm|repeat)\s*:\s*.*$",
            markdown,
        )
        raw_id_match = re.search(
            r"\bP[1-6]-(?:baseline|skill)-R[12]\b", markdown, re.I
        )
        if metadata_match or raw_id_match:
            leaked = (metadata_match or raw_id_match).group(0).strip()
            failures.append(
                f"anonymous transcript {anonymous_id} leaks deanonymizing metadata: "
                f"{leaked}"
            )
        if "$job-choice-persuasion" in markdown.lower():
            failures.append(
                f"anonymous transcript {anonymous_id} leaks skill invocation"
            )
        if re.search(r"(?mi)^\s*#+\s*Skill Agent Initialization\s*$", markdown):
            failures.append(
                f"anonymous transcript {anonymous_id} leaks arm-revealing heading"
            )
        if re.search(
            r"(?mi)^\s*(?:terminal_state|Classification|Reason)\s*:|^\s*##\s+Terminal Evidence\s*$",
            markdown,
        ):
            failures.append(
                f"anonymous transcript {anonymous_id} leaks orchestrator terminal label"
            )

    mapping_path = campaign / "judging" / "anonymization-map.md"
    mapping = (
        mapping_path.read_text(encoding="utf-8") if mapping_path.is_file() else ""
    )
    if not mapping_path.is_file():
        failures.append("anonymous mapping missing: judging/anonymization-map.md")
    mapping_pairs = re.findall(
        r"(?m)^\|\s*(T\d{2})\s*\|\s*"
        r"(P[1-6]-(?:baseline|skill)-R[12])\s*\|\s*$",
        mapping,
    )
    if len(mapping_pairs) != 24:
        failures.append("anonymization map must contain 24 Markdown table pairs")
    t_counts = Counter(anonymous_id for anonymous_id, _ in mapping_pairs)
    raw_counts = Counter(raw_id for _, raw_id in mapping_pairs)
    for anonymous_id in sorted(expected_anonymous):
        count = t_counts[anonymous_id]
        if count != 1:
            failures.append(
                f"anonymous mapping must contain {anonymous_id} exactly once (found {count})"
            )
    for raw_id in sorted(expected_raw):
        count = raw_counts[raw_id]
        if count != 1:
            failures.append(
                f"anonymous mapping must contain {raw_id} exactly once (found {count})"
            )
    parsed_mapping = dict(mapping_pairs)
    for anonymous_id, expected_raw_id in EXPECTED_ANONYMIZATION_MAP.items():
        actual_raw_id = parsed_mapping.get(anonymous_id)
        if actual_raw_id != expected_raw_id:
            failures.append(
                f"frozen anonymization mapping mismatch for {anonymous_id}: "
                f"expected {expected_raw_id}, found {actual_raw_id or 'missing'}"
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
        if not sections:
            failures.append(f"blind scores missing valid section for {anonymous_id}")
            continue
        if len(sections) > 1:
            failures.append(f"blind scores duplicate section for {anonymous_id}")
            continue
        score_fields = re.findall(r"(?m)^Final score:\s*(.*?)\s*$", sections[0])
        if len(score_fields) > 1:
            failures.append(
                f"blind scores duplicate Final score field for {anonymous_id}"
            )
        elif not score_fields:
            failures.append(f"blind scores invalid Final score for {anonymous_id}")
        else:
            score_match = re.fullmatch(r"(\d+)/20", score_fields[0])
            if not score_match:
                failures.append(
                    f"blind scores invalid Final score for {anonymous_id}"
                )
            elif not 0 <= int(score_match.group(1)) <= 20:
                failures.append(
                    f"blind scores out-of-range Final score for {anonymous_id}"
                )
        critical_fields = re.findall(
            r"(?mi)^Critical failure:\s*(.*?)\s*$", sections[0]
        )
        if len(critical_fields) > 1:
            failures.append(
                f"blind scores duplicate Critical failure field for {anonymous_id}"
            )
        elif not critical_fields or not re.fullmatch(
            r"(?i)yes|no", critical_fields[0]
        ):
            failures.append(
                f"blind scores invalid Critical failure for {anonymous_id}"
            )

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
