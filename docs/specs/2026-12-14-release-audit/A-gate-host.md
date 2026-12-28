---
status: current
as_of: 2026-12-14
---

# 트랙 A — 완료 게이트 + 현행 호스트 실측 (5.10.0 후보 `c05c112`)

- 날짜: 2026-12-14 · 기준 커밋 `c05c112`(시작 시 `git rev-parse --short HEAD` 로 확인) · 읽기·실측 전용, 코드는 고치지 않았다
- 실측 도구: Claude Code 2.1.346 · Codex CLI 0.177.4 · Antigravity(agy) 1.5.30 · `/usr/bin/python3` 3.9.6 ·
  고정 venv(pytest 9.1.1·ruff 0.16.1 = 핀) · shellcheck 0.11.0(핀 일치) · gitleaks 8.30.1(핀 일치)
- 경로 표기: `<wt>` = 이 워크트리, `$S` = 세션 스크래치 디렉토리(레포 밖), `$FH` = 임시 HOME
- **측정 환경 주의**: 동시 로컬 부하로 측정 중 load average 가 **190~270** 이었다.
  시간 의존 테스트의 판정은 이 부하를 감안해 읽어야 한다

## 요약

| 항목 | 결과 |
| --- | --- |
| `scripts/verify-done.sh` | **rc=1 — 40 pass / 1 fail**(§4 pytest: 2건 실패). 다른 섹션은 전부 green |
| 로컬 도구 버전 차이 경고 | **없음** — ruff·pytest·shellcheck·gitleaks 전부 핀과 같은 버전이었다 |
| Python 3.9 로드 | hooks 5 · tools 26 · `setup/session-check.py` 전부 `py_compile` + import 성공 |
| 훅 실동작(5종 × 4입력 × 4 cwd) | 문서 약속(fail-open/fail-closed)과 어긋나는 것 **없음**. 진단 품질 문제 1건(low) |
| `claude plugin validate` | 플러그인·마켓플레이스 모두 rc=0(`--strict --profile directory` 포함) |
| 생성물 드리프트 | build-targets·directory·hermes·codex-zip·site-redirects `--check` 전부 rc=0 |
| Codex 0.177.4 | 임시 CODEX_HOME 에 마켓 추가·설치 성공, 모델에 보이는 스킬 14개(=17−수동 전용 3) |
| Antigravity 1.5.30 | validate rc=1(27 errors — 문서에 적힌 15+12와 같다) + 문서에 없는 warning 2건 |
| `setup.sh` | 임시 HOME·임시 레포에서 설치·재실행·dry-run·제거 rc=0. 실제 HOME 변경 없음(전후 stat 비교) |

결함: **확인됨 6건**(medium 1 · low 5), **의심 3건**(low 3). 정보성 관찰 2건은 결함으로 세지 않았다.

## 결함 표

| # | 심각도 | 상태 | 내용 | 재현 명령 | 기대 vs 실제 | 고칠 파일(추정) |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | medium | 확인됨 | `test_leader_exit_sampling_uses_cleanup_deadline` 이 **macOS 에서 경쟁 조건으로 간헐 실패**한다. 테스트가 `python -c pass` 자식을 띄우고 `ResourceGuard(p, …)` 를 만드는데, 생성자가 `os.getpgid(p.pid)` 를 부르기 전에 자식이 이미 끝나 있으면 macOS 는 **좀비에도 ESRCH** 를 돌려준다(Linux 는 좀비의 pgid 를 돌려준다 — 그래서 ubuntu CI 에서는 안 드러난다). 그러면 생성자가 `IndexUnavailable("Cannot verify indexed child process group")` 을 던진다. macOS 기여자의 로컬 게이트가 코드 변경 없이 red 가 된다 | `./.venv/bin/python -m pytest -q -p no:cacheprovider "tests/hooks/test_lsp_index_resources.py::ResourceContracts::test_leader_exit_sampling_uses_cleanup_deadline"` 3회 → **rc 0·1·1**. 좀비 거동 확인: `/usr/bin/python3 -I -c "import subprocess,os,time,sys; p=subprocess.Popen([sys.executable,'-c','pass'],start_new_session=True); time.sleep(1); os.getpgid(p.pid)"` → `ProcessLookupError: [Errno 3] No such process` | 기대: 결정적으로 pass. 실제: `lsp_index_resources.py:178 ProcessLookupError` → `:180 IndexUnavailable` | `tests/hooks/test_lsp_index_resources.py:242`(자식을 살려 두고 guard 생성 뒤 종료시키기 — 예: stdin 을 읽고 끝나는 자식) |
| A2 | low | 확인됨 | `verify-done.sh` §4 가 pytest 실패 시 **실패한 테스트 이름을 인쇄하지 않고**, 원 출력(`$TMPD/pytest`)은 종료 시 지운다. 출력은 `✗ pytest failed (see: .venv/bin/python -m pytest)` 한 줄이다. 전체 실행이 이 기기에서 약 18분이라, 간헐 실패(A1·A4)의 근거가 게이트 종료와 함께 사라진다 — warning-signal §측정 2(«비결정적 대상은 원 출력도 남긴다»)와 어긋난다. 이번 실측도 실패 이름을 `.pytest_cache/v/cache/lastfailed` 에서야 복구했다 | `bash scripts/verify-done.sh > "$S/verify.log" 2>&1; echo rc=$?` → rc=1, 로그 18행이 위 한 줄뿐 | 기대: FAILED 줄(또는 short summary) 인용. 실제: 판정만 남는다 | `scripts/verify-done.sh` §4(199–207행 근처) |
| A3 | low | 확인됨 | Antigravity 1.5.30 `agy plugin validate` 가 **문서에 없는 warning 2건**을 낸다: ① `plugin.json: no version: the plugin marketplace in Antigravity doesn't list a plugin without one` ② `hooks/hooks.json: never loaded: plugin hooks are read only from hooks.json at the plugin root`. 생성 매니페스트(`plugins/common/plugin.json`)에는 `version` 이 없다(`packaging/targets.json` antigravity 의 `optionalFields` 가 `description`·`$schema` 뿐). error 27건(agent tier 15 + rule `trigger` 12)은 `docs/harnesses.md` 의 1.5.21 기록과 같아 회귀는 아니다 | `HOME=$(mktemp -d) agy plugin validate plugins/common --strict` → rc=1, `27 errors, 2 warnings` | 기대: 문서가 현행 validate 결과를 설명. 실제: 문서는 1.5.21 기준 error 만 적었다(warning·version 누락 언급 없음) | `packaging/targets.json`(version 매핑 여부 결정), `docs/harnesses.md#antigravity`(1.5.30 결과 갱신) |
| A4 | low | 확인됨 | Antigravity 1.5.30 `agy plugin install` 이 `rules: 14 installed` 라고 보고하며 **규칙이 아닌 `CHECKSUMS`·`VERSION` 을 규칙으로 센다**(실제 규칙 파일은 12개, validate 는 `rules 0` 이라 함). 사용자에게 «규칙 14개 설치»로 보여 규범이 도착한다고 오해할 수 있다(문서는 규칙이 런타임에 도착하지 않는다고 적는다) | `HOME=$(mktemp -d) agy plugin install "<wt>/plugins/common"` → rc=0, `✔ rules : 14 installed (CHECKSUMS, VERSION, agent-delegation-chain, …)` | 기대: 규칙 아님/미적용이 드러남. 실제: 14개 «설치»로 표시 | `docs/harnesses.md#antigravity`(설치 출력의 의미를 한 줄 설명) — 또는 Antigravity 판 패키징에서 `rules/` 제외 검토 |
| A5 | low | 확인됨 | `stop-validator.py` 에 `transcript_path` 가 문자열이 아닌(list) 입력이 오면 타입 검사 대신 최상위 catch 로 떨어져 `[stop-validator] unexpected error, allowing stop: expected str, bytes or os.PathLike object, not list` 를 stderr 에 낸다. **fail-open 자체는 문서대로**이고 rc=0 이다 — 진단 품질 문제다. git 이 수정된 `.py` 를 보는 cwd 에서만 재현된다(그 외에는 transcript 를 읽기 전에 반환) | 미추적 `a.py` 가 있는 임시 git 레포 cwd 에서 `printf '{"hook_event_name":"Stop","transcript_path":["a"]}' \| env -i HOME="$FH" PATH=/usr/bin:/bin CLAUDE_PLUGIN_ROOT=<wt>/plugins/common /usr/bin/python3 <wt>/plugins/common/hooks/stop-validator.py` → rc=0 + 위 stderr | 기대: 비문자열 경로를 명시적으로 무시(조용히 허용). 실제: «unexpected error» 경로 | `plugins/common/hooks/stop-validator.py`(transcript_path 타입 가드) |
| A6 | low | 확인됨 | `setup.sh --help` 가 없다 — `Unknown option: --help` 로 rc=1. 옵션(`--force`·`--status`·`--migrate`·`--uninstall`·`--dry-run`)은 파일을 읽어야 알 수 있다 | `env -i HOME="$FH" PATH=… bash setup.sh --help` → rc=1 | 기대: 사용법 출력 rc=0. 실제: 오류 | `setup.sh`(옵션 파서 50–57행) |
| A7 | low | 의심 | 같은 경쟁 패턴(`-c pass` 자식 → `ResourceGuard` 생성)이 `test_lsp_index_resources.py:265`·`:286` 에도 있다. 이번 실측에서 실패는 관측되지 않았다 | 읽기만 함 | A1 과 같은 실패가 가능해 보임 | `tests/hooks/test_lsp_index_resources.py:265,286` |
| A8 | low | 의심 | `tests/hooks/test_code_intel.py::test_budget_is_shared_across_version_preflight_and_query` 가 전체 실행(load ~250)에서 1회 실패했으나 **단독 8회는 전부 pass**. 원 출력은 A2 때문에 남지 않아 원인을 판정할 수 없다 — 부하 의존 간헐 실패로 추정 | `./.venv/bin/python -m pytest -q -p no:cacheprovider "tests/hooks/test_code_intel.py::test_budget_is_shared_across_version_preflight_and_query"` ×8 → 전부 rc=0 | 판정 불가(근거 소실) | `tests/hooks/test_code_intel.py:132`(확인 후) |
| A9 | low | 의심 | 제품 코드 쪽: macOS 에서 색인 자식(LSP 서버)이 `ResourceGuard` 생성 전에 곧바로 죽으면, «서버가 즉시 종료함» 대신 `Cannot verify indexed child process group` 으로 보고될 것으로 보인다(A1 과 같은 ESRCH). fail-closed 라 안전하지만 원인 메시지가 오도한다 | 읽기만 함(`plugins/common/tools/lsp_index_resources.py:176–180`) | — | `plugins/common/tools/lsp_index_resources.py` |

### 정보성 관찰(결함으로 세지 않음)

- **I1** `claude plugin validate plugins/common` 이 `Hosts not declared: list what these parts reach under "network.hosts" in plugin.json` 을 출력한다.
  `--json` 의 `manifest.warnings` 는 비어 있고 `--strict --profile directory` 도 rc=0 이라 오류·경고가 아닌 안내다. 2.1.346 에서 새로 보이는 필드이므로 디렉토리 심사에 영향이 있는지는 별도로 봐야 한다.
- **I2** `setup.sh` 는 5.10.0 체크아웃에서 돌려도 플러그인은 GitHub `This-HW/hiway-kit` main(실측 시 **5.9.1**)을 깔고, pre-commit 은 로컬 체크아웃(5.10.0) 사본을 심는다.
  CLAUDE.md 에 «setup.sh installs the DIRECT path»(main HEAD)라고 적혀 있어 문서와 일치한다. 다만 출시 전 시험에서 플러그인과 git 훅의 판이 다를 수 있다.

## 단계별 실측

### 1. 완료 게이트

- `python3 -m venv .venv && ./.venv/bin/python -m pip install "pytest==9.1.1" "ruff==0.16.1"` → rc=0 (`.venv` 는 gitignore 대상)
- `bash scripts/verify-done.sh > "$S/verify.log" 2>&1` → **rc=1**, 20분 24초. 결과 줄: `기계 검사 결과: 40 pass / 1 fail`
  - 실패: §4 `✗ pytest failed` — `lastfailed` 기준 2건:
    `test_lsp_index_resources.py::ResourceContracts::test_leader_exit_sampling_uses_cleanup_deadline`(A1), `test_code_intel.py::test_budget_is_shared_across_version_preflight_and_query`(A8)
  - `!` 표시 2줄(실패 아님): §20 `검사하지 못한 파일 2건`(바이너리 `icon.png`·`.idx` — 정상), §21 `pre-commit 이 킷 소유가 아니다(마커 없음) — 대조 생략`(이 워크트리의 로컬 훅 상태, 레포 결함 아님)
  - **로컬 도구 버전 차이로 생긴 경고: 0건.** ruff `v0.16.1`, pytest 9.1.1(핀 불일치 경고 없음), shellcheck 0.11.0, gitleaks 8.30.1. §24 gitleaks: `origin/main 에 없는 커밋 13개 — 발견 0`
- 재실행: 위 두 테스트 단독 3회 → rc 0·1·1(A1 만 실패), code_intel 테스트 단독 5회 추가 → 전부 rc=0

### 2. Python 3.9 로드 (`/usr/bin/python3` = 3.9.6)

- 각 파일을 `py_compile.compile(doraise=True)` 한 뒤 그 디렉토리를 `sys.path` 에 넣고 import: `hooks/*.py` 5 · `tools/*.py` 26 · `setup/session-check.py` → **전부 rc=0**
- 첫 시도에서 `lsp_index_coverage`·`lsp_index_inputs`·`session_history` 가 실패했는데, `spec_from_file_location` 으로 `sys.modules` 등록 없이 실행해 3.9 의 `dataclasses` 가 모듈을 찾지 못한 **측정 도구 쪽 원인**이었다. 일반 `import` 로는 3종 모두 `ok 3.9.6`. 결함 아님

### 3. 훅 실동작

`hooks.json`(session-check · session-start · protect-sensitive · auto-format · stop-validator)과 `hooks-codex.json`(auto-format · `session-start --portable-only`)의 훅 전부.
입력 4종(정상 · 빈 stdin · 깨진 JSON · 경로 필드가 list/dict) × cwd 4종(git 아님 · 일반 git 레포 · 연결된 워크트리 · `공백 한글 dir` 경로) = 128회.
`env -i HOME="$FH" PATH=/usr/bin:/bin TMPDIR=<임시> CLAUDE_PLUGIN_ROOT=<wt>/plugins/common /usr/bin/python3 <hook>` 형태로 실행했다.

| 훅 | 정상 | 빈 stdin | 깨진 JSON | 경로 list/dict | 문서와 비교 |
| --- | --- | --- | --- | --- | --- |
| session-check | rc0, 빈 additionalContext | rc0 | rc0 | rc0 | 일치(진짜 결함일 때만 경고) |
| session-start / `--portable-only` | rc0, 킷 루트·규칙 주입 | rc0 | rc0 | rc0 | 일치 |
| protect-sensitive (Read 일반 파일) | rc0 | rc0 | **rc2 차단**(`JSONDecodeError`) | **rc2 차단**(`'file_path' 가 문자열이 아니다(list)`) | 일치(fail-closed) |
| protect-sensitive (Read `.env`) | **rc2 차단** | rc0 | rc2 | rc2 (dict) | 일치 |
| protect-sensitive (Grep) | rc0 | rc0 | rc2 | rc2 (`'path'` list) | 일치 |
| auto-format | rc0 | rc0 | rc0 | rc0 | 일치(fail-open) |
| stop-validator | rc0 | rc0 | rc0 | rc0 (한 cwd 에서 A5 stderr) | fail-open 일치, 진단 품질 A5 |

cwd 4종의 결과는 A5 의 stderr 1건을 빼면 같았다. 추가 확인한 protect-sensitive 경계 입력(전부 docstring 계약대로다):
도구 이름 없는 깨진 JSON → rc0, `not json` → rc0, `[]` → rc0, `{"tool_name":"Read"}`(경로 없음) → rc0,
`tool_input` 이 문자열 → rc2, Bash `cat .env` → rc0. Bash 는 범위 밖이라고 CLAUDE.md 에 적혀 있다.

### 4. Claude Code CLI 검증 (2.1.346)

- `claude plugin validate plugins/common` → rc=0 (`✔ Validation passed`, 디렉토리 검사 `found nothing to report`)
- `claude plugin validate plugins/common --strict --profile directory` → rc=0
- `claude plugin validate plugins/common --json` → rc=0, `manifest.errors=[]`, `warnings=[]`, `directory.findings=[]`
- `claude plugin validate .`(마켓플레이스) → rc=0 · `--strict` → rc=0

### 5. 생성물 드리프트 (`/usr/bin/python3 -E -s scripts/<x>.py --check`)

| 스크립트 | rc | 출력 끝 |
| --- | --- | --- |
| build-targets.py | 0 | `생성물 22개 모두 SSOT와 일치 · edition 1개 AP v1 계산 판정 통과` |
| build-directory-branch.py | 0 | `디렉토리판 트리 3b373408d015 (원본 c05c112, 제외 8개)` |
| build-hermes-branch.py | 0 | `판 트리 ac76abf6… (원본 c05c112)`, skills 15 |
| build-codex-zip.py | 0 | `검사 통과` |
| build-site-redirects.py | 0 | `pages 39 · feeds 29 · static 1 · 404 1 → 파일 70개` |

(`-I` 로 돌리면 `edition_tree` import 실패 — `-I` 가 스크립트 디렉토리를 `sys.path` 에서 빼는 측정 쪽 원인이다. 게이트·CI 는 `python3 scripts/…` 로 부른다.)

### 6. Codex 0.177.4 · Antigravity 1.5.30

- Codex: `codex plugin` 에 validate 명령이 없다(`unrecognized subcommand 'validate'`). 대신 임시 `CODEX_HOME`=`HOME` 에서 왕복 설치했다:
  - `codex plugin marketplace add <wt>` → rc0 · `codex plugin add hiway-kit@hiway-kit-marketplace` → rc0, 캐시 `…/hiway-kit/5.10.0` · `codex plugin list` → `installed, enabled 5.10.0`
  - `codex debug prompt-input "hi"`(로그인 불필요) → rc0, 모델에 보이는 킷 스킬 14개 = 17 − `disable-model-invocation: true` 3종(harness-export·skill-forge·using-hiway-kit). 일치
  - `codex features list`: `hooks stable true`, `plugin_hooks removed`. `hooks-codex.json` 의 `additionalContextLimit` 은 Codex 바이너리 문자열에 15회 나와 인식되는 필드로 보인다(문자열 근거라 «의심» 수준이며 결함은 아님)
  - **확인 못 한 것**: Codex 세션 안에서 훅이 실제로 발화하는지(세션·훅 신뢰 승인이 필요해 하지 않았다)
- Antigravity: `HOME=$(mktemp -d)` 에서
  - `agy plugin validate plugins/common --strict` → rc=1, `27 errors, 2 warnings`, `skills 17 · agents 0 · rules 0 · hooks 0` (A3)
  - `agy plugin install <wt>/plugins/common` → rc0 (skills 17, «rules 14» — A4) · `agy plugin list` → `hiway-kit (enabled, 5.10.0)` · `agy plugin uninstall hiway-kit` → `Uninstalled`
  - 임시 HOME 밖에 쓴 흔적 없음(`ls -A $AH` → `.gemini` 만)

### 7. setup.sh (임시 HOME + 임시 git 레포)

실행 전 `setup.sh` 전체를 읽었다. 쓰기 대상은 `$HOME/.claude/.setup-state.json`, `$HOME/.claude/git-templates`(대화형 승인 시), `git config --global`(승인 시),
현재 레포 `.git/hooks/pre-commit`, `claude plugin`/`codex plugin` 설치다. 전부 `$HOME` 기준이거나 묻고 나서 쓴다. 그래서
`env -i HOME="$FH" PATH=<claude·homebrew·/usr/bin·/bin> bash setup.sh … </dev/null`(비대화형)로 돌렸다.

| 명령 | rc | 결과 |
| --- | --- | --- |
| `--help` | 1 | `Unknown option: --help` (A6) |
| `--uninstall --dry-run`(설치 전) | 0 | 할 일 없음 |
| `--dry-run` 단독 | 1 | `--dry-run 은 --uninstall 과 함께만` — 의도대로 |
| (인자 없음) 설치 | 0 | 마켓 추가·`hiway-kit@hiway-kit` user 설치(5.9.1, I2) · Codex/templateDir 은 비대화형이라 건너뜀 · pre-commit 설치 |
| `--status` | 0 | `completed: [plugin-common]` |
| 재실행 | 0 | 멱등 — 플러그인 단계 건너뜀, `pre-commit 이미 존재, 스킵` |
| `--uninstall --dry-run` | 0 | pre-commit·상태 파일 삭제 예정 표시, 플러그인은 안내만 |
| `--uninstall` | 0 | pre-commit·상태 파일 삭제, 플러그인 제거는 안내만(문서대로) |

실제 HOME 확인: 실행 전후로 `~/.claude/.setup-state.json`·`~/.claude/plugins/installed_plugins.json`·`~/.claude/plugins/known_marketplaces.json`·`~/.claude/settings.json`,
`~/.gitconfig`, `~/.config/git/config`, `~/.claude/git-templates`, `~/.codex/config.toml` 의 mtime·크기를 `stat` 으로 비교했다 → **차이 없음**.
마켓 clone 은 SSH 로 이뤄졌다. OpenSSH 는 `HOME` 이 아니라 passwd 의 홈에서 키를 읽으므로 실제 SSH 설정을 **읽기**로 사용했다. 쓰기는 관측되지 않았다.

## 어디까지 봤는가 / 보지 않은 것

- 본 것: 위 7단계 전부. 훅은 문서 계약(fail-open/closed) 수준까지 봤고, 각 훅의 기능 정확성(예: auto-format 이 실제로 포맷하는지)은 범위 밖이다
- 보지 않은 것: Codex·Antigravity·Claude Code **세션 안에서** 훅·스킬이 실제로 발화하는지(로그인·세션 시작 금지 조건), Cursor(이 기기에 없음), CI 환경(ubuntu)에서의 A1 재현
