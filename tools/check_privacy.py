"""Offline, fail-closed checks of public source, Git messages and outgoing history.

This tool reads Git objects; it never stages, commits, fetches or pushes. Detection
is a backstop for synthetic-only source provenance and human review, not proof that
arbitrary prose cannot describe a real person's journal.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

# Last independently verified public cleanup. New refs still scan their target
# tree; only already-published ancestors are outside the *new history* boundary.
PUBLISHED_BASE = "d31cad96536e560d5c9b4a66fa825900d6c52a71"
MAX_BLOB = 2_000_000
PUBLIC_NAMES = {"russluber", "github-actions[bot]", "GitHub"}
NOREPLY = re.compile(
    r"(?:\d+\+)?[A-Za-z0-9-]+(?:\[bot\])?@users\.noreply\.github\.com\Z"
)
ROOT_FILES = {
    ".gitattributes",
    ".gitignore",
    ".python-version",
    "AGENTS.md",
    "CHANGELOG.md",
    "LICENSE",
    "README.md",
    "THIRD_PARTY_NOTICES.md",
    "pyproject.toml",
    "uv.lock",
}
HOOK_NAMES = {"pre-commit", "commit-msg", "pre-push", "run-privacy"}
RUNTIME_NAMES = {
    "reckonsolve-journal.json",
    "journal-identity.json",
    "journal-location.json",
    "journal-move.json",
    "journal-access.lock",
    "presentation.ini",
}
PRIVATE_DIRS = {
    "notes",
    "build",
    "dist",
    ".venv",
    ".uv-cache",
    "__pycache__",
    "backups",
    "exports",
    "logs",
    ".ssh",
    ".aws",
    ".azure",
    ".pytest_cache",
    ".ruff_cache",
}
RULES = {
    "absolute-windows-path": re.compile(r"(?i)\b[A-Z]:[\\/]+[A-Za-z0-9_.~-][^\s\"'`]*"),
    "network-share-path": re.compile(r"\\\\[A-Za-z0-9_.-]+\\[A-Za-z0-9_$.-]+"),
    "personal-profile-path": re.compile(
        r"(?i)(?:\b[A-Z]:[\\/]+(?:Users|Documents and Settings)[\\/]+|/(?:Users|home)/)"
    ),
    "private-key": re.compile(
        r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----|PuTTY-User-Key-File-[23]:"
    ),
    "provider-credential": re.compile(
        r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{30,}|xox[baprs]-[A-Za-z0-9-]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|(?:sk|rk)_live_[A-Za-z0-9]{16,}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{20,})\b"
    ),
    "jwt": re.compile(
        r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
    ),
    "credential-url": re.compile(
        r"\b(?:https?|postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s/<>\"']+:[^\s/<>\"']+@"
    ),
    "signed-url": re.compile(
        r"(?i)[?&](?:sig|X-Amz-Signature|token)=[A-Za-z0-9%+/_=-]{16,}"
    ),
    "secret-value": re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd)\b[\"']?\s*[:=]\s*[\"'][^\"'\r\n]{8,}[\"']"
    ),
    "embedded-payload": re.compile(r"(?i)data:[^\s\"']+;base64,"),
    "external-payload-pointer": re.compile(
        r"version https://git-lfs\.github\.com/spec/v1"
    ),
    "machine-name": re.compile(r"\b(?:DESKTOP|LAPTOP)-[A-Z0-9]{4,}\b"),
}
EMAIL = re.compile(
    r"\b[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b"
)
# Audited synthetic layout fixture and generic OS-font fallback. Exact-line
# fingerprints never suppress credentials, runtime files or other findings.
SYNTHETIC_LINES = {
    (
        "tests/conftest.py",
        "9eb91226651425e17f2cf39c2d461e2e2cc4d65070891dc2b3b9edcb78a0a2e7",
    ),
    (
        "tests/test_settings_ui.py",
        "ce785456597bb1209f89701646f7f3a8ddabe377b4f7cb806c8be82de7bee6e0",
    ),
}


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str


class CheckError(Exception):
    """Unable to prove a requested Git snapshot was fully inspected."""


def allowed_path(name: str) -> bool:
    path = PurePosixPath(name)
    if (
        path.is_absolute()
        or ".." in path.parts
        or any(p in PRIVATE_DIRS for p in path.parts)
    ):
        return False
    if path.name in RUNTIME_NAMES or path.name.startswith("presentation.ini."):
        return False
    if re.search(
        r"\.(?:db|sqlite3?)(?:[-.].*)?$|\.(?:tmp|log|bak|pem|p12|pfx|key|zip|exe|dll)$",
        path.name,
        re.IGNORECASE,
    ):
        return False
    if len(path.parts) == 1:
        return name in ROOT_FILES
    if name == ".github/workflows/privacy.yml":
        return True
    if path.parts[0] == "docs":
        return path.suffix == ".md"
    if path.parts[0] in {"src", "tests", "tools"} and path.suffix == ".py":
        return True
    if path.parts[0] == "tools" and path.suffix == ".ps1":
        return True
    if path.parts[:2] == ("tools", "hooks") and len(path.parts) == 3:
        return path.name in HOOK_NAMES
    if path.parts[0] == "packaging" and path.suffix in {".py", ".spec"}:
        return True
    return name.startswith("src/reckonsolve/ui/assets/") and (
        path.suffix == ".svg"
        or name
        in {
            "src/reckonsolve/ui/assets/icons/LUCIDE_LICENSE.txt",
            "src/reckonsolve/ui/assets/icons/SOURCES.md",
        }
    )


def inspect_text(name: str, body: str) -> list[Finding]:
    findings = []
    for number, line in enumerate(body.splitlines(), 1):
        fingerprint = hashlib.sha256(line.strip().encode()).hexdigest()
        for rule, pattern in RULES.items():
            if pattern.search(line):
                if (
                    rule
                    in {
                        "personal-profile-path",
                        "absolute-windows-path",
                        "network-share-path",
                    }
                    and (name, fingerprint) in SYNTHETIC_LINES
                ):
                    continue
                findings.append(Finding(name, number, rule))
        for match in EMAIL.finditer(line):
            address = match.group()
            domain = address.rsplit("@", 1)[1].lower()
            if (
                NOREPLY.fullmatch(address)
                or address == "noreply@github.com"
                or domain in {"example.com", "example.org", "example.net"}
                or domain.endswith((".test", ".invalid"))
            ):
                continue
            findings.append(Finding(name, number, "personal-email"))
    return findings


def inspect_blob(name: str, data: bytes, mode: str = "100644") -> list[Finding]:
    if mode not in {"100644", "100755"}:
        return [Finding(name, 0, "non-regular-file")]
    if not allowed_path(name):
        return [Finding(name, 0, "unreviewed-or-runtime-file")]
    if len(data) > MAX_BLOB:
        return [Finding(name, 0, "oversized-file")]
    if b"\0" in data or data.startswith(
        (b"SQLite format 3", b"PK\x03\x04", b"\x89PNG", b"%PDF", b"MZ")
    ):
        return [Finding(name, 0, "binary-or-database-content")]
    try:
        body = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return [Finding(name, 0, "unreviewed-encoding")]
    findings = inspect_text(name, body)
    try:
        document = json.loads(body)
    except (ValueError, RecursionError):
        document = None
    if (
        isinstance(document, dict)
        and {"journal_id", "move_id", "bootstrap"} <= document.keys()
    ):
        findings.append(Finding(name, 0, "journal-location-metadata"))
    return findings


class Git:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.checked: dict[tuple[str, str, str], list[Finding]] = {}
        actual = self.run("rev-parse", "--show-toplevel").decode("utf-8").strip()
        if Path(actual).resolve() != self.root:
            raise CheckError("The requested root is not the repository root")

    def run(
        self, *args: str, data: bytes | None = None, missing_ok: bool = False
    ) -> bytes:
        try:
            result = subprocess.run(
                ["git", *args],
                cwd=self.root,
                input=data,
                capture_output=True,
                check=False,
                env={
                    **os.environ,
                    "GIT_NO_LAZY_FETCH": "1",
                    "GIT_TERMINAL_PROMPT": "0",
                },
            )
        except OSError as error:
            raise CheckError(
                "Git could not be run; privacy verification stopped."
            ) from error
        if result.returncode:
            if missing_ok and result.returncode in {1, 128}:
                return b""
            # Git diagnostics may quote private paths or credential-bearing URLs.
            raise CheckError("A required Git read failed; nothing was approved.")
        return result.stdout

    def commit(self, ref: str) -> str:
        value = (
            self.run("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")
            .decode()
            .strip()
        )
        if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", value):
            raise CheckError("Invalid commit identity")
        return value

    def blobs(self, oids: set[str]) -> dict[str, bytes | None]:
        """Read each new object once, with a size preflight and strict framing."""
        if not oids:
            return {}
        ordered = sorted(oids)
        sizes = (
            self.run(
                "cat-file",
                "--batch-check=%(objectname) %(objecttype) %(objectsize)",
                data=("\n".join(ordered) + "\n").encode(),
            )
            .decode()
            .splitlines()
        )
        if len(sizes) != len(ordered):
            raise CheckError("Incomplete object inventory")
        result: dict[str, bytes | None] = {}
        load = []
        for expected, record in zip(ordered, sizes, strict=True):
            fields = record.split()
            if len(fields) != 3 or fields[:2] != [expected, "blob"]:
                raise CheckError("Unexpected object type or missing blob")
            if int(fields[2]) > MAX_BLOB:
                result[expected] = None
            else:
                load.append(expected)
        if not load:
            return result
        raw = self.run("cat-file", "--batch", data=("\n".join(load) + "\n").encode())
        position = 0
        for expected in load:
            end = raw.index(b"\n", position)
            fields = raw[position:end].decode().split()
            if len(fields) != 3 or fields[:2] != [expected, "blob"]:
                raise CheckError("Incomplete blob read")
            size = int(fields[2])
            position = end + 1
            body = raw[position : position + size]
            position += size
            if len(body) != size or raw[position : position + 1] != b"\n":
                raise CheckError("Truncated blob read")
            position += 1
            result[expected] = body
        if position != len(raw):
            raise CheckError("Unexpected blob output")
        return result

    def inspect_snapshot(self, ref: str | None) -> list[Finding]:
        if ref is None:
            raw = self.run("ls-files", "--stage", "-z")
        else:
            raw = self.run("ls-tree", "-r", "-z", "--full-tree", self.commit(ref))
        entries = []
        for record in raw.split(b"\0"):
            if not record:
                continue
            try:
                metadata, name = record.split(b"\t", 1)
                mode, middle, last = metadata.decode().split()
                if ref is None:
                    oid, stage = middle, last
                    if stage != "0":
                        raise CheckError(
                            "Unmerged index entries block privacy verification."
                        )
                else:
                    oid = last
                entries.append((name.decode("utf-8"), mode, oid))
            except (ValueError, UnicodeError) as error:
                raise CheckError("A Git file entry could not be verified.") from error
        blobs = self.blobs(
            {
                oid
                for name, mode, oid in entries
                if (name, mode, oid) not in self.checked
                and mode in {"100644", "100755"}
                and allowed_path(name)
            }
        )
        findings = []
        for name, mode, oid in entries:
            identity = name, mode, oid
            if identity in self.checked:
                findings.extend(self.checked[identity])
                continue
            if mode not in {"100644", "100755"} or not allowed_path(name):
                result = inspect_blob(name, b"", mode)
            elif blobs[oid] is None:
                result = [Finding(name, 0, "oversized-file")]
            else:
                result = inspect_blob(name, blobs[oid], mode)
            self.checked[identity] = result
            findings.extend(result)
        return findings

    def inspect_identity(self, name: str, email: str, label: str) -> list[Finding]:
        findings = []
        if name not in PUBLIC_NAMES:
            findings.append(Finding(label, 0, "unreviewed-public-author-name"))
        if not NOREPLY.fullmatch(email) and (name, email) != (
            "GitHub",
            "noreply@github.com",
        ):
            findings.append(Finding(label, 0, "non-noreply-author-email"))
        return findings

    def staged(self) -> list[Finding]:
        findings = self.inspect_snapshot(None)
        for role in ("AUTHOR", "COMMITTER"):
            ident = self.run("var", "GIT_" + role + "_IDENT").decode("utf-8")
            match = re.fullmatch(r"(.*) <([^<>]+)> \d+ [+-]\d+\s*", ident)
            if not match:
                raise CheckError("Commit identity could not be verified.")
            findings.extend(
                self.inspect_identity(match[1], match[2], "<commit-identity>")
            )
        return findings

    def history(self, tip: str, base: str | None) -> list[Finding]:
        commit = self.commit(tip)
        args = ["rev-list", commit]
        if base:
            args.append("^" + self.commit(base))
        commits = self.run(*args).decode().splitlines()
        findings = self.inspect_snapshot(commit)
        for revision in commits:
            findings.extend(self.inspect_snapshot(revision))
            message = self.run("show", "-s", "--format=%B", revision).decode("utf-8")
            findings.extend(inspect_text("<commit-message>", message))
            identity = (
                self.run("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce", revision)
                .decode("utf-8")
                .rstrip("\n")
                .split("\0")
            )
            if len(identity) != 4:
                raise CheckError("An outgoing commit identity could not be verified.")
            findings.extend(
                self.inspect_identity(identity[0], identity[1], "<commit-author>")
            )
            findings.extend(
                self.inspect_identity(identity[2], identity[3], "<commit-committer>")
            )
        return findings

    def pre_push(self, updates: str) -> list[Finding]:
        findings = []
        for update in updates.splitlines():
            fields = update.split()
            if len(fields) != 4:
                raise CheckError("Push ref information is incomplete.")
            local_ref, local_oid, remote_ref, remote_oid = fields
            findings.extend(inspect_text("<ref-name>", local_ref + "\n" + remote_ref))
            if not all(
                re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", oid)
                for oid in (local_oid, remote_oid)
            ):
                raise CheckError("Push object identity is invalid.")
            if set(local_oid) == {"0"}:
                continue
            base = remote_oid if set(remote_oid) != {"0"} else None
            if base is None:
                exists = self.run(
                    "rev-parse",
                    "--verify",
                    "--end-of-options",
                    PUBLISHED_BASE + "^{commit}",
                    missing_ok=True,
                )
                if exists:
                    base = PUBLISHED_BASE
            if local_ref.startswith("refs/tags/"):
                target = local_oid
                seen = set()
                while self.run("cat-file", "-t", target).decode().strip() == "tag":
                    if target in seen:
                        raise CheckError("Cyclic tag object")
                    seen.add(target)
                    tag = self.run("cat-file", "tag", target).decode("utf-8")
                    findings.extend(inspect_text("<tag-message>", tag))
                    tagger = re.search(
                        r"^tagger (.*) <([^<>]+)> \d+ [+-]\d+$", tag, re.MULTILINE
                    )
                    if tagger:
                        findings.extend(
                            self.inspect_identity(
                                tagger[1], tagger[2], "<tag-identity>"
                            )
                        )
                    else:
                        raise CheckError(
                            "Annotated tag identity could not be verified."
                        )
                    match = re.match(r"object ([a-f0-9]{40}|[a-f0-9]{64})\n", tag)
                    if not match:
                        raise CheckError("Annotated tag target could not be verified")
                    target = match[1]
            findings.extend(self.history(local_oid, base))
        return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "staged", help="Inspect the full Git index and proposed author identity."
    )
    tree = commands.add_parser("tree", help="Inspect a complete committed source tree.")
    tree.add_argument("ref", nargs="?", default="HEAD")
    history = commands.add_parser(
        "history", help="Inspect every new commit, message and identity."
    )
    history.add_argument("tip")
    history.add_argument("--base")
    commands.add_parser(
        "pre-push", help="Consume Git's pre-push ref records from stdin."
    )
    message = commands.add_parser(
        "message", help="Inspect a proposed commit message file."
    )
    message.add_argument("file", type=Path)
    options = parser.parse_args(argv)
    try:
        git = Git(options.root)
        if options.command == "staged":
            findings = git.staged()
        elif options.command == "tree":
            findings = git.inspect_snapshot(options.ref)
        elif options.command == "history":
            findings = git.history(options.tip, options.base)
        elif options.command == "pre-push":
            findings = git.pre_push(sys.stdin.read())
        else:
            findings = inspect_text(
                "<commit-message>", options.file.read_text(encoding="utf-8")
            )
        unique = sorted(
            set(findings), key=lambda item: (item.path, item.line, item.rule)
        )
        for finding in unique:
            safe_path = (
                finding.path
                if finding.rule != "unreviewed-or-runtime-file"
                and not inspect_text("<path>", finding.path)
                else "<redacted-path>"
            )
            print(
                f"{json.dumps(safe_path, ensure_ascii=True)}:{finding.line}: {finding.rule}"
            )
        if unique:
            print(
                "Privacy check BLOCKED. Remove private data; review findings without bypassing hooks."
            )
            return 1
        print(
            "Privacy check passed for the requested snapshot/history. Human provenance review is still required."
        )
        return 0
    except (CheckError, OSError, UnicodeError, ValueError) as error:
        # Deliberately omit raw exception text: it can contain a user's path/data.
        print(
            f"Privacy check could not finish ({type(error).__name__}); action blocked.",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
