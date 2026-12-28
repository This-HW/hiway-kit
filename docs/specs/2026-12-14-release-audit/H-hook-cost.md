---
status: current
as_of: 2026-12-14
---

# 트랙 H — 훅 지연·주입 비용 실측 (release-1214)

기준 커밋 `c05c112`(5.10.0 후보), 비교 대상 `v5.9.1`. 읽기·실측 전용이다. 이 문서 외에 코드는 바꾸지 않았다.
원 수치(조건별 20회 벽시계·CPU 배열): [`H-hook-cost-raw.json`](H-hook-cost-raw.json).

## 결론 먼저

- **회귀 없음(확인됨).** `v5.9.1..c05c112` 사이에 `hooks/`·`setup/`·`rules/`는 바이트 단위로 같다
  (`git archive` 두 벌 `diff -r` → 차이 없음). 바뀐 것은 `tools/model_*`(새 파일, 훅이 import하지 않음),
  스킬 본문 7개, 매니페스트 3개뿐이다. 측정에서도 23개 조건의 CPU 중앙값 차이는 −10.6 ~ +5.2 ms로
  잡음 범위 안이다. 주입 본문도 같다(경로를 정규화한 뒤 `diff` → 동일). 상시 노출 description 바이트도 같다.
- **상시 비용(빈 레포 세션 1회):** 주입 7,048 B + 에이전트 설명 5,367 B + 스킬 설명 3,300~3,973 B
  ≈ **15.7~16.4 KB ≈ 3.9~4.1k 토큰**(4 B≈1 토큰). SessionStart 훅 두 개는 순차로 돌고
  CPU **≈156 ms**를 쓴다(벽시계는 부하 탓에 ≈530 ms).
- **턴·편집마다 드는 비용:** Read·Grep·Edit 한 번에 protect-sensitive가 CPU ≈40 ms, Edit 한 번에
  auto-format이 ≈49 ms(ruff 설정 없음)~92 ms(ruff 실행), 턴이 끝날 때마다 stop-validator가
  **≈122 ms**를 쓴다(수정된 .py가 없어도). 테스트 파일을 편집했다면 pytest 때문에 ≈435 ms가 된다.
- **예산 여유가 거의 없다(확인됨, 결함은 아님).** `check_injection_budget.py`의 "항상" 축은
  7,050 B / 7,168 B로 **여유가 118 B(1.6%)**다. core 규범에 한 문장만 더해도 red가 된다.
- **낭비 후보 중 효과 대비 위험이 가장 낮은 셋:** ① stop-validator의 git 호출 3회를 1회로 합치기
  (매 턴 CPU ≈30 ms 절감 추정), ② session-check를 `startup` 때만 돌리기(`clear`·`compact`마다 ≈63 ms),
  ③ `mcp-usage` 내부 중복 제거(조건부, ≈600 B). 아래 표에 절감·위험 순으로 정리했다.

## 측정 방법

- 각 훅을 `hooks.json` 그대로 `python3 <CLAUDE_PLUGIN_ROOT>/<script>` 서브프로세스로 실행했다. 대표 stdin
  JSON을 주고, `CLAUDE_PLUGIN_ROOT`·`CLAUDE_PROJECT_DIR`·cwd는 임시 픽스처로 지정했다. 그 밖의 `CLAUDE_*`
  환경 변수는 지웠고, `TMPDIR`는 격리된 임시 디렉토리로 바꿨다(stop-validator 상태가 실제 환경과 섞이지 않게).
- 인터프리터는 macOS 시스템 `python3` 3.9.6이다. 킷의 하한이고, 소비자가 가장 흔히 쓰는 값이다.
  ruff는 레포 고정판 0.16.1, pytest는 `PATH`에 있는 것을 썼다.
- 플러그인 루트는 `git archive v5.9.1` / `git archive c05c112` 두 벌이다. **반복마다 두 벌을 번갈아
  돌리고 순서도 매번 뒤집었다**(짝지은 비교). 조건마다 워밍업 1회는 버리고 N=20회를 쟀다.
- **측정 오염 고지(warning-signal §측정 2):** 동시 로컬 부하로 측정 내내 load1이 **226~315**였다.
  **벽시계 값은 부풀려져 있고 p95의 변동이 특히 크다.** 판단은 부하에 덜 민감한 **CPU 시간**(훅 프로세스 트리의 user+sys,
  `RUSAGE_CHILDREN` 차분)으로 한다. 참고로 같은 부하에서 `python3 -c pass` 하나가 CPU 26.9 ms였다
  (인터프리터 기동 하한).
- 픽스처: `empty`(커밋 1개짜리 git), `nongit`(빈 디렉토리), `big`(이 레포를 `c05c112`로 로컬 클론한 것,
  활성 계획 1개 포함), `plans3`(활성 계획 3개), `lessons`(실물 `feedback_ledger.py upsert`로 교훈 5개),
  `all`(계획 3 + 교훈 5 + `.mcp.json`), `ruffy`(`ruff.toml` 있음), `noruff`(ruff 설정 없음).
  수정 .py 조건은 파일 끝에 주석 한 줄을 덧붙여 lint를 깨끗하게 유지했다. 모든 실행이 allow 경로였다
  (`.env` 차단 조건만 rc 2).

## 1. 지연 — 조건 × 훅 (ms, N=20)

| 훅 | 조건 | c05c112 벽 중앙/p95 | c05c112 CPU 중앙/p95 | v5.9.1 벽 중앙/p95 | v5.9.1 CPU 중앙/p95 | CPU 중앙 차(c05−v591) | rc | load1 |
|---|---|---|---|---|---|---|---|---|
| session-check | empty | 199.3 / 380.9 | 65.3 / 78.8 | 190.8 / 318.3 | 64.7 / 77.2 | +0.6 | [0] | 314.9→307.5 |
| session-check | nongit | 172.6 / 318.0 | 60.0 / 62.9 | 162.8 / 266.5 | 58.8 / 66.7 | +1.2 | [0] | 307.5→293.8 |
| session-check | big | 148.1 / 181.9 | 62.8 / 71.5 | 148.2 / 363.6 | 65.2 / 74.1 | -2.4 | [0] | 293.8→291.3 |
| session-start | empty | 332.2 / 486.0 | 91.0 / 104.9 | 315.1 / 514.0 | 91.7 / 105.2 | -0.7 | [0] | 291.3→293.0 |
| session-start | nongit | 397.4 / 862.6 | 92.8 / 119.8 | 421.6 / 659.8 | 96.4 / 110.3 | -3.6 | [0] | 293.0→290.3 |
| session-start | big | 360.2 / 511.7 | 89.7 / 105.9 | 342.7 / 668.8 | 89.5 / 102.5 | +0.2 | [0] | 290.3→284.4 |
| session-start | plans3 | 347.1 / 580.0 | 101.0 / 119.4 | 350.0 / 607.8 | 100.8 / 118.1 | +0.2 | [0] | 284.4→259.9 |
| session-start | lessons | 331.5 / 438.8 | 96.5 / 113.9 | 287.6 / 415.0 | 94.9 / 107.0 | +1.6 | [0] | 259.9→250.9 |
| session-start | all | 273.7 / 698.8 | 96.4 / 114.8 | 295.9 / 491.7 | 100.2 / 110.2 | -3.8 | [0] | 250.9→244.6 |
| protect-sensitive | Read normal (empty) | 93.9 / 175.8 | 47.0 / 54.0 | 110.3 / 240.7 | 47.0 / 56.5 | +0.0 | [0] | 244.6→242.3 |
| protect-sensitive | Read normal (big) | 55.3 / 80.3 | 39.6 / 47.1 | 61.9 / 122.8 | 41.5 / 50.4 | -1.9 | [0] | 242.3→246.3 |
| protect-sensitive | Edit .env (block) | 72.0 / 218.2 | 40.5 / 48.7 | 79.0 / 189.3 | 43.7 / 53.8 | -3.2 | [2] | 246.3→247.8 |
| protect-sensitive | Grep dir (big) | 53.2 / 76.8 | 38.9 / 49.6 | 58.5 / 96.8 | 41.2 / 51.0 | -2.3 | [0] | 247.8→247.8 |
| auto-format | py + ruff.toml | 358.5 / 605.1 | 91.8 / 104.6 | 372.7 / 631.2 | 98.9 / 106.8 | -7.1 | [0] | 247.8→240.0 |
| auto-format | py, no ruff config | 65.6 / 201.7 | 49.3 / 64.1 | 64.3 / 109.1 | 47.6 / 55.3 | +1.7 | [0] | 240.0→236.5 |
| auto-format | md, no prettier | 71.2 / 205.0 | 50.0 / 63.7 | 64.7 / 122.5 | 46.0 / 55.4 | +4.0 | [0] | 236.5→232.4 |
| auto-format | py, nongit | 71.5 / 158.5 | 49.2 / 60.7 | 73.5 / 131.6 | 49.5 / 56.6 | -0.3 | [0] | 232.4→228.1 |
| stop-validator | no modified py (empty) | 432.9 / 742.6 | 121.7 / 144.9 | 420.8 / 507.8 | 127.3 / 144.4 | -5.6 | [0] | 228.1→236.0 |
| stop-validator | nongit | 313.4 / 623.9 | 112.4 / 127.9 | 422.6 / 528.0 | 117.2 / 128.8 | -4.8 | [0] | 236.0→234.5 |
| stop-validator | no modified py (big) | 412.6 / 646.2 | 127.4 / 152.3 | 475.6 / 637.1 | 134.6 / 157.7 | -7.2 | [0] | 234.5→251.4 |
| stop-validator | src .py modified (ruff.toml) | 440.4 / 573.3 | 136.1 / 148.7 | 428.3 / 659.5 | 131.3 / 148.1 | +4.8 | [0] | 251.4→258.6 |
| stop-validator | test .py modified (pytest) | 1941.4 / 2917.2 | 434.9 / 495.6 | 1854.8 / 2437.1 | 429.7 / 468.6 | +5.2 | [0] | 258.6→229.3 |
| stop-validator | src .py modified (big) | 418.3 / 533.5 | 144.4 / 162.9 | 426.6 / 565.1 | 155.0 / 169.5 | -10.6 | [0] | 229.3→226.3 |

조건 축 해석:

- **빈 프로젝트 vs 레포 크기:** 차이가 작다. session-check·session-start·protect-sensitive는 트리를
  순회하지 않는다. stop-validator는 `big`에서 CPU가 +6~23 ms 늘었는데, git diff/ls-files가 큰 인덱스를
  읽기 때문이다(같은 부하에서 `big`의 `git diff --name-only HEAD` 하나가 CPU 15.9 ms).
- **git 아님:** session-start는 차이가 없다. stop-validator는 −9 ms로 조금 줄지만 git 호출을
  실패할 때까지 그대로 시도한다(후보 W2).
- **활성 계획 0 → 3:** session-start CPU가 +10 ms(91.0 → 101.0)다. 계획 파일 파싱과 conditional 규범 두 개 때문이다.
- **Python vs Markdown 편집, ruff 설정 있음/없음:** auto-format은 ruff 설정이 있는 .py에서만 ruff를
  두 번 실행한다(check·format, fork 2회). CPU는 +42 ms, 벽시계는 ≈+290 ms다. 설정이 없거나 Markdown이면
  서브프로세스 없이 끝난다(cProfile에서 fork 0회 확인).
- **stop-validator "src .py modified":** 트랜스크립트에 `Edit`로 기록된 파일은 auto-format이 이미
  ruff를 돌린 것으로 보고 lint 대상에서 뺀다. 그래서 이 조건의 추가 비용은 거의 없다(설계대로).
  ruff 설정이 없을 때의 stop-validator와 Bash로 쓴 .py는 따로 재지 않았다.

훅별 서브프로세스 수(cProfile `fork_exec` 호출 수, `empty` 기준): session-check 1(`git rev-parse`),
session-start 2, protect-sensitive 0, auto-format 0(md·설정 없음)/2(ruff), stop-validator 4(수정된 .py가 없어도).

## 2. 주입량 — `session-start.py`의 `additionalContext`

측정한 플러그인 루트 경로가 길어서, 아래 바이트는 머리줄(`<킷 루트> = …`, 206 B)이 실제 소비자 경로보다
조금 크게 잡혔다. 게이트는 대표 소비자 경로(78자)로 바꿔 재는데, 빈 레포에서 그 값은 7,050 B다.

| 조건 | 바이트 | 문자 수 | ≈토큰(B/4) | 머리줄 | WORKFLOW | ACTIVE PLANS | LESSONS | RULES 합 | core | conditional | reference 색인 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| empty / nongit | 7,048 | 3,831 | 1,762 | 206 | 981 | — | — | 5,857 | 5,322 | 0 | 488 |
| lessons(교훈 5) | 8,557 | 4,880 | 2,140 | 206 | 981 | — | 781 | 6,583 | 5,322 | 721 | 488 |
| plans3 | 10,165 | 5,608 | 2,542 | 206 | 981 | 400 | — | 8,572 | 5,322 | 2,705 | 488 |
| big(이 레포, 계획 1) | 10,130 | 5,535 | 2,533 | 206 | 981 | 365 | — | 8,572 | 5,322 | 2,705 | 488 |
| all(계획 3 + 교훈 5 + `.mcp.json`) | 13,506 | 8,453 | 3,377 | 206 | 981 | 400 | 781 | 11,130 | 5,322 | 5,253 | 488 |

(RULES 합에는 구분선과 섹션 마커 바이트가 들어가므로, core·conditional·색인을 더한 값보다 조금 크다.)

규범별 기여(B): core — `definition-of-done` 2,025 · `planning-protocol` 1,804 · `untrusted-text` 1,493.
conditional — `mcp-usage` 1,827(`.mcp.json`) · `loop-engineering` 1,432 + `task-resume` 1,273(활성 계획)
· `feedback-loop` 721(교훈). reference 5종은 색인 488 B로만 들어간다.

증가분: 교훈 5개 → +1,509 B(LESSONS 781 + `feedback-loop` 721 + 구분자). 활성 계획 1~3개 → +3,082~3,117 B
(그중 규범 두 개가 2,705 B다. 계획 목록 자체는 365~400 B다). `.mcp.json` → +1,827 B.
문자 수 대비 바이트 비율은 1.6~1.8이다(한국어가 3 B/문자). 실제 토크나이저로는 재지 않았다.
B/4 근사는 한글 비중이 높은 이 텍스트에서 토큰을 과소추정할 수 있다(미검증).

`scripts/check_injection_budget.py`(`./.venv/bin/python`, rc 0) 출력과 여유:

| 축 | 실측 | 상한 | 여유 |
|---|---|---|---|
| 주입(항상, 빈 레포) | 7,050 B | 7,168 B | **118 B (1.6%)** |
| 주입(최악, 게이트 픽스처) | 21,376 B | 22,528 B | 1,152 B (5.1%) |
| 에이전트 설명(15종) | 5,367 B | 6,144 B | 777 B (12.6%) |
| 진입점 AGENTS.md / GEMINI.md | 18,388 / 18,294 B | 24,576 B | ≈6.2 KB |
| 프로젝트 지침(이 레포 CLAUDE.md + @import, 소비자 무관) | 42,766 B | 43,008 B | 242 B |

상시 노출 description(하네스가 노출하는 목록, 주입 밖):

- 에이전트 15종 name+description: 게이트 기준 **5,367 B**. 단순 파싱으로는 5,232 B였다. 차이는 블록
  스칼라의 줄바꿈·들여쓰기를 세는 방식 때문이고, 게이트 값을 정본으로 둔다.
- 스킬 17종 name+description: **3,973 B**. 이 중 `disable-model-invocation: true` 3종(`harness-export`·
  `skill-forge`·`using-hiway-kit`, 673 B)을 빼면 3,300 B다. 그 3종이 모델 노출 목록에서 빠지는지는
  이 작업에서 확인하지 않았다. 그래서 범위로 적는다.
- v5.9.1과 c05c112는 두 값 모두 같다.

## 3. 낭비 후보 — 절감·위험 순

절감 추정은 위 실측 구성요소에서 계산했다. 후보 자체를 구현해서 잰 값은 아니다(**전부 "의심" 등급의
추정치**다). "위험"은 바꾸면 잃는 것이다.

| # | 후보 | 빈도 | 절감 추정 | 위험(잃는 것) | 순위 근거 |
|---|---|---|---|---|---|
| W1 | stop-validator `get_modified_py_files()`의 git 3회(`diff HEAD`·`diff --cached`·`ls-files --others`)를 `git status --porcelain -z --untracked-files=all` 1회로 합친다 | **매 턴** | fork 2회 ≈ CPU 30 ms/턴(git 1회 15.9 ms 실측 × 2), 벽시계는 부하 따라 그 이상 | 같은 함수가 auto-dev 마커의 `_worktree_state_hash` 지문에 쓰인다. 출력 집합이 바뀌면 마커 계약이 깨진다. rename·`evals/scenarios/` 제외 의미를 그대로 맞춰야 한다 | 빈도가 가장 높고 동작 범위가 국소적이다 |
| W2 | 같은 함수에서 git 저장소가 아니면(첫 호출 rc≠0) 나머지 호출을 건너뛴다 | 매 턴(git 아닌 cwd) | fork 2회 ≈ 20~30 ms | 거의 없다. git이 없으면 어차피 빈 목록이다 | W1과 함께 하면 사실상 무료다 |
| W3 | session-check의 matcher를 `startup`으로 좁힌다(지금은 session-start와 같은 그룹이라 `clear`·`compact`에도 돈다) | `clear`·`compact`마다 | CPU ≈63 ms, 벽시계 ≈150~200 ms | 검사 대상(python 하한·이중 설치·stale venv·이름 충돌)은 clear/compact로 변하지 않는다. 다만 세션 중간에 이중 설치를 만든 경우의 재경고를 잃는다 | 한 세션에서 결함 조건이 새로 생길 가능성이 낮다 |
| W4 | `mcp-usage`의 "Tool Selection" 목록(629 B)이 "MCP Servers" 목록의 폴백을 다시 적는다. "never assume"도 규범 안에서 세 번 나온다(그중 문단 하나가 192 B) | `.mcp.json`이 있는 세션 | ≈600~800 B | 문서 변경이라 동작 손실은 없다. 미러 sha 재생성이 필요하다(`rules-mirror.md`) | 중복이 명백하다. 다만 조건부라 빈 레포 여유에는 기여하지 않는다 |
| W5 | `untrusted-text`의 "왜 강한가" 문단(220 B)을 미러(`docs/architecture/rules/`)로 옮긴다 | **매 세션(core)** | 220 B(여유가 118 → 338 B로 늘어난다) | 근거 문장이 빠지면 규율을 지키는 강도가 떨어질 수 있다(효과 측정 없음) | 늘어나는 바이트는 작지만 "항상" 축 여유가 가장 빠듯한 곳이다 |
| W6 | `loop-engineering`(1,432 B)을 활성 계획 조건에서 빼고 auto-dev 스킬 본문이나 reference로 내린다 | 활성 계획이 있는 세션 | 1,432 B | 손으로 재개할 때(auto-dev 밖) 무진전·검증 실패 종료 가드를 잃는다. `task-resume`은 "단순 질문이면 그냥 답한다"라고 하므로, 활성 계획이 있다고 루프 규율이 필요한 것은 아니다 | 절감이 크지만 손실도 실재한다 |
| W7 | 규범 사이 중복: `loop-engineering` 종료 가드(534 B)가 P0 정의(`planning-protocol`)와 완료 정의(`definition-of-done`)를 다시 적는다. ACTIVE PLANS 꼬리줄("재개 시 plan.md 원문과 checklist …", ≈90 B)이 `task-resume` 1번을 다시 적는다. LESSONS 머리 3줄 중 두 줄이 같은 말이다(≈60 B) | 조건부 | ≈150~250 B | 문맥이 빠지면 규범이 혼자서 읽히지 않는다(지금은 각 규범이 자립적이다) | 바이트가 작다 |
| W8 | `feedback-loop`의 "digest 확보"(281 B) 중 "없으면 직접 조회" 분기는 훅으로 주입될 때는 쓰이지 않는다 | 교훈이 있는 세션 | ≈150 B | 같은 규범이 `harness-export`(AGENTS.md, 훅 없음)로도 나가므로 경로별로 변형을 둬야 한다. 복잡도가 바이트보다 비싸다 | 비추천 |
| W9 | SessionStart 훅 두 개를 한 프로세스로 합친다 | 세션 시작·clear·compact | 인터프리터 기동 1회 ≈27 ms CPU | session-check 실패와 타임아웃이 session-start로 번진다(지금은 session-check에 timeout이 없고 따로 격리돼 있다). W3을 하면 이득이 대부분 사라진다 | 비추천 |
| W10 | `definition-of-done`의 "검증과 상태 변경을 잇지 마라" 문단(431 B, core)을 줄인다 | 매 세션 | ≈200 B | 실측 사고 두 건에서 나온 규칙이다. 상세는 이미 control-loop에 있지만, 짧게 남기지 않으면 효과가 사라질 수 있다 | 가치가 높아서 우선순위가 낮다 |

후보가 아닌 것(확인함):

- **"위임 규칙은 위임할 때만":** `agent-delegation-chain`·`agent-system`·`child-marker`·`delegation-contract`·
  `parallel-worktree`는 이미 `tier: reference`라 색인 한 줄(합계 488 B)로만 들어간다.
- **"계획 재개 규칙은 활성 계획이 있을 때만":** `task-resume`은 이미 conditional이다
  (`conditional_signals()`의 `bool(active_plans)`). `empty`·`lessons`에서 빠지는 것을 확인했다.
- **protect-sensitive(Read·Grep·Edit마다 CPU ≈40 ms):** 서브프로세스가 0회이고, 인터프리터 기동 하한
  26.9 ms에 import와 경로 검사가 더해진 값이다. 경로 기반 차단이라 matcher를 좁힐 수 없고, 프로세스 모델을
  바꾸지 않는 한 줄일 여지가 작다.

## 4. 5.9.1 → c05c112 회귀

- 코드(확인됨): `diff -r`로 비교한 결과 `hooks/`·`setup/`·`rules/`가 같다. 훅이 import하는 `tools/`
  (`feedback_ledger`·`hidden_chars` 등)도 바뀌지 않았다. 새 파일은 `model_resolve.py`·`model_route.py`·
  `model_tiers.json`인데, 훅 어느 것도 이들을 import하지 않는다.
- 지연(확인됨): CPU 중앙값 차이는 −10.6 ~ +5.2 ms이고 부호가 섞여 있다(23개 중 c05 쪽이 큰 것 9개, 같은 것 1개,
  작은 것 13개). 같은 코드를 번갈아 돌린 짝 측정이므로 이 폭이 측정 잡음이다.
- 주입(확인됨): `all` 조건에서 루트 경로를 정규화한 뒤 출력이 같다. 예산 게이트 수치도 같은 코드라 같다.
- 상시 노출(확인됨): 에이전트 5,232 B·스킬 3,973 B(단순 파싱)로 두 커밋이 같다. 스킬 본문 7개가 바뀌었지만
  description은 바뀌지 않았다.

## 등급 집계

- **확인된 결함: 0건.** 훅 5개·조건 23개 × 2커밋 × 20회 실행에서 비정상 rc는 없었다(`.env` 차단의 rc 2는
  기대값이다). 예산 게이트는 green이다.
- **확인된 관찰(결함 아님): 2건.** ① "항상" 예산 여유 118 B(1.6%), ② stop-validator가 수정된 .py가 없거나
  git 저장소가 아니어도 서브프로세스를 4회 띄운다(cProfile `fork_exec` 4회, CPU ≈112~127 ms).
- **의심(추정): 10건.** W1~W10의 절감치다. 구현해서 잰 값이 아니다.

어디까지 봤나: `hooks.json`(Claude Code)에 등록된 훅 5개만 쟀다. `hooks-codex.json` 경로, Bash로 쓴 .py의
stop 경로, prettier·eslint·gofmt·rustfmt가 있는 auto-format 경로, Windows·Linux, python 3.12 인터프리터는
재지 않았다.
