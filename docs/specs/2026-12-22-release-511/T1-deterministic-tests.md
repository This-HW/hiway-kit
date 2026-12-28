---
status: current
as_of: 2026-12-22
---

# T1 — 부하·Python 버전에 흔들리는 테스트, 그리고 그 과정에서 찾은 결함 2건

기준은 공개된 5.10.0(`457f4b9`)이다. 제품의 시간 예산 값은 바꾸지 않았다.

## 제품 결함 (macOS)

macOS 는 프로세스 그룹에 좀비만 남으면 `killpg` 를 EPERM 으로 거부한다. 리더가 끝나기 시작한 순간부터
거부하는데 `poll()` 은 몇 ms 뒤에야 종료를 본다. 셸 자식 400개로 재니 그 틈이 171번 보였고 최대 7 ms 였다
(load 약 78).

| 결함 | 사용자에게 보이는 것 | 기준 커밋 재현 | 고친 뒤 |
| --- | --- | --- | --- |
| `bounded_process.ProcessBudget.run`: 그 틈에서 EPERM 을 그대로 올렸다 | `code-intel` 이 «output exceeded … narrow the paths» 대신 `[Errno 1] Operation not permitted` 를 돌려준다 | 출력 초과 테스트 묶음 60회 중 4회 | 60회 중 0회 |
| `lsp_transport.Connection.close`(C/C++ 폴백 경로): 이미 끝난 서버의 그룹에 신호를 보내다 EPERM 을 올렸다 | 폴백 조회의 닫기 단계가 권한 오류로 끝난다 | 스스로 종료한 서버로 1회 시도, 재현 | 같은 시도에서 정상 종료 |

수정: 전자는 마감 뒤의 모든 대기가 1초 하나를 나눠 쓴다. 그 안에서 리더를 회수하고 다시 신호를 보내며, 1초가 지나도
거부되면 그룹이 멈췄다고 확인할 수 없으므로 그 거부를 올린다. 정리 중의 시간 초과는 먼저 난 오류를 덮지 않는다(독립 검토에서
재현: 거부가 이어지면 2초를 기다린 뒤 `TimeoutExpired` 로 덮였다). 후자는 같은 메서드가 일반 경로에서 쓰던 `signal_group` 을 폴백에서도 쓴다.

**A8 의 원인은 첫 번째 결함이다.** `test_budget_is_shared_across_version_preflight_and_query` 를 기준 커밋의
`bounded_process.py` 로 150회 돌리니 1회 실패했고, 원문이 `'output exceeded' in '[Errno 1] Operation not permitted'`
였다. 고친 뒤 150회 중 0회다.

## 결정적으로 바꾼 테스트

| 테스트 | 전 | 후 |
| --- | --- | --- |
| `test_stage_timeout_cannot_extend_request_deadline` | 0.3초 예산을 벽시계로 | 테스트가 움직이는 시계. 남은 10초를 기다리는지(25초가 아니라) 본다 |
| `test_descendants_cleaned_even_after_leader_exit` | 0.5초 안에 자손이 떠야 했다 | 자손(또는 리더 종료)이 확인된 뒤에 마감이 지난다. 자손이 끝까지 살았으면 남기는 표시가 없어야 한다 |
| `test_real_transport_error_retains_shards_and_skips_shutdown` | 전체 4초 미만 | 서버가 자연 종료 표시를 남기지 않았는지, 그리고 의도한 오류였는지 본다. 요청 시간 초과는 `delayed` 에서만 만든다 |
| `test_grep_glob_judging_time_is_bounded` → `…_work_is_bounded` | 1.5초 미만 | 판정에 넘긴 글자 수 상한 + 패턴 앞 `.*` 금지 |
| `test_read_json_treats_deep_nesting_as_broken` → `…_decoder_recursion_error_as_broken` | 200 KB 중첩이 오류를 내기를 기대 | 디코더 오류를 직접 던진다. 비객체 입력은 `test_non_object_settings_…` 가 12가지로 본다 |

## 확인

- 되돌려-FAIL: 지키던 결함 9개를 하나씩 되살렸고 해당 테스트가 모두 실패했다. 호출부가 비객체를 거르지 않는 변이는
  처음에 통과해서, 검사별 «내부 오류» 문구까지 보도록 조인 뒤 다시 확인했다.
- Python 3.11: 관련 파일 8개 796 passed, 1 skipped. Python 3.15: 바꾼 파일 4개 450 passed.
- Python 3.9.6: 고친 두 모듈이 로드된다. `ruff check .` 통과.
- 전체 게이트(`verify-done.sh`)와 Linux 실행은 통합 뒤에 한다.

## 남긴 것

- `test_deadline_includes_wait_after_pipe_eof`(2초 미만)는 벽시계 단언이 남아 있다. 실패가 관측된 적이 없어 두었다.
- `lsp_transport` 일반 경로의 회수 대기 0.05초는 그대로다. 측정한 틈(최대 7 ms)보다 길다.

## CHANGELOG 조각

> **Fixed** — On macOS, `code-intel` could report “Operation not permitted” instead of the real reason when a
> search exceeded its output limit, or when a C/C++ language server had already exited.
