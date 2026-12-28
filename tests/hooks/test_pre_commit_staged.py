"""pre-commit judges what is committed — the staged blobs, renames included.

Origin (2026-12-14, release audit C2-1/C2-2): the `.private-names`, JSON and agent-frontmatter checks
read the **working tree** file of each staged path, and every check listed paths with
`--diff-filter=ACM`. So a name staged and then removed from the working tree was committed, and a
`git mv` with an edit (reported as `R`) skipped every check. Each case below builds a real repo,
stages a state where index and working tree differ, and runs the shipped hook as a process.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

PRE_COMMIT = (
    Path(__file__).resolve().parents[2] / "plugins" / "common" / "setup" / "pre-commit"
)
NAME = "plughxyzzy"  # placeholder private name — not a real one


def _env(tmp: Path) -> dict:
    home = tmp / "home"
    home.mkdir(exist_ok=True)
    return {
        # ruff 를 빼서 ruff 단계가 결과에 끼지 않게 한다
        "PATH": "/usr/bin:/bin",
        "HOME": str(home),
        "GIT_CONFIG_GLOBAL": str(home / ".gitconfig"),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CEILING_DIRECTORIES": str(tmp),
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
        **({"TMPDIR": os.environ["TMPDIR"]} if "TMPDIR" in os.environ else {}),
    }


def _git(repo: Path, env: dict, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, env=env, check=True, capture_output=True, text=True
    ).stdout


def _repo(tmp: Path, *, names: bool = True) -> tuple:
    env = _env(tmp)
    repo = tmp / "proj"
    repo.mkdir()
    _git(repo, env, "init", "-q", "-b", "main")
    (repo / ".gitignore").write_text(".private-names\n")
    if names:
        (repo / ".private-names").write_text(f"# comment\n{NAME}\n")
    (repo / "a.md").write_text("line one\nline two\nline three\nline four\n")
    (repo / "conf.json").write_text("{\n" + ",\n".join(f'  "k{i}": {i}' for i in range(20)) + "\n}\n")
    agents = repo / "plugins" / "x" / "agents"
    agents.mkdir(parents=True)
    (agents / "ok.md").write_text(
        "---\nname: ok\ndescription: d\n---\nbody\nmore body\n"
    )
    _git(repo, env, "add", "-A")
    _git(repo, env, "commit", "-q", "-m", "init")
    return env, repo


def _run(repo: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(PRE_COMMIT)],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


# ── C2-1: 작업 트리가 아니라 인덱스를 본다 ─────────────────────────────


def test_private_name_staged_then_removed_from_the_working_tree_is_blocked(tmp_path):
    env, repo = _repo(tmp_path)
    (repo / "b.md").write_text(f"hello {NAME}\n")
    _git(repo, env, "add", "b.md")
    (repo / "b.md").write_text(
        "hello\n"
    )  # 작업 트리만 고쳤다 — 커밋될 것은 이름이 든 blob
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert "b.md" in run.stdout
    assert NAME not in run.stdout + run.stderr  # 이름 자체는 여전히 찍지 않는다


def test_private_name_only_in_the_working_tree_does_not_block(tmp_path):
    """음성 대조 — 스테이징한 내용이 깨끗하면 작업 트리에만 있는 이름으로 막지 않는다."""
    env, repo = _repo(tmp_path)
    (repo / "b.md").write_text("hello\n")
    _git(repo, env, "add", "b.md")
    (repo / "b.md").write_text(f"hello {NAME}\n")
    run = _run(repo, env)
    assert run.returncode == 0, run.stdout + run.stderr


def test_private_name_in_a_plainly_staged_file_is_still_blocked(tmp_path):
    """양성 대조 — 예전부터 막던 경로."""
    env, repo = _repo(tmp_path)
    (repo / "d.md").write_text(f"{NAME}\n")
    _git(repo, env, "add", "d.md")
    run = _run(repo, env)
    assert run.returncode == 1
    assert "d.md" in run.stdout


def test_private_name_in_an_unstaged_tracked_file_is_not_reported(tmp_path):
    """스테이징 안 한 다른 추적 파일의 이름까지 끌어오지 않는다(인덱스 전체 grep 이 아니다)."""
    env, repo = _repo(tmp_path)
    _git(repo, env, "rm", "-q", "--cached", ".gitignore")
    (repo / ".gitignore").write_text(".private-names\n")
    (repo / "a.md").write_text(f"{NAME}\n")
    _git(repo, env, "add", "a.md")
    _git(repo, env, "commit", "-q", "--no-verify", "-m", "already in history")
    (repo / "e.md").write_text("clean\n")
    _git(repo, env, "add", "e.md")
    run = _run(repo, env)
    assert run.returncode == 0, run.stdout + run.stderr


def test_broken_json_staged_then_fixed_in_the_working_tree_is_blocked(tmp_path):
    env, repo = _repo(tmp_path)
    (repo / "conf.json").write_text('{"a": 1,}\n')
    _git(repo, env, "add", "conf.json")
    (repo / "conf.json").write_text('{"a": 1}\n')
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert "Invalid JSON: conf.json" in run.stdout


def test_valid_json_staged_with_a_broken_working_tree_passes(tmp_path):
    env, repo = _repo(tmp_path)
    (repo / "conf.json").write_text('{"a": 1}\n')
    _git(repo, env, "add", "conf.json")
    (repo / "conf.json").write_text('{"a": 1,}\n')
    run = _run(repo, env)
    assert run.returncode == 0, run.stdout + run.stderr


def test_agent_frontmatter_is_judged_on_the_staged_blob(tmp_path):
    env, repo = _repo(tmp_path)
    agent = repo / "plugins" / "x" / "agents" / "ok.md"
    agent.write_text("---\ndescription: d\n---\nbody\n")  # name 없음
    _git(repo, env, "add", str(agent.relative_to(repo)))
    agent.write_text("---\nname: ok\ndescription: d\n---\nbody\n")
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert "'name:' 필드 없음" in run.stdout


# ── C2-2: 이름 바꾸기(R)도 검사한다 ────────────────────────────────────


def _assert_reported_as_rename(repo: Path, env: dict) -> None:
    status = _git(repo, env, "diff", "--cached", "--name-status")
    assert status.startswith("R"), status  # 픽스처가 정말 이름 바꾸기 경로를 밟는지


def test_rename_with_a_private_name_added_is_blocked(tmp_path):
    env, repo = _repo(tmp_path)
    _git(repo, env, "mv", "a.md", "c.md")
    with (repo / "c.md").open("a") as fh:
        fh.write(f"{NAME}\n")
    _git(repo, env, "add", "c.md")
    _assert_reported_as_rename(repo, env)
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert "c.md" in run.stdout


def test_rename_with_broken_json_is_blocked(tmp_path):
    env, repo = _repo(tmp_path, names=False)
    _git(repo, env, "mv", "conf.json", "conf2.json")
    body = (repo / "conf2.json").read_text()
    (repo / "conf2.json").write_text(body.replace('"k19": 19', '"k19": 19,'))  # 끝 쉼표
    _git(repo, env, "add", "conf2.json")
    _assert_reported_as_rename(repo, env)
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert "Invalid JSON: conf2.json" in run.stdout


def test_renamed_agent_frontmatter_is_checked(tmp_path):
    env, repo = _repo(tmp_path, names=False)
    _git(repo, env, "mv", "plugins/x/agents/ok.md", "plugins/x/agents/new.md")
    (repo / "plugins/x/agents/new.md").write_text(
        "---\ndescription: d\n---\nbody\nmore body\n"
    )
    _git(repo, env, "add", "plugins/x/agents/new.md")
    _assert_reported_as_rename(repo, env)
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert "new.md" in run.stdout


@pytest.mark.parametrize("part", ["with\ttab", "with\nnewline", "with\\backslash", "한글"])
@pytest.mark.parametrize(
    ("path", "body", "diagnostic"),
    [
        ("{}.json", '{"a": 1,}\n', "Invalid JSON"),
        ("plugins/x/agents/{}.md", "---\ndescription: d\n---\n", "'name:' 필드 없음"),
        ("{}.md", f"{NAME}\n", "비공개 이름이 스테이징된 파일에 있습니다"),
    ],
)
def test_staged_checks_preserve_git_path_bytes(tmp_path, part, path, body, diagnostic):
    env, repo = _repo(tmp_path)
    name = path.format(part)
    (repo / name).write_text(body)
    _git(repo, env, "add", "--", name)
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert diagnostic in run.stdout + run.stderr
    assert NAME not in run.stdout + run.stderr


@pytest.mark.parametrize(
    ("path", "diagnostic"),
    [
        ("new.json", "스테이징된 파일을 읽을 수 없습니다"),
        ("plugins/x/agents/new.md", "스테이징된 파일을 읽을 수 없습니다"),
        ("new.md", ".private-names 검사 중 인덱스를 읽을 수 없습니다"),
    ],
)
def test_unreadable_staged_blobs_fail_with_a_diagnostic(tmp_path, path, diagnostic):
    env, repo = _repo(tmp_path)
    (repo / path).write_text("new staged blob\n")
    _git(repo, env, "add", "--", path)
    oid = _git(repo, env, "rev-parse", f":{path}").strip()
    (repo / ".git" / "objects" / oid[:2] / oid[2:]).unlink()
    run = _run(repo, env)
    assert run.returncode == 1, run.stdout + run.stderr
    assert diagnostic in run.stdout + run.stderr
    assert NAME not in run.stdout + run.stderr
