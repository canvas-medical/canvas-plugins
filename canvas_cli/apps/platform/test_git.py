"""Tests for the git plumbing behind publishing a plugin to Canvas Platform."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
import typer

from canvas_cli.apps.platform import git

GIT = "canvas_cli.apps.platform.git"


def _completed(
    returncode: int = 0, stdout: str = "", stderr: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr=stderr)


def _runs(*results: subprocess.CompletedProcess[str]) -> Any:
    """A stand-in for ``git.run`` that returns ``results`` in order."""
    remaining = iter(results)
    return patch(f"{GIT}.run", side_effect=lambda *a, **k: next(remaining))


@pytest.fixture
def plugin_dir(tmp_path: Path) -> Path:
    """A plugin package outside any git repository."""
    package = tmp_path / "repo" / "acme__hello"
    package.mkdir(parents=True)
    (package / "CANVAS_MANIFEST.json").write_text("{}")
    return package


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """An empty git repository with an identity for commits."""
    root = tmp_path / "work"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email", "t@example.com"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
    return root


def test_require_installed_names_where_to_get_git() -> None:
    """A missing git binary is an actionable error."""
    with (
        patch(f"{GIT}.shutil.which", return_value=None),
        pytest.raises(git.GitError, match="git was not found"),
    ):
        git.require_installed()


def test_output_names_the_failed_command(tmp_path: Path) -> None:
    """A git command that has to succeed and fails is reported by name with git's stderr."""
    with pytest.raises(git.GitError, match="git status failed: .*missing"):
        git._output(tmp_path / "missing", "status", what="git status")


def test_run_sends_stdin_as_utf8_bytes_with_lf_newlines(repo: Path) -> None:
    """Stdin reaches git as UTF-8 bytes, so no platform's text mode rewrites its newlines."""
    real_run = subprocess.run
    sent: list[object] = []

    def recording_run(*args: Any, **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        sent.append(kwargs.get("input"))
        return real_run(*args, **kwargs)

    with patch(f"{GIT}.subprocess.run", side_effect=recording_run):
        result = git.run(repo, "hash-object", "--stdin", input="Monorepo-Path: café\n")

    assert sent == ["Monorepo-Path: café\n".encode()]
    assert result.returncode == 0
    assert len(result.stdout.strip()) == 40


def test_ensure_repo_refuses_to_init_without_a_terminal(plugin_dir: Path) -> None:
    """Without a TTY it refuses instead of initializing a possibly shared parent."""
    with (
        patch(f"{GIT}.in_repo", return_value=False),
        patch(f"{GIT}.interactive", return_value=False),
        pytest.raises(typer.BadParameter, match="is not in a git repository"),
    ):
        git.ensure_repo(plugin_dir)
    assert not (plugin_dir.parent / ".git").exists()


def test_ensure_repo_aborts_when_the_person_declines(plugin_dir: Path) -> None:
    """Declining the offer leaves the directory alone."""
    with (
        patch(f"{GIT}.in_repo", return_value=False),
        patch(f"{GIT}.interactive", return_value=True),
        patch(f"{GIT}.typer.confirm", return_value=False),
        pytest.raises(typer.Abort),
    ):
        git.ensure_repo(plugin_dir)
    assert not (plugin_dir.parent / ".git").exists()


def test_ensure_repo_initializes_the_repository_root_after_confirmation(plugin_dir: Path) -> None:
    """Accepting the offer runs git init in the package's parent."""
    with (
        patch(f"{GIT}.in_repo", return_value=False),
        patch(f"{GIT}.interactive", return_value=True),
        patch(f"{GIT}.typer.confirm", return_value=True),
    ):
        git.ensure_repo(plugin_dir)
    assert (plugin_dir.parent / ".git").is_dir()


def test_ensure_repo_surfaces_a_failed_git_init(plugin_dir: Path) -> None:
    """A failing git init reports git's stderr."""
    with (
        patch(f"{GIT}.in_repo", return_value=False),
        patch(f"{GIT}.interactive", return_value=True),
        patch(f"{GIT}.typer.confirm", return_value=True),
        patch(f"{GIT}.run", return_value=_completed(1, stderr="boom")),
        pytest.raises(git.GitError, match="git init failed: boom"),
    ):
        git.ensure_repo(plugin_dir)


def test_connect_remote_replaces_an_existing_origin(repo: Path) -> None:
    """An existing origin is repointed rather than added twice."""
    git.run(repo, "remote", "add", "origin", "https://old.example.com/x.git")
    git.connect_remote(
        repo, "https://git.example.com/acme__hello.git", "https://platform.example.com"
    )
    assert git.run(repo, "remote", "get-url", "origin").stdout.strip() == (
        "https://git.example.com/acme__hello.git"
    )


def test_connect_remote_surfaces_a_remote_failure(repo: Path) -> None:
    """A failure to add the remote reports git's stderr."""
    with (
        patch(f"{GIT}.run", return_value=_completed(2, stderr="nope")),
        pytest.raises(git.GitError, match="Could not set the 'origin' remote: nope"),
    ):
        git.connect_remote(repo, "https://git.example.com/x.git", "https://p.example.com")


def test_connect_remote_surfaces_a_failure_to_clear_config(repo: Path) -> None:
    """An --unset-all failure other than exit 5 is an error."""
    with (
        _runs(_completed(0), _completed(0), _completed(3, stderr="locked")),
        pytest.raises(git.GitError, match="Could not clear credential.*locked"),
    ):
        git.connect_remote(repo, "https://git.example.com/x.git", "https://p.example.com")


def test_connect_remote_surfaces_a_failure_to_set_config(repo: Path) -> None:
    """A failing --add reports which key could not be set."""
    # get-url, set-url, two --unset-all (helper, useHttpPath), then the first --add fails.
    with (
        _runs(*[_completed(0)] * 4, _completed(1, stderr="readonly")),
        pytest.raises(git.GitError, match="Could not set credential.*readonly"),
    ):
        git.connect_remote(repo, "https://git.example.com/x.git", "https://p.example.com")


def test_commit_working_tree_surfaces_a_failed_status(tmp_path: Path) -> None:
    """A failing git status (here, no such directory) is an error."""
    with pytest.raises(git.GitError, match="git status failed"):
        git.commit_working_tree(tmp_path / "missing", assume_yes=True)


def test_commit_working_tree_aborts_when_the_person_declines(repo: Path) -> None:
    """Declining the commit confirmation commits nothing."""
    (repo / "a.txt").write_text("a")
    with (
        patch(f"{GIT}.interactive", return_value=True),
        patch(f"{GIT}.typer.confirm", return_value=False),
        pytest.raises(typer.Abort),
    ):
        git.commit_working_tree(repo, assume_yes=False)
    assert git.run(repo, "rev-parse", "HEAD").returncode != 0


def test_commit_working_tree_surfaces_a_failed_add(repo: Path) -> None:
    """A failing git add reports git's stderr."""
    with (
        _runs(_completed(0, stdout="?? a.txt\n"), _completed(1, stderr="index locked")),
        pytest.raises(git.GitError, match="git add failed: index locked"),
    ):
        git.commit_working_tree(repo, assume_yes=True)


def test_commit_working_tree_surfaces_a_failed_commit(repo: Path) -> None:
    """A failing git commit reports git's stderr."""
    with (
        _runs(
            _completed(0, stdout="?? a.txt\n"),
            _completed(0),
            _completed(1, stderr="no identity"),
        ),
        pytest.raises(git.GitError, match="git commit failed: no identity"),
    ):
        git.commit_working_tree(repo, assume_yes=True)


def test_head_sha_of_a_repository_without_commits(repo: Path) -> None:
    """An unborn HEAD asks the person to commit first."""
    with pytest.raises(git.GitError, match="no commits yet"):
        git.head_sha(repo)


def test_push_head_surfaces_the_push_error(repo: Path) -> None:
    """A rejected push reports the failure."""
    (repo / "a.txt").write_text("a")
    git.commit_working_tree(repo, assume_yes=True)
    git.run(repo, "remote", "add", "origin", str(repo.parent / "does-not-exist.git"))
    with pytest.raises(git.GitError, match="git push to Canvas Platform failed"):
        git.push_head(repo, "main")


def test_clone_surfaces_the_clone_error(tmp_path: Path) -> None:
    """A failed clone reports the failure."""
    with pytest.raises(git.GitError, match="git clone failed"):
        git.clone(str(tmp_path / "does-not-exist.git"), tmp_path / "dest", "https://p.example.com")


def test_pushed_files_are_what_the_push_sends(repo: Path) -> None:
    """A plain deploy pushes the whole repository, tracked or new and not ignored, hidden files
    included; a snapshot pushes the package folder alone. Symbolic links are not read.
    """
    package = repo / "acme__hello"
    package.mkdir()
    (package / "CANVAS_MANIFEST.json").write_text("{}")
    (package / ".hidden.json").write_text("{}")
    (package / "ignored.json").write_text("{}")
    (repo / ".gitignore").write_text("acme__hello/ignored.json\n")
    (repo / "README.md").write_text("readme\n")
    (package / "link.json").symlink_to(package / "CANVAS_MANIFEST.json")
    git.run(repo, "add", "-A")
    git.run(repo, "commit", "-m", "first")
    (package / "new.json").write_text("{}")

    def listed(snapshot: bool) -> set[str]:
        files = git.pushed_files(package, snapshot=snapshot)
        assert files is not None
        assert all(path == (package / relative).resolve() for path, relative in files)
        return {str(relative) for _, relative in files}

    assert listed(snapshot=False) == {
        "CANVAS_MANIFEST.json",
        ".hidden.json",
        "new.json",
        "../.gitignore",
        "../README.md",
    }
    assert listed(snapshot=True) == {"CANVAS_MANIFEST.json", ".hidden.json", "new.json"}


def test_pushed_files_outside_a_repository_are_unknown(plugin_dir: Path) -> None:
    """Before `git init` nothing is pushed yet, so the caller falls back to the package's files."""
    assert git.pushed_files(plugin_dir, snapshot=False) is None


def test_unpushed_history_is_what_earlier_unpushed_commits_carry(
    repo: Path, tmp_path: Path
) -> None:
    """Versions only earlier commits hold come back; HEAD's own files, binary versions and
    commits the remote already has do not.
    """
    package = repo / "acme__hello"
    package.mkdir()
    (package / "CANVAS_MANIFEST.json").write_text("{}")
    (package / "keys.json").write_text("first version\n")
    (package / "blob.bin").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
    git.run(repo, "add", "-A")
    git.run(repo, "commit", "-m", "first")
    (package / "keys.json").write_text("second version\n")
    (package / "blob.bin").unlink()
    git.run(repo, "add", "-A")
    git.run(repo, "commit", "-m", "second")
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    git.run(repo, "remote", "add", "origin", str(remote))

    assert git.unpushed_history(package) == [(Path("keys.json"), "first version\n")]

    git.run(repo, "push", "origin", "HEAD:refs/heads/main")
    (package / "keys.json").write_text("third version\n")
    git.run(repo, "add", "-A")
    git.run(repo, "commit", "-m", "third")

    assert git.unpushed_history(package) == []


def test_unpushed_history_fails_when_the_remote_cannot_be_read(repo: Path) -> None:
    """Without the remote's branches every commit would count as pushed or unpushed by guess."""
    (repo / "a.txt").write_text("a")
    git.commit_working_tree(repo, assume_yes=True)
    git.run(repo, "remote", "add", "origin", str(repo.parent / "does-not-exist.git"))
    with pytest.raises(git.GitError, match="git ls-remote failed"):
        git.unpushed_history(repo)
