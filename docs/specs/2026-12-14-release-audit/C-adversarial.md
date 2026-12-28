---
status: current
as_of: 2026-12-14
---

# 트랙 C — 배포 코드 적대적 리뷰 (기준 `c05c112`)

읽기·재현 전용 감사다. 코드는 고치지 않았다. 재현은 전부 임시 디렉토리(아래 `<scratch>`)에서 했고,
일회성 실행은 `/usr/bin/python3 -I`, 테스트는 레포 고정 venv 로 돌렸다.
«확인됨»은 재현 명령과 rc·출력이 있는 것, «의심»은 읽기만으로 추정한 것이다.

## 요약 (확인됨 high → 의심 순)

high 등급으로 확인된 결함은 없다.

| # | 심각도 | 상태 | 위치 | 한 줄 |
| --- | --- | --- | --- | --- |
| C-1 | medium | 확인됨 | `plugins/common/hooks/stop-validator.py:285-298`, `:467-471` | 비ASCII 이름의 `.py`(한글 등)를 git 이 따옴표로 감싸 내보내서, 그 파일은 lint·pytest 검증에서 빠진다. 실패하는 테스트가 있어도 통과한다 |
| C-2 | medium | 확인됨 | `plugins/common/hooks/session-start.py:109`, `:191` | 클론한 레포의 `docs/plans/*/plan.md` 가 `/dev/zero` 를 가리키는 심링크면 SessionStart 에서 메모리가 끝없이 늘고(4초에 1.47 GB), 타임아웃이 나서 규칙 주입이 통째로 빠진다 |
| C-3 | low | 확인됨 | `plugins/common/hooks/auto-format.py:128-132` | 경로의 **조상 디렉토리** 중 하나라도 심링크면 모든 파일 포맷을 아무 말 없이 건너뛴다 |
| C-4 | low | 확인됨 | `plugins/common/hooks/stop-validator.py:634` | 실패한 테스트 출력에 `No module named pytest` 라는 글자가 있으면 "pytest 미설치"로 보고 통과시킨다 |
| C-5 | low | 확인됨 | `plugins/common/setup/session-check.py:76`, `:112`, `plugins/common/hooks/hooks.json:13` | 검사 대상 경로에 FIFO 가 있으면 `open()` 이 무기한 블록한다. session-check 에는 `timeout` 이 없다(동기 SessionStart) |
| C-6 | low | 확인됨 | `scripts/bump-version.sh:81` | 쉘 변수를 Python 소스 문자열 안에 넣는다. 경로에 `'` 가 있으면 문법 오류가 나고 "JSON 파싱 실패?"라는 틀린 메시지를 낸다 (메인테이너 전용) |
| C-7 | low | 의심 | `plugins/common/hooks/utils.py:100-128` | git 저장소 밖에서는 루트까지 최대 40단계를 거슬러 올라가며 상위의 `ruff.toml`·`pyproject.toml[tool.ruff]` 를 그 프로젝트의 동의로 본다 |
| C-8 | low | 의심 | `plugins/common/hooks/stop-validator.py:654-693` | C-1 의 같은 목록이 auto-dev 마커 지문(`_worktree_state_hash`)에도 쓰여서, 비ASCII `.py` 를 바꿔도 지문이 그대로다 |

확인됨 6건, 의심 2건.

---

## C-1 — stop-validator 가 비ASCII 경로의 `.py` 를 보지 못한다 (medium, 확인됨)

- **위치**: `stop-validator.py:285-298`(`get_modified_py_files`)과 `:467-471`(`_untracked_py_files`).
  `git diff --name-only`·`git ls-files --others` 를 `core.quotePath=false` 나 `-z` 없이 부른다.
  git 기본값(`core.quotePath=true`)은 0x80 이상 바이트가 든 경로를 `"test_\355\225\234\352\270\200.py"` 처럼
  따옴표로 감싸 내보낸다. 그러면 `f.endswith(".py")` 가 거짓이라 그 파일은 목록에서 빠진다.
- **같은 레포 안의 대조**: `plugins/common/setup/pre-commit:34,101,122,128,170` 과 `skills/review/SKILL.md:68,70`
  은 `-c core.quotePath=false` 를 쓴다. 이 함정을 알면서 stop-validator 에만 적용하지 않았다.
- **재현** (`<scratch>/repoA`: 빈 커밋 하나, pytest 가 든 `.venv`, `ruff.toml` 없음):

  ```
  $ printf 'def test_x():\n    assert False\n' > test_ascii.py
  $ printf 'def test_x():\n    assert False\n' > "test_한글.py"
  $ git ls-files --others --exclude-standard
  test_ascii.py
  "test_\355\225\234\352\270\200.py"
  $ echo '{"session_id":"s3"}' | /usr/bin/python3 -I <kit>/hooks/stop-validator.py
  rc=0
  {"decision": "block", "reason": "테스트가 실패했습니다. ... test_ascii.py:2: in test_x ...
  $ rm test_ascii.py
  $ echo '{"session_id":"s4"}' | /usr/bin/python3 -I <kit>/hooks/stop-validator.py
  rc=0            (stdout 0 바이트 = allow)
  $ .venv/bin/python -m pytest -q "test_한글.py"
  1 failed in 0.21s
  ```

- **영향**: 파일 이름에 한글이나 악센트 문자가 있는 Python 파일은 Stop 안전망(lint·편집한 테스트 실행)을
  조용히 우회한다. 킷 사용자층이 한국어권이라 실제로 마주칠 가능성이 있다. CI 는 별개다.
- **테스트 공백**: `tests/hooks/test_stop_validator.py` 에 비ASCII 경로 케이스가 없다(`grep` 0건).
- **최소 수정 방향**: 세 git 호출과 `_untracked_py_files` 를 `git -c core.quotePath=false … -z` 로 바꾸고 `\0` 로 나눈다.

## C-2 — `plan.md` 심링크 하나로 SessionStart 메모리 폭주와 규칙 주입 상실 (medium, 확인됨)

- **위치**: `session-start.py:109` `parse_frontmatter()` 의 `filepath.read_text()`, `:191` `_checklist_progress()` 의
  `path.read_text()`. 둘 다 크기 상한도, 일반 파일인지 확인도 없이 파일 전체를 읽는다. git 은 심링크를
  커밋할 수 있으므로 남이 만든 레포를 클론해서 열기만 하면 터진다.
- **재현**:

  ```
  $ mkdir -p docs/plans/2026-01-01-x && git init -q
  $ ln -s /dev/zero docs/plans/2026-01-01-x/plan.md
  $ echo '{}' | CLAUDE_PROJECT_DIR=$PWD CLAUDE_PLUGIN_ROOT=<kit> /usr/bin/time -l timeout 4 \
      /usr/bin/python3 -I <kit>/hooks/session-start.py
          4.55 real         0.12 user         0.70 sys
    1468760064  maximum resident set size
  ```

  4초 만에 RSS 가 1.47 GB 였다. hooks.json 의 `timeout` 은 10초라서 그 시간 동안 계속 늘어난 뒤 죽는다.
- **영향**: (1) 소비자 기기에서 SessionStart 마다 수 GB 를 순간 점유한다. (2) 훅이 타임아웃으로 죽으므로
  RULES·WORKFLOW·LESSONS 주입이 **통째로** 빠진다. 사용자는 규칙 없는 세션인 줄 모른다.
  FIFO 를 가리키는 심링크면 10초 동안 블록한다.
- **최소 수정 방향**: 읽기 전에 `Path.is_file` 로 (심링크를 따라간 뒤) 일반 파일인지 확인하고, `open().read(상한)` 으로 앞
  N KB 만 읽는다(session-check `_frontmatter_name` 이 이미 8 KB 상한을 쓴다).

## C-3 — 심링크 조상 경로에서 auto-format 이 조용히 꺼진다 (low, 확인됨)

- **위치**: `auto-format.py:128-132`. `realpath(abs) != abs` 이면 거절한다. 이 비교는 파일 자신이 심링크일 때만이
  아니라 **경로 중간의 어느 디렉토리든** 심링크일 때 참이다(macOS 의 `/tmp`·`/var`, 사용자가 링크로 걸어 둔 작업 폴더).
- **재현** (`ruff.toml` 이 있는 git 레포, `/tmp` → `/private/tmp`):

  ```
  $ printf 'x=1\n' > a.py
  $ printf '{"tool_name":"Write","tool_input":{"file_path":"/tmp/.../repoD/a.py"}}' | python3 -I <kit>/hooks/auto-format.py
  rc=0                      → a.py: x=1   (포맷 안 됨, 메시지 없음)
  $ printf '{"tool_name":"Write","tool_input":{"file_path":"/private/tmp/.../repoD/a.py"}}' | python3 -I <kit>/hooks/auto-format.py
  ✓ Formatted with ruff: /private/tmp/.../repoD/a.py
  rc=0                      → a.py: x = 1
  ```

- **영향**: 하네스가 논리 경로(심링크를 거치는 경로)로 파일 경로를 넘기는 환경에서는 포맷과 ruff 피드백이
  전부 사라진다. 디버그 모드가 아니면 아무것도 출력하지 않는다. 하네스가 실제로 논리 경로를 넘기는지는 측정하지 않았다.
- **최소 수정 방향**: 파일 자신에만 `os.path.islink()`/`lstat` 를 쓰거나, 검증한 `realpath` 를 그대로 사용 경로로 쓴다(한 번만 resolve).

## C-4 — 테스트 출력 속 문자열 하나가 실패를 "pytest 미설치"로 바꾼다 (low, 확인됨)

- **위치**: `stop-validator.py:634` `if "No module named pytest" in combined: return True`. rc 를 보지 않고 stdout+stderr 의
  부분 문자열로 판정한다.
- **재현**:

  ```
  $ printf 'def test_x():\n    assert False, "No module named pytest"\n' > test_msg.py
  $ echo '{"session_id":"s9"}' | python3 -I <kit>/hooks/stop-validator.py
  rc=0 stdout_bytes=0
  [WARN] pytest not installed — test check skipped
  $ .venv/bin/python -m pytest -q test_msg.py
  1 failed in 0.12s
  ```

- **영향**: 도구 설치 상태를 검사하는 테스트처럼 그 문자열을 출력하는 실패가 있으면 차단 대신 통과한다. 드물지만
  이 판정은 warning-signal §측정 8(실패를 정상값으로 바꾸는 폴백)과 같은 모양이다.
- **최소 수정 방향**: 미설치 판정은 rc 1 이면서 출력이 `<python>: No module named pytest` 한 줄로 시작하는 경우로 좁히거나,
  실행 전에 `python -c "import pytest"` 로 따로 묻는다.

## C-5 — session-check 가 FIFO 에서 무기한 블록하고 타임아웃이 없다 (low, 확인됨)

- **위치**: `session-check.py:76`(venv `bin/*` shebang 읽기), `:112`(`.claude/agents/**/*.md` frontmatter 읽기).
  `open(…, "rb")` 는 FIFO 에서 writer 가 생길 때까지 블록한다. `hooks.json:6-13` 의 session-check 항목은
  `"async": false` 이고 `timeout` 이 없다. 바로 다음의 session-start 에는 `"timeout": 10` 이 있다.
- **재현**:

  ```
  $ mkdir -p .claude/agents && git init -q && mkfifo .claude/agents/review-code.md
  $ echo '{}' | CLAUDE_PROJECT_DIR=$PWD CLAUDE_CONFIG_DIR=<empty> timeout 8 python3 -I <kit>/setup/session-check.py
  rc=124 elapsed=8s
  $ rm .claude/agents/review-code.md; mkdir -p .venv/bin; mkfifo .venv/bin/pytest
  (같은 명령) rc=124 elapsed=8s
  ```

- **영향**: git 은 FIFO 를 담지 못하므로 클론으로 심을 수는 없다. 로컬 도구가 만든 FIFO 가 대상이고, 세션 시작이
  하네스 기본 타임아웃까지 멈춘다. 기본값이 몇 초인지는 이 감사에서 확인하지 않았다. 그래서 low 다.
- **최소 수정 방향**: `os.open(…, O_RDONLY|O_NONBLOCK)` 후 `S_ISREG` 확인, 그리고 hooks.json 의 session-check 에도 `timeout` 을 둔다.

## C-6 — bump-version.sh 가 경로를 Python 소스에 끼워 넣는다 (low, 확인됨)

- **위치**: `scripts/bump-version.sh:81` `python3 -c "…open('$PLUGIN_JSON')…"`. 같은 파일 `:89` 는 `sys.argv` 로 넘긴다.
- **재현** (해당 줄을 그대로 흉내 냈다. 스크립트 자체는 파일을 바꾸므로 돌리지 않았다):

  ```
  $ PLUGIN_JSON="<scratch>/bob's/x/plugin.json"
  $ python3 -c "import json; print(json.load(open('$PLUGIN_JSON'))['version'])"
  rc=1  File "<string>", line 1 … SyntaxError
  ```

  스크립트에서는 `2>/dev/null` 이 이 오류를 삼키고 "JSON 파싱 실패?"라고 안내한다.
- **영향**: 메인테이너 체크아웃 경로에 `'` 가 있으면 릴리스 절차가 원인을 잘못 짚은 메시지로 멈춘다. 배포물에는 들어가지 않는다.
- **최소 수정 방향**: `:89` 처럼 `python3 - "$PLUGIN_JSON" <<'PY'` 를 쓰고 `sys.argv[1]` 로 받는다.

## C-7 — git 밖에서 상위 디렉토리 ruff 설정을 동의로 본다 (low, 의심)

- `utils.py:112-127` 은 `.git` 을 만나면 멈추지만, git 저장소가 아니면 `_MAX_CONFIG_DEPTH`(40)까지, 사실상 `/` 까지
  올라간다. 홈 디렉토리에 `pyproject.toml[tool.ruff]` 나 `ruff.toml` 이 있으면 git 밖의 모든 `.py` 편집에
  `ruff format`·`check --fix` 가 돈다. docstring 이 막으려는 것(프로젝트가 동의하지 않았는데 포맷하는 것)과 어긋난다.
  ruff 자신도 같은 탐색을 하므로 의도된 동작일 수 있어서 의심으로 둔다. 재현하지 않았다(전역 경로 쓰기 금지).

## C-8 — C-1 이 auto-dev 검증 마커 지문에도 번진다 (low, 의심)

- `_worktree_state_hash()`(`:654-693`)는 `get_modified_py_files()` 의 결과로 지문을 만든다. 따라서 C-1 로 빠진
  비ASCII `.py` 는 마커를 만든 뒤 바꿔도 지문이 그대로라 마커가 유효하다고 판정된다. 코드 경로상 C-1 에서 바로
  이어지지만 마커 시나리오 자체를 재현하지는 않았다. C-1 을 고치면 함께 닫힌다.

---

## 결함을 찾지 못한 곳 (본 범위와 시도)

**5.10.0 신규 `tools/model_route.py`·`model_resolve.py`·`model_tiers.json`**: 결함 없음. 시도한 입력은 다음과 같다.
- 패키지 에이전트 15종 전부를 `--agent` 로 실행했다. 옵트인이 없으면 전부 `omit` "disabled" rc 0, 옵트인과 pin 이 있으면 쌍을 반환했다.
- opt-in 파일 변형 13종: pin 값이 정수나 리스트, `deny` 가 문자열, 최상위가 리스트, `pins: null`, 디렉토리, 깨진 JSON,
  10만 단계 중첩, 유니코드 숫자(`gpt-٥-astra`), 끝에 개행이 붙은 slug, 중복 키, `HOME` 미설정. 전부 정해진
  사유로 `omit` 했고 트레이스백은 없었다. `env HIWAY_TIER_ROUTING=codex` 에 opt-in 파일이 깨진 경우도 쌍을 내지 않았다.
- `--check`: `CODEX_HOME`·`--codex-home`, 세대 비교(`5.10` > `5.9`, `05.9`, `5.01`), `pin_missing`·`higher_generation`.
- 스킬 본문의 `route_kit_root`(task-tools-fallback.md)를 추출해 bash·zsh 로 실행했다. 공백이 든 `CODEX_HOME`,
  `plugins` → 공유 스토어 심링크, 버전 두 개(구버전에 라우터 없음), Hermes 와 `SKILL_DIR` 미설정 → rc 1. 모두 문서대로 동작했다.
- 기존 테스트 `tests/hooks/test_model_route.py`·`test_model_resolve.py` 는 전부 통과했다(고정 venv).

**읽었지만 결함을 찾지 못한 곳**: `stop-validator.py` 상태 디렉토리(0700·소유자·lstat), 원자 쓰기, 세션 스코프 카운터.
`feedback_ledger.py` 의 원장·락 경로(공용 gitdir, `_lock_dir_is_safe`, 심링크 소유권, mkstemp+fsync).
`session-start.py` 비신뢰 라벨 정제(`<킷 루트>` 유사 문자 무력화, 은닉 문자). `setup.sh` 앞부분(`set -euo pipefail`, 상태 파일 `sys.argv` 전달).
`intel_runtime.py`·`export_harness.py`·`checklist.py`·`hidden_chars.py` 는 훑어만 봤다. `build-targets.py`·`build-directory-branch.py`·`build-hermes-branch.py`
본문과 `protect-sensitive.py`·`pre-commit`·`git-hooks/` 는 시간 안에 적대 재현을 하지 못했다. **미검토**로 남긴다.

## 재현 환경

- macOS, `/usr/bin/python3`(시스템), 레포 고정 venv 의 pytest·ruff. 모든 픽스처는 `<scratch>` 아래의 임시 git 레포다.
- 사용자 전역 설정은 읽지도 쓰지도 않았다. `--check` 의 기본 `CODEX_HOME` 경로는 호출하지 않았다(임시 `--codex-home` 만).
