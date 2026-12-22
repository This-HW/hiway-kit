#!/usr/bin/env python3
"""check_doc_status.py — 문서 지위 표기와, 살아있는 문서의 낡은 토큰·깨진 표.

`verify-done.sh §28` 과 CI 가 **같은 스크립트**를 호출한다(F-023).

## 검사 조건 (한 문장)

**① 추적 중인 모든 `docs/**/*.md` 의 frontmatter 가 `status`·`as_of`(·`superseded_by`) 스키마를
어기면 fail, ② `status: current` 인 `docs/` 문서와 `docs/` 밖의 살아있는 문서(제외 아래)에
금지 토큰이 있거나 GFM 표의 열 수가 헤더와 다른 행이 있으면 fail.** 분기가 없다 — 항상 돈다
(`docs/conventions/warning-signal.md` §검토 절차 4).

## 왜 있는가

감사(`docs/specs/2026-10-05-audit-remediation/audit/B-docs.md`)가 낸 P0 급 사실 오류 9건의 공통
원인 첫째가 **시점 고정 문서에 지위 표기가 없는 것**이었다 — 4.0.0 에서 Work 시스템을 걷어냈는데
`docs/` 곳곳이 `docs/works`·`work.sh`·`W-0xx` 를 현재형으로 말했고, 독자는 그 문서가 *그때의
기록* 인지 *지금의 안내* 인지 가릴 수 없었다. 표 열 수 불일치는 렌더에서 조용히 잘리는 셀이다.

## 지위 스키마 (스펙 D0-2)

| 필드 | 값 |
| --- | --- |
| `status` | 문서: `current` · `historical` · `proposal` · `superseded` / 계획 파일: `current` · `proposal` · `done`(아래) |
| `as_of` | `YYYY-MM-DD` — 그 지위가 확인된 날 |
| `superseded_by` | `status: superseded` 일 때 필수 — 대체 문서의 **레포 상대 경로**(추적 파일이어야 한다). 키가 있으면 지위와 관계없이 같은 검사를 받는다(빈 값도 red) |

`historical`·`superseded` 문서는 ②(금지 토큰·표)와 `check_doc_refs.py` 에서 **제외**한다. 시점 고정
기록은 그때의 이름·경로를 쓰는 것이 정확하다. 본문에 지위를 한 줄로 반복하지 않는다 — 필드가 SSOT 다.
§27·§28 은 **같은 최상위 `status` 파싱 결과**(`doc_status()`)와 같은 제외 판정(`frozen_document()`)을 쓴다.

## 계획 파일 — 킷 계획 규약과의 접점

킷의 SessionStart 훅과 `verify-done.sh §8` 은 `docs/plans/*/plan.md` 를 계획으로 읽고, 그중 `status: done`
**만** 끝난 계획으로 본다(`plugins/common/skills/plan-task/references/plan-format.md`). 다른 값은 전부 영원히
활성이다 — 끝난 계획이 매 세션 주입되는 소음이다(`warning-signal.md` §1). 그래서 훅이 읽는 계획 파일에는:

- **값을 `current` · `proposal` · `done` 으로 좁힌다.** `historical`·`superseded` 는 red 다 — 끝났거나 대체된
  계획은 `done`(+ `superseded_by`)이다. `planning`·`in-progress` 도 받지 않는다 — 진행 중 계획은 `current`.
- **`done` 은 `docs/plans/<YYYY-MM-DD>-<slug>/plan.md`(날짜 실재)에서만** 받고 `historical` 처럼 시점 고정
  문서로 다룬다. 날짜 없는 `docs/plans/<이름>/plan.md` 는 훅이 계획으로 읽지만 `done` 을 받을 수 없어 **영원히
  활성**이다 — 날짜-slug 디렉토리로 옮겨라.
- **`status` 를 두 파서가 다르게 읽을 수 있는 표기는 red 다** — 키 중복, 들여쓴 `status:`(훅은 들여쓰기를
  무시하고 평면화한다), 한 단어·짝 맞는 따옴표가 아닌 값, 그 밖에 **훅의 파서를 그대로 불러** 읽은 값이 이 검사의
  값과 다른 경우. 그래서 이 검사가 `done` 으로 받은 계획은 훅도 끝난 계획으로 본다.
- **`done` 계획의 `checklist.json` 은 전 항목 pass 여야 한다** — `checklist.py status` 를 그대로 돌린다. §8 은
  done 계획의 checklist 를 과거 기록으로 보고 건너뛰므로(킷 설계), 이 레포에서 status 한 줄로 미완 checklist 를
  통과시키지 못하게 여기서 막는다(CI 에도 걸린다).

## ② 의 대상 — 제외를 나열한다 (`warning-signal.md` §검토 절차 5)

`docs/` 밖의 마크다운(README·CLAUDE.md·플러그인 문서·스킬·에이전트)은 지위 필드가 없지만 **살아있는
문서**이므로 current 로 본다. 빠지는 것은 정당화된 아래뿐이다.

- `CHANGELOG.md` — 옛 이름이 사실로서 적힌다.
- `AGENTS.md`·`GEMINI.md` — 생성물이다. 원본(`rules/`·`docs/conventions/`)이 검사 대상이고 드리프트는
  `verify-done.sh §11` 이 잡는다 — 여기서 또 걸면 같은 결함을 두 번 보고한다.
- `evals/scenarios/` — 의도적으로 틀린 코드를 담은 픽스처다.
- 구 플러그인 이름 토큰만: `packaging/name-targets.json` 의 `oldNameScanExclude` 에 걸리는 파일
  (구 이름이 사실로서 등장해야 하는 곳 — `check_old_names.py` 와 **같은 정책 파일**이 소유한다).
- 줄 단위: 그 줄에 `doc-status-ok` 가 있으면 건너뛴다(`old-name-ok` 와 같은 관례).

## 표 열 수 — GFM 규칙 그대로

헤더 행·구분 행(`|---|---|`)의 셀 수가 같아야 표고, 이후 행의 셀 수가 다르면 fail 이다.
GFM 은 이스케이프(`\\|`)하지 않은 `|` 를 **코드 스팬 안에서도** 셀 구분자로 센다 — 그래서
`` `a|b` `` 는 열이 하나 늘어난다(렌더는 초과 셀을 조용히 버린다). 펜스 코드블록 안은 표가 아니다.

## `superseded_by` 는 경로를 만든다 — 봉쇄한다

`docs/conventions/path-containment.md`: 문서에서 읽은 값으로 경로를 만드는 코드는 그 값을 검증해야
한다. 여기서는 파일을 열지 않고 **추적 파일 집합과 대조**한다 — 값을 한 번 정규화(`posixpath.normpath`)해
쓰고, 절대경로·`..` 탈출·빈 값은 red 다. 파일시스템을 다시 resolve 하지 않으므로 검사와 사용 사이
틈(TOCTOU)이 없다.

## red 메시지

고치는 법을 한 줄로 적는다(`C-M3`). 낡은 토큰은 *현재 대응물로 고치거나, 시점 고정 기록이면
`status: historical`* 을 달라고 안내한다.
"""

from __future__ import annotations

import datetime
import functools
import importlib.util
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from typing import Callable

from git_tracked import SkipTally, tracked_files

REPO_ROOT = Path(__file__).resolve().parent.parent
NAME_POLICY = REPO_ROOT / "packaging" / "name-targets.json"
LABEL = "check-doc-status"
LINE_OPT_OUT = "doc-status-ok"
#: 킷 코드는 **이 스크립트 옆의** 체크아웃에서 읽는다 — 테스트가 `REPO_ROOT` 를 임시 레포로 바꿔도 실물을 쓴다.
_KIT_ROOT = Path(__file__).resolve().parent.parent / "plugins" / "common"
#: 킷 SessionStart 훅 — 계획 status 를 훅과 같은 코드로 읽으려고 그 파서를 불러 쓴다(§8 과 같은 방식).
SESSION_START = _KIT_ROOT / "hooks" / "session-start.py"
#: `checklist.py status` — done 계획의 checklist 판정을 §8 과 같은 helper 로 낸다.
CHECKLIST_HELPER = _KIT_ROOT / "tools" / "checklist.py"
CHECKLIST_TIMEOUT_S = 60

STATUSES = ("current", "historical", "proposal", "superseded")
#: 지위 때문에 ②(금지 토큰·표)에서 빠지는 값 — check_doc_refs.py 도 `frozen_document()` 로 같은 판정을 쓴다.
SKIPPED_STATUSES = frozenset({"historical", "superseded"})
#: 킷 계획 규약의 끝난 계획(`session-start.py` 의 `_PLAN_DONE_STATUS`) — 계획 파일에서만 받는다.
PLAN_DONE_STATUS = "done"
#: 훅이 읽는 계획 파일이 쓸 수 있는 값. done 은 날짜 있는 계획 파일에서만(`allowed_statuses()`).
PLAN_STATUSES = ("current", "proposal", PLAN_DONE_STATUS)
#: 킷 훅이 계획으로 읽는 파일 — `docs/plans/*/plan.md`(디렉토리 이름 무관).
HOOK_PLAN_RE = re.compile(r"docs/plans/[^/]+/plan\.md", re.ASCII)
#: 킷 계획 규약의 계획 파일 경로. 날짜가 실재하는지는 `is_plan_file()` 이 따로 본다.
PLAN_FILE_RE = re.compile(r"docs/plans/(\d{4}-\d{2}-\d{2})-[^/]+/plan\.md", re.ASCII)
#: 계획의 `status:` 값 표기 — 한 단어, 또는 짝 맞는 따옴표 하나로 감싼 한 단어. 그 밖은 파서마다 갈린다
#: (예: `""done""` 은 이 검사의 strip 으로는 done, 훅의 따옴표 처리로는 빈 값).
PLAN_STATUS_VALUE_RE = re.compile(
    r"[a-z][a-z-]*|\"[a-z][a-z-]*\"|'[a-z][a-z-]*'", re.ASCII
)

#: ② 에서 빠지는 파일 — 정당화된 것만(위 독스트링).
EXCLUDE_FILES = frozenset({"CHANGELOG.md", "AGENTS.md", "GEMINI.md"})
EXCLUDE_PREFIXES = ("evals/scenarios/",)

#: 금지 토큰 — 4.0.0(Work 제거)·5.2.0(`tools/` 분리)·5.3.0(에이전트 평탄화) 이후 **현재형으로 쓰면 틀리는**
#: 이름이다. (정규식, 가리키는 것, 고치는 법)
FORBIDDEN: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (
        re.compile(r"agents/(?:dev|meta|planning)/"),
        "5.3.0 에서 평탄화된 `agents/<분류>/` 경로",
        "`plugins/common/agents/<name>.md` 로 고쳐라",
    ),
    (
        re.compile(r"hooks/(?:checklist|feedback_ledger|export_harness)\b"),
        "5.2.0 에서 `tools/` 로 옮긴 스크립트 경로",
        "`plugins/common/tools/<name>.py` 로 고쳐라",
    ),
    (
        re.compile(r"docs/works\b"),
        "4.0.0 에서 제거된 Work 시스템 경로",
        "계획은 `docs/plans/<날짜>-<slug>/plan.md`, 이 레포 산출물은 `docs/specs/<날짜>-<주제>/` 다",
    ),
    (
        re.compile(r"\bwork\.sh\b"),
        "4.0.0 에서 제거된 Work 스크립트",
        "문장을 지우거나 plan-task 스킬 절차로 바꿔라",
    ),
    (
        re.compile(r"\bW-0\d\d\b"),
        "4.0.0 에서 제거된 Work ID",
        "스펙 경로(`docs/specs/<날짜>-<주제>/`)로 바꾸거나, 시점 고정 기록이면 `status: historical`",
    ),
)
OLD_NAME_WHAT = "개명 전 플러그인 이름"
OLD_NAME_FIX = "현재 이름으로 고치거나, 사실로서 인용하는 기록이면 `status: historical`"

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
FIELD_RE = re.compile(r"^([A-Za-z_][\w-]*):[ \t]*(.*?)[ \t]*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
DELIM_CELL_RE = re.compile(r"^:?-+:?$")
UNESCAPED_PIPE_RE = re.compile(r"(?<!\\)\|")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """최상위 `key: value` 만 읽는다(지위 스키마는 평면이다). 없으면 None."""
    fm = FRONTMATTER_RE.match(text)
    if fm is None:
        return None
    fields: dict[str, str] = {}
    for line in fm.group(1).splitlines():
        m = FIELD_RE.match(line)
        if m:
            fields[m.group(1)] = m.group(2).strip("\"'")
    return fields


def doc_status(text: str) -> str | None:
    """§27·§28 이 함께 쓰는 최상위 `status` — `parse_frontmatter()` 의 값(같은 키면 마지막). 없으면 None."""
    fields = parse_frontmatter(text)
    return None if fields is None else fields.get("status")


def is_hook_plan(rel: str) -> bool:
    """킷 훅이 계획으로 읽는 파일인가 — `docs/plans/*/plan.md`(디렉토리 이름에 날짜가 없어도)."""
    return HOOK_PLAN_RE.fullmatch(rel) is not None


def is_plan_file(rel: str) -> bool:
    """`rel`(레포 상대 POSIX 경로)이 킷 계획 규약의 `docs/plans/<YYYY-MM-DD>-<slug>/plan.md` 인가."""
    m = PLAN_FILE_RE.fullmatch(rel)
    if m is None:
        return False
    try:
        datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return False
    return True


def allowed_statuses(rel: str) -> tuple[str, ...]:
    """그 파일이 쓸 수 있는 `status` 값.

    훅이 읽는 계획 파일은 `current | proposal | done` — 훅은 done 이 아니면 전부 활성으로 보므로
    `historical`·`superseded` 는 끝난 계획을 영원히 활성으로 남긴다. done 은 날짜 있는 계획 파일에서만.
    """
    if is_plan_file(rel):
        return PLAN_STATUSES
    if is_hook_plan(rel):
        return tuple(s for s in PLAN_STATUSES if s != PLAN_DONE_STATUS)
    return STATUSES


def is_frozen(rel: str, status: str | None) -> bool:
    """값만으로 본 시점 고정 여부 — 실제 제외 판정은 표기까지 보는 `frozen_document()` 를 써라.

    계획 파일은 `done` 만 시점 고정이다(그 밖의 값은 스키마 위반이거나 활성). 계획 파일 밖의 `done` 은
    시점 고정이 아니다 — 스키마 위반(①)으로 red 이고, 다른 검사에서 조용히 빠지지도 않는다.
    """
    if is_hook_plan(rel):
        return status == PLAN_DONE_STATUS and is_plan_file(rel)
    return status in SKIPPED_STATUSES


@functools.lru_cache(maxsize=1)
def _hook_parse_frontmatter() -> Callable[[Path], dict]:
    """킷 SessionStart 훅의 `parse_frontmatter` — 훅 코드를 그대로 불러 같은 판정을 보장한다.

    훅 모듈은 import 시 `sys.path` 에 자기 디렉토리를 넣는다 — 이 프로세스의 import 를 오염시키지 않게
    되돌린다. 실패하면 예외가 그대로 올라간다(호출자가 fail-closed 로 red 를 낸다).
    """
    saved = list(sys.path)
    try:
        spec = importlib.util.spec_from_file_location(
            "_kit_session_start", SESSION_START
        )
        if spec is None or spec.loader is None:
            raise ImportError(f"{SESSION_START} 를 모듈로 읽지 못했다")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = saved
    return mod.parse_frontmatter


def plan_status_problems(text: str, path: Path) -> list[str]:
    """훅이 읽는 계획 파일에서 `status` 를 이 검사와 훅이 **다르게 읽을 수 있는** 표기 — red 사유.

    `path` 는 훅 파서가 읽을 실제 파일이다(`text` 와 같은 파일). frontmatter 자체가 없으면 ① 이 이미 red 다.
    """
    fm = FRONTMATTER_RE.match(text)
    if fm is None:
        return []
    out: list[str] = []
    status_lines: list[tuple[str, str]] = []
    # 키 판정은 훅과 같다 — 들여쓰기·콜론 앞 공백을 무시하고 첫 `:` 앞을 키로 본다
    for line in fm.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip() == "status":
            status_lines.append((line, value.strip()))
    if len(status_lines) > 1:
        out.append(
            f"`status` 키가 {len(status_lines)}번 나온다(들여쓴 키 포함) — 최상위 `status:` 한 줄만 둬라. "
            "레포 검사와 킷 훅이 서로 다른 줄을 읽을 수 있다"
        )
    for line, value in status_lines:
        if line[:1].isspace() or line.split(":", 1)[0] != "status":
            out.append(
                f"`{line.strip()}` — 킷 훅은 들여쓰기·콜론 앞 공백을 무시하고 이것도 status 로 읽는다. "
                "최상위 `status:` 로 고치거나 다른 키 이름을 써라"
            )
        elif value and not PLAN_STATUS_VALUE_RE.fullmatch(value):
            out.append(
                f"`status:` 값 `{value}` 의 표기가 모호하다 — 따옴표 없이 `status: done` 처럼 한 단어로 써라"
                "(짝 맞는 따옴표 하나는 된다)"
            )
    ours = doc_status(text)
    try:
        hook = _hook_parse_frontmatter()(path).get("status")
    except Exception as err:  # noqa: BLE001 — 훅을 대조할 수 없으면 받지 않는다
        out.append(
            f"킷 훅 파서로 이 계획을 읽지 못했다({type(err).__name__}: {err}) — status 를 훅과 대조할 수 없다(fail-closed)"
        )
        return out
    if hook != ours:
        out.append(
            f"킷 훅은 이 계획의 status 를 {hook!r} 로, 레포 검사는 {ours!r} 로 읽는다 — frontmatter 를 "
            "`---` 줄로 열고 닫는 평범한 `key: value` 줄로만 써라"
        )
    return out


def frozen_document(rel: str, text: str, path: Path) -> bool:
    """§27·§28 의 공통 제외 판정 — 같은 최상위 status 에, 계획 파일이면 모호한 표기가 없어야 한다.

    모호한 계획은 제외하지 않는다(fail-closed) — 훅이 활성으로 보는 계획의 깨진 참조가 지위 때문에 통과하면
    안 된다.
    """
    if not is_frozen(rel, doc_status(text)):
        return False
    return not (is_hook_plan(rel) and plan_status_problems(text, path))


def checklist_problems(plan_dir: Path) -> list[str]:
    """done 계획의 `checklist.json` — `checklist.py status` 를 그대로 돌린다(0=전부 pass, 1=미완·손상, 3=부재).

    §8 이 활성 계획에 거는 판정과 같은 helper·같은 해석이다. 파일이 없으면(심링크가 끊긴 경우 포함 — helper 가
    3 을 낸다) 검사할 것이 없다.
    """
    if not os.path.lexists(plan_dir / "checklist.json"):
        return []
    if not CHECKLIST_HELPER.is_file():
        return [
            f"checklist.json 이 있는데 helper({CHECKLIST_HELPER.name})가 없다 — 검증할 수 없다(fail-closed)"
        ]
    try:
        r = subprocess.run(
            [sys.executable, str(CHECKLIST_HELPER), "status", str(plan_dir)],
            capture_output=True,
            text=True,
            timeout=CHECKLIST_TIMEOUT_S,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        return [
            f"checklist 판정을 실행하지 못했다({err}) — 검증할 수 없다(fail-closed)"
        ]
    if r.returncode in (0, 3):
        return []
    detail = " ".join(r.stderr.split()) or f"rc {r.returncode}"
    return [
        f"`status: done` 인데 checklist 가 전부 pass 가 아니다({detail}) — 남은 항목을 "
        "`checklist.py complete` 로 통과시키거나, 끝나지 않았으면 status 를 current 로 되돌려라"
    ]


def schema_problems(
    fields: dict[str, str] | None, tracked: set[str], *, rel: str
) -> list[str]:
    """D0-2 스키마 위반 사유. 비었으면 통과. `rel` 은 계획 파일의 값 집합을 가르는 데 쓴다."""
    if fields is None:
        return [
            "frontmatter 가 없다 — 맨 위에 `---` / `status: current` / `as_of: YYYY-MM-DD` / `---` 를 달아라"
        ]
    out: list[str] = []
    status = fields.get("status")
    allowed = allowed_statuses(rel)
    plan = is_hook_plan(rel)
    if status is None:
        hint = "(진행 중 계획은 current)" if plan else "(시점 고정 기록이면 historical)"
        out.append(f"`status` 가 없다 — {' | '.join(allowed)} 중 하나를 달아라{hint}")
    elif status == PLAN_DONE_STATUS and status not in allowed and plan:
        out.append(
            f"`status: {PLAN_DONE_STATUS}` 는 날짜 있는 계획 파일(`docs/plans/<YYYY-MM-DD>-<slug>/plan.md`)에서만 "
            "받는다 — 날짜 없는 계획 디렉토리는 done 을 받지 못해 킷 훅에서 영원히 활성이다. 날짜-slug 로 옮겨라"
        )
    elif status == PLAN_DONE_STATUS and status not in allowed:
        out.append(
            f"`status: {PLAN_DONE_STATUS}` 는 계획 파일(`docs/plans/<YYYY-MM-DD>-<slug>/plan.md`)에서만 "
            f"받는다 — 문서는 {' | '.join(STATUSES)} 중 하나(끝난 기록이면 historical)"
        )
    elif plan and status in SKIPPED_STATUSES:
        out.append(
            f"`status: {status}` 는 계획 파일에서 받지 않는다 — 끝났거나 대체된 계획은 `done`"
            "(+ `superseded_by`) — 그 밖의 값은 킷 훅에서 계속 활성"
        )
    elif status not in allowed:
        hint = " (진행 중 계획은 current)" if plan else ""
        out.append(
            f"`status: {status}` 는 스키마 밖이다 — {' | '.join(allowed)} 중 하나{hint}"
        )
    as_of = fields.get("as_of")
    if as_of is None:
        out.append(
            "`as_of` 가 없다 — 그 지위를 확인한 날을 `as_of: YYYY-MM-DD` 로 달아라"
        )
    else:
        try:
            datetime.date.fromisoformat(as_of)
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", as_of):
                raise ValueError(as_of)
        except ValueError:
            out.append(f"`as_of: {as_of}` 가 `YYYY-MM-DD` 날짜가 아니다")
    if status == "superseded" or "superseded_by" in fields:
        # 키가 있으면 값을 본다 — superseded 가 아닌 지위(예: 대체된 뒤 done 으로 닫은 계획)에 남은 값도
        # 경로다. 빈 값도 red 다(가리키는 곳이 없는 포인터).
        out.extend(_superseded_by_problems(fields.get("superseded_by"), tracked))
    return out


def _superseded_by_problems(value: str | None, tracked: set[str]) -> list[str]:
    if value is None:
        return [
            "`status: superseded` 인데 `superseded_by` 가 없다 — 대체 문서의 레포 상대 경로를 달아라"
        ]
    if not value:
        return [
            "`superseded_by` 가 비었다 — 대체 문서의 레포 상대 경로를 달거나, 대체 문서가 없으면 키를 지워라"
            "(`status: superseded` 면 필수)"
        ]
    norm = posixpath.normpath(value)
    if posixpath.isabs(value) or norm == ".." or norm.startswith("../") or norm == ".":
        return [
            f"`superseded_by: {value}` 가 레포 밖을 가리킨다 — 레포 상대 경로여야 한다"
        ]
    if norm not in tracked:
        return [
            f"`superseded_by: {value}` 가 추적 파일이 아니다 — 대체 문서의 실제 경로로 고쳐라"
        ]
    return []


def split_cells(row: str) -> list[str]:
    """GFM 셀 분할 — 이스케이프하지 않은 `|` 는 코드 스팬 안에서도 구분자다."""
    body = row.strip()
    body = body.removeprefix("|")
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return UNESCAPED_PIPE_RE.split(body)


def is_delimiter_row(row: str) -> bool:
    if "|" not in row and "-" not in row:
        return False
    cells = [c.strip() for c in split_cells(row)]
    return bool(cells) and all(DELIM_CELL_RE.match(c) for c in cells)


def table_problems(text: str) -> list[tuple[int, str]]:
    """(줄, 사유) — 헤더와 열 수가 다른 표 행. 펜스·frontmatter 안은 보지 않는다."""
    fm = FRONTMATTER_RE.match(text)
    skip = text[: fm.end()].count("\n") if fm else 0
    lines = text.splitlines()
    out: list[tuple[int, str]] = []
    in_fence = False
    i = skip
    while i < len(lines):
        line = lines[i]
        if FENCE_RE.match(line):
            in_fence = not in_fence
            i += 1
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if (
            not in_fence
            and "|" in line
            and "|" in nxt
            and is_delimiter_row(nxt)
            and LINE_OPT_OUT not in line
        ):
            width = len(split_cells(line))
            if len(split_cells(nxt)) == width:
                j = i + 2
                while j < len(lines) and "|" in lines[j] and lines[j].strip():
                    n = len(split_cells(lines[j]))
                    if n != width and LINE_OPT_OUT not in lines[j]:
                        out.append(
                            (
                                j + 1,
                                f"표 행의 열이 {n}개인데 헤더는 {width}개다 — 셀 안의 `|` 는 `\\|` 로 "
                                "이스케이프하라(코드 스팬 안에서도 구분자로 센다)",
                            )
                        )
                    j += 1
                i = j
                continue
        i += 1
    return out


def token_problems(
    text: str, check_old_names: bool, old_names: list[str]
) -> list[tuple[int, str, str]]:
    """(줄, 설명, 고치는 법) — 금지 토큰이 든 줄. frontmatter 는 보지 않는다(지위 필드는 메타데이터다)."""
    fm = FRONTMATTER_RE.match(text)
    skip = text[: fm.end()].count("\n") if fm else 0
    out: list[tuple[int, str, str]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if lineno <= skip or LINE_OPT_OUT in line:
            continue
        for pat, what, fix in FORBIDDEN:
            m = pat.search(line)
            if m:
                out.append((lineno, f"`{m.group(0)}` — {what}", fix))
        if check_old_names:
            for name in old_names:
                if name in line:
                    out.append((lineno, f"`{name}` — {OLD_NAME_WHAT}", OLD_NAME_FIX))
                    break
    return out


def load_old_name_policy() -> tuple[list[str], tuple[str, ...]]:
    """(구 이름 목록, 구 이름 검사 제외 접두사). 정책을 못 읽으면 exit 1(green 위장 금지)."""
    try:
        policy = json.loads(NAME_POLICY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        print(f"[{LABEL}] ✗ 이름 정책을 읽지 못했다: {NAME_POLICY} ({err})")
        raise SystemExit(1) from err
    names = [
        n for n in policy.get("previousNames", []) if isinstance(n, str) and n.strip()
    ]
    if not names:
        print(
            f"[{LABEL}] ✗ previousNames 가 비었다 — 구 이름 검사가 영원히 아무것도 못 잡는다"
        )
        raise SystemExit(1)
    exclude = tuple(
        x for x in policy.get("oldNameScanExclude", []) if isinstance(x, str)
    )
    return names, exclude


def main() -> int:
    files = tracked_files(REPO_ROOT, label=LABEL)
    tracked = set(files)
    mds = [f for f in files if f.endswith(".md")]
    if not mds:
        print(f"[{LABEL}] ✗ 추적 중인 마크다운이 0개다 — 파일 선택 경로의 결함이다")
        return 1
    old_names, old_exclude = load_old_name_policy()
    skipped = SkipTally(LABEL)
    schema_bad: list[tuple[str, list[str]]] = []
    content_bad: list[tuple[str, int, str, str]] = []
    n_docs = n_scanned = n_status_skipped = 0
    for rel in mds:
        in_docs = rel.startswith("docs/")
        if not in_docs and (rel in EXCLUDE_FILES or rel.startswith(EXCLUDE_PREFIXES)):
            continue
        skipped.attempted += 1
        try:
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        except OSError as err:
            skipped.add(rel, "읽기실패", str(err))
            continue
        except UnicodeDecodeError:
            skipped.add(rel, "비-UTF-8", "문서가 아니다")
            continue
        fields = parse_frontmatter(text)
        path = REPO_ROOT / rel
        if in_docs:
            n_docs += 1
            problems = schema_problems(fields, tracked, rel=rel)
            if is_hook_plan(rel):
                problems += plan_status_problems(text, path)
                if doc_status(text) == PLAN_DONE_STATUS:
                    problems += checklist_problems(path.parent)
            if problems:
                schema_bad.append((rel, problems))
        if rel in EXCLUDE_FILES or rel.startswith(EXCLUDE_PREFIXES):
            continue
        if frozen_document(rel, text, path):
            n_status_skipped += 1
            continue
        if in_docs and (fields is None or fields.get("status") != "current"):
            # proposal 이거나 스키마 위반(이미 ① 에서 red) — 지위가 current 로 확정된 것만 ② 를 건다
            continue
        n_scanned += 1
        skip_old = rel.startswith(old_exclude)
        for lineno, what, fix in token_problems(text, not skip_old, old_names):
            content_bad.append((rel, lineno, what, fix))
        for lineno, why in table_problems(text):
            content_bad.append((rel, lineno, why, "표 행의 셀 수를 헤더에 맞춰라"))
    rc = skipped.report(frozenset({"비-UTF-8"}))
    if schema_bad:
        print(
            f"[{LABEL}] ✗ 문서 지위 스키마 위반 {len(schema_bad)}개 파일 — `docs/` 문서 {n_docs}개 중"
        )
        for rel, problems in schema_bad:
            print(f"    {rel}")
            for p in problems:
                print(f"        → {p}")
        rc = 1
    if content_bad:
        print(f"[{LABEL}] ✗ 살아있는 문서의 낡은 토큰·깨진 표 {len(content_bad)}건")
        for rel, lineno, what, fix in content_bad:
            print(f"    {rel}:{lineno}  {what}")
            print(f"        → {fix}")
        rc = 1
    if rc == 0:
        print(
            f"[{LABEL}] ✓ 지위 스키마 {n_docs}개 · 토큰·표 {n_scanned}개 검사 "
            f"({n_status_skipped}개는 지위로 제외)"
        )
    return rc


if __name__ == "__main__":
    sys.exit(main())
