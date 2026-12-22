---
status: current
as_of: 2026-12-14
---

# FX3 — 문서 어긋남 수정 + 공개 문서의 메일 주소 정리 (release-1214, 기준 `c05c112`)

입력은 트랙 D(`D-docs-reality.md`), I(`I-install-smoke.md`), G(`G-harness-editions.md`), A(`A-gate-host.md`)의
감사 보고서다. 네 보고서는 각 트랙 브랜치에 있고, 이 브랜치에는 없다. 시작할 때 `git rev-parse --short HEAD` → `c05c112` 를 확인했다.
문서 수정은 «실패하는 테스트 먼저» 대신 게이트·검사 스크립트로 확인했다. 메일 검사는 코드라서 테스트를 먼저 썼다.

## 1. 메일 주소 (추가 필수 작업)

### 1a. 재발 방지 검사 — `scripts/check_local_traces.py`

- 추적되는 텍스트 전체에서 메일 주소 패턴을 찾는다. 판정은 **제외를 나열하는 방식**이다(`warning-signal.md` §5). 주소는 기본적으로 모두 결함으로 잡고, 아래 예외만 통과시킨다. 이유는 코드 주석에도 적었다.
  - 예약 도메인: `example.com`·`.org`·`.net`, TLD `.example`·`.test`·`.invalid`·`.localhost`. 메일이 배달되지 않는 문서·테스트용 도메인이다(RFC 2606·6761).
  - `users.noreply.github.com`: GitHub 의 no-reply 별칭이다.
  - 로컬 파트가 `git` 인 주소: 클론 URL 의 SSH 사용자이고 메일함이 아니다.
  - 제3자 공개 역할 메일함은 **정확한 주소 5개**만 허용한다. 커밋 서명 `noreply`, Claude 디렉토리 심사 연락처 2개, OpenAI 지원, Cursor Marketplace 회신 주소다. 도메인 전체를 허용하지 않은 이유는, 그러면 그 도메인에 있는 개인 메일함까지 통과하기 때문이다.
  - 매니페스트 `author.email`: SSOT 매니페스트를 실행 시점에 읽는다. 허용 범위는 `plugins/common/(.<x>-plugin/)plugin.json`(SSOT 와 그 생성물)뿐이다.
- 오탐을 막으려고 로컬 파트는 영숫자로 시작해야 하고, 앞 글자가 단어 문자·`\`·`+` 이면 주소로 보지 않는다. 그래서 diff 의 `+@decorator` 나 문자열 안의 `\n@os.popen` 은 잡히지 않는다.
- 위반 메시지는 `파일:줄: email <첫 글자>… (<길이> chars)` 형식이다. 주소 원문도 도메인도 찍지 않는다(`warning-signal.md` §6).
- 기존 줄 단위 예외 정책(`scripts/local-trace-exceptions.json`, path·line·sha256·reason)을 그대로 쓴다. 이번에 7건을 등재했다. `docs/specs/2026-04-21-superpowers-upgrade-{design,plan}.md` 는 `status: historical` 문서이고, 그 안의 plugin.json 예시가 `"email"` 필드(매니페스트와 같은 공개 값)를 그대로 인용한다. 동결된 기록이라 고쳐 쓰지 않고 예외로 두었다. 이 판단을 뒤집어 지우기로 하면, 해당 7줄을 고치고 예외 7건을 빼면 된다.

| 단계 | 명령 | 결과 |
| --- | --- | --- |
| 실패하는 테스트 먼저 | `./.venv/bin/python -m pytest -q -p no:cacheprovider scripts/tests/test_check_local_traces.py` (구현 전) | 5 failed(메일 탐지·예약 이름 위장·매니페스트 범위·예외 경로). 나머지 제외 테스트는 아직 탐지가 없어서 통과했다 |
| 구현 후 | 같은 명령 | **49 passed** |
| 되돌려-FAIL | `check_local_traces.py` 만 `c05c112` 판으로 되돌리고 같은 명령 | rc 1, **7 failed, 42 passed** → 복원 후 49 passed |
| 현재 트리(문서 수정 전) | `python3 scripts/check_local_traces.py` | rc 1. `docs/marketplace-submission.md:25`(2건), `:48`, `:286` — **정확히 브리프의 3행** |
| 문서 수정 후 | 같은 명령 | rc 0, `check-local-traces: 649 tracked text files checked` |
| 문서 되돌려-FAIL | `marketplace-submission.md` 만 `c05c112` 판으로 되돌리고 같은 명령 | rc 1, 위와 같은 3행 → 복원 후 rc 0 |

### 1b. `docs/marketplace-submission.md` 수정 — 4행

- 25행(주소 2건): 연락처 표기를 «게시자 연락 메일» 로 바꿨다.
- 48행(1건): «게시자 계정» 으로 바꿨다.
- 286행(1건): «연락 메일은 매니페스트의 `author` 참조» 로 바꿨다.
- 18행: 브리프에는 없던 행이다. `@` 가 없어 검사에는 안 잡히지만, 같은 계정 식별자가 1건 있어서 «게시자 계정» 으로 바꿨다.
- `git grep -i` 로 그 식별자를 다시 찾았다. 남은 것은 매니페스트 2개와 위 historical 스펙 7줄뿐이다.

## 2. 항목별 처리표

판정이 «확인됨» 인 것은 원 보고서에 재현 명령과 출력이 있다는 뜻이다. «출처» 는 그 보고서의 ID 다.

| 출처 | 내용 | 처리 | 위치 |
| --- | --- | --- | --- |
| D-1 | path A «축소» 단정 — 상태에 따라 뒤집힘 | **고침** — «오늘 5.5.1(훅·도구 포함, 2.1.346 실측), 5.9.1+ 축소판은 심사 통과 시 전환» 으로 상태 조건을 붙였다. 보안 절도 같은 식으로 고쳤다 | `README.md` Quick Install·Security, `plugins/common/README.md` |
| D-2 | Codex `AGENTS.override.md` 가 export 블록을 가림 | **고침** — 공식 문서 링크를 붙였다. `--entrypoints AGENTS.override.md` 가 실제로 쓰고 `--check` rc 0 인 것을 스크래치 레포에서 확인했다 | `harness-export/SKILL.md` Codex 행, `docs/harnesses.md` §Codex, `README.md` Codex Rules 칸 |
| D-3 | Claude Code 가 `AGENTS.md` 를 읽는 조건 | **고침** — `CLAUDE.md`·`.claude/CLAUDE.md`·`CLAUDE.local.md` 셋 다 없을 때 읽는다. 전역·관리형·`.claude/rules/` 는 세지 않는다 | `harness-export/SKILL.md` 표 2곳 |
| D-4 | README 구조에서 Cursor 매니페스트 누락 | **고침** | `README.md` Project structure |
| D-5 / G D-8 | 하네스 목록 불일치 | **고침** — README 5·23행, plugin README, harness-export description(Antigravity·Cursor 추가). description 이 바뀌어 `openai.yaml` 을 `build-targets.py --write --only codex` 로 재생성했다. 이 스킬은 `disable-model-invocation: true` 라 자동 트리거 비율에는 영향이 없다 | 같은 곳 |
| D-6 | Codex config-reference 옛 도메인 | **고침** — `learn.chatgpt.com/docs/config-file/config-reference` | `docs/control-loop-transport.md:228` |
| D-6 부속 | `packaging/targets.json:128` 의 고정되지 않은 `blob/main` 링크 3건 | **안 고침** — 고정할 sha 의 내용을 이번에 대조하지 않았다. 대조 없이 sha 를 박으면 근거가 바뀐다 | — |
| D-7 | Codex 의 레포 `.agents/skills` 탐색 누락 | **고침** — 공식 문서 링크를 붙였다 | `docs/harnesses.md` §Sharing skills |
| S-1 | `install_doctor.py` 예시 경로 | **고침** — `<installed plugin root>/tools/install_doctor.py` | `docs/harnesses.md` §Codex |
| S-2 | CHANGELOG 5.10.0 에 «위임 보류» 동작 누락 | **조각으로만** — 아래 §5 Changed. CHANGELOG 는 건드리지 않았다 | — |
| S-3 | 버전 표기 없는 현재형 두 곳 | **고침** — Codex 2,500 토큰·신뢰 해시 문단에 «upstream source + codex 0.154.0, 2026-09-11; 0.177.4 미재측정», Claude Code Precedence 에 «docs 2026-12-01 + CLI 2.1.333; 2.1.346 미재측정» 꼬리표를 붙였다 | `docs/harnesses.md` |
| S-4 | Claude Code 설치 확인 단계 없음 | **고침(실측분만)** — `claude plugin list` 에 `hiway-kit` 항목이 정확히 1개, `Status: ✔ enabled` 로 나와야 한다(트랙 I 가 2.1.346 에서 측정한 출력 형식). «`=== RULES ===` 가 보인다» 는 세션 측정이 없어 넣지 않았다 | `README.md` Quick Install |
| I-1 | «scratch install» → 로컬 마켓플레이스는 main 을 설치 | **고침** — `claude --plugin-dir <worktree>/plugins/common` 으로 바꿨다. 로컬 마켓이 `git-subdir` 출처라 main 을 깐다는 점도 적었다(`.claude-plugin/marketplace.json` 의 `source` 로 확인). `--plugin-dir` 실행 자체는 원 보고서도 이번에도 하지 않았다. 근거는 `claude --help` 다 | `CLAUDE.md` Development Conventions |
| I-2 | 캐시 경로 `[-<sha>]` 누락 | **고침**. 같은 문단에 «2.1.346 재실측 결과 동일, 단 `marketplace add` 거부만 다름, 이중 ID 로드 혼합은 미재측정» 을 덧붙였다 | `docs/harnesses.md` What was measured |
| I-3 (문서 쪽) | `marketplace add` 가 출처 표기가 다르면 rc 1 `declared` 로 거부 | **고침** — 이미 등록돼 있으면 건너뛰어도 되고, 다음 `install` 은 성공한다는 안내를 넣었다. `setup.sh` 코드는 FX2 몫이다 | `docs/harnesses.md` From path A to path B |
| G D-6 | README 표의 측정 버전이 낡음 | **고침(재측정분만)** — Antigravity 규칙·에이전트 칸은 agy 1.5.30 으로 갱신했다(A·G 모두 validate 를 다시 돌렸다). 패리티 표의 «skipped by the 1.5.21 loader» 링크 문구는 `scripts/tests/test_delegation_routing_doc.py` 가 고정하고 라우팅 절을 다시 재지 않았으므로 그대로 두었다. Codex Skills 칸에는 0.177.4 에서 모델에 보이는 스킬 14개(=17−수동 전용 3)를 덧붙였다(A §6 `codex debug prompt-input`). 머리말에는 «0.177.4·1.5.30 꼬리표 칸만 2026-12-14 재측정» 을 적었다. Codex 훅 칸과 차단 칸은 다시 재지 않았으므로 옛 꼬리표를 그대로 두었다 | `README.md` Where it runs |
| G D-7 | harness-export 의 Antigravity 규칙 미도착 원인이 낡음 | **고침** — 원인을 `trigger` frontmatter 부재로 바꿨다(1.5.21·1.5.30 validate) | `harness-export/SKILL.md` 네이티브 패키지 절 |
| A3 (문서 쪽) | agy 1.5.30 validate 경고 2건이 문서에 없음 | **고침** — `no version` 과 `hooks/hooks.json never loaded` 를 적고 각각의 의미를 설명했다. 매니페스트에 `version` 을 넣을지는 FX2 몫이다 | `docs/harnesses.md` §Antigravity |
| A4 (문서 쪽) | `agy plugin install` 이 `rules: 14 installed` 로 표시 | **고침** — `CHECKSUMS`·`VERSION` 까지 세서 14개로 나온다는 점, 파일 복사일 뿐 규칙이 적용된다는 뜻이 아니라는 점을 적었다 | 같은 곳 |

## 3. 고치지 않은 것과 이유

- **G D-1~D-4**(Cursor 폴더 탐색, `ENTRYPOINT_SOFT_CAP`, Codex 패키징 기준, agy dmi): 의심·미확인 항목이다. G2 가 실측 중이라 브리프 지시대로 손대지 않았다.
- **D-6 부속**(`targets.json` 의 `blob/main` 링크 3건): §2 표에 적은 대로 근거 대조 없이 sha 를 고정하지 않았다. `targets.json` 은 이번에 바꾼 곳이 없다. 고칠 note 문구가 없었다. G D-1 의 «left out» 문구는 의심 항목이고, A3 의 `version` 매핑은 FX2 몫이다.
- **S-3 표의 나머지 행**: 대부분 본문에 측정 버전과 날짜가 이미 적혀 있어 «기록» 으로 읽힌다. D 보고서가 예외로 꼽은 두 문단에만 꼬리표를 붙였다.
- **README 의 `docs/specs/2026-12-14-release-audit/` 참조**: 이 디렉토리는 이 보고서로 생긴다. 트랙 A·G 보고서는 통합 때 같은 디렉토리로 합쳐진다.

## 4. 게이트 결과

빠른 문서 게이트는 문서 커밋 전에 각각 돌렸다.

- `check_doc_counts`·`check_old_names`·`check_unicode_safety`·`check_local_traces`·`check_injection_budget`: 모두 rc 0.
- `build-targets.py --check`, `build-directory-branch.py --check`, `build-hermes-branch.py --check`, `build-codex-zip.py --check`: 모두 rc 0.
- `check_injection_budget`: 프로젝트 지침(`CLAUDE.md` + @import)이 **42,991B / 상한 43,008B** 다. 여유가 17B 뿐이라 다음 `CLAUDE.md` 추가는 상한을 넘는다.
- `check_doc_refs`: 이 보고서를 쓰기 전에는 rc 1 이었다(README 가 가리키는 위 디렉토리가 아직 없었다). 보고서를 만든 뒤의 결과는 아래 전체 게이트 줄에 있다.

전체 게이트(`bash scripts/verify-done.sh`, 고정 venv): 결과는 아래 «전체 게이트 결과» 절에 적는다.

## 5. CHANGELOG 조각

### Fixed

- `README` no longer says the directory install (path A) is a reduced edition unconditionally: it serves 5.5.1 with hooks and tools today, and the reduced edition applies once 5.9.1+ passes review.
- Docs now say that Codex prefers `AGENTS.override.md` over `AGENTS.md` in each directory. If you have one, export with `--entrypoints AGENTS.override.md`, or the kit's rules are not read.
- `/harness-export` states the exact condition under which Claude Code reads `AGENTS.md`: it reads it when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists in the working directory or above.
- `/harness-export` gives the current reason Antigravity ignores plugin rules: they lack its required `trigger` frontmatter.
- Contributor docs: to try an unreleased definition, start a session with `claude --plugin-dir`. Adding the working tree as a local marketplace installs main.
- Fixed the plugin cache path (`<version>[-<sha>]`), the `install_doctor.py` example path, and the Codex config-reference link.

### Changed

- `docs/harnesses.md` explains the Claude Code 2.1.346 `marketplace add` refusal (`"failureCode":"declared"`), the agy 1.5.30 validate warnings, and the `rules: 14 installed` install line. Statements that were not re-measured now carry their host version.
- README support lists now name Hermes Agent and Cursor consistently. Quick Install has a `claude plugin list` verify step.
- (S-2, 5.10.0 entry) When a required model/effort pair cannot be passed (no `fork_turns`, V1 tools, role override), the delegation is held and the reason reported instead of silently running on the default.

### Added

- `scripts/check_local_traces.py` now flags email addresses in tracked text. It works by exclusion: reserved documentation domains, GitHub no-reply, exact third-party role mailboxes, and the manifest author contact inside the manifests are allowed. Reports show file, line, first character and length only. Removed account addresses from `docs/marketplace-submission.md`.

## 전체 게이트 결과

`bash scripts/verify-done.sh`(고정 venv, 전체 약 20분):

- 첫 실행(문서 커밋 4개 뒤): rc 1, **39 pass / 2 fail**. 하나는 이 보고서의 `status: frozen`(스키마 밖 → `current` 로 수정), 다른 하나는 `test_delegation_routing_doc.py`. 이 테스트가 README 패리티 표의 «skipped by the 1.5.21 loader» 링크 문구를 고정하는데 내가 1.5.30 으로 바꿨었다. 라우팅 절은 재측정하지 않았으므로 문구를 원복했다(§2 G D-6 행).
- 수정 뒤 재실행: rc 1, **40 pass / 1 fail**. 남은 실패는 §4 pytest 의 `tests/hooks/test_lsp_index_resources.py::ResourceContracts` 두 테스트(`test_leader_exit_sampling_uses_cleanup_deadline`, `test_reap_post_join_sample_rejects_late_group_member`)다. 트랙 A 가 A1·A7 로 보고한 macOS 경쟁 조건(자식이 `ResourceGuard` 생성 전에 끝나면 좀비에도 ESRCH)이다. 첫 번째 테스트를 단독으로 3회 돌리자 pass·fail·pass 였다. 문서·`check_local_traces` 와 무관하고 이 워커 범위(훅·도구 코드 금지) 밖이라 고치지 않았다. 다른 모든 섹션은 green 이다.
- 따라서 **게이트는 green 이 아니다.** 이 브랜치 때문에 생긴 실패는 없다(첫 실행의 두 건은 고쳤다).
