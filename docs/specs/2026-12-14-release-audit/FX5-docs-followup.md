---
status: current
as_of: 2026-12-14
---

# FX5 — 호스트 동작 문서 후속 (release-1214)

`git rev-parse --short HEAD` 는 작업 시작 시 `19f08ff`였다. 트랙 B·G2와 FX3 결과,
R2의 Codex·Antigravity 검토, FX2의 Antigravity 매니페스트 실측을 대조했다.
문서와 진단 문구를 수정했다.

## 항목별 처리

확인됨 4건(B-2, G2 D-3b, R2 Antigravity 집계, R2 FX2 경고). 공식 문서로 확인하고
해당 런타임을 재현하지 않은 항목 5건(B-1·B-3·B-4, G2 D-1·D-2). 추정과 달랐던
G2 D-4는 R2의 세션 관측으로 기각했다. 세션에서 수집한 트랙 결과는 아래에 출처를 표기했다.

| 항목 | 판정 및 반영 |
| --- | --- |
| B-1 Claude Code 호출 충돌 | 공식 명령 표의 기본 명령과 별칭을 킷 스킬 17종에 대조했다. 교집합은 `debug`, `review` 두 개다. `README.md`의 시작 예시와 스킬 표, `CLAUDE.md`·`plugins/common/README.md`의 스킬 표를 `/hiway-kit:review`·`/hiway-kit:debug`로 수정했다. Claude Code 2.1.346의 플러그인 인벤토리에서 양쪽 킷 스킬이 존재하는 것을 확인했다. 대화형 명령 호출은 미실측이다. [명령](https://code.claude.com/docs/en/commands) · [스킬 이름](https://code.claude.com/docs/en/skills#how-a-skill-gets-its-command-name) |
| B-2 Codex `-c` | Codex 0.175.0에서 폐기 예정으로 표시했고 레거시 키만 받는다. `docs/harnesses.md`는 별도 실행의 모델·effort를 `$CODEX_HOME/<name>.config.toml`과 `codex exec --profile <name>`으로 안내한다. 같은 문서의 임시 마켓플레이스 출처 덮어쓰기 문장도 영속 설정의 동작으로 정리했다. [0.175.0 릴리스](https://github.com/openai/codex/releases/tag/rust-v0.175.0) · [공식 프로필 안내](https://learn.chatgpt.com/docs/config-file/config-advanced#profiles) |
| B-3 스킬 frontmatter 근거 | 인라인 `effort`는 현재 턴의 남은 구간에 적용된다. `model`은 사용자가 호출한 턴의 모델을 바꿀 수 있다. `scripts/check_skill_frontmatter.py`의 docstring·실패 메시지를 고쳤다. 판정 로직에는 변경이 없다. [frontmatter 레퍼런스](https://code.claude.com/docs/en/skills#frontmatter-reference) |
| B-4 네이티브 원장 | `docs/native-absorption.md`의 `as_of`를 2026-12-14로 올렸다. 코드 리뷰·스케줄링·검증·워크플로·다중 하네스 배포를 갱신하고, 모델 별칭·훅 오류 시 차단·호스트 선언을 추가했다. 기존 행의 상태는 유지했다. 근거와 적용 한계는 아래 원장 기록에 있다. |
| G2 D-3b Codex 매니페스트 | Codex 0.177.4에서 Antigravity 스키마를 쓰는 루트 매니페스트를 건너뛰고 Codex → Claude Code → Cursor 매니페스트 순으로 선택한 결과를 `docs/harnesses.md`에 넣었다. Codex 매니페스트 누락 시 Claude Code용 훅 5개가 등록되는 D-3a 실측도 명시했다. D-3a의 생성물 가드 변경은 후속 범위다. [Codex 플러그인 형식](https://developers.openai.com/plugins/build/plugins) |
| G2 D-1 Cursor 탐색 | `docs/harnesses.md`의 스킬 전용 단정을 기본 폴더 탐색 설명으로 고쳤다. 경로 필드가 생략된 `agents/`·`rules/`의 `.md`도 탐색 대상이다. 킷 frontmatter와 Claude 모델·도구 값의 런타임 처리는 미측정이다. 기존 Cursor 문서 URL이 열람 시 Grok Build로 리디렉션되어, 기본 폴더 탐색은 Cursor 공식 플러그인 저장소의 작성 지침으로도 대조했다. [기존 문서 URL](https://cursor.com/docs/reference/plugins) · [Cursor 공식 작성 지침](https://github.com/cursor/plugins/blob/main/create-plugin/skills/create-plugin-scaffold/SKILL.md) |
| G2 D-2 Antigravity 규칙 크기 | `docs/harnesses.md`에 공식 상한 24,000바이트, 현재 export 경고 기준 24,576바이트, 합산 상시 규칙 20,000토큰을 적었다. `harness-export` 본문에는 파일 한도와 합산 예산을 설명했다. 현재 진입점 파일은 둘 다 파일 한도 이내다. 세션 절단과 합산 사용량은 미측정이다. [Antigravity 규칙](https://antigravity.google/docs/rules/) |
| G2 D-4 Antigravity 수동 스킬 | 기각. Review-Agy R2가 1.5.30 세션의 모델 프롬프트에서 해당 3종이 빠진 것을 관측했다. `README.md`와 `docs/harnesses.md`에 실측한 14종 노출을 적었다. [Antigravity 스킬](https://antigravity.google/docs/skills/) |
| R2 Antigravity 집계 | `README.md`와 `docs/harnesses.md`에 agy 1.5.30에서 `trigger`가 없는 규칙 12종과 잘못된 `model` tier의 에이전트 15종을 건너뛰며, 설치 출력은 `rules/CHECKSUMS.sha256`·`rules/VERSION`을 합쳐 14개로 센다고 적었다. 구조 변경은 5.11.0 후속이다. |
| R2 FX2 경고 | FX2의 `ab67fe7`에 `version`·`logo`가 추가된 상태를 기준으로 `docs/harnesses.md`를 맞췄다. `hooks/hooks.json: never loaded`가 남는 경고다. 이 브랜치는 문서만 바꾸며 매니페스트는 FX2와 통합할 때 바뀐다. |

### 원장 갱신 근거

- `/review` 별칭(2.1.223), 버그·`CLAUDE.md` 위반 중심 리뷰와 심각도(2.1.328),
  루트·폴더 `REVIEW.md`(2.1.333·2.1.334), `/schedule` 명칭과 `/routines` 호환(2.1.332),
  `/workflows`의 `p` 재개(2.1.345)를 벤더 기록에서 확인했다. 내장 `/verify`는
  공식 명령 목록을 근거로 앱을 빌드·실행해 관찰하는 스킬로 바꿔 적었다.
  [Claude Code 변경 기록](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)
  · [명령 목록](https://code.claude.com/docs/en/commands)
- Claude Code의 `fable`·`best` 모델 별칭, 서브에이전트의 `fable`, 훅 오류·시간 초과 시
  `onFailure: "block"`, 매니페스트 `network.hosts`를 확인했다. 트랙 B에서
  `claude plugin validate plugins/common --strict`(2.1.346) → rc 0,
  `Hosts not declared` 안내를 관측했다. [모델](https://code.claude.com/docs/en/model-config)
  · [서브에이전트](https://code.claude.com/docs/en/sub-agents)
  · [훅](https://code.claude.com/docs/en/hooks) · [매니페스트](https://code.claude.com/docs/en/plugins-reference)
- 제안된 8행에서 근거가 있는 내용을 반영했다. Agent Plugins 1.1.0의 이식형 훅은
  Antigravity App 문서로 확인했다. Codex 0.175.0의 `plugin.json` 훅 선언은 별도 계약이다.
  Hermes에서 이식형 훅이 동작한다는 근거는 없으므로 관찰 후보까지만 적었다.
  [Antigravity 플러그인](https://antigravity.google/docs/build-plugins/)
  · [Codex 0.175.0](https://github.com/openai/codex/releases/tag/rust-v0.175.0)

### 변경한 스킬 본문

- `auto-dev`의 리뷰 선택지는 킷의 `review`를 이름으로 가리킨다.
- `review`의 조건부 의견 처리 예시는 호출 인자만 보여준다.
- `harness-export`는 Antigravity의 파일 한도와 합산 예산을 설명한다.

세 파일과 나머지 배포 스킬의 frontmatter는 바뀌지 않았다. 행동 eval 대상은 위 세 파일이다.

## 재현 및 검증

- B-1: `curl -fsSL https://code.claude.com/docs/en/commands.md`(rc 0)의 명령 표와 별칭을
  `plugins/common/skills/*/SKILL.md`의 이름과 비교했다. 교집합은 `debug, review`다.
  격리한 Claude 설정 디렉토리와 네트워크 차단으로 실행한
  `claude --plugin-dir plugins/common plugin details hiway-kit` → rc 0,
  `Skills (17)` 목록에 `debug`·`review`가 함께 나왔다.
- B-2: 임시 `CODEX_HOME`에서 `codex --version` → rc 0, `codex-cli 0.177.4`.
  `codex --help`, `codex -c x=y --help`, `codex exec --help`는 모두 rc 0이며
  `Deprecated. Override a legacy configuration key.`와 `--profile`의
  `$CODEX_HOME/<name>.config.toml` 안내를 출력했다. 도움말 결과는 실제 키 적용 여부를
  검사하지 않는다. 설정 변경이나 로그인은 없었다.
- G2 D-3b: G2가 수행한 격리 `codex plugin marketplace add <worktree>` →
  `codex plugin add hiway-kit@hiway-kit-marketplace` → `codex app-server`의
  `plugin/read`·`hooks/list` 요청은 rc 0이었다. 현행 구성의 훅 출처는
  `hooks/hooks-codex.json`(2건, `trustStatus: untrusted`), Codex 매니페스트만 뺀
  변형 F에서는 `hooks/hooks.json`(5건)으로 바뀌었다. 루트가 Agent Plugins 스키마인
  변형 M은 루트의 버전과 `FROM-ROOT-EXT` 이름을 반환했다.
- G2 D-2: `wc -c AGENTS.md GEMINI.md` → rc 0, `18388 AGENTS.md`, `18294 GEMINI.md`.
- G2 D-4: Review-Agy R2 S1의 설치 스킬 목록 17종과 `disable-model-invocation`
  frontmatter 검색 3종을 같은 상주 세션의 `<skills>` 항목과 대조했다. 모델 입력은
  14종이었고 세 스킬은 나오지 않았다. 이 결과는 해당 세션의 관측이다.
- R2 Antigravity 집계: G C1의 `agy plugin validate --json plugins/common` → rc 1,
  `27 errors, 2 warnings`, `agents 0`, `rules 0`. A4의 격리된
  `agy plugin install <worktree>/plugins/common` → rc 0, `rules: 14 installed`.
  두 메타데이터 파일의 실제 이름은 `ls plugins/common/rules`(rc 0)에서 확인했다.
- R2 FX2 경고: FX2의 `agy plugin validate`에서 rc 1과 에러 27개는 유지됐다.
  `no version` 경고와 `no logo` 노트는 사라지고 `hooks/hooks.json: never loaded`가
  남았다. 생성 매니페스트 변경은 FX2의 `ab67fe7`이다.

### 실패 확인 → 수정 → 되돌려 확인

임시 문서 검사 스크립트를 `/usr/bin/python3 -I`로 실행했다. 되돌려 확인은 작업 파일을
바꾸지 않고 `git show 19f08ff:<path>`에서 검사 입력을 읽었다. B-3은 문서 비교와 함께
임시 `effort: high` 스킬을 검사기에 넣어 진단까지 확인했다.

| 범위 | 수정 전 | 수정 후 | 기준 커밋 재검사 |
| --- | --- | --- | --- |
| 최초 FX5 8개 항목 | rc 1, 8건 실패. 맨 `/review` 안내, 레거시 effort 예시, `세션 끝까지` 진단, 원장 날짜, 세 호스트의 안내 누락 | rc 0, 8건 통과 | rc 1, 8건 실패 |
| R2 집계 추가 | rc 1, `rules/CHECKSUMS.sha256` 누락 | rc 0, 9건 통과 | rc 1, 9건 실패 |
| R2 D-4 반증과 FX2 경고 추가 | rc 1, 14종 노출·`logo` 반영 누락 | rc 0, 10건 통과 | rc 1, 10건 실패 |

### 완료 게이트

Control의 결정에 따라 전체 게이트(`scripts/verify-done.sh`, pytest 포함)는 FX1~FX6 통합
브랜치에서 한 번 실행한다. FX5에서는 고정 venv(pytest 9.1.1, ruff 0.16.1)로 아래
검사를 재실행했다.

| 명령 | 결과 |
| --- | --- |
| `./.venv/bin/python scripts/check_doc_refs.py` | rc 0, 문서 114개와 도식 1개 검사 |
| `./.venv/bin/python scripts/check_doc_counts.py` | rc 0, 에이전트 15종·스킬 17종·규칙 12종 일치 |
| `./.venv/bin/python scripts/check_local_traces.py` | rc 0, 추적 텍스트 651개 검사 |
| `./.venv/bin/python scripts/check_injection_budget.py` | rc 0, 프로젝트 지침 42,819 / 43,008바이트 |
| `./.venv/bin/ruff check scripts/check_skill_frontmatter.py scripts/tests/test_check_skill_frontmatter.py` | rc 0, 수정 파일 2개 통과 |

앞선 `git diff --check`, `check_skill_frontmatter.py`(스킬 17종), `check_unicode_safety.py`,
`check_old_names.py`, 수정한 Python 파일의 `ruff format --check`도 모두 rc 0이다.
마감 대조에서 D-4 기각과 FX2의 경고 정정을 확인했다. `CLAUDE.md`는 스킬 표의 공백을
줄여 기준 커밋의 24,649바이트에서 24,477바이트로 줄었다.

## CHANGELOG 조각

### Fixed

- Use `/hiway-kit:review` and `/hiway-kit:debug` in Claude Code where the short names select built-ins.
- Use Codex configuration profiles for per-run model and effort settings. Document the deprecation of `-c` and `--config`.
- Describe skill frontmatter overrides in terms of the current turn in the validation diagnostic.
- Describe Cursor's folder discovery for agents and rules and mark the kit's runtime behavior as unmeasured.
- Align the Antigravity validation warning with the release manifest and explain why 14 copied entries include only 12 rule files.

### Changed

- Refresh the native absorption ledger with current Claude Code, Codex and Antigravity features and versioned evidence.

### Added

- Document Codex 0.177.4 manifest selection, Antigravity's 24,000-byte rule limit and the measured 14-skill model roster on agy 1.5.30.
