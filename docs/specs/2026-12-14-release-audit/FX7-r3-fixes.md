---
status: current
as_of: 2026-12-14
---

# FX7 — R3 리뷰 반영

`git rev-parse --short HEAD`에서 5.10.0 통합 후보 `0d258e4`를 확인했다. R3의 수정 항목 네 묶음(체크리스트, CHANGELOG, EOF 공백, 공개 감사 보고서)을 확인하고 반영했다. 의심으로 남긴 지적은 0건이다.

## 체크리스트 항목 검증

기준판에서는 `"passes": "false"`가 든 체크리스트에 `status`와 `verify`가 rc 0을 반환했다. 문자열 원소에는 두 명령이 rc 2와 `[checklist] error: 'str' object has no attribute 'get'`을 반환했다. 실제 완료 게이트 §8을 추출해 실행한 테스트도 문자열 `"false"`에 `GREEN checklist 전항목 pass`를 출력했다. `verify`가 결과를 병합하기 전에 파일의 `passes` 값이 문자열로 바뀐 경우에도 rc 0이었다.

`status`와 `verify`의 공용 로더는 항목이 JSON 객체인지, `passes`가 불리언인지, `id`·`description`·`acceptance`·`verify`가 문자열인지 검사한다. `verify`는 공백만으로 구성할 수 없고, `evidence`가 있으면 문자열이어야 한다. 손상된 항목은 번호와 필드가 포함된 진단을 내고 rc 1로 거부한다. `verify`는 파일 전체를 먼저 검사한 뒤 명령을 실행하며, 결과를 기록하기 직전에도 같은 검사를 적용한다. Python 3.9.6에서 두 명령을 실행했을 때 손상 입력은 rc 1과 `항목 1 손상: 'passes' 불리언이 필요함 → FAIL` 또는 `항목 1 손상: JSON 객체가 필요함 → FAIL`을 출력했다. 정상 입력은 두 명령 모두 rc 0이었고, 레포에 있는 기존 체크리스트 세 개도 `status`가 rc 0을 반환했다.

고정 venv의 pytest 9.1.1로 다음 명령을 실행했다. 첫 실행과 되돌려-FAIL에는 두 체크리스트 테스트 파일만 지정하고 `-k 'reject_a_corrupt_item or corrupted_during_verification or string_pass_is_red'`로 신규 회귀 테스트를 골랐다.

```sh
./.venv/bin/python -m pytest -q -o addopts='' -p no:cacheprovider \
  tests/hooks/test_checklist.py scripts/tests/test_verify_done_checklist_section.py \
  scripts/tests/test_bump_version.py
```

| 단계 | 결과 |
| --- | --- |
| 먼저 실패 | rc 1, 24 실패. 문자열 `passes`는 rc 0, 객체가 아닌 항목은 rc 2, 일부 손상 항목은 `손상` 진단 없이 처리됐다. §8은 문자열 `"false"`에 GREEN을 출력했다. |
| 수정 후 | rc 0, 전체 72건 통과. 손상된 파일을 다시 쓰거나 그 파일의 검증 명령을 실행하지 않는지도 검사했다. 정상 체크리스트의 완료·미완·부재 및 재검증과 §8의 정상 GREEN·미완 RED도 통과했다. |
| 되돌려-FAIL | 테스트를 그대로 두고 `plugins/common/tools/checklist.py`만 `0d258e4` 사본으로 교체했다. rc 1, 같은 24건이 실패했다. 검사 직후 수정본을 복원했다. |

## EOF 공백과 공개 보고서

- `git diff --check 19ad9e6..0d258e4`는 rc 2와 `scripts/tests/test_bump_version.py:208: new blank line at EOF.`를 출력했다. 파일 끝에 추가된 빈 줄을 제거했다. `git diff --check 19ad9e6`에서 rc 0과 빈 출력을 확인했다.
- Review-Agy가 지목한 [A](A-gate-host.md), [I](I-install-smoke.md), [INT](INT-integration.md)의 측정 환경은 동시 로컬 부하와 관측값으로 정리했다. 감사 디렉토리의 Markdown을 `rg -ni`로 검색해 같은 종류의 운영 묘사가 있던 [H](H-hook-cost.md)도 수정했다. 부하 평균, 측정 시각과 기간, 격리 실험에서 배경 갱신으로 추정한 근거는 보존했다.

## 가벼운 검사

| 명령 | 결과 |
| --- | --- |
| `./.venv/bin/python scripts/check_doc_refs.py` | rc 0, 문서 128개와 도식 블록 1개 검사 |
| `./.venv/bin/python scripts/check_local_traces.py` | rc 0, 추적 텍스트 669개 검사 |
| `./.venv/bin/python scripts/check_injection_budget.py` | rc 0, 프로젝트 지침 42,907 / 43,008B, 빈 레포 주입 7,050 / 7,168B |
| `./.venv/bin/ruff check` (변경한 Python 파일 4개) | rc 0, `All checks passed!` |
| `git diff --cached --check 19ad9e6` | rc 0, 빈 출력 |

세 Python 검사 스크립트는 `-I`로 직접 실행하면 같은 디렉토리의 모듈을 찾지 못해 rc 1을 반환했다. 위 표는 레포 고정 venv에서 스크립트의 일반 진입점으로 다시 실행한 결과다. 전체 `verify-done.sh`와 전체 pytest는 Control의 최종 트리 검증에 포함된다.

## CHANGELOG 변경 전후

`git show 0d258e4:setup.sh`의 `--force` 분기에서 상태 파일 제거와 `State reset.` 출력을 확인했다. 현재 레포의 Git 훅 설치 분기는 `core.hooksPath`가 있으면 해당 관리자를 안내하고, 그 외 기존 pre-commit 파일은 `--force`일 때 복사로 덮어쓴다. `plugins/common/setup/pre-commit`에서 작업 트리에 스테이징되지 않은 변경이 감지되면 `ruff check --fix` 전에 건너뛴다. [FX5](FX5-docs-followup.md)는 agy 1.5.30 한 세션의 모델 입력에서 스킬 14종을 확인했다.

| 항목 | 변경 전 | 변경 후 |
| --- | --- | --- |
| Action required | “review any local hook edits and run `./setup.sh --force` from the updated checkout to refresh its installed copy” | “This resets setup state and overwrites the repository’s existing pre-commit hook. If you edited the hook or combined it with another hook, back it up before running setup and merge your changes into the updated hook afterward.” `core.hooksPath` 사용자는 기존 훅 관리자를 통해 갱신하도록 안내한다. |
| Ruff | “preserves partially staged Ruff changes” | “skips Ruff auto-fixes for partially staged files” |
| Antigravity | “14 skills are visible to the model” | “The model received 14 kit skills in the session observed.” |
| 체크리스트 | “Status and verify distinguish a missing checklist from a corrupt or empty one.” | “Status and verify distinguish a missing checklist from a corrupt or empty one and reject malformed entries, including non-boolean `passes` values.” |

## CHANGELOG 조각

### Fixed

- Checklist status and verify reject malformed entries, including non-boolean `passes` values.
- The Git pre-commit hook skips Ruff auto-fixes for partially staged files.

### Changed

- Explain that `./setup.sh --force` resets setup state and overwrites the installed pre-commit hook, and how to refresh customized hooks or hooks managed through `core.hooksPath`.
- Attribute the 14 skills received by the model to one observed agy 1.5.30 session.
