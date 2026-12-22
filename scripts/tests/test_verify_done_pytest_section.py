"""verify-done.sh §4 가 pytest 실패 시 **무엇이 실패했는지** 보여 주는가.

전체 게이트는 한 번에 십수 분이 걸리고 `$TMPD` 는 종료 때 지워진다. 실패 이름을
인쇄하지 않으면 간헐 실패의 근거가 게이트 종료와 함께 사라진다(warning-signal §측정 2).

§4 의 pytest 실행·판정 블록을 **원문 그대로 추출**해 스텁 인터프리터로 실행한다
(§8 테스트와 같은 방식) — 게이트 전체를 돌리지 않으면서 실제 분기 코드를 검사한다.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
GATE = REPO_ROOT / "scripts" / "verify-done.sh"

# `"$PYTEST_PY" -m pytest >"$TMPD/pytest"` 부터 그 판정 if 의 닫는 `  fi` 까지.
_BLOCK_RE = re.compile(
    r'^  "\$PYTEST_PY" -m pytest >"\$TMPD/pytest".*?^  fi$', re.DOTALL | re.MULTILINE
)

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="POSIX shell 전용")

FAILED_OUTPUT = """\
..F.E
=================================== FAILURES ===================================
____________________________ test_alpha ____________________________
E   AssertionError: boom
=========================== short test summary info ============================
FAILED tests/hooks/test_a.py::test_alpha - AssertionError: boom
ERROR tests/hooks/test_b.py::test_beta - ProcessLookupError: [Errno 3] No such process
1 failed, 3 passed, 1 error in 0.42s
"""


def _section_4() -> str:
    m = _BLOCK_RE.search(GATE.read_text(encoding="utf-8"))
    assert m, "§4 pytest 블록을 찾지 못했다 — 게이트 구조가 바뀌었다(테스트를 갱신하라)"
    return m.group(0)


def _run(tmp_path: Path, output: str, rc: int) -> str:
    out_file = tmp_path / "canned.txt"
    out_file.write_text(output, encoding="utf-8")
    stub = tmp_path / "stub-python"
    stub.write_text(f'#!/bin/sh\ncat "{out_file}"\nexit {rc}\n', encoding="utf-8")
    stub.chmod(0o755)
    tmpd = tmp_path / "tmpd"
    tmpd.mkdir()
    logs = tmp_path / "logs"
    logs.mkdir()
    script = tmp_path / "run.sh"
    script.write_text(
        'green() { printf "GREEN %s\\n" "$1"; }\n'
        'red()   { printf "RED %s\\n" "$1"; }\n'
        f'TMPD="{tmpd}"\nPYTEST_PY="{stub}"\nTMPDIR="{logs}"\n' + _section_4() + "\n",
        encoding="utf-8",
    )
    r = subprocess.run(
        ["bash", str(script)], capture_output=True, text=True, timeout=30, check=False
    )
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_failure_prints_failed_tests_and_summary(tmp_path):
    out = _run(tmp_path, FAILED_OUTPUT, 1)
    assert "RED pytest failed" in out
    assert "FAILED tests/hooks/test_a.py::test_alpha - AssertionError: boom" in out
    assert "ERROR tests/hooks/test_b.py::test_beta" in out
    assert "1 failed, 3 passed, 1 error in 0.42s" in out


def test_failure_keeps_full_log_outside_the_run_tmpdir(tmp_path):
    out = _run(tmp_path, FAILED_OUTPUT, 1)
    m = re.search(r"전체 출력: (\S+)", out)
    assert m, out
    kept = Path(m.group(1))
    assert kept.parent == tmp_path / "logs"
    assert kept.read_text(encoding="utf-8") == FAILED_OUTPUT


def test_failure_listing_is_bounded(tmp_path):
    many = (
        "".join(f"FAILED t.py::test_{i} - x\n" for i in range(50)) + "50 failed in 1s\n"
    )
    out = _run(tmp_path, many, 1)
    assert "FAILED t.py::test_0 - x" in out
    assert "FAILED t.py::test_49 - x" not in out
    assert "50 failed in 1s" in out


def test_pass_stays_one_green_line(tmp_path):
    out = _run(tmp_path, "....\n4 passed in 0.10s\n", 0)
    assert out.strip() == "GREEN pytest: 4 passed (pytest.ini testpaths)"
