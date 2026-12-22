---
status: current
as_of: 2026-12-14
---

# FX2 — 게이트·테스트 경합·setup.sh·Antigravity 매니페스트

기준 커밋 `c05c112`. 입력: 트랙 A(A1~A9)·트랙 I(I-3)·Control 참고(트랙 G 에서도 같은 경합 관측).
버전·`CHANGELOG.md` 는 건드리지 않았다(통합 때 한 번에). 훅·`session-check.py`·`bump-version.sh`(FX1)와 문서 문장(FX3)은 범위 밖이라 손대지 않았다.

## 요약

| 항목 | 결과 | 커밋 |
| --- | --- | --- |
| A1·A7·A9 + Control 참고(같은 클래스 전수) | 수정 — 테스트 경합 4곳 + 제품 메시지 1곳 | `5409cc2` |
| A2 verify-done §4 실패 출력 | 수정 | `80febd4` |
| A6 `setup.sh --help` · I-3 `marketplace add` 삼킴 | 수정 | `854e8cc` |
| A3 Antigravity `version`·`logo` | 수정 | `ab67fe7` |
| A4 규칙 14개 «설치» | 원인 확인, 고치지 않음(5.11.0) | — |
| A5 stop-validator 진단 | **범위 밖(FX1 — 훅)** | — |
| A8 code_intel 간헐 실패 | 재현 안 됨 — 의심으로 유지 | — |

## 1. 게이트 red 의 원인 — 경합 (A1·A7·A9)

**원인은 테스트 쪽이다.** 제품 코드(`ResourceGuard.__init__`)는 «자기 그룹을 못 읽으면 거부한다(fail-closed)»는 계약대로 동작했다.
macOS 는 아직 reap 하지 않은 좀비의 `os.getpgid` 에도 ESRCH 를 돌려주므로(Linux 는 pgid 를 돌려준다), `-c pass` 자식을 띄우고 guard 를 만드는 테스트는 부하가 걸리면 guard 생성 전에 자식이 끝나 거부당한다.

같은 클래스를 전수 조사했다(`ResourceGuard(` 호출 22곳, `getpgid` 사용처 전부):

| 위치 | 상태 |
| --- | --- |
| `test_lsp_index_resources.py` `test_leader_exit_sampling_uses_cleanup_deadline`(A1) | 수정 |
| 같은 파일 `test_reap_post_join_sample_rejects_late_group_member`(A7) | 수정 |
| 같은 파일 `test_kill_pre_signal_sample_uses_cleanup_deadline`(A7, Control 참고에서도 관측) | 수정 |
| 같은 파일 `test_reap_sampler_failure_uses_fixed_reason` — A 보고서에 없던 4번째. 자식이 0.1초 뒤 종료 | 수정 |
| `test_lsp_index_round1.py`·`test_lsp_index_cache.py`·`test_lsp_query.py` 의 guard 테스트 | 자식이 `sleep(10~20)` 이라 해당 없음 |
| `test_lsp_query.py::test_close_after_server_exits`·`..._unreaped_server_exit` | `monitor=True` 가 아니라 guard 를 만들지 않아 해당 없음 |
| `plugins/common/tools/checklist.py:308` `os.getpgid(proc.pid)` | `except Exception` 안, 실패 시 `proc.kill()` 로 폴백 — 해당 없음 |

**수정(테스트)**: 자식이 stdin EOF 까지 살아 있게 하고(`exiting_child()`), guard 생성 뒤에 stdin 을 닫아 종료시킨다(`leader_exit()`). sleep 늘리기·재시도·skip 은 쓰지 않았다.
**수정(제품, A9)**: guard 가 그룹을 못 읽은 원인이 «자식이 이미 끝남»(`ProcessLookupError` + `poll() is not None`)이면 `Indexed child exited before resource monitoring started` 로 보고한다. 거부(fail-closed)와 reason(`index_unavailable`)은 그대로이고 메시지만 정확해졌다.

| 검증 | 결과 |
| --- | --- |
| 먼저 실패하는 테스트 | 수정 전 같은 3개 테스트 10회 중 9회 red(`ProcessLookupError` → `IndexUnavailable`), 신규 `test_child_exited_before_guard_is_reported_as_exit` 는 `'exited before' not found in 'Cannot verify indexed child process group'` 로 red |
| 고친 뒤 | 3개 테스트 20/20 pass, 파일 전체 20/20 pass — **load average 220~230 에서**(측정 중 기기 부하) |
| 되돌려-FAIL | 테스트만 되돌리면 5회 중 4회 red, 제품 메시지만 되돌리면 신규 테스트 red(위) |
| 관련 파일 전체 | `test_lsp_index_resources/round1/cache/query` 전부 pass |

## 2. verify-done §4 (A2)

실패 시 `FAILED`/`ERROR` 줄(최대 20), 요약 줄, 그리고 원 출력 전체를 `$TMPDIR/ckkit-pytest.*` 로 보존해 경로를 인쇄한다(`$TMPD` 는 종료 때 지워진다).
`scripts/tests/test_verify_done_pytest_section.py` 4건 — §4 블록을 원문 그대로 추출해 스텁 인터프리터로 실행(§8 테스트와 같은 방식). 수정 전 3건 red(실패 이름·보존 경로·상한), 통과 경로 1건은 green 유지. 게이트 파일만 되돌리면 다시 red. `lint-shell.sh` rc 0.
보존 파일은 실패할 때만 생긴다(상시 참인 산출물이 아니다).

## 3. setup.sh (A6·I-3)

- `--help`/`-h`: 옵션 파서 맨 앞에서 사용법을 출력하고 rc 0 으로 끝난다. 아무것도 쓰지 않는다(HOME·레포 무변화를 테스트가 확인). README 옵션 목록에 한 줄 추가.
- `marketplace add`: `2>/dev/null || true` 를 걷어냈다. 출력을 잡아 rc≠0 이면 분류한다 —
  - 메시지에 `extraKnownMarketplaces` 가 있으면(실측: Claude Code 2.1.346, rc 1, `failureCode: declared`) «이미 다른 출처 표기로 선언돼 있어 그 출처로 설치합니다» 안내 후 계속한다.
  - 그 밖의 실패는 `⚠ marketplace add 실패 (rc=N)` 와 원 출력을 stderr 에 보인다. 이어지는 `install` 이 실패하면 기존대로 `set -e` 로 멈춘다.
- **분류 기준을 실측으로 골랐다**: 격리 설정에서 같은 마켓을 `https` 표기로 먼저 넣고 `This-HW/hiway-kit` 로 다시 추가 → rc 1 + 평문 stderr 에 위 문구(`--json` 없이도). 같은 출처 재추가는 rc 0(«already on disk»), 없는 경로는 rc 1 + `Path does not exist`(→ «그 밖의 실패» 분기).
- 테스트(`test_consumer_footprint.py` 3건): help 가 부작용 없음 / 선언 충돌은 정상 경로(rc 0, 안내, «실패» 문구 없음) / 그 밖의 실패는 stderr 에 rc·원문. 수정 전 3건 red, 되돌리면 3건 red.
- 가정: 분류 문자열 `extraKnownMarketplaces` 는 Claude Code 문구에 기댄다. 문구가 바뀌면 «declared» 가 «그 밖의 실패»로 떨어져 **경고가 보일 뿐 설치는 계속**되므로(fail-visible) 조용히 죽지 않는다.

## 4. Antigravity 매니페스트 (A3)

`packaging/targets.json` antigravity: `requiredFields` 에 `version` 추가, 새 정책 키 `fieldsFrom: {"logo": "icon"}`(`interfaceFrom` 과 같은 규칙 — 정책에 리터럴 없음, 원천이 없으면 exit 1). `scripts/build-targets.py::build_manifest` 에 그 처리를 더했고 `plugins/common/plugin.json` 은 `--write` 로 재생성했다(손으로 고치지 않음).
생성물: `"version": "5.10.0"`(SSOT), `"logo": "./assets/icon.png"`(SSOT `icon`). `$schema`·`description`·`name` 은 그대로.

`agy plugin validate plugins/common --json`(읽기 전용, 임시 HOME):

| | 전 | 후 |
| --- | --- | --- |
| warning `no version` | 있음 | **없음** |
| note `no logo` | 있음 | **없음** |
| warning `hooks/hooks.json never loaded` | 있음 | 있음(범위 밖 — 아래) |
| error | 27 | 27(agent tier 15 + rule `trigger` 12 — 범위 밖, 변화 없음) |

양성 대조: 없는 logo 경로를 주면 `logo file … doesn't exist` warning 이 난다(validate 가 logo 파일을 실제로 확인함). `./assets/icon.png`·`assets/icon.png` 두 표기 모두 통과. `agy plugin import/install` 은 쓰지 않았다.
테스트 3건(`test_build_targets.py`): `fieldsFrom` 이 SSOT 값을 옮기고 SSOT 변경이 드리프트로 잡힘 / 원천 없음은 exit 1 / 실제 레포 antigravity 매니페스트가 SSOT version·icon 과 같음. 수정 전 3건 red.
`build-targets`·`build-directory-branch`·`build-hermes-branch`·`build-codex-zip --check` 전부 rc 0, `scripts/tests/` 전체 pass.

### A4 — 규칙 14개 «설치» (원인만, 고치지 않음)

`plugins/common/rules/` 에는 규칙 `.md` 12개 외에 `CHECKSUMS.sha256`·`VERSION` 이 있고(훅 `session-start` 이 읽는 무결성 파일), agy 는 디렉토리 항목을 내용 검증 없이 세므로 14 가 된다. 이 파일들을 빼려면 Antigravity 용 패키징 루트나 파일 위치 변경이 필요하다 — **구조 변경이라 5.11.0 으로 넘긴다.** `rules` 가 런타임에 도착하지 않는다는 기록(`targets.json` `_recognizedDirsNote`)은 그대로 유효하다. 규칙 `trigger` frontmatter 12건도 범위 밖.

## 5. 나머지 A 항목

- **A5**(stop-validator `transcript_path` list 진단): `plugins/common/hooks/*` 라서 **FX1 범위** — 건드리지 않았다. 겹침 없음.
- **A8**(`test_code_intel::test_budget_is_shared…` 전체 실행 중 1회 실패): 단독 25회 추가 실행 전부 pass(이번엔 load 20~100 으로 A 측정 때보다 낮았다). 원 출력이 없고 재현되지 않으므로 **의심 유지 — 고치지 않았다.** 이 테스트는 자식 stderr 600 바이트 두 번이 `MAX_OUTPUT_BYTES=1000` 을 넘는지만 보므로 시간 의존이 보이지 않는다; 다음에 red 가 나면 A2 수정 덕에 이제 실패 줄과 전체 로그 경로가 남는다.
- **A3 ②**(`hooks/hooks.json never loaded`): agy 가 훅을 플러그인 루트 `hooks.json` 에서만 읽는다는 경고. `targets.json` 은 훅을 Antigravity 에 싣지 않기로 확정(`omit.hooks.json`, 발화 미실측)했으므로 정책 결정 사안이다 — 이번엔 건드리지 않았다.
- **A3·A4 문서 갱신**(`docs/harnesses.md#antigravity` 에 1.5.30 결과): 문서 문장이라 FX3 몫.

## 6. 완료 게이트

고정 venv(pytest 9.1.1·ruff 0.16.1)로 `PATH=.venv/bin:$PATH bash scripts/verify-done.sh` 전체 실행(커밋 `ab67fe7` + 이 보고서): **rc=1, 40 pass / 1 fail**(§4 pytest). `3 failed, 3622 passed, 6 skipped in 960s` — 이 실행 동안 기기 load average 는 **280~380** 이었다.
다른 섹션(§3b shellcheck·§14 생성물 드리프트·§20 옛 이름·§24 gitleaks 등)은 전부 green, `!` 2줄은 A 보고서와 같다(바이너리 2건 미검사·로컬 pre-commit 마커 없음 — 정상).
**A2 수정이 처음으로 실물에서 일했다**: 실패 3건의 이름과 요약, 전체 로그 경로가 게이트 출력에 그대로 남았다.

| 실패 | 원문 | 단독 재실행 |
| --- | --- | --- |
| `test_bounded_process.py::test_stage_timeout_cannot_extend_request_deadline` | `subprocess.TimeoutExpired … sleep(0.1) timed out after 0.3 seconds` | 6/6 pass |
| `test_bounded_process.py::test_descendants_cleaned_even_after_leader_exit[timeout]` | `child.pid` 가 제때 안 생김(`exists()` False) | 6/6 pass |
| `test_lsp_index_round1.py::test_real_transport_error_retains_shards_and_skips_shutdown[duplicate]` | `assert (monotonic() - start) < 4` — 5.2초 걸림 | 6/6 pass |

**확인됨(관측), 원인은 «벽시계 예산이 짧은 테스트가 load 300+ 에서 넘는 것»** — 위 원문이 그 증거다. `getpgid` ESRCH 계열이 아니라(자식 종료 경합 아님) 이번 수정 범위의 «같은 클래스»가 아니다. 예산(0.3초·4초)을 늘리는 것은 과제가 금지한 «sleep 늘리기·재시도»와 같은 종류라 **고치지 않았다.** 결정적으로 만들려면(예: 주입 가능한 clock) 테스트·제품 시그니처 변경이 필요하다 — 별건으로 넘긴다. 정상 부하(load < 100)에서 재현되는지는 보지 못했다(이 기기가 계속 과부하였다). 위 3건은 A 의 A8 과 같은 «부하 의존 간헐 실패» 범주로 본다.

## 보지 않은 것

- 실제 Claude Code 세션 안에서 `setup.sh` 를 돌린 결과(격리 설정에서 `claude plugin marketplace add` 만 실측).
- ubuntu CI 에서의 A1(Linux 는 좀비 pgid 를 돌려줘 원래 드러나지 않는다 — 수정은 양쪽에서 무해).
- agy 로 `plugin install` 한 뒤의 `version`/`logo` 표시(금지 조건).

## CHANGELOG 조각

**Fixed**
- Local gate no longer fails intermittently on macOS: resource-guard tests no longer race a child that has already exited, and the guard reports "child exited before monitoring started" instead of "cannot verify process group".
- `scripts/verify-done.sh` now prints the failed test names and summary when pytest fails, and keeps the full output in a temp file whose path it prints.
- `setup.sh` no longer hides `claude plugin marketplace add` failures: an already-declared marketplace is reported as a notice, any other failure is shown with its exit code.
- The generated Antigravity `plugin.json` now carries `version` and `logo`, clearing two `agy plugin validate` messages.

**Added**
- `setup.sh --help` / `-h`.
- `packaging/targets.json` `fieldsFrom` — copy an SSOT field to a target manifest under another name.
