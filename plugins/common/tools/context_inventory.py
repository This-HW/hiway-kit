#!/usr/bin/env python3
"""context_inventory.py — 프로젝트 안의 에이전트 컨텍스트 파일 재고(읽기 전용, JSON).

`context-audit` 스킬의 1단계(재고)를 결정론적으로 돕는다. 스킬은 이 도구 없이도 동작한다
(디렉토리판에는 `tools/` 가 없다) — 도구는 같은 탐색을 손으로 하는 대신 쓰는 지름길이다.

## 무엇을 보고 무엇을 보지 않는가

- 보는 것: `--root`(기본: 현재 디렉토리) **안**에서 카탈로그(`CATALOG`) 이름과 맞는 지침 파일·규칙·스킬·
  에이전트 정의, Antigravity 플러그인 `rules/`, 프로젝트 설정 파일의 **키 이름**. 크기·줄 수·문자 수와
  하네스별 로드 조건·상한 대비 상태, Claude Code `@import` 한 단계의 크기.
- 보지 않는 것: 루트 밖(전역 설정·홈·플러그인 캐시) — `not_inspected` 에 위치 이름만 적는다.
  자격 증명류(`.env*`·`*.env`·`.yarnrc*`·키·인증서·`auth.json`·`credentials*`·DB·`vault/`·`memories/`)는 열지 않고 이름도
  출력하지 않는다 — 허용된 이름의 심링크가 그런 파일을 가리켜도 마찬가지다. 설정 파일의 **값**은 출력하지
  않는다(키 이름·MCP 서버 이름·훅 이벤트 이름만). 지침 파일의 본문도 출력하지 않는다 — 예외는 모델 ID 모양의
  문자열(`MODEL_ID_RE`)과 없는 문서를 가리키는 `@경로` 뿐이다.

## 봉쇄 (docs/conventions/path-containment.md)

루트는 한 번만 resolve 하고 그 디렉토리 fd 를 연다. 파일은 **루트 fd 에서 경로 조각마다 `O_NOFOLLOW`
로 열어 내려가며** 읽는다 — 검사와 사용 사이에 중간 디렉토리를 심링크로 바꿔치기해도(TOCTOU) 루트 밖으로
나가지 않는다. 마지막 조각이 심링크면 대상을 한 번 resolve 해 루트 안·민감 이름 아님일 때만 같은 방식으로
연다(대상 경로에 심링크가 또 있으면 거부). 일반 파일이 아니면(FIFO·장치) 읽지 않는다.

## 검사 조건 (한 문장)

**실행할 때마다, 루트 안에서 카탈로그 이름과 맞는 파일만** 크기를 재고, 그 하네스의 상한·가림·frontmatter
규칙에 걸리면 `findings` 에 넣는다. 카탈로그에 없는 이름은 보지 않는다 — 이것이 대상 밖이고, 스킬 본문이
나머지(전역·메모리·모델 설정)를 사람에게 확인시킨다. 루트 안에서 보지 않은 것(깊이 상한 밖·읽을 수 없는
디렉토리·연결된 git 워크트리·민감 이름과 겹친 파일)은 경고가 아니라 `scan` 의 **수**로 알린다.

하네스 규칙의 출처·확인 날짜는 `skills/context-audit/references/harness-loading.md` 가 소유한다.
여기 숫자는 그 표의 사본이다 — 표가 바뀌면 같이 고친다.

Exit: 0 = 재고 완료(결함이 있어도 0), 2 = 사용 오류(루트 없음·`--cwd` 가 루트 밖) 또는 봉쇄 열기를 못 하는
플랫폼(`unsupported_platform` — Windows 등 `dir_fd` 미지원), 예상 못 한 실패(`internal_error` — 예외 이름만,
경로 없음).
"""

from __future__ import annotations

import argparse
import errno
import fnmatch
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

SCHEMA = 1
MAX_DEPTH = 8
MAX_FILES = 2000
READ_CAP = 4 * 1024 * 1024 + 1  # Claude Code 의 4 MiB 건너뛰기 판정에 1바이트 더
SETTINGS_CAP = 1024 * 1024

#: 열지도 훑지도 않는 디렉토리 이름 — 탐색·심링크 대상·`@import` 대상에 같이 적용한다.
SENSITIVE_DIRS = frozenset({"vault", "memories", ".ssh", ".gnupg", ".aws"})
#: 순회하지 않는 디렉토리 이름.
SKIP_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        ".venv",
        "venv",
        "__pycache__",
        "dist",
        "build",
        ".tox",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        ".next",
        "target",
        *SENSITIVE_DIRS,
    }
)
#: 열지 않는 파일 이름(glob, 소문자 비교). 이름조차 출력하지 않는다.
SENSITIVE_GLOBS = (
    ".env*",
    "*.env",
    ".yarnrc*",
    "*.pem",
    "*.key",
    "*.p12",
    "*.pfx",
    "id_rsa*",
    "id_ed25519*",
    "id_ecdsa*",
    "auth.json",
    "credentials*",
    "*.db",
    "*.db-*",
    "*.sqlite",
    "*.sqlite3",
    "state.db*",
    "*.keychain*",
    ".netrc",
    ".npmrc",
    ".pypirc",
    "*token*",
    "*secret*",
)

#: (하네스, 매칭, 범위, 로드 조건, 상한) — references/harness-loading.md 의 사본.
#: "name:<파일명>" 은 어느 디렉토리든, "sub:<파일명>" 은 루트가 아닌 디렉토리, "glob:<루트 기준 glob>" 은 경로 전체.
_MIB4 = 4 * 1024 * 1024
CATALOG = (
    (
        "claude-code",
        "name:CLAUDE.md",
        "dir",
        "시작 시(작업 디렉토리·상위) / 하위는 그 안 파일을 읽을 때",
        {"skip_bytes": _MIB4, "advise_lines": 200},
    ),
    (
        "claude-code",
        "name:CLAUDE.local.md",
        "dir",
        "CLAUDE.md 와 같다(개인, 보통 gitignore)",
        {"skip_bytes": _MIB4},
    ),
    (
        "claude-code",
        "glob:**/.claude/rules/*.md",
        "rule",
        "frontmatter `paths:` 없으면 시작 시, 있으면 일치 파일을 다룰 때 / 하위 디렉토리의 것은 그 안 파일을 다룰 때",
        {},
    ),
    (
        "claude-code",
        "name:AGENTS.md",
        "dir",
        "그 디렉토리(와 상위)에 CLAUDE.md 계열이 없을 때만(기본 설정)",
        {},
    ),
    (
        "claude-code",
        "glob:.claude/skills/*/SKILL.md",
        "skill",
        "description 이 매 세션 목록에",
        {"desc_chars": 1536},
    ),
    (
        "codex",
        "glob:.agents/skills/*/SKILL.md",
        "skill",
        "name·description 이 매 세션 목록에(현재 디렉토리~레포 루트)",
        {},
    ),
    (
        "antigravity",
        "glob:.agents/skills/*/SKILL.md",
        "skill",
        "name·description 이 매 세션 목록에",
        {},
    ),
    (
        "claude-code",
        "glob:.claude/agents/*.md",
        "agent",
        "description 이 위임 후보 목록에",
        {},
    ),
    (
        "codex",
        "name:AGENTS.override.md",
        "chain",
        "git 루트→현재 디렉토리, 디렉토리당 하나(override 우선)",
        {"chain_bytes": 32768},
    ),
    (
        "codex",
        "name:AGENTS.md",
        "chain",
        "git 루트→현재 디렉토리, 디렉토리당 하나",
        {"chain_bytes": 32768},
    ),
    (
        "antigravity",
        "name:AGENTS.md",
        "dir",
        "작업 폴더~레포 루트 각 수준, GEMINI.md 와 둘 다",
        {"file_bytes": 24000},
    ),
    (
        "antigravity",
        "name:GEMINI.md",
        "dir",
        "작업 폴더~레포 루트 각 수준, AGENTS.md 와 둘 다",
        {"file_bytes": 24000},
    ),
    (
        "antigravity",
        "glob:.agents/rules/**/*.md",
        "rule",
        "바로 아래 .md 만, 유효한 trigger frontmatter 필수",
        {"file_bytes": 24000},
    ),
    (
        "antigravity",
        "glob:.agent/rules/**/*.md",
        "rule",
        "구 위치, 유효한 trigger frontmatter 필수",
        {"file_bytes": 24000},
    ),
    (
        "cursor",
        "glob:.cursor/rules/**/*.mdc",
        "rule",
        "alwaysApply / globs / description / @언급",
        {},
    ),
    (
        "cursor",
        "glob:.cursor/rules/**/*.md",
        "rule",
        "Agents Window 는 무시(확장자가 .mdc 아님), Terminal UI 는 바로 아래 것만 매 세션 통째로",
        {"ignored": True},
    ),
    ("cursor", "name:AGENTS.md", "dir", "루트·하위(그 디렉토리 파일을 다룰 때)", {}),
    (
        "hermes",
        "glob:.hermes.md",
        "family",
        "프로젝트 지침 한 종류만 — 첫 일치",
        {"min_chars": 20000},
    ),
    (
        "hermes",
        "glob:HERMES.md",
        "family",
        "프로젝트 지침 한 종류만 — 첫 일치",
        {"min_chars": 20000},
    ),
    (
        "hermes",
        "glob:AGENTS.override.md",
        "family",
        "프로젝트 지침 한 종류만 — 첫 일치",
        {"min_chars": 20000},
    ),
    (
        "hermes",
        "glob:AGENTS.md",
        "family",
        "프로젝트 지침 한 종류만 — 첫 일치",
        {"min_chars": 20000},
    ),
    (
        "hermes",
        "glob:CLAUDE.md",
        "family",
        "프로젝트 지침 한 종류만 — 첫 일치",
        {"min_chars": 20000},
    ),
    (
        "hermes",
        "glob:.cursorrules",
        "family",
        "프로젝트 지침 한 종류만 — 첫 일치",
        {"min_chars": 20000},
    ),
    *(
        (
            "hermes",
            "sub:" + _name,
            "dir",
            "디렉토리당 첫 일치 — git 루트~작업 디렉토리의 AGENTS.md 는 시작 시, 나머지는 도구가 그 경로를 건드릴 때",
            {"hint_chars": 32000},
        )
        for _name in ("AGENTS.override.md", "AGENTS.md", "CLAUDE.md")
    ),
)
HERMES_ORDER = (
    ".hermes.md",
    "HERMES.md",
    "AGENTS.override.md",
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
)
CLAUDE_FAMILY = ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md")
#: 나중에 실리는 Claude Code 파일(하위 디렉토리·`paths:` 규칙)의 파일당 상한 — 200K 창 기준, 1M 창은 더 크다.
CLAUDE_ON_DEMAND_CHARS = 40000
AGY_TRIGGERS = frozenset({"always_on", "model_decision", "glob", "manual"})
#: `rules/` 하위 폴더를 등록하는 파일 — 내용은 해석하지 않고 있는지만 본다.
AGY_RULES_MANIFESTS = (".agents/rules.json", ".agent/rules.json")
#: 이 이름이 있는 디렉토리는 Antigravity 플러그인 루트 — 그 `rules/*.md` 도 trigger 가 필요하다.
AGY_PLUGIN_MANIFESTS = ("plugin.json", ".antigravity-plugin/plugin.json")

#: 값을 출력하지 않고 키 이름만 보는 설정 파일(루트 기준).
SETTINGS_FILES = (
    ".claude/settings.json",
    ".claude/settings.local.json",
    ".mcp.json",
    ".cursor/mcp.json",
)

#: 확장자가 `.md`·`.mdc` 가 아닌 대상 이름 — 큰 저장소에서 나머지 파일을 glob 대조 전에 거른다.
_OTHER_NAMES = frozenset({".cursorrules"} | {s.rsplit("/", 1)[-1] for s in SETTINGS_FILES})

#: 루트 밖이라 이 도구가 열지 않는 위치 — 이름만 알린다.
NOT_INSPECTED = (
    "~/.claude/CLAUDE.md",
    "~/.claude/rules/",
    "~/.claude/projects/<project>/memory/MEMORY.md",
    "~/.claude/settings.json",
    "$CODEX_HOME/AGENTS.md (기본 ~/.codex)",
    "$CODEX_HOME/config.toml",
    "~/.gemini/GEMINI.md · ~/.gemini/AGENTS.md · ~/.gemini/config/rules/",
    "Cursor·Grok Build 사용자 규칙(앱 설정 · ~/.grok/)",
    "$HERMES_HOME/SOUL.md · config.yaml",
    "플러그인 캐시(설치된 스킬·규칙)",
)

MODEL_ID_RE = re.compile(
    r"\b(?:claude-(?:opus|sonnet|haiku|fable|instant|[0-9])[\w.-]*|gpt-[0-9][\w.-]*|o[134]-[\w.-]+"
    r"|gemini-[0-9][\w.-]*)\b"
)
#: 스킬 frontmatter 에서 호스트 공식 문서가 요구하는 필드(Claude Code 의 description 은 권장).
SKILL_FIELDS = {
    "claude-code": ("description",),
    "codex": ("name", "description"),
    "antigravity": ("description",),
}
#: Antigravity 가 크기를 재기 전에 펼치는 include. `@파일명` 은 펼치지 않는다.
AGY_INCLUDE_RE = re.compile(r"@\[[^\[\]]*\]\([^()]+\)")
#: Claude Code `@import` — 공백 뒤(또는 줄 첫머리)의 `@경로`. 코드 블록·인라인 코드 안은 뺀다.
IMPORT_RE = re.compile(r"(?:^|(?<=\s))@([~./\w-][\w./-]*)")


class Refused(Exception):
    """봉쇄·민감·형식 때문에 읽지 않은 파일. args[0] = finding kind."""


def _sensitive(name: str) -> bool:
    low = name.lower()
    return any(fnmatch.fnmatch(low, g) for g in SENSITIVE_GLOBS)


def _sensitive_path(parts: tuple) -> bool:
    return _sensitive(parts[-1]) or not SENSITIVE_DIRS.isdisjoint(p.lower() for p in parts[:-1])


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


def _open_contained(root_fd: int, parts: tuple, cap: int) -> tuple:
    """루트 fd 에서 조각마다 O_NOFOLLOW 로 내려가 일반 파일을 읽는다 → (bytes, 크기). 실패는 Refused."""
    if not parts or any(p in ("", ".", "..") for p in parts):
        raise Refused("outside_root")
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    directory = getattr(os, "O_DIRECTORY", 0)
    fds = []
    cur = root_fd
    try:
        for part in parts[:-1]:
            cur = os.open(part, os.O_RDONLY | directory | nofollow, dir_fd=cur)
            fds.append(cur)
        fd = os.open(
            parts[-1], os.O_RDONLY | nofollow | getattr(os, "O_NONBLOCK", 0), dir_fd=cur
        )
        fds.append(fd)
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise Refused("not_regular_file")
        chunks, left = [], cap
        while left > 0:
            chunk = os.read(fd, min(left, 65536))
            if not chunk:
                break
            chunks.append(chunk)
            left -= len(chunk)
        return b"".join(chunks), st.st_size
    except OSError as err:
        if err.errno in (errno.ELOOP, errno.ENOTDIR, getattr(errno, "EMLINK", -1)):
            raise Refused("symlink_refused") from None
        if err.errno == errno.ENOENT:
            raise Refused("target_missing") from None
        raise Refused("unreadable") from None
    finally:
        for f in fds:
            os.close(f)


def _read(root: Path, root_fd: int, rel: str, cap: int) -> tuple:
    """`rel` 을 봉쇄해 읽는다 → (bytes, 크기, 실제로 연 상대경로). 마지막 조각이 심링크면 대상을 한 번
    resolve 해 루트 안일 때만 연다."""
    path = root / rel
    if os.path.islink(path):
        try:
            target = path.resolve()
        except (OSError, RuntimeError):  # 순환 링크 — 3.12 까지는 RuntimeError
            raise Refused("symlink_refused") from None
        if not _inside(target, root):
            raise Refused("outside_root")
        tparts = target.relative_to(root).parts
        if not tparts or _sensitive_path(tparts):
            raise Refused("sensitive_target")
        return (*_open_contained(root_fd, tparts, cap), "/".join(tparts))
    return (*_open_contained(root_fd, tuple(rel.split("/")), cap), rel)


class _ListText(str):
    """YAML 목록으로 적힌 값 — 글자는 근사."""


class _Unsure(str):
    """이 해석기가 확실히 읽지 못하는 값(이스케이프·별칭·태그·여러 줄 인용·중복 키) — 글자는 근사."""


class _Front(dict):
    """최상위 키→값. `unsure` 면 읽지 못한 줄이 있다 — 없는 키를 «없다»고 단정하지 않는다."""

    unsure = False


_KEY_RE = re.compile(r"([A-Za-z_][\w-]*)\s*:(?:\s+(.*))?")
_QUOTED_RE = re.compile(r"""(?:"([^"\\]*)"|'((?:[^']|'')*)')(?:\s+#.*)?""")
_COMMENT_RE = re.compile(r"(?<!\s)\s+#.*")  # 앞의 (?<!\s) 는 긴 공백에서 되짚지 않게 한다


def _scalar(raw: str) -> str:
    """한 줄짜리 YAML 값 — 따옴표와 줄 끝 `# 주석` 을 뗀다. 확실하지 않으면 `_Unsure`."""
    raw = raw.strip()
    if raw[:1] in ("'", '"'):
        m = _QUOTED_RE.fullmatch(raw)
        if m is None:
            return _Unsure(raw.strip(raw[0]))
        return m.group(1) if m.group(1) is not None else m.group(2).replace("''", "'")
    text = "" if raw.startswith("#") else _COMMENT_RE.sub("", raw, count=1)
    return _Unsure(text) if text and text[0] in "&*!{}%@`" else text


def _frontmatter(text: str) -> _Front | None:
    """첫 줄이 `---` 이고 들여쓰지 않은 닫는 `---` 줄이 있을 때만 최상위 키→값(글자). 없으면 None.

    완전한 YAML 파서가 아니다 — 확실히 읽지 못한 것은 `_Unsure`·`_Front.unsure` 로 표시하고, 부르는 쪽은 그것으로
    «버려진다»·«없다»를 단정하지 않는다. 여러 줄 값(이어 쓴 글·`>`·`|`)은 한 줄로 잇는다.
    """
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].rstrip() != "---":
        return None
    end = next((i for i, line in enumerate(lines[1:], start=1) if line.rstrip() == "---"), 0)
    if not end:
        return None
    out = _Front()
    out.unsure = text.startswith("\ufeff")  # BOM 을 건너뛰는지는 호스트마다 다를 수 있다
    key, block = None, False
    for raw in lines[1:end]:
        m = _KEY_RE.fullmatch(raw)
        if m:
            repeated = m.group(1) in out
            key, value = m.group(1), (m.group(2) or "").strip()
            block = re.fullmatch(r"[>|][+\-0-9]*(?:\s+#.*)?", value) is not None
            if block:
                out[key] = ""
            else:
                out[key] = _ListText(value.strip("[] ")) if value.startswith("[") else _scalar(value)
            if repeated:
                out[key] = _Unsure(out[key])
            continue
        more, indented = raw.strip(), raw[:1] in (" ", "\t")
        if not more or (more.startswith("#") and not (block and indented)):
            continue
        listed = not block and (more == "-" or more.startswith("- "))
        old = out.get(key, "")
        if key is None or not (indented or listed or (isinstance(old, _ListText) and more[0] == "]")):
            out.unsure, key, block = True, None, False  # 최상위 키도, 이어 쓴 줄도 아니다
            continue
        if block:
            out[key] = " ".join(v for v in (old, more) if v)
            continue
        part = _scalar(more[1:] if listed else more)
        if isinstance(old, _ListText) or (listed and not old):
            out[key] = _ListText(", ".join(v for v in (old, part) if v))
        else:
            joined = " ".join(v for v in (old, part) if v)
            out[key] = _Unsure(joined) if _Unsure in (type(old), type(part)) else joined
    return out


def _matches(spec: str, rel: str) -> bool:
    kind, _, pat = spec.partition(":")
    if kind == "name":
        return rel.rsplit("/", 1)[-1] == pat
    if kind == "sub":
        return "/" in rel and rel.rsplit("/", 1)[-1] == pat
    if fnmatch.fnmatchcase(rel, pat):
        return True
    # fnmatch 의 `**/` 는 최소 한 단계를 요구한다 — 0단계(바로 그 디렉토리)도 받도록 한 번 더 본다.
    if pat.startswith("**/") and fnmatch.fnmatchcase(rel, pat[3:]):
        return True
    return "/**/" in pat and fnmatch.fnmatchcase(rel, pat.replace("/**/", "/"))


def _agy_plugin_rule(rel: str, plugin_dirs: set) -> bool:
    parts = rel.split("/")
    return (
        len(parts) >= 2
        and parts[-2] == "rules"
        and rel.endswith(".md")
        and "/".join(parts[:-2]) in plugin_dirs
    )


def _linked_worktree(root_fd: int, rel: str) -> bool:
    """`git worktree` 로 연결된 체크아웃인가 — `.git` 이 `…/worktrees/<이름>` 을 가리키는 일반 파일.

    서브모듈(`…/modules/…`)은 이 저장소의 내용이므로 해당하지 않는다.
    """
    try:
        data, _size = _open_contained(root_fd, (*rel.split("/"), ".git"), 4096)
    except Refused:
        return False
    head = data.replace(b"\\", b"/")
    return head.startswith(b"gitdir:") and b"/worktrees/" in head


def _walk(root: Path, root_fd: int, findings: list, scan: dict) -> tuple:
    """(루트 기준 상대경로 목록, Antigravity 플러그인 루트 집합). 심링크 디렉토리는 따라가지 않는다."""
    out, plugin_dirs = [], set()

    def unreadable(_err: OSError) -> None:
        scan["unreadable_dirs"] += 1

    for dirpath, dirnames, filenames in os.walk(root, onerror=unreadable, followlinks=False):
        here = Path(dirpath)
        here_rel = here.relative_to(root).as_posix()
        if here_rel != "." and _linked_worktree(root_fd, here_rel):
            scan["linked_worktrees"] += 1
            dirnames[:] = []
            continue
        depth = 0 if here_rel == "." else len(here_rel.split("/"))
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and d.lower() not in SENSITIVE_DIRS
        )
        if depth >= MAX_DEPTH:
            scan["dirs_beyond_depth"] += len(dirnames)
            dirnames[:] = []
        for manifest in AGY_PLUGIN_MANIFESTS:
            if (here / manifest).is_file():
                plugin_dirs.add("" if here_rel == "." else here_rel)
        prefix = "" if here_rel == "." else here_rel + "/"
        for name in sorted(filenames):
            if not name.endswith((".md", ".mdc")) and name not in _OTHER_NAMES:
                continue
            rel = prefix + name
            if not (
                any(_matches(spec, rel) for _, spec, *_ in CATALOG)
                or rel in SETTINGS_FILES
                or _agy_plugin_rule(rel, plugin_dirs)
            ):
                continue
            if _sensitive(name):
                scan["sensitive_names_skipped"] += 1
                continue
            out.append(rel)
            if len(out) >= MAX_FILES:
                findings.append(
                    {
                        "kind": "scan_truncated",
                        "path": ".",
                        "harness": "*",
                        "detail": f"{MAX_FILES}개에서 멈췄다 — 재고가 완전하지 않다",
                    }
                )
                return out, plugin_dirs
    return out, plugin_dirs


def _settings_keys(data: bytes) -> dict:
    """설정 파일의 최상위 키와 MCP 서버·훅 이벤트·env 키 이름만. 값은 돌려주지 않는다."""
    try:
        doc = json.loads(data.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        return {"parse_error": True}
    if not isinstance(doc, dict):
        return {"parse_error": True}
    out = {"keys": sorted(doc)}
    for key, field in (
        ("mcpServers", "mcp_servers"),
        ("hooks", "hook_events"),
        ("env", "env_keys"),
    ):
        if isinstance(doc.get(key), dict):
            out[field] = sorted(doc[key])
    return out


def _outside_code(text: str):
    """코드 블록과 인라인 코드를 뺀 줄들."""
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            yield re.sub(r"`[^`]*`", "", line)


def _imports(text: str) -> list:
    """코드 밖의 `@경로` 토큰."""
    return [raw for line in _outside_code(text) for raw in IMPORT_RE.findall(line)]


def inventory(root: Path, cwd: Path) -> dict:
    findings: list = []
    files, settings, texts = [], [], {}
    scan = {
        "max_depth": MAX_DEPTH,
        "dirs_beyond_depth": 0,
        "unreadable_dirs": 0,
        "linked_worktrees": 0,
        "sensitive_names_skipped": 0,
        "skipped_dir_names": sorted(SKIP_DIRS),
    }
    root_fd = os.open(str(root), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        rels, plugin_dirs = _walk(root, root_fd, findings, scan)
        for rel in rels:
            cap = SETTINGS_CAP if rel in SETTINGS_FILES else READ_CAP
            try:
                data, size, opened = _read(root, root_fd, rel, cap)
            except Refused as why:
                findings.append(
                    {
                        "kind": why.args[0],
                        "path": rel,
                        "harness": "*",
                        "detail": "읽지 않았다(봉쇄·민감 대상·일반 파일 아님·권한·대상 없음)",
                    }
                )
                continue
            if rel in SETTINGS_FILES:
                settings.append({"path": rel, **_settings_keys(data)})
                continue
            text = data.decode("utf-8", errors="replace")
            texts[rel] = text
            loads = [
                {"harness": h, "scope": s, "load": c, "limits": lim}
                for h, spec, s, c, lim in CATALOG
                if _matches(spec, rel)
                # Claude Code 는 `.agents/` 아래를 읽지 않는다.
                and not (h == "claude-code" and ".agents" in rel.split("/")[:-1])
            ]
            if _agy_plugin_rule(rel, plugin_dirs):
                loads.append(
                    {
                        "harness": "antigravity",
                        "scope": "plugin-rule",
                        "load": "플러그인 rules/ — 유효한 trigger frontmatter 필수",
                        "limits": {"file_bytes": 24000},
                    }
                )
            entry = {
                "path": rel,
                "bytes": size,
                "lines": text.count("\n")
                + (0 if text.endswith("\n") or not text else 1),
                "chars": len(text),
                "sha256_12": hashlib.sha256(data).hexdigest()[:12],
                "loads": loads,
            }
            if opened != rel:
                entry["symlink_to"] = opened
            if any(load["harness"] == "claude-code" for load in loads):
                entry.update(_measure_imports(root, root_fd, rel, text, findings))
            files.append(entry)
    finally:
        os.close(root_fd)
    present = {f["path"] for f in files}
    present.update(m for m in AGY_RULES_MANIFESTS if (root / m).is_file())
    _diagnose(files, texts, present, cwd.relative_to(root).as_posix(), findings)
    return {
        "schema": SCHEMA,
        "root": ".",
        "cwd": cwd.relative_to(root).as_posix(),
        "files": files,
        "settings": settings,
        "findings": findings,
        "scan": scan,
        "not_inspected": list(NOT_INSPECTED),
        "source_table": "skills/context-audit/references/harness-loading.md",
    }


def _measure_imports(root: Path, root_fd: int, rel: str, text: str, findings: list) -> dict:
    """Claude Code `@import` 한 단계 — 루트 안 대상만 봉쇄해 잰다(재귀 import 는 세지 않는다)."""
    base = (root / rel).parent
    imports, outside, total = [], 0, 0
    for raw in dict.fromkeys(_imports(text)):
        if raw.startswith(("~", "/")):
            outside += 1
            continue
        target = Path(os.path.normpath(base / raw))
        if not _inside(target, root):
            outside += 1
            continue
        trel = target.relative_to(root).as_posix()
        if _sensitive_path(tuple(trel.split("/"))):
            outside += 1
            continue
        try:
            data, size, _opened = _read(root, root_fd, trel, READ_CAP)
        except Refused as why:
            # 있는지 따로 묻지 않는다 — 중간 심링크 너머(루트 밖)의 존재 여부가 새지 않게, 봉쇄된 열기의 결과만 본다.
            if why.args[0] != "target_missing":
                outside += 1
            elif raw.endswith(".md"):
                # `@someone`·`@types/node` 는 import 가 아니라 글이다 — 문서를 가리킨 것만 결함으로 적는다.
                findings.append(
                    {
                        "kind": "import_target_missing",
                        "path": rel,
                        "harness": "claude-code",
                        "detail": f"@{raw} 가 없다 — 아무것도 실리지 않는다",
                    }
                )
            continue
        del data
        imports.append({"path": trel, "bytes": size})
        total += size
    if not imports and not outside:
        return {}
    return {
        "imports": imports,
        "imports_unmeasured": outside,
        "imports_bytes": total,
    }


def _diagnose(
    files: list, texts: dict, present: set, cwd_rel: str, findings: list
) -> None:
    def add(kind, path, harness, detail):
        findings.append(
            {"kind": kind, "path": path, "harness": harness, "detail": detail}
        )

    hermes_present = [n for n in HERMES_ORDER if n in present]
    hermes_winner = hermes_present[0] if hermes_present else None
    by_sha: dict = {}
    real = {f["path"]: f.get("symlink_to", f["path"]) for f in files}
    imported = {f["path"]: {i["path"] for i in f.get("imports", [])} for f in files}
    sizes = {f["path"]: f["bytes"] for f in files}
    steps = [] if cwd_rel == "." else cwd_rel.split("/")
    #: 루트~작업 디렉토리의 경로 접두사. 여기 있는 것은 시작할 때 실린다.
    chain_dirs = ["".join(s + "/" for s in steps[:i]) for i in range(len(steps) + 1)]
    for f in files:
        rel, text = f["path"], texts[f["path"]]
        base = rel.rsplit("/", 1)[-1]
        folder = rel.rsplit("/", 1)[0] if "/" in rel else "."
        prefix = "" if folder == "." else folder + "/"
        by_sha.setdefault(f["sha256_12"], []).append(rel)
        if f["chars"] > CLAUDE_ON_DEMAND_CHARS and _claude_on_demand(rel, text, cwd_rel):
            add(
                "may_truncate",
                rel,
                "claude-code",
                f"{f['chars']}자 > {CLAUDE_ON_DEMAND_CHARS}자(200K 창 기준, 1M 창은 더 크다) — 나중에 실리는 "
                "파일이라 앞부분만 들어가고 나머지는 모델이 따로 읽어야 한다",
            )
        for load in f["loads"]:
            lim, h = load["limits"], load["harness"]
            if lim.get("skip_bytes") and f["bytes"] > lim["skip_bytes"]:
                add(
                    "dropped_over_limit",
                    rel,
                    h,
                    f"{f['bytes']} bytes > {lim['skip_bytes']} — 건너뛴다",
                )
            if lim.get("advise_lines") and f["lines"] > lim["advise_lines"]:
                add(
                    "over_advisory",
                    rel,
                    h,
                    f"{f['lines']}줄 > 권고 {lim['advise_lines']}줄",
                )
            if lim.get("file_bytes") and f["bytes"] > lim["file_bytes"]:
                add(
                    "truncated_over_limit",
                    rel,
                    h,
                    f"{f['bytes']} bytes > {lim['file_bytes']} — 뒤가 잘린다",
                )
            if (
                lim.get("min_chars")
                and rel == hermes_winner
                and f["chars"] > lim["min_chars"]
            ):
                add(
                    "may_truncate",
                    rel,
                    h,
                    f"{f['chars']}자 > 최소 상한 {lim['min_chars']}자 — 모델 창·설정에 따라 가운데가 잘린다",
                )
            if (
                lim.get("hint_chars")
                and f["chars"] > lim["hint_chars"]
                and base == next(n for n in HERMES_ORDER if prefix + n in present)
            ):
                add(
                    "may_truncate",
                    rel,
                    h,
                    f"{f['chars']}자 > {lim['hint_chars']}자 — 하위 디렉토리 지침은 가운데가 잘린다",
                )
            if lim.get("ignored"):
                nested = rel.count("/") > 2
                add(
                    "silently_ignored",
                    rel,
                    h,
                    "Cursor(현 Grok Build) Agents Window 는 .cursor/rules 안의 .md 를 무시하고, Terminal UI 는 "
                    + ("하위 폴더를 보지 않는다" if nested else "매 세션 통째로 싣는다")
                    + " — .mdc + frontmatter 로 옮기거나 AGENTS.md 로",
                )
            if h == "antigravity" and any(map(AGY_INCLUDE_RE.search, _outside_code(text))):
                add(
                    "includes_unmeasured",
                    rel,
                    h,
                    "`@[이름](경로)` include 가 있다 — Antigravity 는 펼친 뒤의 크기로 24000 bytes 를 재지만 이 도구는 "
                    "파일 자체만 쟀다",
                )
            if h == "antigravity" and load["scope"] in ("rule", "plugin-rule"):
                _agy_rule(rel, text, load["scope"], present, add)
            if load["scope"] == "skill":
                _skill(rel, text, h, lim.get("desc_chars"), add)
        if f.get("imports"):
            total = sum(i["bytes"] for i in f["imports"])
            add(
                "imports_expand",
                rel,
                "claude-code",
                f"@import {len(f['imports'])}개가 {total} bytes 를 더 싣는다(파일 자체 {f['bytes']} bytes, 한 단계만 셈)",
            )
        if rel.endswith(".mdc"):
            fm = _frontmatter(text)
            if fm is None:
                add(
                    "missing_frontmatter",
                    rel,
                    "cursor",
                    "frontmatter 가 없다 — @언급 때만 로드된다",
                )
            elif not fm.unsure and not any(k in fm for k in ("alwaysApply", "globs", "description")):
                add(
                    "manual_only",
                    rel,
                    "cursor",
                    "alwaysApply·globs·description 없음 — @언급 때만 로드된다",
                )
        if "/.claude/rules/" in "/" + rel:
            fm = _frontmatter(text)
            extra = sorted(set(fm) - {"paths"}) if fm else []
            if extra:
                add(
                    "ignored_frontmatter",
                    rel,
                    "claude-code",
                    "paths 밖 필드는 무시된다: " + ", ".join(extra),
                )
        if base == "AGENTS.md":
            # 가리는 것은 작업 디렉토리와 그 상위, 그리고 이 파일 자신의 디렉토리에 있는 CLAUDE.md 계열이다
            # (루트 위는 보지 않는다 — 대상 밖).
            own = _claude_dir(folder)
            places = dict.fromkeys([*chain_dirs, own + "/" if own else ""])
            winners = [d + c for d in places for c in CLAUDE_FAMILY if d + c in present]
            # 이긴 파일이 이 파일을 import 하거나 같은 파일이면(심링크) 내용은 실린다.
            brought_in = any(
                {rel, real[rel]} & imported[w] or real[w] == real[rel] for w in winners
            )
            if winners and not brought_in and ".agents" not in folder.split("/"):
                add(
                    "shadowed",
                    rel,
                    "claude-code",
                    "작업 디렉토리나 그 상위, 또는 같은 디렉토리에 이 파일을 직접 import 하지 않는 CLAUDE.md 계열이 있다 — "
                    "기본 설정의 Claude Code 는 읽지 않는다(사용자 설정 Project instructions 로 바뀔 수 있다)",
                )
            if sizes.get(prefix + "AGENTS.override.md", 0) > 0:  # 빈 파일은 Codex 가 건너뛴다
                add(
                    "shadowed",
                    rel,
                    "codex",
                    "같은 디렉토리의 AGENTS.override.md 가 대신 읽힌다",
                )
            if prefix + "GEMINI.md" in real and real[prefix + "GEMINI.md"] != real[rel]:
                both = f["bytes"] + next(
                    x["bytes"] for x in files if x["path"] == prefix + "GEMINI.md"
                )
                add(
                    "double_loaded",
                    rel + " + " + prefix + "GEMINI.md",
                    "antigravity",
                    f"Antigravity 는 같은 수준의 AGENTS.md·GEMINI.md 를 둘 다 싣는다 — 합계 {both} bytes",
                )
        ids = sorted(set(MODEL_ID_RE.findall(text)))
        if ids:
            add(
                "model_ids_mentioned",
                rel,
                "*",
                "모델 ID 언급 — 호스트 문서로 지원 여부 확인: " + ", ".join(ids[:20]),
            )

    for loser in hermes_present[1:]:
        add("shadowed", loser, "hermes", f"Hermes 는 첫 일치 {hermes_winner} 만 읽는다")

    # Codex 체인: 루트→cwd 각 디렉토리에서 override 우선 하나(빈 파일은 건너뜀), 합산 상한.
    chain, total = [], 0
    for d in chain_dirs:
        for name in ("AGENTS.override.md", "AGENTS.md"):
            rel = d + name
            if sizes.get(rel, 0) > 0:
                chain.append(rel)
                total += sizes[rel]
                break
    if total > 32768:
        add(
            "truncated_over_limit",
            " + ".join(chain),
            "codex",
            f"합산 {total} bytes > 32768(기본 project_doc_max_bytes) — 뒤 파일이 잘린다",
        )

    for sha, rels in by_sha.items():
        if len({real[r] for r in rels}) > 1:
            add(
                "duplicate_content",
                ", ".join(sorted(rels)),
                "*",
                f"내용이 같다(sha256 {sha}) — 두 하네스가 둘 다 읽으면 두 번 실린다",
            )


def _claude_dir(folder: str) -> str:
    """`.claude/` 안의 지침 파일은 그 상위 디렉토리의 것이다. 루트는 빈 문자열."""
    if folder in (".", ".claude"):
        return ""
    return folder.removesuffix("/.claude")


def _claude_on_demand(rel: str, text: str, cwd_rel: str) -> bool:
    """시작할 때가 아니라 나중에 실리는 Claude Code 파일인가 — `paths:` 규칙, 또는 작업 디렉토리 아래의 것."""
    base = rel.rsplit("/", 1)[-1]
    head, marker, _ = ("/" + rel).partition("/.claude/rules/")
    if marker:
        if "paths" in (_frontmatter(text) or {}):
            return True
        folder = head.strip("/")
    elif base in ("CLAUDE.md", "CLAUDE.local.md"):
        folder = _claude_dir(rel.rpartition("/")[0])
    else:
        return False
    return bool(folder) and not (cwd_rel + "/").startswith(folder + "/")


def _absent(fm: dict | None, field: str) -> bool:
    value = (fm or {}).get(field)
    return not value and not isinstance(value, _Unsure)


def _skill(rel: str, text: str, harness: str, desc_chars: int | None, add) -> None:
    """스킬 frontmatter — 호스트마다 요구하는 필드가 다르다(`SKILL_FIELDS`)."""
    fm = _frontmatter(text)
    if fm is not None and fm.unsure:
        add(
            "frontmatter_unverified",
            rel,
            harness,
            "이 도구가 읽지 못한 줄이 frontmatter 에 있다 — 필드를 판정하지 않았다. 호스트의 검사 명령으로 확인할 것",
        )
        return
    missing = [k for k in SKILL_FIELDS[harness] if _absent(fm, k)]
    if missing:
        what = "·".join(missing)
        add(
            "missing_frontmatter",
            rel,
            harness,
            f"{what} 이 없다 — 공식 문서가 권장하는 필드다. 모델이 언제 쓸지 알기 어렵다"
            if harness == "claude-code"
            else f"{what} 이 없다 — 공식 문서가 필수로 적는 필드다",
        )
    fields = [(fm or {}).get(k, "") for k in ("description", "when_to_use")]
    shown = sum(map(len, fields))
    if desc_chars and shown > desc_chars:
        about = "약 " if any(isinstance(v, _Unsure) for v in fields) else ""
        add(
            "description_cut",
            rel,
            harness,
            f"description+when_to_use {about}{shown}자 > {desc_chars}자",
        )


def _agy_rule(rel: str, text: str, scope: str, present: set, add) -> None:
    """Antigravity 규칙: 유효한 trigger 가 없으면 조용히 버려진다. `.agents/rules/` 하위 폴더는 rules.json 없이는 무시."""
    parts = rel.split("/")
    if scope == "rule" and len(parts) > 3:
        manifest = "/".join(parts[:2]) + ".json"  # .agents/rules.json
        if manifest not in present:
            add(
                "silently_ignored",
                rel,
                "antigravity",
                f"rules/ 하위 폴더는 {manifest} 에 등록하지 않으면 읽지 않는다",
            )
            return
    fm = _frontmatter(text)
    trigger = (fm or {}).get("trigger")
    globs = (fm or {}).get("globs") or (fm or {}).get("glob")
    if fm is not None and (fm.unsure or isinstance(trigger, (_ListText, _Unsure))):
        add(
            "frontmatter_unverified",
            rel,
            "antigravity",
            "이 도구가 frontmatter 를 확실히 읽지 못했다 — trigger 가 유효한지 확인하지 않았다. `trigger: 이름` 한 줄로 적으면 분명하다",
        )
    elif trigger not in AGY_TRIGGERS:
        # 값은 적지 않는다 — 분류만.
        shown = "frontmatter 없음" if fm is None else "trigger 없음" if trigger is None else "trigger 값이 틀렸다"
        add(
            "silently_discarded",
            rel,
            "antigravity",
            f"{shown} — 유효한 trigger(always_on·model_decision·glob·manual)가 없으면 규칙이 버려진다",
        )
    elif trigger == "model_decision" and _absent(fm, "description"):
        add(
            "silently_discarded",
            rel,
            "antigravity",
            "trigger=model_decision 인데 description 이 없다",
        )
    elif trigger == "glob" and _absent(fm, "globs") and _absent(fm, "glob"):
        add("silently_discarded", rel, "antigravity", "trigger=glob 인데 globs 가 없다")
    elif trigger == "glob" and isinstance(globs, _ListText):
        add(
            "globs_not_a_string",
            rel,
            "antigravity",
            "globs 가 YAML 목록이다 — 공식 문서는 쉼표로 구분한 문자열을 요구한다(목록일 때의 동작은 적혀 있지 않다)",
        )
    elif trigger == "glob" and isinstance(globs, _Unsure) and globs.startswith("*"):
        add(
            "globs_need_quotes",
            rel,
            "antigravity",
            "globs 가 따옴표 없이 `*` 로 시작한다 — YAML 이 별칭으로 읽는다. 공식 문서는 따옴표로 감싸라고 한다",
        )


def _directory(raw: str) -> Path | None:
    try:
        path = Path(raw).resolve()
    except (OSError, RuntimeError):
        return None
    return path if path.is_dir() else None


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--root", default=".", help="프로젝트 루트(이 안만 본다)")
    ap.add_argument(
        "--cwd", default=None, help="Codex 체인 끝 디렉토리(루트 안). 기본: 루트"
    )
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        # JSON 은 콘솔 인코딩과 무관하게 UTF-8 이다. 짝 없는 서로게이트(비 UTF-8 파일 이름)는 이스케이프로 남긴다.
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    if os.open not in os.supports_dir_fd:
        print(json.dumps({"error": "unsupported_platform"}))
        return 2
    root = _directory(args.root)
    if root is None:
        print(json.dumps({"error": "root_not_directory"}))
        return 2
    cwd = _directory(args.cwd) if args.cwd else root
    if cwd is None or not _inside(cwd, root):
        print(json.dumps({"error": "cwd_outside_root"}))
        return 2
    try:
        report = inventory(root, cwd)
    except (OSError, RuntimeError, ValueError) as err:  # 트레이스백에는 절대경로가 실린다
        print(json.dumps({"error": "internal_error", "type": type(err).__name__}))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
