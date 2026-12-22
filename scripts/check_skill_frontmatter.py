#!/usr/bin/env python3
"""check_skill_frontmatter.py — 스킬 frontmatter 는 `model`·`effort` 를 선언하지 않는다.

`verify-done.sh` §25 와 CI(`validate.yml`)가 같은 이 스크립트를 호출한다.

## 무엇을 막는가

Claude Code 공식 스킬 문서(2026-12-14, https://code.claude.com/docs/en/skills#frontmatter-reference)에
따르면 인라인 스킬의 `effort` 는 **현재 턴의 남은 구간**에 적용되며 세션 effort 를
덮어쓸 수 있다. `model` 은 사용자가 스킬을 명시적으로 호출한 턴의 모델을 바꿀 수
있다. Claude 가 인라인 스킬을 호출하면 세션 모델을 유지한다. `context: fork` 에서는
두 설정이 분리된 서브에이전트에 적용된다.

한 턴이라도 킷 스킬이 모델·effort 를 지정하면 사용자/호스트 설정을 덮어쓸 수 있다.
모델·effort 의 선택은 사용자와 호스트에 맡긴다(control-loop).

**에이전트 frontmatter 는 대상이 아니다** — 에이전트는 별도 컨텍스트에서 돌고,
그 깊이가 배포되는 계약이다(evals 가 그것을 잰다).

## 검사 조건 (한 문장)

**`plugins/*/skills/` 아래의 모든 `SKILL.md` 의 frontmatter 에 최상위 `model:`·`effort:`
키가 있으면 red.** 대상은 나열하지 않고 디렉토리에서 파생한다 — 새 스킬은 놓이는
것만으로 대상이 된다(`docs/conventions/warning-signal.md` §검토 절차 5). 예외는
`EXEMPT` 에만, 사유와 함께 등재한다.

frontmatter 를 읽지 못한 스킬(구분자 없음·닫힘 없음)도 red 다 — 검사하지 못한 것을
통과로 세지 않는다.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

#: 스킬 frontmatter 에 있으면 안 되는 키. 둘 다 턴에 적용되는 설정을 덮어쓸 수 있다.
FORBIDDEN_KEYS = ("model", "effort")

#: 금지 키를 선언해도 되는 스킬. **비우는 것이 기본이다** — 등재하려면 왜 그 스킬은
#: 턴의 effort·model 을 덮어써도 되는지를 여기 한 줄로 적어라.
EXEMPT: dict[str, str] = {}

_KEY_RE = re.compile(rf"^({'|'.join(FORBIDDEN_KEYS)})\s*:", re.MULTILINE)


def frontmatter(text: str) -> str | None:
    """첫 줄 `---` 과 다음 `---` 줄 사이를 돌려준다. 구조가 없으면 None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "\n".join(lines[1:i])
    return None


def main() -> int:
    plugins_dir = REPO_ROOT / "plugins"
    skills = sorted(plugins_dir.glob("*/skills/**/SKILL.md"))
    if not skills:
        # 0 건은 통과가 아니다 — 파생 경로가 깨졌다는 뜻이다.
        print(
            "[skill-frontmatter] ✗ SKILL.md 를 하나도 찾지 못했다 — 파생 경로가 깨졌다"
        )
        return 1

    violations: list[str] = []
    unreadable: list[str] = []
    for p in skills:
        rel = p.relative_to(REPO_ROOT).as_posix()
        try:
            fm = frontmatter(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as err:
            unreadable.append(f"{rel} ({err})")
            continue
        if fm is None:
            unreadable.append(f"{rel} (frontmatter 구분자 없음)")
            continue
        if p.parent.name in EXEMPT:
            continue
        keys = sorted(set(_KEY_RE.findall(fm)))
        if keys:
            violations.append(f"{rel}: {', '.join(keys)}")

    rc = 0
    if unreadable:
        print(
            f"[skill-frontmatter] ✗ frontmatter 를 읽지 못한 스킬 {len(unreadable)}건 — 검사 불가"
        )
        for u in unreadable:
            print(f"    {u}")
        rc = 1
    if violations:
        print(
            f"[skill-frontmatter] ✗ model/effort 를 선언한 스킬 {len(violations)}건 — "
            "스킬 frontmatter 의 effort 는 현재 턴의 남은 구간에 적용되며, "
            "model 은 사용자가 호출한 턴의 모델을 바꿀 수 있다"
        )
        for v in violations:
            print(f"    {v}")
        print("    → 그 줄을 지워라. 모델·effort 는 사용자/호스트 설정의 몫이다")
        print(
            "      (깊이가 필요한 일은 frontmatter 에 effort 를 가진 에이전트에 위임한다)"
        )
        rc = 1
    if rc == 0:
        print(f"[skill-frontmatter] ✓ 스킬 {len(skills)}종 모두 model/effort 미선언")
    return rc


if __name__ == "__main__":
    sys.exit(main())
