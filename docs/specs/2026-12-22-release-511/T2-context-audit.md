---
status: current
as_of: 2026-12-22
---

# T2 — context-audit 스킬을 5.10.0 위로 옮기고 다시 검증

`This-HW/rl-e-ctx`(`13be309`)의 변경을 5.10.0(`457f4b9`) 위에 한 번에 얹었다. 충돌은 README 표 한 줄이었고 5.10.0 의
측정 문구를 살렸다. 설계 판단과 첫 시험 기록(E 보고서)은 그 브랜치에 있다.

## 설치한 사람의 프로젝트로 본 결과

합성 프로젝트 15종을 Python 3.9.6 으로 돌렸다. 값·비밀·절대경로 출력과 프로젝트에 쓰는 동작은 없었다. 아래는
모두 재현한 뒤 고친 결함이고, 각각 고치기 전에 실패하는 테스트가 있다(9건 실패 → 통과).

| 입력 | 전 | 후 |
| --- | --- | --- |
| `.agents/rules.json` 이 있는 `rules/` 하위 폴더 | 있어도 «무시된다»고 보고 | 파일이 없을 때만 보고. 내용은 해석하지 않는다 <!-- doc-ref-ok: 소비자 프로젝트의 하네스 경로 --> |
| `.claude` 폴더의 `CLAUDE.md` | 같은 지적을 두 번 | 한 번 |
| 상위 폴더에 `CLAUDE.md` 가 있는 하위 `AGENTS.md` | 가려진 것을 놓침 | 가려짐으로 보고 |
| 연결된 git 워크트리(`.claude/worktrees/` 등) | 사본을 중복 결함으로 보고 | 재고에서 빼고 수만 센다. 서브모듈과, 루트 자신이 워크트리인 경우는 그대로 본다 |
| 8단계보다 깊은 폴더·읽을 수 없는 폴더·이름이 자격 증명과 겹친 파일 | 말없이 빠짐 | `scan` 에 수를 적는다(이름은 내지 않는다). 스킬은 «N곳은 보지 못했다»고 적게 한다 |
| 없는 문서를 가리키는 `@import` | «재지 못함» 수에 `@someone` 같은 글과 섞임 | `.md` 를 가리키면 `import_target_missing`, 글은 세지 않는다 |
| UTF-8 이 아닌 콘솔 | `UnicodeEncodeError` 로 종료 | 항상 UTF-8 JSON |
| `dir_fd` 가 없는 플랫폼(Windows) | 고치기 전 코드에는 이 검사가 없다(실기 미확인) | `unsupported_platform`, rc 2. 스킬은 손으로 한다 |

파일 60,000개짜리 트리의 재고 시간은 4.85초에서 0.33초가 됐다(각 1회, 같은 기기). 이름으로 먼저 거른 덕이다.

## 출처를 다시 열어 보고 고친 것

통합하면서 로드 규칙 표의 공식 문서를 모두 다시 받아 대조했다(2026-12-22). 표와 도구가 틀렸던 곳이고, 모두 고치기
전에 실패하는 테스트가 있다(5건).

| 입력 | 전 | 후 |
| --- | --- | --- |
| `CLAUDE.md` 가 `@AGENTS.md` 로 import 하거나 심링크인 프로젝트 | Claude Code 는 `AGENTS.md` 를 «읽지 않는다»(거짓), 심링크를 중복 파일로 보고 | 가려졌다고 하지 않는다. 같은 파일은 중복으로 세지 않는다 |
| 하위 디렉토리의 `.claude/rules/` | 재고에 없음 | 재고에 넣는다 |
| 나중에 실리는 4만 자 초과 파일(하위 `CLAUDE.md`·`paths:` 규칙) | 지적 없음 | 앞부분만 실린다고 보고. 기준은 문서의 200K 창 값 |
| `.agents/AGENTS.md` | Claude Code 가 읽는 파일로 적음 | 뺀다 <!-- doc-ref-ok: 소비자 프로젝트의 하네스 경로 --> |
| Hermes 의 `HERMES.md`·하위 디렉토리 지침 | 재고에 없음 | 넣고, 하위 지침은 32,000자 상한을 본다 |
| `.cursor/rules/` 의 `.md` | «읽지 않는다» | Agents Window 는 무시, Terminal UI 는 매 세션 싣는다고 둘 다 적는다 <!-- doc-ref-ok: 소비자 프로젝트의 하네스 경로 --> |

Cursor 는 2026-11-30 에 Grok Build 로 이름이 바뀌었고 cursor.com 의 문서 주소는 docs.grok.com 으로 넘어간다. Codex 와
Hermes 문서도 주소가 바뀌었다. 표에 새 주소를 적었고, Grok Build Terminal UI 는 표에만 있고 도구는 재고하지 않는다.

## 독립 검토에서 나온 것

통합본을 다른 엔진 두 곳(Codex, Antigravity)이 따로 검토했다. 재현된 지적을 모두 고쳤고 각각 테스트가 있다.

| 입력 | 전 | 후 |
| --- | --- | --- |
| `@import` 가 `vault/`·`memories/` 안이나 `.envrc`·`*.env`·`.yarnrc*` 를 가리킴, 대소문자만 다른 `Vault/` | 열어서 경로·크기를 출력 | 탐색·심링크·import 에 같은 제외 정책. 열지 않고 수만 센다 |
| 루트 밖을 가리키는 심링크 폴더를 거친 `@import` | 밖에 파일이 있는지에 따라 출력이 달랐다 | 봉쇄된 열기의 결과만 본다 |
| 자기 자신을 가리키는 심링크 | 절대경로가 든 트레이스백 | `symlink_refused`. 그 밖의 예상 못 한 실패는 예외 이름만 |
| 틀린 `trigger` 값 | 값을 그대로 출력 | 분류만 |
| 여러 줄로 쓴 frontmatter, 줄 끝 주석 | 없는 것으로 보고 «버려진다»고 지적, 긴 description 을 놓침 | 이어서 읽는다. `globs` 목록은 형식 문제로 따로 알린다 |
| 빈 `AGENTS.override.md` | `AGENTS.md` 가 가려졌다고 보고 | 빈 파일은 건너뛴다 |
| 하위 디렉토리에서 시작한 경우 | 가리는 `CLAUDE.md` 를 잘못 골랐다 | `--cwd` 기준으로 고른다 |
| 스캔 루트가 플러그인 자신 | `rules/` 를 놓침 | 본다 |

두 번째 검토에서 한 가지가 더 나왔다. 간이 해석기가 읽지 못하는 표현(목록·이스케이프·별칭·중복 키 등)을 틀린 값으로
단정했다. 이제 `frontmatter_unverified` 로 «판정하지 않았다»고 알린다. 스킬 필드도 호스트별 공식 문서대로 나눴다 —
Codex 는 name·description 필수, Antigravity 는 description 필수, Claude Code 는 description 권장이다. 스킬 답에도 필드값을
옮기지 않는 규칙을 넣었다.

Antigravity 의 `@[이름](경로)` include 는 펼치지 않는다 — 있으면 «재지 않았다»고 알린다.

## 확인하지 않은 것

- 로드 규칙은 문서로만 확인했다. 하네스마다 실제로 무엇이 실리는지는 표에 «실측» 으로 적은 행만 재 봤다.
- 두 단계 이상 거친 `@import` 는 따라가지 않는다. 그렇게만 실리는 `AGENTS.md` 는 가려졌다고 나올 수 있다.
- `@docs/a.md.` 처럼 문장 부호가 붙은 import 를 Claude Code 가 어떻게 읽는지 모른다. 도구는 적힌 그대로 본다.
- 설치된 플러그인으로 `/context-audit` 를 부른 시험은 합성 프로젝트에서 몇 번뿐이다. 진단의 질은 재지 않았다.
- Hermes 판에는 싣지 않는다(판의 스킬 수는 실측 상수).

## CHANGELOG 조각

> **Added** — `/context-audit` lists the instruction files, rules, skills and settings each supported agent loads in
> your project, points out files that are ignored, shadowed or cut off, and proposes trims. It changes nothing
> unless you ask. Settings values are never printed.
