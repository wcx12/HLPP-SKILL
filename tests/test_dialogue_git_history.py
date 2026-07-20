from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from tests.dialogue_git_history import GitCommandError, GitRepo
from tests.verify_dialogue_checkout_bytes import verify_checkout


def run_git(
    root: Path,
    *args: str,
    env: dict[str, str] | None = None,
) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=root,
        env={**os.environ, **(env or {})},
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return completed.stdout.decode("utf-8").rstrip("\n")


def make_repo(root: Path, *, autocrlf: str = "false") -> None:
    run_git(root, "init", "-q", "-b", "main")
    run_git(root, "config", "user.name", "Dialogue History Tests")
    run_git(root, "config", "user.email", "dialogue-history@example.invalid")
    run_git(root, "config", "core.autocrlf", autocrlf)


def commit_file(
    root: Path,
    relative_path: str,
    body: bytes,
    message: str,
    when: str,
) -> str:
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    run_git(root, "add", "--", relative_path)
    run_git(
        root,
        "commit",
        "-q",
        "-m",
        message,
        env={"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when},
    )
    return run_git(root, "rev-parse", "HEAD")


class DialogueGitHistoryTests(unittest.TestCase):
    def test_discovers_repo_and_requires_anchor_ancestor(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            outside = root / "outside"
            outside.mkdir()
            with self.assertRaises(ValueError):
                GitRepo.discover(outside)
            with self.assertRaises(ValueError):
                GitRepo.discover(root / "missing")
            outside_file = root / "not-a-directory.txt"
            outside_file.write_text("not a repository", encoding="utf-8")
            with self.assertRaises(ValueError):
                GitRepo.discover(outside_file)

            repository = root / "repository"
            repository.mkdir()
            make_repo(repository)
            self.assertEqual("main", run_git(repository, "branch", "--show-current"))
            anchor = commit_file(
                repository, "campaign/one.md", b"one\n", "anchor", "2026-07-17T01:00:00+00:00"
            )
            with self.assertRaises(ValueError):
                GitRepo.discover(repository / "campaign" / "one.md")
            nested = repository / "campaign" / "nested"
            nested.mkdir()
            discovered = GitRepo.discover(nested)
            self.assertEqual(repository.resolve(), discovered.root)
            self.assertTrue(discovered.is_ancestor(anchor))
            with self.assertRaises(ValueError):
                discovered.ancestry_commits("0" * 40)
            with self.assertRaises(ValueError):
                discovered.worktree_bytes("../outside.txt")
            with self.assertRaises(GitCommandError):
                discovered.text("not-a-real-git-subcommand")

    def test_reads_exact_blob_and_committer_time(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root)
            expected = b"\xef\xbb\xbfbytes\r\n\x00tail\n"
            commit = commit_file(
                root, "campaign/exact.bin", expected, "exact", "2026-07-17T09:15:30+08:00"
            )
            repo = GitRepo.discover(root)
            self.assertEqual(expected, repo.blob(commit, "campaign/exact.bin"))
            self.assertEqual(
                run_git(root, "rev-parse", f"{commit}:campaign/exact.bin"),
                repo.blob_oid(commit, "campaign/exact.bin"),
            )
            self.assertEqual(
                run_git(root, "rev-parse", f"{commit}:campaign/exact.bin"),
                repo.index_blob_oids()["campaign/exact.bin"],
            )
            self.assertIsNone(repo.blob(commit, "campaign/missing.md"))
            self.assertIsNone(repo.blob_oid(commit, "campaign/missing.md"))
            self.assertEqual(
                {
                    (commit, "campaign/exact.bin"): expected,
                    (commit, "campaign/missing.md"): None,
                },
                repo.batch_blobs(
                    (
                        (commit, "campaign/exact.bin"),
                        (commit, "campaign/missing.md"),
                    )
                ),
            )
            with self.assertRaises(GitCommandError):
                repo.blob("0" * 40, "campaign/exact.bin")
            with self.assertRaises(GitCommandError):
                repo.blob_oid("0" * 40, "campaign/exact.bin")
            self.assertEqual(
                datetime(2026, 7, 17, 1, 15, 30, tzinfo=timezone.utc),
                repo.committer_time(commit),
            )

    def test_lists_all_ancestry_path_versions_in_order(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root)
            anchor = commit_file(
                root, "other.md", b"anchor\n", "anchor", "2026-07-17T01:00:00+00:00"
            )
            add = commit_file(
                root, "campaign/item.md", b"first\n", "add", "2026-07-17T02:00:00+00:00"
            )
            unchanged = commit_file(
                root, "other.md", b"other\n", "unrelated", "2026-07-17T03:00:00+00:00"
            )
            changed = commit_file(
                root, "campaign/item.md", b"second\n", "change", "2026-07-17T04:00:00+00:00"
            )
            repo = GitRepo.discover(root)
            self.assertEqual((anchor, add, unchanged, changed), repo.ancestry_commits(anchor))
            self.assertEqual(
                (
                    (anchor, None),
                    (add, b"first\n"),
                    (unchanged, b"first\n"),
                    (changed, b"second\n"),
                ),
                repo.path_versions(anchor, "campaign/item.md"),
            )
            self.assertEqual(add, repo.first_post_anchor_add(anchor, "campaign/item.md"))

    def test_ancestry_order_is_topological_with_skewed_committer_dates(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root)
            anchor = commit_file(
                root, "item.md", b"0\n", "anchor", "2030-01-01T00:00:00+00:00"
            )
            child = commit_file(
                root, "item.md", b"1\n", "child", "2020-01-01T00:00:00+00:00"
            )
            grandchild = commit_file(
                root, "item.md", b"2\n", "grandchild", "2010-01-01T00:00:00+00:00"
            )
            self.assertEqual(
                (anchor, child, grandchild),
                GitRepo.discover(root).ancestry_commits(anchor),
            )

    def test_merge_dag_versions_keep_every_parent_before_its_child(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root)
            anchor = commit_file(
                root, "base.md", b"base\n", "anchor", "2030-01-01T00:00:00+00:00"
            )
            run_git(root, "branch", "right", anchor)
            left = commit_file(
                root,
                "campaign/item.md",
                b"left\n",
                "left",
                "2010-01-01T00:00:00+00:00",
            )
            run_git(root, "checkout", "-q", "right")
            right = commit_file(
                root, "right.md", b"right\n", "right", "2040-01-01T00:00:00+00:00"
            )
            run_git(root, "checkout", "-q", "main")
            run_git(
                root,
                "merge",
                "--no-ff",
                "-m",
                "merge",
                "right",
                env={
                    "GIT_AUTHOR_DATE": "2000-01-01T00:00:00+00:00",
                    "GIT_COMMITTER_DATE": "2000-01-01T00:00:00+00:00",
                },
            )
            merge = run_git(root, "rev-parse", "HEAD")
            commits = GitRepo.discover(root).ancestry_commits(anchor)
            self.assertEqual(anchor, commits[0])
            self.assertLess(commits.index(left), commits.index(merge))
            self.assertLess(commits.index(right), commits.index(merge))
            self.assertEqual(
                left,
                GitRepo.discover(root).first_post_anchor_add(
                    anchor, "campaign/item.md"
                ),
            )

    def test_first_add_rejects_delete_and_readd(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root)
            anchor = commit_file(
                root, "base.md", b"base\n", "anchor", "2026-07-17T01:00:00+00:00"
            )
            commit_file(
                root, "campaign/item.md", b"first\n", "add", "2026-07-17T02:00:00+00:00"
            )
            (root / "campaign/item.md").unlink()
            run_git(root, "add", "--", "campaign/item.md")
            run_git(
                root,
                "commit",
                "-q",
                "-m",
                "delete",
                env={
                    "GIT_AUTHOR_DATE": "2026-07-17T03:00:00+00:00",
                    "GIT_COMMITTER_DATE": "2026-07-17T03:00:00+00:00",
                },
            )
            commit_file(
                root, "campaign/item.md", b"second\n", "readd", "2026-07-17T04:00:00+00:00"
            )
            self.assertIsNone(
                GitRepo.discover(root).first_post_anchor_add(anchor, "campaign/item.md")
            )

    def test_effective_attributes_require_text_and_lf(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root, autocrlf="true")
            (root / ".gitattributes").write_bytes(b"campaign/** text eol=lf\n")
            run_git(root, "add", "--", ".gitattributes")
            commit_file(
                root, "campaign/nested/item.md", b"lf\n", "attributes", "2026-07-17T01:00:00+00:00"
            )
            repo = GitRepo.discover(root)
            self.assertEqual(
                {"text": "set", "eol": "lf"},
                repo.attributes("campaign/nested/item.md"),
            )
            self.assertNotEqual(
                {"text": "set", "eol": "lf"}, repo.attributes("outside.md")
            )

    def test_checkout_verifier_rejects_bom_cr_and_blob_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root, autocrlf="true")
            (root / ".gitattributes").write_bytes(b"campaign/** text eol=lf\n")
            run_git(root, "add", "--", ".gitattributes")
            commit_file(
                root, "campaign/good.md", b"good\n", "good", "2026-07-17T01:00:00+00:00"
            )
            self.assertEqual([], verify_checkout(root, "campaign"))
            (root / "empty").mkdir()
            invalid_scopes = (
                "campaign\\nested",
                "C:/campaign",
                "campaign/../campaign",
                "missing",
                "empty",
            )
            for scope in invalid_scopes:
                with self.subTest(scope=scope):
                    self.assertNotEqual([], verify_checkout(root, scope))
            cli = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("verify_dialogue_checkout_bytes.py")),
                    "--root",
                    str(root),
                    "--campaign",
                    "campaign",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            self.assertEqual(0, cli.returncode, cli.stderr.decode("utf-8"))
            missing_scope_cli = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("verify_dialogue_checkout_bytes.py")),
                    "--root",
                    str(root),
                    "--campaign",
                    "missing",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            self.assertEqual(1, missing_scope_cli.returncode)
            self.assertNotIn(b"Traceback", missing_scope_cli.stderr)

            nonexistent_root_cli = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("verify_dialogue_checkout_bytes.py")),
                    "--root",
                    str(root / "does-not-exist"),
                    "--campaign",
                    "campaign",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            self.assertEqual(1, nonexistent_root_cli.returncode)
            self.assertNotIn(b"Traceback", nonexistent_root_cli.stderr)

            path = root / "campaign/good.md"
            mutations = (
                (b"\xef\xbb\xbfgood\n", "UTF-8 BOM"),
                (b"good\r\n", "CR byte"),
                (b"changed\n", "differs from HEAD blob"),
            )
            for body, expected in mutations:
                with self.subTest(expected=expected):
                    path.write_bytes(body)
                    self.assertTrue(
                        any(expected in failure for failure in verify_checkout(root, "campaign"))
                    )
            path.write_bytes(b"good\n")
            (root / "campaign/untracked.md").write_bytes(b"untracked\n")
            failures = verify_checkout(root, "campaign")
            self.assertTrue(any("untracked campaign file" in failure for failure in failures))
            self.assertTrue(any("repository status is not clean" in failure for failure in failures))

    def test_checkout_verifier_uses_only_trusted_attribute_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root, autocrlf="true")
            (root / ".gitattributes").write_bytes(b"campaign/** text eol=lf\n")
            run_git(root, "add", "--", ".gitattributes")
            commit_file(
                root,
                "campaign/item.md",
                b"item\n",
                "trusted attributes",
                "2026-07-17T01:00:00+00:00",
            )

            info_attributes = root / ".git" / "info" / "attributes"
            info_attributes.write_bytes(b"campaign/item.md text eol=lf\n")
            self.assertTrue(
                any(
                    "untrusted Git attribute source" in failure
                    for failure in verify_checkout(root, "campaign")
                )
            )
            info_attributes.unlink()

            local_attributes = root / ".git" / "local-attributes"
            local_attributes.write_bytes(b"campaign/** text eol=lf\n")
            run_git(root, "config", "--local", "core.attributesFile", str(local_attributes))
            self.assertTrue(
                any(
                    "untrusted Git attribute source" in failure
                    for failure in verify_checkout(root, "campaign")
                )
            )
            run_git(root, "config", "--local", "--unset", "core.attributesFile")

            run_git(root, "config", "--local", "core.attributesFile", "")
            self.assertTrue(
                any(
                    "untrusted Git attribute source" in failure
                    for failure in verify_checkout(root, "campaign")
                )
            )
            run_git(root, "config", "--local", "--unset", "core.attributesFile")

            bad_attributes = root / ".git" / "bad-global-attributes"
            bad_attributes.write_bytes(b"campaign/** -text\noutside.md -text\n")
            global_config = root / ".git" / "global.gitconfig"
            global_config.write_text(
                "[core]\n"
                f"\tattributesFile = {bad_attributes.as_posix()}\n",
                encoding="utf-8",
                newline="\n",
            )
            with patch.dict(
                os.environ,
                {
                    "GIT_CONFIG_GLOBAL": str(global_config),
                    "GIT_CONFIG_SYSTEM": str(global_config),
                },
                clear=False,
            ):
                self.assertEqual([], verify_checkout(root, "campaign"))
                self.assertEqual(
                    {"outside.md": {"text": "unspecified", "eol": "unspecified"}},
                    GitRepo.discover(root).trusted_attributes(("outside.md",)),
                )

    def test_checkout_verifier_rejects_replace_refs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root, autocrlf="true")
            (root / ".gitattributes").write_bytes(b"campaign/** text eol=lf\n")
            run_git(root, "add", "--", ".gitattributes")
            commit_file(
                root,
                "campaign/item.md",
                b"item\n",
                "trusted campaign",
                "2026-07-17T01:00:00+00:00",
            )
            tree = run_git(root, "rev-parse", "HEAD^{tree}")
            replacement = run_git(root, "commit-tree", tree, "-m", "replacement")
            run_git(root, "replace", "HEAD", replacement)
            run_git(root, "pack-refs", "--all", "--prune")

            failures = verify_checkout(root, "campaign")
            self.assertTrue(
                any("replace ref" in failure for failure in failures), failures
            )

    def test_dangling_packed_replace_ref_fails_helper_checkout_and_cli(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            make_repo(root, autocrlf="true")
            (root / ".gitattributes").write_bytes(b"campaign/** text eol=lf\n")
            run_git(root, "add", "--", ".gitattributes")
            commit_file(
                root,
                "campaign/item.md",
                b"item\n",
                "trusted campaign",
                "2026-07-17T01:00:00+00:00",
            )
            (root / ".git" / "packed-refs").write_text(
                "# pack-refs with: peeled fully-peeled sorted\n"
                + "0" * 40
                + " refs/replace/"
                + "2" * 40
                + "\n",
                encoding="ascii",
                newline="\n",
            )

            with self.assertRaises(GitCommandError):
                GitRepo.discover(root).require_no_replace_refs()
            failures = verify_checkout(root, "campaign")
            self.assertTrue(
                any("trusted Git history" in failure for failure in failures), failures
            )
            cli = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("verify_dialogue_checkout_bytes.py")),
                    "--root",
                    str(root),
                    "--campaign",
                    "campaign",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            self.assertEqual(1, cli.returncode)
            self.assertIn(b"trusted Git history", cli.stdout)
            self.assertNotIn(b"Traceback", cli.stderr)


if __name__ == "__main__":
    unittest.main()
