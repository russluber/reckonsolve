"""Privacy gates inspect real staged/history objects in disposable repositories."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1] / "tools/check_privacy.py"
SPEC = importlib.util.spec_from_file_location("reckonsolve_privacy_test_tool", TOOL)
assert SPEC is not None and SPEC.loader is not None
CHECKER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECKER
SPEC.loader.exec_module(CHECKER)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    # Test identities/configuration never inherit a developer's private settings.
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in (
        "GIT_AUTHOR_NAME",
        "GIT_AUTHOR_EMAIL",
        "GIT_COMMITTER_NAME",
        "GIT_COMMITTER_EMAIL",
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
    ):
        monkeypatch.delenv(name, raising=False)
    run_git(tmp_path, "init", "-b", "main")
    run_git(tmp_path, "config", "user.name", "russluber")
    run_git(
        tmp_path, "config", "user.email", "12345+russluber@users.noreply.github.com"
    )
    return tmp_path


def run_git(root, *args, data=None, check=True):
    return subprocess.run(
        ["git", *args], cwd=root, input=data, capture_output=True, check=check
    )


def write(root, name, content):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode() if isinstance(content, str) else content)
    return path


def commit(root, content="# Synthetic fixture\n", message="Synthetic test checkpoint"):
    write(root, "README.md", content)
    run_git(root, "add", "README.md")
    run_git(root, "commit", "--allow-empty", "-m", message)
    return run_git(root, "rev-parse", "HEAD").stdout.decode().strip()


def invoke(root, *args, data=None):
    return subprocess.run(
        [sys.executable, str(TOOL), "--root", str(root), *args],
        cwd=root,
        input=data,
        capture_output=True,
        text=True,
        check=False,
    )


def personal_path():
    return "C:/" + "Users/" + "private-person/Documents/journal"


def credential():
    return "ghp_" + "A" * 36


@pytest.mark.parametrize(
    "name",
    [
        "reckonsolve-journal.json",
        "journal-identity.json",
        "journal-location.json",
        "journal-move.json",
        "journal-access.lock",
        "presentation.ini",
        "data/record.sqlite3",
        "renamed/export.zip",
        "notes/private.md",
        "build/capture.png",
        ".env",
        "logs/output.txt",
        "snapshot.tmp",
        "unexpected.json",
    ],
)
def test_blocks_runtime_and_unreviewed_paths(name):
    assert CHECKER.inspect_blob(name, b"synthetic")


@pytest.mark.parametrize(
    "name",
    [
        "README.md",
        "LICENSE",
        "uv.lock",
        "pyproject.toml",
        "docs/guides/user-guide.md",
        "src/reckonsolve/data/migrations.py",
        "tests/test_example.py",
        "tools/check_privacy.py",
        "tools/build_windows.ps1",
        "tools/hooks/pre-commit",
        "packaging/Reckonsolve.spec",
        "src/reckonsolve/ui/assets/icons/LUCIDE_LICENSE.txt",
        "src/reckonsolve/ui/assets/icons/moon.svg",
    ],
)
def test_allows_reviewable_source_roles(name):
    assert not CHECKER.inspect_blob(name, b"synthetic\n")


@pytest.mark.parametrize(
    "body",
    [
        lambda: personal_path(),
        lambda: "D:/" + "private-folder/journal",
        lambda: "\\" * 2 + "private-host\\share\\journal",
        lambda: credential(),
        lambda: "-----BEGIN " + "PRIVATE KEY-----",
        lambda: "https://" + "user:secret-value@example.com",
        lambda: "me@" + "personal-mail.example",
        lambda: "data:image/png;" + "base64," + "A" * 40,
    ],
)
def test_content_checks_are_independent_of_filename(body):
    assert CHECKER.inspect_blob("README.md", body().encode())


def test_ownership_json_is_blocked_after_renaming():
    body = json.dumps(
        {"journal_id": "synthetic", "move_id": "synthetic", "bootstrap": "synthetic"}
    ).encode()
    assert any(
        x.rule == "journal-location-metadata"
        for x in CHECKER.inspect_blob("README.md", body)
    )


def test_only_exact_synthetic_profile_line_is_reviewed():
    line = next(
        line
        for line in (TOOL.parents[1] / "tests/test_settings_ui.py")
        .read_text()
        .splitlines()
        if "Users/visual" in line
    )
    assert not CHECKER.inspect_text("tests/test_settings_ui.py", line)
    assert CHECKER.inspect_text("README.md", line)
    assert CHECKER.inspect_text(
        "tests/test_settings_ui.py", line.replace("visual", "different-person")
    )


@pytest.mark.parametrize("mode", ["120000", "160000"])
def test_symlinks_and_submodules_are_not_treated_as_plain_source(mode):
    assert (
        CHECKER.inspect_blob("README.md", b"synthetic", mode)[0].rule
        == "non-regular-file"
    )


def test_binary_and_oversized_data_are_blocked():
    assert CHECKER.inspect_blob("README.md", b"SQLite format 3\0" + bytes(20))
    assert CHECKER.inspect_blob("README.md", bytes(CHECKER.MAX_BLOB + 1))


def test_index_is_scanned_instead_of_clean_working_file(repo):
    write(repo, "README.md", personal_path())
    run_git(repo, "add", "README.md")
    write(repo, "README.md", "Safe unstaged replacement")
    result = invoke(repo, "staged")
    assert result.returncode == 1
    assert "personal-profile-path" in result.stdout
    assert personal_path() not in result.stdout + result.stderr


def test_private_unstaged_draft_is_not_mistaken_for_staged_content(repo):
    write(repo, "README.md", "Synthetic source")
    run_git(repo, "add", "README.md")
    write(repo, "README.md", personal_path())
    assert invoke(repo, "staged").returncode == 0


def test_force_added_runtime_file_is_blocked(repo):
    write(repo, ".gitignore", "reckonsolve-journal.json\n")
    write(repo, "reckonsolve-journal.json", "{}")
    run_git(repo, "add", "-f", "reckonsolve-journal.json")
    assert invoke(repo, "staged").returncode == 1


@pytest.mark.parametrize(
    ("key", "value", "rule"),
    [
        (
            "user.email",
            "private@" + "personal-mail.example",
            "non-noreply-author-email",
        ),
        ("user.name", "Private Legal Name", "unreviewed-public-author-name"),
    ],
)
def test_commit_identity_is_checked(repo, key, value, rule):
    write(repo, "README.md", "Synthetic source")
    run_git(repo, "add", "README.md")
    run_git(repo, "config", key, value)
    result = invoke(repo, "staged")
    assert result.returncode == 1 and rule in result.stdout
    assert value not in result.stdout + result.stderr


def test_clean_tip_cannot_hide_a_private_intermediate_commit(repo):
    base = commit(repo)
    commit(repo, credential())
    tip = commit(repo, "Clean final content")
    assert invoke(repo, "tree", tip).returncode == 0
    result = invoke(repo, "history", tip, "--base", base)
    assert result.returncode == 1
    assert "provider-credential" in result.stdout
    assert credential() not in result.stdout + result.stderr


def test_outgoing_commit_messages_are_checked(repo):
    base = commit(repo)
    tip = commit(repo, message=personal_path())
    assert invoke(repo, "history", tip, "--base", base).returncode == 1


def test_message_hook_does_not_echo_sensitive_text(repo):
    path = write(repo, "message", personal_path())
    result = invoke(repo, "message", str(path))
    assert result.returncode == 1
    assert personal_path() not in result.stdout + result.stderr


def test_push_rechecks_new_ref_history_and_target(repo):
    tip = commit(repo, credential())
    update = f"refs/heads/new {tip} refs/heads/new {'0' * 40}\n"
    assert invoke(repo, "pre-push", data=update).returncode == 1


def test_push_uses_updated_ref_boundary(repo):
    base = commit(repo)
    tip = commit(repo, "Synthetic changed source")
    update = f"refs/heads/main {tip} refs/heads/main {base}\n"
    assert invoke(repo, "pre-push", data=update).returncode == 0


def test_annotated_tag_message_is_checked(repo):
    commit(repo)
    run_git(repo, "tag", "-a", "synthetic", "-m", personal_path())
    tag = run_git(repo, "rev-parse", "synthetic").stdout.decode().strip()
    update = f"refs/tags/synthetic {tag} refs/tags/synthetic {'0' * 40}\n"
    result = invoke(repo, "pre-push", data=update)
    assert result.returncode == 1
    assert "<tag-message>" in result.stdout
    assert personal_path() not in result.stdout + result.stderr


@pytest.mark.parametrize("data", ["malformed\n", "refs/heads/a bad refs/heads/a bad\n"])
def test_malformed_push_metadata_blocks(repo, data):
    assert invoke(repo, "pre-push", data=data).returncode == 2


def test_missing_repository_blocks_without_echoing_absolute_path(tmp_path):
    result = invoke(tmp_path, "staged")
    assert result.returncode == 2
    assert str(tmp_path) not in result.stdout + result.stderr


def test_missing_remote_boundary_blocks(repo):
    tip = commit(repo)
    update = f"refs/heads/main {tip} refs/heads/main {'a' * 40}\n"
    assert invoke(repo, "pre-push", data=update).returncode == 2


def test_incomplete_blob_inventory_blocks(repo, monkeypatch):
    git = CHECKER.Git(repo)
    monkeypatch.setattr(git, "run", lambda *args, **kwargs: b"")
    with pytest.raises(CHECKER.CheckError):
        git.blobs({"a" * 40})


def test_git_reads_cannot_prompt_or_fetch_missing_objects(repo, monkeypatch):
    git = CHECKER.Git(repo)
    observed = {}

    def fake_run(args, **kwargs):
        observed.update(kwargs["env"])
        return subprocess.CompletedProcess(args, 0, b"synthetic", b"")

    monkeypatch.setattr(CHECKER.subprocess, "run", fake_run)
    assert git.run("cat-file", "-t", "HEAD") == b"synthetic"
    assert observed["GIT_NO_LAZY_FETCH"] == "1"
    assert observed["GIT_TERMINAL_PROMPT"] == "0"


def install_test_hooks(repo):
    destination = repo / "tools/hooks"
    shutil.copytree(TOOL.parent / "hooks", destination)
    for path in destination.iterdir():
        path.chmod(0o755)
    shutil.copy2(TOOL, repo / "tools/check_privacy.py")
    python = (
        repo / ".venv/Scripts/python.exe"
        if os.name == "nt"
        else repo / ".venv/bin/python"
    )
    python.parent.mkdir(parents=True)
    if os.name == "nt":
        # A venv interpreter copied alone needs its matching home descriptor.
        (repo / ".venv/pyvenv.cfg").write_text(
            (Path(sys.prefix) / "pyvenv.cfg").read_text()
        )
        shutil.copy2(sys.executable, python)
    else:
        python.symlink_to(sys.executable)
    run_git(repo, "config", "core.hooksPath", "tools/hooks")


@pytest.mark.parametrize("where", ["staged", "message"])
def test_real_hooks_stop_disposable_private_commits(repo, where):
    install_test_hooks(repo)
    write(
        repo, "README.md", personal_path() if where == "staged" else "Synthetic source"
    )
    run_git(repo, "add", "README.md")
    result = run_git(
        repo,
        "commit",
        "-m",
        personal_path() if where == "message" else "Synthetic checkpoint",
        check=False,
    )
    assert result.returncode != 0
    assert b"personal-profile-path" in result.stdout + result.stderr
    assert run_git(repo, "rev-parse", "--verify", "HEAD", check=False).returncode != 0


def test_real_pre_push_hook_stops_disposable_local_transfer(repo):
    commit(repo, credential())
    install_test_hooks(repo)
    remote = repo / "remote.git"
    run_git(repo, "init", "--bare", str(remote))
    result = run_git(repo, "push", str(remote), "HEAD:refs/heads/main", check=False)
    assert result.returncode != 0
    assert b"provider-credential" in result.stdout + result.stderr
    assert (
        run_git(
            repo,
            "--git-dir",
            str(remote),
            "rev-parse",
            "--verify",
            "refs/heads/main",
            check=False,
        ).returncode
        != 0
    )


def test_nested_tag_annotation_cannot_hide_private_text(repo):
    commit(repo)
    run_git(repo, "tag", "-a", "inner", "-m", personal_path())
    run_git(repo, "tag", "-a", "outer", "inner", "-m", "Synthetic annotation")
    oid = run_git(repo, "rev-parse", "outer").stdout.decode().strip()
    assert (
        invoke(
            repo, "pre-push", data=f"refs/tags/outer {oid} refs/tags/outer {'0' * 40}\n"
        ).returncode
        == 1
    )


def actions_checkout(repo, tip, tag=None):
    """Match Actions: remote refs and a detached commit, without a local main."""
    checkout = repo / "ci-checkout"
    checkout.mkdir()
    run_git(checkout, "init")
    run_git(checkout, "fetch", "--no-tags", str(repo), tip)
    run_git(checkout, "update-ref", "refs/remotes/origin/main", tip)
    if tag:
        run_git(checkout, "fetch", str(repo), f"refs/tags/{tag}:refs/tags/{tag}")
    run_git(checkout, "checkout", "--detach", tip)
    assert (
        run_git(
            checkout, "rev-parse", "--verify", "refs/heads/main", check=False
        ).returncode
        != 0
    )
    return checkout


def run_actions_step(checkout, base, tip, ref, *, event="push", deleted="false"):
    workflow = (TOOL.parents[1] / ".github/workflows/privacy.yml").read_text(
        encoding="utf-8"
    )
    script = textwrap.dedent(workflow.split("        run: |\n", 1)[1])
    if os.name == "nt":
        executable = shutil.which("git")
        assert executable is not None
        bash = Path(executable).resolve().parents[1] / "bin/bash.exe"
    else:
        bash = shutil.which("bash")
        assert bash is not None
    env = {
        **os.environ,
        "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"],
        "PRIVACY_BASE": base,
        "PRIVACY_TIP": tip,
        "PRIVACY_EVENT": event,
        "PRIVACY_REF": ref,
        "PRIVACY_DELETED": deleted,
    }
    return subprocess.run(
        [str(bash), "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", script],
        cwd=checkout,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("private", [False, True])
def test_actions_branch_push_uses_immutable_tip_in_detached_checkout(repo, private):
    base = commit(repo)
    write(repo, "tools/check_privacy.py", TOOL.read_bytes())
    run_git(repo, "add", "tools/check_privacy.py")
    tip = commit(repo, credential() if private else "Wholly synthetic source")
    checkout = actions_checkout(repo, tip)
    result = run_actions_step(checkout, base, tip, "refs/heads/main")
    assert result.returncode == (1 if private else 0), result.stdout + result.stderr
    assert (
        "provider-credential" if private else "Privacy check passed"
    ) in result.stdout
    assert credential() not in result.stdout + result.stderr


def test_actions_tag_push_keeps_annotation_privacy_checks(repo):
    base = commit(repo)
    write(repo, "tools/check_privacy.py", TOOL.read_bytes())
    run_git(repo, "add", "tools/check_privacy.py")
    tip = commit(repo, "Wholly synthetic source")
    run_git(repo, "tag", "-a", "synthetic-ci", "-m", personal_path())
    checkout = actions_checkout(repo, tip, tag="synthetic-ci")
    result = run_actions_step(checkout, base, tip, "refs/tags/synthetic-ci")
    assert result.returncode == 1
    assert "<tag-message>" in result.stdout
    assert personal_path() not in result.stdout + result.stderr


@pytest.mark.parametrize("ref", ["refs/heads/synthetic-old", "refs/tags/synthetic-old"])
def test_actions_reference_deletion_skips_default_branch_history(repo, ref):
    deleted_tip = commit(repo)
    commit(repo, credential())
    write(repo, "tools/check_privacy.py", TOOL.read_bytes())
    run_git(repo, "add", "tools/check_privacy.py")
    default_tip = commit(repo, "Wholly synthetic source")
    checkout = actions_checkout(repo, default_tip)

    # A clean default-branch tip still has a private ancestor in this range.
    ordinary = run_actions_step(checkout, deleted_tip, default_tip, "refs/heads/main")
    assert ordinary.returncode == 1
    assert "provider-credential" in ordinary.stdout

    deletion = run_actions_step(checkout, deleted_tip, default_tip, ref, deleted="true")
    assert deletion.returncode == 0, deletion.stdout + deletion.stderr
    assert "reference deletion publishes no new source" in deletion.stdout
    assert credential() not in ordinary.stdout + deletion.stdout + deletion.stderr


@pytest.mark.parametrize("event", ["pull_request", "workflow_dispatch"])
def test_actions_non_push_events_keep_history_checks(repo, event):
    base = commit(repo)
    commit(repo, credential())
    write(repo, "tools/check_privacy.py", TOOL.read_bytes())
    run_git(repo, "add", "tools/check_privacy.py")
    tip = commit(repo, "Wholly synthetic source")
    checkout = actions_checkout(repo, tip)
    result = run_actions_step(
        checkout, base, tip, "refs/heads/main", event=event, deleted="true"
    )
    assert result.returncode == 1
    assert "provider-credential" in result.stdout
    assert credential() not in result.stdout + result.stderr
