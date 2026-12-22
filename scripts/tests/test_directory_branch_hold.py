"""CI `directory-branch` 작업의 보류 스위치(`DIRECTORY_HOLD` 저장소 변수).

실제 `validate.yml` 의 셸 블록을 꺼내 가짜 `git`·`python3` 로 돌린다 — 워크플로 사본을 검사하면
본문이 바뀌어도 초록으로 남는다. 보류 중에는 `directory` 를 만들지도 push 하지도 않고, 보류 사실이
경고 주석으로 보여야 한다(조용히 건너뛰면 디렉토리 사용자만 낡은 버전에 남는 것을 아무도 모른다).
"""

from __future__ import annotations

import os
import subprocess
import textwrap
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "validate.yml"
STEP = "      - name: Update directory branch\n"


def _step() -> str:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert text.count(STEP) == 1
    lines = text.split(STEP, 1)[1].splitlines(keepends=True)
    body = []
    for line in lines:
        if line.strip() and not line.startswith("        "):
            break
        body.append(line)
    return "".join(body)


def _run(tmp_path: Path, hold: str) -> tuple[subprocess.CompletedProcess[str], str]:
    script = textwrap.dedent(_step().split("        run: |\n", 1)[1])
    calls = tmp_path / "calls"
    calls.write_text("", encoding="utf-8")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    for name in ("git", "python3"):
        tool = fake_bin / name
        tool.write_text(f'#!/bin/sh\necho "{name} $*" >> "$CALLS"\n', encoding="utf-8")
        tool.chmod(0o755)
    result = subprocess.run(
        ["bash", "-c", script],
        cwd=tmp_path,
        env={
            "PATH": f"{fake_bin}{os.pathsep}/usr/bin{os.pathsep}/bin",
            "CALLS": str(calls),
            "GITHUB_SHA": "0" * 40,
            "DIRECTORY_HOLD": hold,
        },
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    return result, calls.read_text(encoding="utf-8")


def test_hold_variable_is_wired_into_the_step():
    assert "DIRECTORY_HOLD: ${{ vars.DIRECTORY_HOLD }}\n" in _step()


@pytest.mark.parametrize("hold", ["true", "1", "false", "review pending"])
def test_any_non_empty_hold_skips_build_and_push_visibly(tmp_path, hold):
    """값의 뜻을 풀이하지 않는다 — 오타가 push 로 이어지는 쪽이 더 나쁘다."""
    result, calls = _run(tmp_path, hold)
    assert result.returncode == 0, result.stderr
    assert calls == ""
    assert "::warning" in result.stdout
    assert "DIRECTORY_HOLD" in result.stdout


def test_without_hold_the_branch_is_built_then_pushed(tmp_path):
    result, calls = _run(tmp_path, "")
    assert result.returncode == 0, result.stderr
    assert "::warning" not in result.stdout
    build = calls.index("python3 scripts/build-directory-branch.py --write")
    push = calls.index("git push origin refs/heads/directory:refs/heads/directory")
    assert build < push
