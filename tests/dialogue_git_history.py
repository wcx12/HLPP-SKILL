from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


class GitCommandError(RuntimeError):
    """A deterministic, shell-free Git command failure."""

    def __init__(self, args: tuple[str, ...], returncode: int, stderr: bytes) -> None:
        detail = stderr.decode("utf-8", errors="replace").strip()
        super().__init__(
            f"git command failed ({returncode}): {' '.join(args)}"
            + (f": {detail}" if detail else "")
        )
        self.args_list = args
        self.returncode = returncode


@dataclass(frozen=True)
class GitRepo:
    root: Path

    @staticmethod
    def audit_environment(*, trusted_config: bool = False) -> dict[str, str]:
        environment = os.environ.copy()
        environment["GIT_NO_REPLACE_OBJECTS"] = "1"
        if trusted_config:
            environment["GIT_ATTR_NOSYSTEM"] = "1"
            environment["GIT_CONFIG_NOSYSTEM"] = "1"
            environment["GIT_CONFIG_GLOBAL"] = os.devnull
            environment.pop("GIT_CONFIG_PARAMETERS", None)
            for name in tuple(environment):
                if (
                    name == "GIT_CONFIG_COUNT"
                    or name.startswith("GIT_CONFIG_KEY_")
                    or name.startswith("GIT_CONFIG_VALUE_")
                ):
                    environment.pop(name, None)
        return environment

    @classmethod
    def discover(cls, path: Path) -> "GitRepo":
        try:
            start = path.resolve()
        except OSError as error:
            raise ValueError(f"unable to resolve Git discovery path: {path}") from error
        if not start.exists():
            raise ValueError(f"Git discovery path does not exist: {start}")
        if not start.is_dir():
            raise ValueError(f"Git discovery path is not a directory: {start}")
        try:
            completed = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                cwd=start,
                env=cls.audit_environment(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
        except OSError as error:
            raise ValueError(f"unable to inspect Git worktree: {start}") from error
        if completed.returncode != 0:
            raise ValueError(f"not inside a Git worktree: {start}")
        try:
            root = Path(completed.stdout.decode("utf-8", errors="strict").rstrip("\n"))
        except UnicodeDecodeError as error:
            raise ValueError("Git worktree root is not valid UTF-8") from error
        return cls(root.resolve())

    def _run(self, *args: str) -> subprocess.CompletedProcess[bytes]:
        completed = subprocess.run(
            ["git", *args],
            cwd=self.root,
            env=self.audit_environment(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if completed.returncode != 0:
            raise GitCommandError(tuple(args), completed.returncode, completed.stderr)
        return completed

    def bytes(self, *args: str) -> bytes:
        return self._run(*args).stdout

    def text(self, *args: str) -> str:
        raw = self.bytes(*args)
        if raw.endswith(b"\n"):
            raw = raw[:-1]
        return raw.decode("utf-8", errors="strict")

    def _path_exists(self, commit: str, relative_path: str) -> bool:
        self._run("cat-file", "-e", f"{commit}^{{commit}}")
        completed = subprocess.run(
            ["git", "cat-file", "-e", f"{commit}:{relative_path}"],
            cwd=self.root,
            env=self.audit_environment(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        return completed.returncode == 0

    def blob(self, commit: str, relative_path: str) -> bytes | None:
        if not self._path_exists(commit, relative_path):
            return None
        return self.bytes("cat-file", "blob", f"{commit}:{relative_path}")

    def blob_oid(self, commit: str, relative_path: str) -> str | None:
        if not self._path_exists(commit, relative_path):
            return None
        return self.text("rev-parse", f"{commit}:{relative_path}")

    def batch_blobs(
        self, specs: tuple[tuple[str, str], ...]
    ) -> dict[tuple[str, str], bytes | None]:
        """Read many immutable tree blobs through one cat-file process."""
        if not specs:
            return {}
        encoded_specs: list[bytes] = []
        for commit, relative_path in specs:
            if "\n" in commit or "\n" in relative_path or "\0" in relative_path:
                raise ValueError("batch blob specs must not contain newline or NUL")
            encoded_specs.append(f"{commit}:{relative_path}".encode("utf-8"))
        completed = subprocess.run(
            ["git", "cat-file", "--batch"],
            cwd=self.root,
            env=self.audit_environment(),
            input=b"\n".join(encoded_specs) + b"\n",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if completed.returncode != 0:
            raise GitCommandError(
                ("cat-file", "--batch"), completed.returncode, completed.stderr
            )
        output = completed.stdout
        cursor = 0
        blobs: dict[tuple[str, str], bytes | None] = {}
        for spec in specs:
            header_end = output.find(b"\n", cursor)
            if header_end < 0:
                raise ValueError("truncated git cat-file batch header")
            header = output[cursor:header_end]
            cursor = header_end + 1
            if header.endswith(b" missing"):
                blobs[spec] = None
                continue
            fields = header.split()
            if len(fields) != 3 or fields[1] != b"blob":
                raise ValueError("unexpected git cat-file batch object")
            size = int(fields[2])
            end = cursor + size
            if end >= len(output) or output[end:end + 1] != b"\n":
                raise ValueError("truncated git cat-file batch blob")
            blobs[spec] = output[cursor:end]
            cursor = end + 1
        if cursor != len(output):
            raise ValueError("unexpected trailing git cat-file batch output")
        return blobs

    def index_blob(self, relative_path: str) -> bytes | None:
        staged_entry = self.bytes("ls-files", "--stage", "-z", "--", relative_path)
        if not staged_entry:
            return None
        return self.bytes("cat-file", "blob", f":{relative_path}")

    def index_blob_oids(self) -> dict[str, str]:
        """Return stage-zero index paths and object IDs in one read."""
        raw = self.bytes("ls-files", "--stage", "-z")
        result: dict[str, str] = {}
        for entry in raw.split(b"\0"):
            if not entry:
                continue
            metadata, separator, path_bytes = entry.partition(b"\t")
            fields = metadata.split()
            if separator != b"\t" or len(fields) != 3:
                raise ValueError("unexpected git ls-files --stage record")
            _, oid, stage = fields
            if stage != b"0":
                continue
            path = path_bytes.decode("utf-8", errors="strict")
            result[path] = oid.decode("ascii")
        return result

    def is_ancestor(self, older: str, newer: str = "HEAD") -> bool:
        completed = subprocess.run(
            ["git", "merge-base", "--is-ancestor", older, newer],
            cwd=self.root,
            env=self.audit_environment(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if completed.returncode == 0:
            return True
        if completed.returncode == 1:
            return False
        raise GitCommandError(
            ("merge-base", "--is-ancestor", older, newer),
            completed.returncode,
            completed.stderr,
        )

    def ancestry_commits(self, anchor: str, head: str = "HEAD") -> tuple[str, ...]:
        try:
            ancestor = self.is_ancestor(anchor, head)
        except GitCommandError as error:
            raise ValueError(f"invalid anchor or head: {anchor}..{head}") from error
        if not ancestor:
            raise ValueError(f"anchor is not an ancestor of {head}: {anchor}")
        descendants = self.text(
            "rev-list",
            "--topo-order",
            "--reverse",
            "--ancestry-path",
            f"{anchor}..{head}",
        )
        return (anchor, *(line for line in descendants.splitlines() if line))

    def path_versions(
        self, anchor: str, relative_path: str, head: str = "HEAD"
    ) -> tuple[tuple[str, bytes | None], ...]:
        commits = self.ancestry_commits(anchor, head)
        specs = tuple((commit, relative_path) for commit in commits)
        blobs = self.batch_blobs(specs)
        return tuple((commit, blobs[(commit, relative_path)]) for commit in commits)

    def first_post_anchor_add(
        self, anchor: str, relative_path: str, head: str = "HEAD"
    ) -> str | None:
        versions = self.path_versions(anchor, relative_path, head)
        blobs = dict(versions)
        commits = set(blobs)
        additions: list[str] = []
        for commit, blob in versions[1:]:
            if blob is None:
                continue
            parents = tuple(
                parent
                for parent in self.text("show", "-s", "--format=%P", commit).split()
                if parent in commits
            )
            if parents and all(blobs[parent] is None for parent in parents):
                additions.append(commit)
        if len(additions) != 1:
            return None
        first_add = additions[0]
        if any(
            blob is None and self.is_ancestor(first_add, commit)
            for commit, blob in versions
        ):
            return None
        return first_add

    def committer_time(self, commit: str) -> datetime:
        parsed = datetime.fromisoformat(self.text("show", "-s", "--format=%cI", commit))
        if parsed.tzinfo is None:
            raise ValueError(f"commit has a naive committer timestamp: {commit}")
        return parsed.astimezone(timezone.utc)

    def attributes(self, relative_path: str) -> dict[str, str]:
        raw = self.bytes("check-attr", "-z", "text", "eol", "--", relative_path)
        return self._parse_attributes(raw, (relative_path,))[relative_path]

    @staticmethod
    def _parse_attributes(
        raw: bytes, expected_paths: tuple[str, ...]
    ) -> dict[str, dict[str, str]]:
        fields = raw.split(b"\0")
        if fields and fields[-1] == b"":
            fields.pop()
        if len(fields) % 3:
            raise ValueError("git check-attr returned malformed NUL-delimited triples")
        attributes: dict[str, dict[str, str]] = {}
        for index in range(0, len(fields), 3):
            checked_path, name, value = (
                field.decode("utf-8", errors="strict")
                for field in fields[index : index + 3]
            )
            if checked_path not in expected_paths:
                raise ValueError(f"git check-attr returned unexpected path: {checked_path}")
            attributes.setdefault(checked_path, {})[name] = value
        return attributes

    def trusted_attributes(
        self, relative_paths: tuple[str, ...], *, cached: bool = False
    ) -> dict[str, dict[str, str]]:
        if not relative_paths:
            return {}
        info_path_text = self.text("rev-parse", "--git-path", "info/attributes")
        info_path = Path(info_path_text)
        if not info_path.is_absolute():
            info_path = self.root / info_path
        if info_path.is_file() and info_path.read_bytes():
            raise ValueError(
                "untrusted Git attribute source: .git/info/attributes must be empty"
            )

        local_config = subprocess.run(
            ["git", "config", "--local", "--get-all", "core.attributesFile"],
            cwd=self.root,
            env=self.audit_environment(trusted_config=True),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if local_config.returncode not in {0, 1}:
            raise GitCommandError(
                ("config", "--local", "--get-all", "core.attributesFile"),
                local_config.returncode,
                local_config.stderr,
            )
        if local_config.returncode == 0:
            raise ValueError(
                "untrusted Git attribute source: local core.attributesFile is forbidden"
            )

        trusted_environment = self.audit_environment(trusted_config=True)
        command = ["git", "check-attr"]
        if cached:
            command.append("--cached")
        command.extend(("-z", "text", "eol", "--", *relative_paths))
        completed = subprocess.run(
            command,
            cwd=self.root,
            env=trusted_environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if completed.returncode != 0:
            raise GitCommandError(
                ("check-attr", "-z", "text", "eol", "--", *relative_paths),
                completed.returncode,
                completed.stderr,
            )
        return self._parse_attributes(completed.stdout, relative_paths)

    def replace_refs(self) -> tuple[str, ...]:
        args = (
            "for-each-ref",
            "--format=%(refname) %(objecttype)",
            "refs/replace/",
        )
        completed = self._run(*args)
        if completed.stderr:
            raise GitCommandError(args, completed.returncode, completed.stderr)
        try:
            lines = completed.stdout.decode("utf-8", errors="strict").splitlines()
        except UnicodeDecodeError as error:
            raise ValueError("Git replace-ref inventory is not valid UTF-8") from error
        return tuple(line.split(" ", 1)[0] for line in lines if line)

    def require_no_replace_refs(self) -> None:
        refs = self.replace_refs()
        if refs:
            raise ValueError(
                "untrusted Git replace ref is forbidden: " + ", ".join(refs)
            )

    def worktree_bytes(self, relative_path: str) -> bytes:
        if Path(relative_path).is_absolute():
            raise ValueError(f"worktree path must be relative: {relative_path}")
        root = self.root.resolve()
        candidate = (root / relative_path).resolve()
        try:
            candidate.relative_to(root)
        except ValueError as error:
            raise ValueError(f"worktree path escapes repository: {relative_path}") from error
        return candidate.read_bytes()
