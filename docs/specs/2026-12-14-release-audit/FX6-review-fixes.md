---
status: current
as_of: 2026-12-14
---

# FX6 — R2 리뷰 반영

기준 커밋 `be2adc7`에서 시작했다. FX3 메일 검사, FX4 스테이징 경로, FX2 설치 진단을 각각 재현했다. 확인된 지적은 3건이고 의심으로 남긴 지적은 없다.

## 재현과 검증

아래 테스트는 고정 venv의 `./.venv/bin/python -m pytest -q -o addopts='' -p no:cacheprovider`로 실행했다. 되돌려-FAIL은 테스트를 유지하고 해당 구현 파일만 `be2adc7` 버전으로 교체한 뒤 재실행했다.

| 지적 | 재현 대상 | 먼저 실패 | 수정 후 | 되돌려-FAIL |
| --- | --- | --- | --- | --- |
| FX3 추적 경로의 메일 주소 | `scripts/tests/test_check_local_traces.py` | rc 1, 3 실패. 바이너리 파일 경로의 메일 주소는 rc 0으로 빠졌고, 본문 결함이나 파일 읽기 실패는 경로의 원문을 출력했다. | rc 0, 53 통과 | rc 1, 3 실패 및 50 통과 |
| FX4 스테이징 경로와 읽기 오류 | `tests/hooks/test_pre_commit_staged.py` | rc 1, 12 실패. 탭·개행·역슬래시 경로에서 훅이 rc 0을 반환했다. 누락된 blob은 에이전트와 이름 검사에서 rc 0, JSON에서 Git의 rc 128만 반환했다. | rc 0, 25 통과 | rc 1, 12 실패 및 13 통과 |
| FX4 ruff 스테이징 보존 | `tests/hooks/test_consumer_footprint.py -k pre_commit` | 같은 경로 처리 결함의 추가 재현 | 전체 소비자 테스트에 포함 | rc 1, 특수 경로의 완전 스테이징 파일 1 실패 및 8 통과 |
| FX2 marketplace 추가 진단 | `tests/hooks/test_consumer_footprint.py -k marketplace` | rc 1, 5 실패 및 1 통과. 빈 목록·다른 이름·조회 실패·잘못된 JSON도 기존 등록으로 처리했고, 일반 실패에 CLI 원문이 나왔다. | 전체 소비자 테스트에 포함 | rc 1, 5 실패 및 1 통과 |

복원 후 `tests/hooks/test_consumer_footprint.py` 전체는 rc 0, 37 통과였다. ruff 회귀 테스트는 줄바꿈으로 끝나는 디렉터리명과 탭을 포함한 파일명에서 완전 스테이징과 부분 스테이징을 모두 확인했다.

## 수정

- `scripts/check_local_traces.py`는 파일 본문을 읽기 전에 모든 추적 경로에 기존 메일 허용 정책을 적용한다. 바이너리 파일 경로도 검사한다. 경로 위반과 본문·읽기·예외 진단은 주소를 가린 같은 경로 표기를 사용한다.
- pre-commit은 Git에서 받은 NUL 구분 경로를 JSON·frontmatter·비공개 이름·ruff 검사에 전달한다. 인덱스 목록·blob 읽기 실패는 진단과 함께 차단한다. 이름 검사는 Git의 종료 상태와 stderr를 확인한다. ruff는 스테이징한 경로를 리터럴로 비교하고 일부 변경만 스테이징한 파일은 건너뛴다.
- `setup.sh`는 선언 충돌 메시지가 나오면 `claude plugin marketplace list --json`에서 정확히 `hiway-kit`이 등록됐는지 확인한다. 일반 실패에는 종료코드와 확인 명령을 표시한다. CLI 원문에 들어올 수 있는 홈 경로·메일·계정은 터미널 진단에서 제외했다.
- 임시 HOME과 `CLAUDE_CONFIG_DIR`에서 Claude Code 2.1.346을 실측했다. `claude plugin marketplace add https://github.com/This-HW/hiway-kit.git`은 rc 0이었다. `claude plugin marketplace add This-HW/hiway-kit`은 rc 1과 `Cannot add marketplace "hiway-kit"` 진단을 반환했다. `claude plugin marketplace list --json`은 rc 0과 `name=hiway-kit`, `source=git`을 반환했다. 빈 임시 설정에서 같은 조회는 rc 0과 빈 배열을 반환했다.

## 전체 게이트

Control은 전체 게이트(`PATH=.venv/bin:$PATH bash scripts/verify-done.sh`)를 통합 브랜치에서 한 번 실행하기로 했다. FX6 단독 브랜치의 전체 게이트 결과는 통합 검증 대기 상태다.

사전 검사에서 `ruff check .`, `bash scripts/lint-shell.sh`, `check_local_traces.py`, `check_doc_status.py`는 rc 0이었다. `check_doc_refs.py`는 기준판 FX4 보고서에 있는 예시 경로 참조 5곳으로 rc 1이었다. `check_injection_budget.py`는 프로젝트 지침이 43,079B로 한도 43,008B를 71B 넘겨 rc 1이었다. 두 검사의 해당 입력 파일이 `be2adc7`과 동일함을 `git diff --exit-code be2adc7 -- <대상 파일>`로 확인했다. Control에 따르면 FX5가 `CLAUDE.md`를 172B 줄였으므로 주입량 초과 해소 여부는 통합 게이트에서 확인할 수 있다.

## CHANGELOG 조각

### Fixed

- The local-trace check now catches email addresses in tracked paths, including binary file paths, and masks addresses in path diagnostics.
- The pre-commit hook checks staged files whose paths contain tabs, newlines, backslashes, or non-ASCII characters. It reports index read failures and still skips Ruff fixes for partially staged files.
- `setup.sh` verifies that the `hiway-kit` marketplace is registered before treating an add conflict as an existing registration. Other add failures report the exit code and diagnostic commands without exposing raw CLI output.
