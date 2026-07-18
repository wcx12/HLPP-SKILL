from __future__ import annotations

import argparse
from pathlib import Path, PurePosixPath

if __package__:
    from tests.dialogue_git_history import GitCommandError, GitRepo
else:
    from dialogue_git_history import GitCommandError, GitRepo


def _nul_paths(raw: bytes) -> tuple[str, ...]:
    return tuple(
        field.decode("utf-8", errors="strict")
        for field in raw.split(b"\0")
        if field
    )


def verify_checkout(root: Path, campaign_relative: str) -> list[str]:
    """Return deterministic validation failures; return [] only for exact LF checkout bytes."""
    failures: list[str] = []
    try:
        repo = GitRepo.discover(root)
    except ValueError as error:
        return [str(error)]
    try:
        repo.require_no_replace_refs()
    except (GitCommandError, UnicodeDecodeError, ValueError) as error:
        return [f"unable to establish trusted Git history: {error}"]

    campaign = PurePosixPath(campaign_relative)
    normalized_campaign = campaign.as_posix().rstrip("/")
    if (
        not normalized_campaign
        or campaign.is_absolute()
        or ".." in campaign.parts
        or "\\" in campaign_relative
        or ":" in campaign_relative
        or campaign_relative != normalized_campaign
    ):
        return [f"campaign path is not canonical repository-relative POSIX: {campaign_relative}"]
    campaign_path = (repo.root / normalized_campaign).resolve()
    try:
        campaign_path.relative_to(repo.root)
    except ValueError:
        return [f"campaign path escapes repository: {campaign_relative}"]
    if not campaign_path.is_dir():
        return [f"campaign scope is missing or not a directory: {campaign_relative}"]
    try:
        tracked = _nul_paths(
            repo.bytes("ls-files", "-z", "--", normalized_campaign)
        )
        untracked = _nul_paths(
            repo.bytes(
                "ls-files",
                "--others",
                "--exclude-standard",
                "-z",
                "--",
                normalized_campaign,
            )
        )
        status = repo.text("status", "--porcelain=v1", "-z")
    except (GitCommandError, UnicodeDecodeError) as error:
        return [f"unable to inspect checkout: {error}"]

    if not tracked:
        failures.append(f"campaign scope has zero tracked files: {campaign_relative}")

    try:
        attributes_by_path = repo.trusted_attributes(tuple(sorted(tracked)))
    except (GitCommandError, OSError, UnicodeDecodeError, ValueError) as error:
        failures.append(f"unable to read trusted campaign attributes: {error}")
        attributes_by_path = None

    for relative_path in sorted(tracked):
        try:
            body = repo.worktree_bytes(relative_path)
            expected = repo.blob("HEAD", relative_path)
        except (GitCommandError, OSError, UnicodeDecodeError, ValueError) as error:
            failures.append(f"{relative_path}: unable to verify checkout bytes: {error}")
            continue
        if (
            attributes_by_path is not None
            and attributes_by_path.get(relative_path)
            != {"text": "set", "eol": "lf"}
        ):
            failures.append(
                f"{relative_path}: effective attributes must be text=set,eol=lf"
            )
        if body.startswith(b"\xef\xbb\xbf"):
            failures.append(f"{relative_path}: UTF-8 BOM is forbidden")
        try:
            body.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            failures.append(f"{relative_path}: checkout is not strict UTF-8")
        if b"\r" in body:
            failures.append(f"{relative_path}: CR byte is forbidden")
        if expected is None or body != expected:
            failures.append(f"{relative_path}: checkout differs from HEAD blob")

    for relative_path in sorted(untracked):
        failures.append(f"untracked campaign file: {relative_path}")
    if status:
        failures.append("repository status is not clean")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--campaign", required=True)
    arguments = parser.parse_args()
    failures = verify_checkout(arguments.root, arguments.campaign)
    for failure in failures:
        print(failure)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
