"""Unit tests for scripts/build-directory-branch.py.

Claude 디렉토리는 비 Verified 조직에게서 command 훅(2026-11-06), 스크립트 파일과 허용 목록 밖
frontmatter 키(2026-11-21)를 받지 않는다. 디렉토리가 추적할 브랜치가 **디렉토리판**(스크립트·훅·도구
의존 스킬을 빼고 `isolation` 을 지우고, 뺀 것에 기대는 본문을 고친 트리)인지, 이름이 바뀐 제외 대상과 새 스크립트를 조용히 통과시키지
않는지, 그리고 **실제 레포 HEAD 가 통과하는지**(픽스처만으로는 "동작한다"가 아니다)를 고정한다.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import pytest
from module_loader import load_module_by_path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPT = REPO_ROOT / "scripts" / "build-directory-branch.py"
GOLDEN_UPDATE_GUIDANCE = (
    "플러그인 출력이 달라지면 main push 시 directory 브랜치에 새 커밋이 생겨 "
    "Anthropic 심사 중인 버전이 교체된다. 의도한 변경이면 Hermes 판 계획의 "
    "`## 결정`에 근거를 기록하고 기대 SHA를 갱신하라."
)

with pytest.MonkeyPatch.context() as monkeypatch:
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    mod = load_module_by_path(SCRIPT, "build_directory_branch_t")
    edits = load_module_by_path(SCRIPT.parent / "directory_edits.py", "directory_edits_t")


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def _commit_all(repo: Path, message: str) -> str:
    _git(repo, "add", "-A")
    _git(
        repo,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@example.com",
        "commit",
        "-q",
        "-m",
        message,
    )
    return _git(repo, "rev-parse", "HEAD")


@pytest.fixture()
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(mod, "EDITS", FIXTURE_EDITS)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_AUTHOR_NAME", "t")
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", "t@example.com")
    monkeypatch.setenv("GIT_COMMITTER_NAME", "t")
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "t@example.com")
    _git(tmp_path, "init", "-q", "-b", "main", "--object-format=sha1")
    root = tmp_path / "plugins" / "common"
    files = {
        ".claude-plugin/plugin.json": json.dumps(
            {"name": "kit", "version": "1.0.0", "description": mod.MANIFEST_DESCRIPTION[0]}
        ),
        "hooks/hooks.json": '{"hooks": {}}',
        "hooks/session-start.py": "print('x')\n",
        "setup/session-check.py": "print('x')\n",
        "setup/pre-commit": "#!/bin/sh\nexit 0\n",
        "tools/checklist.py": "print('x')\n",
        "rules/CHECKSUMS.sha256": "abc  r.md\n",
        "rules/VERSION": "1\n",
        "rules/r.md": "---\ntier: core\n---\nrule\n",
        "skills/a/SKILL.md": "---\nname: a\ndescription: d\n---\n",
        "skills/auto-dev/SKILL.md": "---\nname: auto-dev\ndescription: d\n---\nRun `<kit>/tools/checklist.py`.\n",
        "skills/c/SKILL.md": "---\nname: c\ndescription: d\n---\n\nDispatch implement-code in parallel.\n",
        "skills/code-intel/SKILL.md": "---\nname: code-intel\ndescription: d\n---\n",
        "skills/session-history/SKILL.md": "---\nname: session-history\ndescription: d\n---\n",
        "skills/harness-export/SKILL.md": "---\nname: harness-export\ndescription: d\n---\n",
        "skills/using-hiway-kit/SKILL.md": "---\nname: using-hiway-kit\ndescription: d\n---\n",
        **{f"skills/{name}/SKILL.md": f"---\nname: {name}\ndescription: d\n---\n" for name in REMOVED_SKILLS},
        **{f"agents/{name}.md": f"---\nname: {name}\ndescription: d\n---\n" for name in REMOVED_AGENTS},
        "skills/a/agents/openai.yaml": "policy: {}\n",
        **{f"rules/{name}.md": "rule\n" for name in REMOVED_RULES},
        ".codex-plugin/plugin.json": "{}",
        ".cursor-plugin/plugin.json": "{}",
        "plugin.json": "{}",
        "agents/fix.md": AGENT,
        "README.md": README,
        "evals/.gitignore": "*.json\n",
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    (root / "assets").mkdir()
    (root / "assets" / "icon.png").write_bytes(PNG)
    _commit_all(tmp_path, "init")
    return tmp_path


#: 다른 세션에 일을 보내는 스킬 셋, 웹을 읽거나 설정·지침 파일을 다루는 스킬 넷.
REMOVED_SKILLS = (
    "control-loop",
    "child-session",
    "cross-engine-review",
    "web-research",
    "agent-creator",
    "skill-forge",
    "context-audit",
)
REMOVED_AGENTS = ("research-external", "git-workflow")
REMOVED_RULES = (
    "agent-delegation-chain",
    "agent-system",
    "child-marker",
    "delegation-contract",
    "feedback-loop",
    "mcp-usage",
    "parallel-worktree",
    "task-resume",
)
README = (
    "# kit\n\nIntro.\n\n## Install\n\n```bash\n/plugin marketplace add o/r\n/plugin install kit@r\n```\n\n"
    "Install from the repository marketplace for the full kit.\n\n"
    "## Key Skills\n\nA selection below — 5 skills total, auto-discovered.\n\n"
    "## Agents\n\nimplement-code runs in a worktree.\n\n"
    "## Hooks (auto-registered in Claude Code)\n\n- **Stop** — lints edited files\n\n"
    "## License\n\nMIT\n"
)

#: 픽스처용 편집 표 — 실물 표(`directory_edits.EDITS`)는 실제 레포로 검사한다(`test_real_repo_head_passes`).
#: 빌더가 실제로 쓰는 클래스여야 `isinstance` 가 맞는다.
_E = mod.apply_edits.__globals__
def _fixture_readme_edits() -> tuple[object, ...]:
    """실물 README 절 편집에서 새 내용은 그대로 쓰고 지문만 픽스처 README 의 것으로 바꾼다."""
    out = []
    for edit in mod.EDITS["README.md"]:
        if isinstance(edit, _E["Section"]):
            begin, stop = _E["_range"](README, edit)
            out.append(_E["Section"](edit.heading, edit.new, _E["_digest"](README[begin:stop])))
    return tuple(out)


FIXTURE_EDITS = {
    "README.md": _fixture_readme_edits(),
    "agents/fix.md": (
        _E["Section"](
            "## Worktree",
            "## 작업 트리\n\n" + mod.WORKING_TREE_RULE,
            source=_E["_digest"]("## Worktree\n\nCommit in the worktree.\n"),
        ),
    ),
    "skills/auto-dev/SKILL.md": (_E["Swap"]("Run `<kit>/tools/checklist.py`.\n", "Track in `plan.md`.\n"),),
}
PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
AGENT = (
    "---\nname: fix\ndescription: |\n  fixes bugs\nmodel: sonnet\n"
    "isolation: worktree\ntools:\n  - Read\n---\n\nisolation: body line stays\n\n## Worktree\n\nCommit in the worktree.\n"
)


def _files(repo: Path, rev: str) -> set[str]:
    return set(_git(repo, "ls-tree", "-r", "--name-only", rev).splitlines())


def _check_fails(repo: Path, match: str) -> None:
    with pytest.raises(SystemExit, match=match):
        mod.main(["--check", "--repo", str(repo)])


def test_write_builds_the_directory_edition(repo: Path) -> None:
    src = _git(repo, "rev-parse", "HEAD")
    assert mod.main(["--write", "--repo", str(repo)]) == 0
    files = _files(repo, "directory")
    for gone in (
        "hooks/hooks.json",
        "hooks/session-start.py",
        "setup/pre-commit",
        "tools/checklist.py",
        "rules/CHECKSUMS.sha256",
        "rules/VERSION",
        "skills/code-intel/SKILL.md",
        "skills/session-history/SKILL.md",
        "skills/harness-export/SKILL.md",
        "skills/using-hiway-kit/SKILL.md",
        *(f"skills/{name}/SKILL.md" for name in REMOVED_SKILLS),
        *(f"agents/{name}.md" for name in REMOVED_AGENTS),
        "skills/a/agents/openai.yaml",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        "plugin.json",
        *(f"rules/{name}.md" for name in REMOVED_RULES),
    ):
        assert f"plugins/common/{gone}" not in files, gone
    assert {
        "plugins/common/skills/a/SKILL.md",
        "plugins/common/rules/r.md",
        "plugins/common/agents/fix.md",
        "plugins/common/assets/icon.png",
        "plugins/common/evals/.gitignore",
    } <= files
    agent = _git(repo, "show", "directory:plugins/common/agents/fix.md")
    front, rest = agent.split("\n---\n", 1)
    assert "isolation" not in front
    assert "model: sonnet" in front and "  - Read" in front
    assert "isolation: body line stays" in rest  # 본문의 같은 글자는 그대로
    # 격리를 지운 에이전트의 worktree 절은 «커밋하지 않는다»로 바뀐다
    assert mod.WORKING_TREE_RULE.strip() in rest and "Commit in the worktree" not in rest
    assert _git(repo, "rev-list", "--parents", "-n1", "directory").split()[1:] == [src]
    # 작업 트리·인덱스는 건드리지 않는다
    assert (repo / "plugins/common/hooks/hooks.json").exists()
    assert "isolation: worktree\n" in (repo / "plugins/common/agents/fix.md").read_text()
    assert _git(repo, "status", "--porcelain") == ""


def test_documents_are_edited_not_annotated(repo: Path) -> None:
    """뺀 도구에 기대는 문장은 바뀌고, 편집 표에 없는 문서는 바이트 그대로다."""
    mod.main(["--write", "--repo", str(repo)])
    auto_dev = _git(repo, "show", "directory:plugins/common/skills/auto-dev/SKILL.md")
    assert "checklist" not in auto_dev and auto_dev.endswith("Track in `plan.md`.")
    for same in ("skills/a/SKILL.md", "skills/c/SKILL.md", "rules/r.md"):
        path = f"plugins/common/{same}"
        assert _git(repo, "show", f"directory:{path}") == _git(repo, "show", f"main:{path}")


def test_changed_source_sentence_stops_the_build(repo: Path) -> None:
    """main 의 문장이 바뀌면 옛 편집을 조용히 건너뛰지 않는다."""
    path = repo / "plugins/common/skills/auto-dev/SKILL.md"
    path.write_text(path.read_text().replace("Run `<kit>/tools/checklist.py`.", "Call the tracker."))
    _commit_all(repo, "reword")
    _check_fails(repo, r"skills/auto-dev/SKILL\.md: 원문이 예상과 다르다 — Swap")


def test_renamed_edited_document_stops_the_build(repo: Path) -> None:
    _git(repo, "mv", "plugins/common/skills/auto-dev", "plugins/common/skills/auto-dev2")
    _commit_all(repo, "rename")
    _check_fails(repo, "고칠 문서가 없다.*skills/auto-dev/SKILL.md")


def test_isolated_agent_without_the_no_commit_rule_fails(repo: Path) -> None:
    """새 수정 에이전트가 편집 없이 들어오면 격리만 지워진 채 나가지 않는다."""
    (repo / "plugins/common/agents/new.md").write_text(AGENT.replace("name: fix", "name: new"))
    _commit_all(repo, "new agent")
    _check_fails(repo, "커밋하지 않는다.*agents/new.md$")


def _edit(kind: str, *args: str, of: str = "") -> object:
    """`of` 는 바꿀 범위의 원문 — 지문을 여기서 만든다."""
    return getattr(edits, kind)(*args, **({} if kind == "Swap" else {"source": edits._digest(of)}))


@pytest.mark.parametrize(
    ("text", "edit", "want"),
    [
        ("a b\n", _edit("Swap", "b", "c"), "a c\n"),
        ("b b\n", _edit("Swap", "b", "c"), None),  # 두 번
        ("x\nfrom\nmid\nto end\ny\n", _edit("Block", "from", "to", "N\n", of="from\nmid\nto end\n"), "x\nN\ny\n"),
        ("x\nfrom\nNEW\nto end\n", _edit("Block", "from", "to", "", of="from\nmid\nto end\n"), None),
        ("one line, more\n", _edit("Block", "one", "one", "", of="one line\n"), None),  # 줄 뒤에 덧붙음
        ("x\nto\nfrom\n", _edit("Block", "from", "to", ""), None),  # 순서가 뒤집힘
        ("## A\none\n## B\ntwo\n", _edit("Section", "## A", "## Z\n", of="## A\none\n"), "## Z\n## B\ntwo\n"),
        ("## A\none\nNEW rule\n## B\n", _edit("Section", "## A", "", of="## A\none\n"), None),
        ("## A\none\n### New\n## B\n", _edit("Section", "## A", "", of="## A\none\n"), None),
        ("## A\n### S\n## B\n", _edit("Section", "## A", "", of="## A\n### S\n"), "## B\n"),
        ("## A\n```bash\n## no\n```\n## B\n", _edit("Section", "## A", "", of="## A\n```bash\n## no\n```\n"), "## B\n"),
        ("## A\n~~~\n## no\n~~~\n## B\n", _edit("Section", "## A", "", of="## A\n~~~\n## no\n~~~\n"), "## B\n"),
        ("## A\n```\nopen\n## B\n", _edit("Section", "## A", "", of="## A\n```\nopen\n"), None),  # 닫히지 않은 펜스
        ("## A\n## A\n", _edit("Section", "## A", "", of="## A\n"), None),
        ("## A\nlast", _edit("Section", "## A", "## Z\n", of="## A\nlast"), "## Z\n"),
    ],
)
def test_edit_operations(text: str, edit: object, want: str | None) -> None:
    assert edits._apply_one(text, edit)[0] == want


def test_rewrite_needs_the_known_source() -> None:
    known = edits._digest("old\n")
    assert edits._apply_one("old\n", edits.Rewrite(known, "new\n")) == ("new\n", "")
    new, reason = edits._apply_one("changed\n", edits.Rewrite(known, "new\n"))
    assert new is None and edits._digest("changed\n") in reason  # 고칠 값을 알려 준다


def _edition_text(rel: str) -> str:
    """실제 레포의 문서를 디렉토리판으로 바꾼 본문."""
    text = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "show", f"HEAD:plugins/common/{rel}"], check=True, capture_output=True, text=True
    ).stdout
    return mod._transform(rel, text)


def _bash_block(text: str, needle: str) -> str:
    blocks = [b for b in re.findall(r"(?ms)^```bash\n(.*?)^```", text) if needle in b]
    assert len(blocks) == 1, (needle, len(blocks))
    return blocks[0]


def _run(script: str, cwd: Path) -> str:
    done = subprocess.run(["bash", "-c", script], cwd=cwd, check=True, capture_output=True, text=True)
    assert not done.stderr, done.stderr
    return done.stdout


@pytest.fixture()
def work(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """커밋 둘이 있는 소비자 저장소 — 마지막 커밋은 `last.py` 만 바꿨다."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)
    root = tmp_path / "consumer"
    (root / "sub").mkdir(parents=True)
    _git(root, "init", "-q", "-b", "main")
    for name, value in (("user.name", "t"), ("user.email", "t@example.invalid")):
        _git(root, "config", name, value)
    (root / "app.py").write_text("a = 1\n")
    _commit_all(root, "one")
    (root / "last.py").write_text("b = 1\n")
    _commit_all(root, "two")
    return root


def test_review_sees_new_files_before_they_are_committed(work: Path) -> None:
    """이 판은 커밋하지 않으므로 새 파일이 `git diff` 에 없는 것이 기본 상태다 — review 가 그것을 빠뜨리면 거짓 통과다."""
    script = _bash_block(_edition_text("skills/review/SKILL.md"), "읽을 대상")
    assert _run(script, work).split() == ["last.py"]  # 깨끗하면 마지막 커밋
    (work / "sub" / "login.py").write_text("c = 1\n")
    assert _run(script, work).split() == ["sub/login.py"]  # 새 파일만 — 직전 커밋을 대신 보지 않는다
    (work / "app.py").write_text("a = 2\n")
    assert _run(script, work / "sub").split() == ["app.py", "sub/login.py"]  # 하위 폴더에서 불러도 같다


def test_review_sees_new_files_under_other_git_settings(work: Path) -> None:
    script = _bash_block(_edition_text("skills/review/SKILL.md"), "읽을 대상")
    _git(work, "config", "status.showUntrackedFiles", "no")
    (work / "로그인.py").write_text("c = 1\n")
    assert _run(script, work).split() == ["로그인.py"]  # 열 수 있는 이름으로 나온다


def test_review_does_not_open_secret_files() -> None:
    """이 판에는 `protect-sensitive` 훅이 없다 — 본문이 막지 않으면 커밋 전 `.env` 가 전문으로 읽힌다."""
    text = _edition_text("skills/review/SKILL.md")
    step = text[text.index("## 1단계: 리뷰 입력 준비") : text.index("## 1.5단계")]
    assert "열지 않는다" in step and all(name in step for name in ("`.env*`", "`*.pem`", "`*.key`", "`id_*`"))


def test_review_lints_new_python_files(work: Path) -> None:
    script = _bash_block(_edition_text("skills/review/SKILL.md"), "PYS=$(git -C")
    head = script[: script.index('cd "$TOP"')] + 'printf "%s\\n" "$PYS"'
    (work / "app.py").write_text("a = 2\n")
    (work / "sub" / "로그인.py").write_text("c = 1\n")
    assert _run(head, work).split() == ["app.py", "sub/로그인.py"]


@pytest.mark.parametrize("skill", ["auto-dev", "test", "debug"])
def test_changed_file_check_sees_every_kind_of_change(work: Path, skill: str) -> None:
    """수정을 위임하는 스킬 셋의 «위임 전후 비교» 명령이 실제로 변경을 드러내는가."""
    script = _bash_block(_edition_text(f"skills/{skill}/SKILL.md"), "git status --porcelain -uall")
    (work / "sub" / "a.py").write_text("x = 1\n")
    seen = {_run(script, work)}
    for path, body in (
        ("sub/a.py", "x = 2\n"),  # 이미 있던 새 파일의 내용
        ("sub/b.py", "y = 1\n"),  # 같은 새 폴더에 하나 더
        ("app.py", "a = 2\n"),  # 추적 파일
        ("app.py", "a = 3\n"),  # 이미 바뀐 추적 파일
    ):
        (work / path).write_text(body)
        out = _run(script, work)
        assert out not in seen, path
        seen.add(out)


def test_edition_does_not_send_users_to_another_install(repo: Path) -> None:
    """디렉토리는 «have Claude or the user install another plugin» 을 사람 승인 사유로 본다(2026-12-28, v5.11.0 거부)."""
    mod.main(["--write", "--repo", str(repo)])
    for path in _files(repo, "directory"):
        if path.startswith("plugins/common/") and path.endswith(".md"):
            text = _git(repo, "show", f"directory:{path}")
            assert not re.search(r"marketplace|plugin install|전체판|마켓플레이스|full kit", text), path


def test_readme_describes_the_edition_it_ships_with(repo: Path) -> None:
    """설치 절은 이 판의 설명으로, 이 판에 없는 훅 절은 없다는 설명으로 바뀐다. 나머지 절은 그대로다."""
    mod.main(["--write", "--repo", str(repo)])
    readme = _git(repo, "show", "directory:plugins/common/README.md")
    heads = [line for line in readme.splitlines() if line.startswith("## ")]
    assert heads == ["## What it ships", "## Try it", "## Key Skills", "## Agents", "## What it runs", "## License"]
    assert "No hooks" in readme and "code-intel" not in readme
    assert "lints edited files" not in readme
    assert "5 skills total" not in readme and "auto-discovered" in readme
    assert "implement-code runs in a worktree." in readme and readme.startswith("# kit\n\nIntro.")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("## Install", "## Renamed"),
        ("## Hooks (auto-registered in Claude Code)", "## Renamed"),
        ("## Agents\n", "## Install\n"),  # 같은 제목이 둘
        ("lints edited files", "lints edited files and calls the network"),  # 지워질 절 안의 새 문장
        ("## License", "### Network\n\nx\n\n## License"),  # 훅 절과 함께 지워질 하위 절
    ],
)
def test_changed_readme_sections_stop_the_build(repo: Path, old: str, new: str) -> None:
    """바꿀 절의 제목이나 내용이 달라지면 조용히 지우지 않고 멈춘다."""
    path = repo / "plugins" / "common" / "README.md"
    assert old in path.read_text()
    path.write_text(path.read_text().replace(old, new))
    _commit_all(repo, "change sections")
    _check_fails(repo, r"README\.md: 원문이 예상과 다르다 — Section")


def test_new_readme_section_is_kept(repo: Path) -> None:
    path = repo / "plugins" / "common" / "README.md"
    path.write_text(path.read_text().replace("## License", "## Troubleshooting\n\nx\n\n## License"))
    _commit_all(repo, "new section")
    assert mod.main(["--write", "--repo", str(repo)]) == 0
    assert "## Troubleshooting" in _git(repo, "show", "directory:plugins/common/README.md")


def test_changed_skill_count_sentence_stops_the_build(repo: Path) -> None:
    path = repo / "plugins" / "common" / "README.md"
    path.write_text(path.read_text().replace("5 skills total", "five skills"))
    _commit_all(repo, "reword count")
    _check_fails(repo, "_README_SKILL_COUNT_RE")


def test_manifest_description_matches_the_edition(repo: Path) -> None:
    """설명 한 줄만 바뀌고 나머지 매니페스트는 같다. 원문이 바뀌면 멈춘다."""
    mod.main(["--write", "--repo", str(repo)])
    before = json.loads(_git(repo, "show", f"main:{mod.MANIFEST}"))
    after = json.loads(_git(repo, "show", f"directory:{mod.MANIFEST}"))
    assert "hook" not in after["description"]
    assert {**before, "description": after["description"]} == after

    path = repo / mod.MANIFEST
    path.write_text(json.dumps({**before, "description": "something else"}))
    _commit_all(repo, "reword description")
    _check_fails(repo, "MANIFEST_DESCRIPTION")


@pytest.mark.parametrize(
    ("rel", "body"),
    [
        ("skills/a/SKILL.md", "---\nname: a\ndescription: d\n---\n`/plugin install x@y` 를 실행한다.\n"),
        ("rules/r.md", "claude plugin marketplace add o/r\n"),
        ("evals/case.yaml", "note: 전체판을 쓴다\n"),
        ("rules/r.md", "이 레포를 마켓플레이스로 설치한다\n"),
        ("rules/r.md", "Install from the repository marketplace.\n"),
        ("rules/r.md", "Get the full kit.\n"),
        ("rules/r.md", "npx skills add o/r\n"),
        ("rules/r.md", "codex plugin add x\n"),
    ],
)
def test_new_install_steering_fails(repo: Path, rel: str, body: str) -> None:
    (repo / "plugins" / "common" / rel).write_text(body)
    _commit_all(repo, "steer")
    _check_fails(repo, rf"다른 설치.*{re.escape(rel)}:\d+ «")


def test_ordinary_wording_is_not_steering(repo: Path) -> None:
    body = "전체판정은 PASS 다. The plugin adds a rule. 마켓플레이스 설치 상태를 묻지 않는다. `src/hooks/useAuth.ts`·`src/setup/index.ts`.\n"
    (repo / "plugins" / "common" / "rules" / "r.md").write_text(body)
    _commit_all(repo, "ordinary")
    assert mod.main(["--check", "--repo", str(repo)]) == 0


def test_strip_keys_only_touches_top_frontmatter() -> None:
    text = "---\na: 1\nisolation: worktree\nb: 2\n---\nisolation: y\n"
    assert mod._strip_keys(text, ("isolation",), label=mod._LOG_LABEL) == "---\na: 1\nb: 2\n---\nisolation: y\n"
    no_frontmatter = "no frontmatter\nisolation: z\n"
    assert mod._strip_keys(no_frontmatter, ("isolation",), label=mod._LOG_LABEL) == no_frontmatter


@pytest.mark.parametrize(
    "front",
    [
        "isolation:\n  worktree\n",  # 블록 값 — 지우면 옆 키에 값이 붙는다
        "maxTurns: 20\nisolation: worktree\n  more\n",  # 들여쓴 이어짐
        "\"isolation\": worktree\n",  # 따옴표 키
        "  isolation: worktree\n",  # 들여쓴 키
    ],
)
def test_ambiguous_key_forms_stop_the_build(repo: Path, front: str) -> None:
    (repo / "plugins/common/agents/fix.md").write_text("---\nname: fix\n" + front + "---\nbody\n")
    _commit_all(repo, "ambiguous")
    _check_fails(repo, "한 줄짜리|들여쓴")


@pytest.mark.parametrize(
    "raw",
    [
        b"\xef\xbb\xbf---\nname: fix\nisolation: worktree\n---\n",  # BOM
        b"--- \nname: fix\nisolation: worktree\n---\n",  # 여는 줄 뒤 공백
        b"---\r\nname: fix\r\nisolation: worktree\r\n---\r\n",  # CRLF
        b"---\nname: fix\nisolation: worktree\n--- \n\n# T\n\n---\n\nbody\n",  # 닫는 줄 뒤 공백 + 본문 수평선
    ],
)
def test_malformed_frontmatter_stops_the_build(repo: Path, raw: bytes) -> None:
    """정확한 `---` 줄이 아닌 경계는 변환하지 않고 멈춘다 — 머리말이 frontmatter 위나 수평선 뒤에 들어가지 않게."""
    (repo / "plugins/common/agents/fix.md").write_bytes(raw)
    _commit_all(repo, "odd frontmatter")
    _check_fails(repo, "정확히 `---`")


def test_leftover_key_is_found_by_an_independent_scan(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """지우는 변환이 빠져도(회귀) 결과 검사가 지우는 코드와 다른 방법으로 남은 키를 찾는다."""
    monkeypatch.setattr(mod, "_strip_keys", lambda text, *args, **kwargs: text)
    _check_fails(repo, "지운 frontmatter 키가 남았다")


def test_non_ascii_agent_path_is_stripped(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(mod.EDITS, "agents/한글 에이전트.md", FIXTURE_EDITS["agents/fix.md"])
    (repo / "plugins/common/agents/한글 에이전트.md").write_text(AGENT)
    _commit_all(repo, "korean name")
    mod.main(["--write", "--repo", str(repo)])
    text = _git(repo, "show", "directory:plugins/common/agents/한글 에이전트.md")
    assert "isolation: worktree" not in text.split("\n---\n", 1)[0]


def test_non_utf8_agent_fails_with_a_message(repo: Path) -> None:
    (repo / "plugins/common/agents/latin.md").write_bytes(b"---\nname: x\ndescription: caf\xe9\n---\n")
    _commit_all(repo, "latin-1")
    _check_fails(repo, "UTF-8")


def test_write_is_idempotent_and_fast_forward(repo: Path) -> None:
    mod.main(["--write", "--repo", str(repo)])
    first = _git(repo, "rev-parse", "directory")
    mod.main(["--write", "--repo", str(repo)])
    assert _git(repo, "rev-parse", "directory") == first

    (repo / "plugins/common/skills/a/SKILL.md").write_text(
        "---\nname: a\ndescription: e\n---\n"
    )
    src2 = _commit_all(repo, "change")
    mod.main(["--write", "--repo", str(repo)])
    second = _git(repo, "rev-parse", "directory")
    assert _git(repo, "rev-list", "--parents", "-n1", second).split()[1:] == [
        first,
        src2,
    ]


def test_older_source_does_not_roll_the_branch_back(repo: Path) -> None:
    """CI 작업이 push 순서와 다르게 끝나도(뒤 커밋 먼저) 옛 원본으로 되돌아가지 않는다."""
    old = _git(repo, "rev-parse", "HEAD")
    (repo / "plugins/common/skills/a/SKILL.md").write_text("---\nname: a\ndescription: new\n---\n")
    _commit_all(repo, "newer")
    mod.main(["--write", "--repo", str(repo)])
    tip = _git(repo, "rev-parse", "directory")
    mod.main(["--write", "--source", old, "--repo", str(repo)])
    assert _git(repo, "rev-parse", "directory") == tip


def test_source_other_than_head_with_changed_excluded_files(repo: Path) -> None:
    """`--source` 가 HEAD 와 다르고 그 사이 제외 경로가 바뀌어도 된다 — 임시 인덱스만 고친다."""
    old = _git(repo, "rev-parse", "HEAD")
    (repo / "plugins/common/tools/checklist.py").write_text("print('changed')\n")
    _commit_all(repo, "tool change")
    assert mod.main(["--check", "--source", old, "--repo", str(repo)]) == 0


def test_docs_only_change_makes_no_new_commit(repo: Path) -> None:
    """문서만 바뀐 원본 커밋으로 디렉토리 브랜치를 갱신하지 않는다."""
    mod.main(["--write", "--repo", str(repo)])
    first = _git(repo, "rev-parse", "directory")
    (repo / "docs").mkdir()
    (repo / "docs" / "note.md").write_text("only docs\n")
    _commit_all(repo, "docs")
    mod.main(["--write", "--repo", str(repo)])
    assert _git(repo, "rev-parse", "directory") == first


def test_excluded_only_change_makes_no_new_commit(repo: Path) -> None:
    """디렉토리판에서 빠지는 파일만 바뀌면(훅 스크립트 수정) 디렉토리판 플러그인 폴더는 같다 — 갱신하지 않는다."""
    mod.main(["--write", "--repo", str(repo)])
    first = _git(repo, "rev-parse", "directory")
    (repo / "plugins/common/hooks/session-start.py").write_text("print('y')\n")
    _commit_all(repo, "hook only")
    mod.main(["--write", "--repo", str(repo)])
    assert _git(repo, "rev-parse", "directory") == first


def test_check_does_not_touch_refs(repo: Path) -> None:
    assert mod.main(["--check", "--repo", str(repo)]) == 0
    assert (
        subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "rev-parse",
                "--verify",
                "--quiet",
                "refs/heads/directory",
            ],
            capture_output=True,
            check=False,
        ).returncode
        != 0
    )


def test_missing_excluded_path_fails(repo: Path) -> None:
    """뺄 경로가 원본에 없으면(이름 변경) 아무것도 빼지 않은 트리를 디렉토리판이라 부르지 않는다."""
    _git(repo, "mv", "plugins/common/tools", "plugins/common/tools2")
    _commit_all(repo, "rename")
    _check_fails(repo, "뺄 경로나 고칠 문서가 없다")


@pytest.mark.parametrize(
    ("rel", "data"),
    [
        ("skills/a/run.py", b"print(1)\n"),
        ("skills/a/script", b"echo hi\n"),
        ("skills/a/notes.md", b"#!/bin/sh\necho hi\n"),
        ("skills/a/bom.md", b"\xef\xbb\xbf#!/bin/sh\necho hi\n"),
        ("skills/a/style.css", b"a{}\n"),
        ("skills/a/README.py", b"import os\n"),
        ("skills/a/data.json", b"{not json\n"),
        ("skills/a/fake.png", b"not an image"),
        ("skills/a/nul.txt", b"a\0b\n"),
    ],
)
def test_new_file_the_directory_refuses_fails(repo: Path, rel: str, data: bytes) -> None:
    """새 스크립트·허용 형식 밖·내용이 형식과 다른 파일은 조용히 빠지지 않고 빌드를 red 로 만든다."""
    (repo / "plugins/common" / rel).write_bytes(data)
    _commit_all(repo, "new file")
    _check_fails(repo, "받지 않는 파일")


@pytest.mark.parametrize(
    "body",
    [
        "Run `<kit>/tools/new_tool.py`.\n",
        "Use the `code-intel` skill.\n",
        "상세: control-loop.\n",
        "`rules/task-resume.md` 를 읽는다.\n",
        "`checklist.json` 을 읽는다.\n",
        "Stop 훅이 다시 검증한다.\n",
        "This agent has `isolation: worktree`.\n",
        "`<kit>/setup/git-hooks/reference-transaction` 를 켠다.\n",
        "규칙은 상시 주입된다.\n",
        "`rules/feedback-loop.md` 와 feedback ledger 를 쓴다.\n",
        "`child.json` 마커를 쓴다.\n",
        "`kit_root` 를 찾는다.\n",
    ],
)
def test_document_pointing_at_removed_parts_fails(repo: Path, body: str) -> None:
    """뺀 도구·스킬·규칙·훅을 말하는 문장은 그대로 나가지 않는다 — 뺄지 고칠지 사람이 정한다."""
    (repo / "plugins/common/skills/new").mkdir()
    (repo / "plugins/common/skills/new/SKILL.md").write_text("---\nname: new\ndescription: d\n---\n" + body)
    _commit_all(repo, "new skill")
    _check_fails(repo, r"이 판에 없는 것.*skills/new/SKILL\.md:5 «")


def test_missing_glob_target_fails(repo: Path) -> None:
    _git(repo, "rm", "-q", "plugins/common/skills/a/agents/openai.yaml")
    _commit_all(repo, "drop codex skill settings")
    _check_fails(repo, "EXCLUDED_GLOBS")


def test_symlink_or_executable_file_fails(repo: Path) -> None:
    link = repo / "plugins/common/skills/a/link.md"
    link.symlink_to("../../tools/checklist.py")
    _commit_all(repo, "symlink")
    _check_fails(repo, "받지 않는 파일")
    _git(repo, "rm", "-q", "plugins/common/skills/a/link.md")
    exe = repo / "plugins/common/skills/a/run.md"
    exe.write_text("# run\n")
    exe.chmod(0o755)
    _commit_all(repo, "exec bit")
    _check_fails(repo, "받지 않는 파일")


def test_submodule_fails_with_a_message(repo: Path) -> None:
    """서브모듈을 blob으로 읽기 전에 디렉토리판 정책으로 거부한다."""
    source = _git(repo, "rev-parse", "HEAD")
    path = "plugins/common/skills/a/sub"
    _git(repo, "update-index", "--add", "--cacheinfo", f"160000,{source},{path}")
    _git(repo, "commit", "-q", "-m", "submodule")
    _check_fails(repo, f"서브모듈은 받지 않는다: {path}$")


def test_manifest_hooks_field_fails(repo: Path) -> None:
    manifest = repo / "plugins/common/.claude-plugin/plugin.json"
    manifest.write_text(
        json.dumps(
            {
                "name": "kit",
                "version": "1.0.0",
                "description": mod.MANIFEST_DESCRIPTION[0],
                "hooks": "./hooks/other.json",
            }
        )
    )
    _commit_all(repo, "inline hooks")
    _check_fails(repo, "hooks 필드")


def test_fixture_tree_golden(repo: Path) -> None:
    """픽스처에서 제외 경로·frontmatter·본문 편집의 전체 결과를 고정한다."""
    source = _git(repo, "rev-parse", "HEAD")
    tree = mod.derive_tree(repo, source)
    assert tree == "813ad7388e49b2e2b475aed3f7ab7b4fefba90c6", (
        f"디렉토리판 픽스처 트리가 바뀌었다. {GOLDEN_UPDATE_GUIDANCE}"
    )


def test_real_repo_plugin_tree_oracle() -> None:
    """실제 원본 커밋(v5.11.0)에 지금의 변환을 적용한 플러그인 트리를 고정한다.

    12-28 에 게시됐다가 거부된 v5.11.0 디렉토리판(`c57bda9`)과는 다르다 — 그 뒤에 변환을 바꿨다.
    """
    source = "cb798e9457774fca9fa801a0bac2a14a0184a5ba"
    assert mod._rev(REPO_ROOT, source) == source, (
        f"Directory oracle source commit {source} is missing. "
        "Fetch history containing this commit (CI uses fetch-depth: 0)."
    )
    tree = mod.derive_tree(REPO_ROOT, source)
    plugin_tree = _git(REPO_ROOT, "rev-parse", f"{tree}:plugins/common")
    assert plugin_tree == "9e986f922a1bd0ab76cc1d925e208721f668ca25", (
        f"v5.11.0 원본에서 만든 디렉토리판 트리가 기대와 다르다. {GOLDEN_UPDATE_GUIDANCE}"
    )


def test_real_repo_head_passes(capsys: pytest.CaptureFixture[str]) -> None:
    assert mod.main(["--check", "--repo", str(REPO_ROOT)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert re.fullmatch(r"\[directory-branch\] plugin tree: [0-9a-f]{40}", lines[-1])


# --- --write 의 브랜치 허용 목록·원본 계보 (Hermes 판 리뷰 ATK-006 의 디렉토리 빌더 몫) -----------------


def _clone_like_ci(repo: Path, dest: Path) -> Path:
    """CI `directory-branch` job 의 체크아웃 모양 — `fetch-depth: 0` 클론, `main` 이 `origin/main` 을 따른다."""
    subprocess.run(["git", "clone", "-q", str(repo), str(dest)], check=True)
    assert _git(dest, "rev-parse", "HEAD") == _git(dest, "rev-parse", "refs/remotes/origin/main")
    return dest


def test_write_refuses_other_branches(repo: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        mod.main(["--write", "--branch", "main", "--repo", str(repo)])
    assert exc.value.code == 2
    assert _git(repo, "rev-parse", "HEAD") == _git(repo, "rev-parse", "refs/heads/main")


def test_write_refuses_source_outside_main(repo: Path) -> None:
    _git(repo, "checkout", "-q", "-b", "side")
    (repo / "plugins/common/rules/r.md").write_text("---\ntier: core\n---\nside\n")
    side = _commit_all(repo, "side")
    _git(repo, "checkout", "-q", "main")
    with pytest.raises(SystemExit, match="main 에 들어간 커밋이 아니다"):
        mod.main(["--write", "--source", side, "--repo", str(repo)])
    assert _git(repo, "branch", "--list", "directory") == ""


def test_write_refuses_when_no_lineage_ref_exists(repo: Path) -> None:
    _git(repo, "checkout", "-q", "--detach")
    _git(repo, "branch", "-D", "main")
    with pytest.raises(SystemExit, match="확인한 ref: 없음"):
        mod.main(["--write", "--repo", str(repo)])


def test_ci_checkout_head_equals_origin_main(repo: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """CI: main push 직후 HEAD == origin/main(로컬 main 도 같다)에서 `--write --source $GITHUB_SHA` 가 통과한다."""
    ci = _clone_like_ci(repo, tmp_path_factory.mktemp("ci") / "co")
    sha = _git(ci, "rev-parse", "HEAD")
    assert mod.main(["--write", "--source", sha, "--repo", str(ci)]) == 0
    assert _git(ci, "rev-list", "--parents", "-n1", "refs/heads/directory").split()[1:] == [sha]


def test_ci_checkout_with_only_origin_main(repo: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """로컬 main 없이 origin/main 만 있는 체크아웃(분리 HEAD)에서도 origin/main 으로 계보를 판정한다."""
    ci = _clone_like_ci(repo, tmp_path_factory.mktemp("ci") / "co")
    sha = _git(ci, "rev-parse", "HEAD")
    _git(ci, "checkout", "-q", "--detach")
    _git(ci, "branch", "-D", "main")
    assert mod.main(["--write", "--source", sha, "--repo", str(ci)]) == 0


def test_origin_main_ahead_of_stale_local_main(repo: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """origin/main 이 로컬 main 보다 앞선(fetch 만 한) 체크아웃 — 새 원본은 origin/main 으로 통과한다."""
    ci = _clone_like_ci(repo, tmp_path_factory.mktemp("ci") / "co")
    (repo / "plugins/common/rules/r.md").write_text("---\ntier: core\n---\nnext\n")
    newer = _commit_all(repo, "next")
    _git(ci, "fetch", "-q", "origin")
    assert _git(ci, "rev-parse", "refs/heads/main") != newer
    assert mod.main(["--write", "--source", newer, "--repo", str(ci)]) == 0


def test_local_main_without_origin(repo: Path) -> None:
    """origin/main 을 아직 fetch 하지 않은(원격 없음) 로컬 — 로컬 main 의 조상이면 통과한다."""
    assert _git(repo, "remote") == ""
    older = _git(repo, "rev-parse", "HEAD")
    (repo / "plugins/common/rules/r.md").write_text("---\ntier: core\n---\nnext\n")
    _commit_all(repo, "next")
    assert mod.main(["--write", "--source", older, "--repo", str(repo)]) == 0
