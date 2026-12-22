---
status: current
as_of: 2026-12-14
---

# 수정 FX1: 훅·스크립트 결함 (트랙 C 확인분, 기준 `c05c112`)

입력은 트랙 C 적대적 리뷰(`C-adversarial.md`)의 «확인됨» 6건과 «의심» 2건이다. 여기에 Control 이 범위를 더했다.
트랙 A(`A-gate-host.md`)의 A5(stop-validator 진단 품질)와 트랙 H(`H-hook-cost.md`)의 W1·W2(stop-validator 가
매 턴 서브프로세스 4개를 띄움)다. W1·W2 는 동작이 바뀌지 않는 경우에만 고치는 조건이었다.

각 결함은 **먼저 실패하는 테스트 → 수정 → 통과 → 수정만 되돌려 다시 FAIL** 순서로 처리했다. 테스트는 레포 고정 venv
(pytest·ruff 고정판)로 돌렸다. 수정 전에는 끝없이 읽거나 멈추는 경우(`/dev/zero`·FIFO)가 있는데, 이 테스트들은
실제 프로세스에 타임아웃을 걸어 돌린다. 그래서 수정 전 코드에서도 러너가 같이 멈추지 않는다.

## 요약

| # | 상태 | 처리 | 위치 |
| --- | --- | --- | --- |
| C-1 | 확인됨 | 수정 | `stop-validator.py`: git 경로 목록을 `-c core.quotePath=false … -z` 로 받는다 |
| C-2 | 확인됨 | 수정 | `session-start.py`: 정규 파일 검사, 파일당 크기 상한, 디렉토리 스캔 상한 |
| C-3 | 확인됨 | 수정 | `auto-format.py`: 파일 자신이 링크일 때만 거절하고, resolve 한 실제 경로를 그대로 쓴다 |
| C-4 | 확인됨 | 수정 | `stop-validator.py`: «pytest 미설치»를 출력 구조로 판정한다 |
| C-5 | 확인됨 | 수정 | `session-check.py`: `O_NONBLOCK`+`S_ISREG` 로 연다. `hooks.json` 의 session-check 에 `timeout: 10` |
| C-6 | **재현 안 됨** | 고치지 않음 | `bump-version.sh` 는 `cd "$ROOT"` 뒤에 상수 상대경로를 넣는다. 레포 경로의 `'` 는 소스에 들어가지 않는다 |
| C-7 | 동작은 재현됨 | **결함 아님**으로 판정, 고치지 않음 | `utils.has_ruff_config`: ruff 자신도 같은 파일에 같은 설정을 적용한다 |
| C-8 | 확인됨(테스트로) | C-1 수정으로 닫힘 | `_worktree_state_hash` |
| A5 | 확인됨 | 수정 | `stop-validator.py`: `transcript_path` 가 문자열이 아니면 없는 것과 같게 본다 |
| W2 | 확인됨 | 수정 | `stop-validator.py`: git 작업 트리 밖이면 git 호출 3회를 띄우지 않는다(fork 4 → 1) |
| W1 | — | **넘김** | git 3회를 `status` 1회로 합치면 출력 집합이 바뀔 수 있다(아래) |
| 클래스 | 확인됨 2건 | 수정 | stop-validator 비정규 `.py` 읽기, `checklist.py` 비정규 `checklist.json` 읽기 |

C-6 을 빼면 확인됨 결함 11건을 고쳤다(트랙 C 5건, C-8, A5, W2, 클래스 2건(그중 stop-validator 는 두 곳)).
재현 안 됨 1건(C-6), 결함 아님 1건(C-7), 넘김 1건(W1)이다.

## 결함별 기록

### C-1: 비ASCII 이름의 `.py` 가 Stop 검증에서 빠진다

- **테스트**: `tests/hooks/test_stop_validator.py`
  - `test_modified_py_files_include_non_ascii_names`: 임시 git 레포에 tracked 수정(tracked_한글.py), staged(staged_é.py), untracked(test_한글.py)를 둔다.
    세 경로가 모두 목록에 나오고, `_untracked_py_files` 에도 나와야 한다.
  - `test_non_ascii_failing_test_blocks_stop`: 이름에 한글이 든 실패 테스트가 있으면 `check_tests` 가 False 여야 한다.
- **수정**: `_git_paths()` 헬퍼를 둔다. `git -c core.quotePath=false <args> -z` 로 부르고 NUL 로 나눈다. `get_modified_py_files` 의
  세 호출과 `_untracked_py_files` 가 이것을 쓴다. 같은 레포의 `pre-commit`·`review` 스킬이 이미 쓰는 관례다.
- **결과**: 수정 전 FAIL → 수정 후 pass → stop-validator 수정만 되돌리면 두 테스트 다시 FAIL.
- 기존 `test_get_modified_py_files_excludes_eval_fixtures` 는 가짜 git 출력을 쓴다. 호출 형식이 `-z` 로 바뀌어 그 출력을
  NUL 구분 바이트로 고쳤다. 기대 결과는 그대로다. 되돌리면 이 테스트도 FAIL 한다(형식 차이 때문이다).

### C-2: `plan.md` 심링크·거대 파일이 SessionStart 규칙 주입 전체를 죽인다

- **테스트**: `tests/hooks/test_session_start.py::TestPlanReadBounds`. 실제 프로세스에 8초 타임아웃을 건다.
  - `/dev/zero`·`/dev/urandom` 을 가리키는 `plan.md`: rc 0, `=== RULES ===` 주입, 정상 계획은 실리고 악성 계획은 빠진다.
  - FIFO `plan.md`: 멈추지 않는다.
  - 거대 plan.md(상한의 4배): 앞 `_PLAN_READ_LIMIT`(64 KiB)만 읽고도 활성 계획이 실린다.
  - 상한(1 MiB)을 넘는 checklist.json: 파싱하지 않고 `checklist 손상` 으로 표기한다.
  - 계획 디렉토리 205개: 최신부터 `_MAX_PLAN_DIRS_SCANNED`(200)개만 열고 생략을 알린다.
  - `checklist.json -> /dev/zero`: 회귀 고정용이다. 기존 is_file 검사 검사 덕에 수정 전에도 통과했다.
- **수정**: `_read_head(path, limit)` 를 둔다. `O_RDONLY|O_NONBLOCK` 로 열고 `fstat` 이 정규 파일일 때만 앞 `limit` 바이트를 읽는다.
  잘린 끝의 반쪽 멀티바이트 문자는 증분 디코더로 버린다. `parse_frontmatter`(계획·규범 공용)와 `_checklist_progress` 가
  이것을 쓴다. 디렉토리 스캔 상한은 파일당 상한과 함께 읽기 예산이 된다.
- **결과**: 수정 전 6건 FAIL(장치 2·FIFO 는 8초 타임아웃) → 수정 후 7건 pass → session-start 수정만 되돌리면 같은 6건 FAIL.
- **판정 영향**: `scripts/check_doc_status.py` 는 이 훅의 `parse_frontmatter` 를 그대로 불러 계획의 status 를 대조한다.
  frontmatter 가 64 KiB 뒤에서 닫히는 계획은 이제 훅이 손상으로 보고, 그 게이트도 같은 판정으로 red 가 된다(일관됨).

### C-3: 조상 디렉토리가 심링크면 auto-format 이 조용히 꺼진다

- **테스트**: `tests/hooks/test_auto_format.py::TestValidatePath`
  - `test_symlinked_ancestor_dir_is_followed_once`: `link/ -> real/` 아래의 `a.py` 는 실제 경로 real 디렉토리 안의 a.py 로 검증을 통과한다.
  - `test_symlinked_file_under_symlinked_dir_still_rejected`: 링크 디렉토리 아래라도 파일 자신이 링크면 여전히 거절한다(ATK-001 유지).
- **수정**: `os.path.islink(abs_path)`(파일 자신)만 거절하고, `realpath` 를 한 번 구해 존재 확인과 반환에 끝까지 쓴다(`path-containment.md` 규칙 1).
- **결과**: 수정 전 1건 FAIL → 수정 후 pass → 되돌리면 같은 1건 FAIL.

### C-4: 실패한 테스트 출력 속 `No module named pytest` 가 실패를 통과로 바꾼다

- **테스트**: `test_pytest_missing_marker_inside_failure_output_still_blocks`(실제 pytest 를 실행한다. `assert False, "No module named pytest"`)
  → 차단이어야 한다. `test_pytest_really_missing_is_skipped`: 진짜 미설치(rc 1, stdout 비어 있음, stderr `<python>: No module named pytest` 한 줄)
  는 여전히 스킵이다(#332 계약 유지).
- **수정**: `_pytest_missing(result)`. rc 1, 빈 stdout, stderr 가 정확히 한 줄이고 `: No module named pytest` 로 끝날 때만 미설치로 본다.
- **결과**: 수정 전 첫 테스트 FAIL → 수정 후 둘 다 pass → 되돌리면 첫 테스트 FAIL.

### C-5: session-check 가 FIFO 에서 무기한 멈추고 timeout 이 없다

- **테스트**: `tests/hooks/test_session_check.py`
  - `test_fifo_in_scanned_paths_does_not_block`(5가지 경우, 실제 프로세스, 8초): `.claude/agents/review-code.md`, `.claude/skills/review/SKILL.md`,
    `.venv/bin/pytest`, `.claude/settings.json`, `$CLAUDE_CONFIG_DIR/plugins/installed_plugins.json`.
  - `test_every_registered_hook_has_timeout`: `hooks.json` 에 등록된 훅 전부를 본다. 이름을 나열하지 않는다.
- **수정**: `_open_regular()`. `O_NONBLOCK` 으로 열고 `S_ISREG` 가 아니면 `OSError` 를 낸다. 세 읽기 지점(venv shebang, frontmatter, `_read_json`)이
  이것을 쓰고, 각 지점은 이미 `OSError` 를 fail-open 으로 처리한다. `hooks.json` 의 session-check 에 `"timeout": 10` 을 둔다.
  git 호출이 하나(5초)뿐이라 session-start 와 같은 값이다. Codex 판(`hooks-codex.json`)은 session-check 를 싣지 않아 변화가 없다.
- **결과**: 수정 전 FIFO 3건(agents·venv·config 쪽 `installed_plugins.json`)이 8초 타임아웃으로 FAIL, timeout 테스트도 FAIL →
  수정 후 6건 pass → 각각만 되돌리면 같은 건이 다시 FAIL. skills·프로젝트 `settings.json` 경우는 수정 전에도 통과했다.
  그 경로는 앞선 `is_file` 검사나 조기 반환 때문에 열지 않는다. 회귀 고정용으로 남겼다.

### C-6: `bump-version.sh` 경로 작은따옴표 (재현 안 됨)

- **근거**: 감사는 `open('$PLUGIN_JSON')` 줄을 **절대경로로 흉내 내** 재현했다(`SyntaxError`, 다시 확인함). 실제 스크립트는
  `cd "$ROOT"` 를 먼저 하고 `PLUGIN_JSON="plugins/common/.claude-plugin/plugin.json"`(상수 상대경로)를 넣는다. 레포 경로에 `'` 가
  있어도 그 문자는 Python 소스에 들어가지 않는다.
- **테스트**: `scripts/tests/test_bump_version.py::test_repo_path_with_single_quote`. `bob's/` 아래의 스크래치 레포에 실제 스크립트를
  돌린다 → rc 0, `1.0.0 → 1.1.0`. 이 사실을 고정하는 회귀 테스트이고, 수정 전후 모두 통과한다.
- **처리**: 규칙(«재현 안 되면 고치지 말고 근거와 함께»)에 따라 고치지 않았다. 다만 셸 변수를 Python 소스에 끼워 넣는 모양은
  남아 있다. 나중에 경로가 변수가 되는 순간 깨진다. 같은 모양이 `scripts/verify-done.sh` §1(`open('$f')`, `find plugins` 결과)에도
  있다. 이쪽은 FX2 범위라 손대지 않았고 «의심»으로 넘긴다(`plugins/` 아래에 `'` 가 든 디렉토리를 만들면 거짓 «JSON invalid» 가 날 것으로 본다. 재현하지 않았다).

### C-7: git 밖에서 상위 디렉토리 ruff 설정을 동의로 본다 (결함 아님)

- **재현**(임시 디렉토리, git 밖, 전역 경로는 건드리지 않음): 상위 디렉토리의 ruff.toml 과 그 아래 깊은 곳의 x.py → `has_ruff_config(x.py)` = True.
  같은 파일에 `ruff check --show-settings` 를 돌리면 `Settings path: …/outer/ruff.toml` 이다.
- **판정**: 킷의 동의 기준은 «ruff 가 실제로 적용할 프로젝트 설정이 있는가»다. ruff 도 같은 상위 탐색으로 그 설정을 적용한다.
  git 밖에는 레포 경계가 없으므로 임의 깊이에서 멈추면 git 을 쓰지 않는 정상 프로젝트를 놓친다. 전역 `~/.config/ruff/ruff.toml` 은
  조상 디렉토리의 `ruff.toml` 이 아니라서 여전히 동의가 아니다. 고치지 않았다.

### C-8: C-1 이 auto-dev 마커 지문에도 번진다

- **테스트**: `test_fingerprint_tracks_non_ascii_py_content`. untracked 모듈.py 내용을 바꾸면 지문이 달라져야 한다.
- **결과**: 수정 전 FAIL(감사의 «의심»이 테스트로 확인됨) → C-1 수정으로 pass → 되돌리면 FAIL.

### A5: `transcript_path` 가 문자열이 아니면 «unexpected error» 진단

- **테스트**: `test_non_string_transcript_path_is_ignored_not_unexpected`. `_scan_transcript` 에 list·dict·int 를 주면 None 이어야 한다.
  `entry()` 를 끝까지 돌려도 rc 0 이고 stderr 에 `unexpected error` 가 없어야 한다.
- **수정**: `isinstance(tp, str)` 가드. 없는 것과 같게 보고 기존 폴백(전체 dirty `.py` 검증)으로 간다.
- **결과**: 수정 전 FAIL → 수정 후 pass → 가드만 되돌리면 FAIL.

### W2: git 밖에서도 매 턴 git 호출 3회

- **테스트**: `test_outside_git_skips_git_queries`. `_IN_GIT_WORKTREE=False` 이면 `get_modified_py_files`·`_untracked_py_files` 가
  subprocess 를 한 번도 부르지 않아야 한다. 처음에는 예외로 막는 테스트를 썼는데, 호출부의 fail-open `except` 가 그것을 삼켜
  가드를 되돌려도 통과했다. 그래서 호출 횟수를 세는 방식으로 고쳤다(측정 3: 음성 결과는 도달을 따로 증명한다).
- **수정**: 시작할 때 `rev-parse --show-toplevel` 이 성공하면 `_IN_GIT_WORKTREE=True` 로 둔다. 실패하면 `_git_paths` 가 바로 빈 목록을 낸다.
  동작 동일성의 근거: git 작업 트리 밖(디렉토리가 git 이 아님, `.git` 내부, git 미설치)에서는 `diff`·`ls-files` 도 전부 실패해,
  이전에도 결과가 빈 목록이었다. unborn HEAD 레포는 작업 트리 안이므로 영향이 없다.
- **실측**(cProfile 대신 `subprocess.Popen` 호출 수, 빈 stdin, 시스템 python3):

  | 판 | git 아님 | 빈 git 레포 |
  | --- | --- | --- |
  | `c05c112` | 4 | 4 |
  | 이 브랜치 | **1** | 4 |

- **결과**: 수정 전 FAIL → 수정 후 pass → 가드만 되돌리면 FAIL.

### W1: git 3회를 1회로 합치기 (넘김)

`git status --porcelain -z --untracked-files=all` 1회로 합치면 git 레포 안에서도 매 턴 fork 2회를 줄일 수 있다. 하지만 출력 집합이
같다는 보장이 없어 고치지 않았다. rename 은 `status -z` 에서 새 경로와 옛 경로 두 항목으로 나오지만 `diff --name-only` 는 새 경로만 낸다.
이 목록은 auto-dev 마커 지문(`_worktree_state_hash`)에도 그대로 들어가므로 집합이 바뀌면 지문 계약이 바뀐다. 할 거라면 diff 3종과
status 1종의 출력을 rename·삭제·staged 후 되돌림·unborn HEAD·`evals/scenarios/` 제외 경우마다 대조하는 테스트를 먼저 세운 뒤에 해야 한다.

## 클래스 훑기

브리프는 인스턴스만 고치지 말고 클래스를 물으라고 했다. 아래 범위를 봤다.

**1. git 경로 인용**: 배포 Python(`plugins/common/{hooks,tools,setup}`)과 `scripts/*.py` 에서 `"git"` 호출 전량을 grep 했다.
- 경로 목록을 문자열로 다루는 곳은 stop-validator 4곳뿐이었고, 전부 고쳤다. 나머지는 `rev-parse`·`cat-file`·`merge-base` 처럼 경로 목록이 아니다.
  또는 이미 `-z`·`core.quotePath=false` 를 쓴다(`git_tracked.py`, `build-codex-zip.py` ls-files).
- `build-codex-zip.py` 의 `status --porcelain` 은 비었는지만 보므로 인용과 무관하다.
- 스킬 본문: `plan-task` 의 «테스트 삭제 0» 스니펫은 비었는지만 본다. 인용과 무관하다.
  `review/SKILL.md:33-34` 와 `auto-dev/SKILL.md:165-166` 은 모델이 읽을 목록을 인용된 형태로 받는다. 모델이 그 경로를 그대로 열면
  실패할 수 있다(«의심», 재현 안 함). 스킬 본문은 행동 변경이라 버전 정책을 따라야 하므로 고치지 않고 넘긴다.
  같은 스킬 68·70행은 이미 `core.quotePath=false` 를 쓴다.

**2. 상한 없는 읽기**(소비자 레포 내용을 읽는 곳만 본다. 플러그인 자기 파일은 신뢰 경계 안이다):
- session-start `plan.md`·`checklist.json`: 고쳤다(C-2).
- stop-validator: `_resolve_paths` 를 거치는 lint·fix·pytest 대상, `_worktree_state_hash` 의 `read_bytes`. **확인됨, 고쳤다.**
  장치 파일은 `st_size` 가 0 이라 기존 1 MB 상한을 통과한다. 그래서 `x.py -> /dev/zero` 가 지문 계산에서 끝없이 읽혔다.
  lint 경로는 `has_ruff_config` 가 `resolve()` 하므로 대상이 `/dev` 면 우연히 빠졌다. 그래도 레포 안의 FIFO 는 막지 못했다.
  테스트: `test_fingerprint_does_not_read_non_regular_py`, `test_resolve_paths_drops_non_regular_files`. 둘 다 수정 전 FAIL → 후 pass → 되돌리면 FAIL.
- `tools/checklist.py`: `status` 가 `checklist.json -> /dev/zero`(커밋 가능)를 통째로 읽었다. `show`·`verify` 는 FIFO 에서 멈췄다.
  `_read` 는 심링크를 이미 거부하고 있었다. **확인됨, 고쳤다.** 이제 `status` 는 심링크·비정규 파일을 FAIL(1)로, `_read` 는 비정규 파일을
  거부(exit 2)로 처리한다. 테스트: `test_status_symlink_to_device_fails_without_reading`, `test_show_fifo_checklist_does_not_block`
  (실제 프로세스, 8초). 둘 다 수정 전 타임아웃으로 FAIL → 후 pass → 되돌리면 FAIL.
- session-check: C-5 로 세 지점 모두 고쳤다.
- auto-format `package.json`(prettier 키 판정): is_file 검사 이 장치·FIFO 를 거르므로 끝없는 읽기는 아니다. 거대한 정규 파일은
  통째로 읽는다(«의심», 낮음, 고치지 않음).
- `feedback_ledger.py` 원장은 공용 gitdir 안에 있어 클론으로 심을 수 없다. 범위 밖이다.

**3. 출력 부분 문자열 판정**: 훅·도구에서 `in <출력>` 판정을 grep 했다. 판정에 쓰는 것은 C-4 한 곳뿐이었다.
`auto-format.py:287` 의 `": error "` 는 표시할 줄만 고르고, 차단 여부는 rc 로 정한다. `code_intel*.py` 는 줄 단위 `startswith`·정확 일치를 쓴다.

**4. 심링크 조상 거절(`realpath != abspath`)**: 같은 비교는 auto-format 에만 있었다. stop-validator `_real` 은 양쪽을 다 realpath 로 바꿔 비교한다.
protect-sensitive 는 원본과 realpath 를 둘 다 검사하는 2단 방식이라 다른 클래스다.

## 문서

이번 수정으로 틀려진 서술은 찾지 못했다. `CLAUDE.md` Hooks 절(stop-validator «git 이 수정된 .py 를 보고하지 않으면 트랜스크립트를
읽기 전에 반환»)은 여전히 맞다. README·규칙·스킬에서 session-check timeout, auto-format 심링크, `No module named pytest` 를 서술하는 곳을 grep 했고
해당 문장은 없었다. 생성물(`hooks-codex.json`)은 session-check 를 싣지 않아 재생성이 필요 없다(`build-targets.py --check` 결과는 게이트 절 참고).

## 게이트

고정 venv(pytest·ruff 고정판)로 `scripts/verify-done.sh` 를 두 번 돌렸다. 기기 부하가 load 200~370 이었다.

| 실행 | 결과 | 남은 FAIL |
| --- | --- | --- |
| 1회 | 40 pass / 1 fail, rc 1 | §4 pytest |
| 2회 | 39 pass / 2 fail, rc 1 | §4 pytest, 문서 참조(§ check-doc-refs) |

- **문서 참조 FAIL(2회)은 이 보고서가 낸 것이고 고쳤다.** 예시 파일명·경로를 백틱으로 감싸서 «존재하지 않는 참조» 9건이 났다.
  백틱을 걷은 뒤 `scripts/check_doc_refs.py` 단독 실행은 통과(`113개 검사`)했다. 이 수정 후 `verify-done.sh` 전체는 **다시 돌리지 않았다**
  (Control 의 부하 제한 지시: 23:30 KST 전 새 게이트·pytest 금지).
- **§4 pytest FAIL 은 부하 의존 간헐 실패로 보이며 원인 테스트를 확정하지 못했다.** `verify-done.sh` 가 실패한 테스트 이름을 남기지 않았다.
  같은 레포 전체를 `pytest -q` 로 따로 돌린 결과는 **rc 0, 실패 0**이다. 별도로 `test_lsp_index_resources.py::ResourceContracts::test_leader_exit_sampling_uses_cleanup_deadline`
  가 훅 테스트 묶음에서 한 번 실패했다(`ProcessLookupError` → `Cannot verify indexed child process group`). 이 테스트는 `c05c112` 사본에서도
  같은 부하에서 1회 실패·1회 통과했다. 트랙 A 의 A1(`-c pass` 자식과 `ResourceGuard` 경합)과 같은 계열이며 이 수정과 무관하다(FX2 범위).
- 이 수정이 만든 red 로 확인된 것은 없다. 단, **«게이트 green»은 주장하지 않는다.** 마지막 `verify-done.sh` 는 rc 1 이다.
- ruff: `ruff check .` 통과. `ruff format --check` 는 기준 `c05c112` 에서도 같은 11개 파일이 걸려(레포는 format 을 게이트로 쓰지 않는다) 비교 대상이 아니다.
- 버전·`CHANGELOG.md` 는 지시대로 건드리지 않았다. 버전·CHANGELOG 불일치로 red 인 항목은 없었다.


## CHANGELOG 조각

### Fixed

- `stop-validator`: Python files whose names contain non-ASCII characters (e.g. Korean) are now linted and tested at Stop.
  Git quoted those paths, so they were silently skipped and a failing test could pass. The same fix restores them in the auto-dev
  validation-marker fingerprint.
- `stop-validator`: a failing test whose output contains the text `No module named pytest` is no longer mistaken for "pytest not installed".
- `stop-validator`: a non-string `transcript_path` is ignored instead of being reported as an unexpected error.
- `stop-validator`, `checklist.py`: non-regular files (a `.py` or `checklist.json` symlinked to `/dev/zero`, FIFOs) are no longer read,
  so they can't hang the hook or tool or exhaust memory. `checklist.py status` reports them as a failure, not a skip.
- `session-start`: a `plan.md` or `checklist.json` that is a symlink to a device, a FIFO, or very large no longer exhausts memory or times
  out SessionStart, which used to drop rule injection entirely. Plan files are read up to 64 KiB, checklists up to 1 MiB, and at most
  the 200 newest plan directories are scanned.
- `auto-format`: files under a symlinked ancestor directory (macOS `/tmp`, a linked workspace) are formatted again; only a symlinked
  file itself is still refused.
- `session-check`: a FIFO in a scanned path (project agents/skills, venv `bin/`, settings files) no longer blocks session start,
  and the hook now has a 10 s timeout.

### Changed

- `stop-validator`: outside a git work tree it no longer spawns the three git queries that would fail anyway (4 → 1 subprocess per turn).
