---
name: auto-dev
description: Automated development pipeline. Runs a completed plan file through Development and Validation phases end-to-end.
---

# Auto-Dev 스킬

계획 파일(`docs/plans/<YYYY-MM-DD>-<slug>/plan.md` — 규약 SSOT: `skills/plan-task/references/plan-format.md`)을
입력으로 Development → Validation 파이프라인을 자동 실행합니다.

```
/auto-dev docs/plans/2026-09-28-login-lockout          # 계획 디렉토리
/auto-dev docs/plans/2026-09-28-login-lockout/plan.md  # 또는 그 plan.md
```

**진행 추적**: 호스트 태스크 도구. 없으면 대화창 진행표 — 대체 경로 SSOT: `skills/plan-task/references/task-tools-fallback.md`.
**영속 상태**: `plan.md` 의 `status`·`## 검증 결과` — 태스크 도구와 진행표는 세션을 넘지 못한다.

---

## Step 0: 계획 확인 + 추적 초기화 [건너뛰기 금지]

### 진입 확인 [건너뛰기 금지]

- **계획 경로가 주어졌으면** `plan.md` 를 읽는다. 파일이 없거나, `status: planning` 이거나,
  `## 구현 계획`·`## 완료 조건` 이 비어 있으면 → *"계획이 완성되지 않았습니다. `/plan-task <경로>` 를 먼저 실행하세요."* 출력 후 중단.
  `status: done` 이면 재실행하지 않고 사용자에게 알린다.
- **새 요청으로 진입했으면**(`/auto-dev 로그인 기능 추가`) → **즉시 `plan-task` 로 보낸다.**
  계획 없이 Step 1 진행 금지 — `brainstorming → plan-task → auto-dev` 체인 준수.
- **plan-task 가 Small 로 판정해 인자 없이 넘겼으면** 대화창의 계획으로 Step 4(Small 경로)를 실행한다.

**재개 위치** — `## 구현 계획` 항목을 실제 코드와 대조한다: 남은 항목이 있으면 Step 1, 전부 구현됐으면
Step 3 을 T-spec 부터 돌린다. `## 검증 결과` 에 앞선 실행의 기록이 있어도 같다 — `status: done` 이 아니면
검증은 끝난 것이 아니다.

### 추적 초기화 [건너뛰기 금지]

1. 호스트 태스크 도구가 있으면 로드한다(Claude Code: `ToolSearch("select:TaskCreate,TaskUpdate,TaskList")`).

> **Task 도구가 없으면 멈추지 말고 대체 경로로 간다** — `skills/plan-task/references/task-tools-fallback.md`
> (대화창 진행표 + `plan.md`).
2. **도구가 있으면** `TaskList` 로 이 계획의 `[Dev]`/`[Validation]` Task 가 있는지 보고 상태 확인 후
   재개 (재생성 스킵). **도구가 없으면** 위 "재개 위치"대로 `plan.md` 와 작업 트리에서 읽는다.
3. 없으면 → Step 1

---

## Step 1: Development Tasks 생성

`plan.md` 의 `## 구현 계획` 항목 분석 + **소스코드 직접 탐색**:

1. 구현 계획 항목 목록화
2. 코드베이스 직접 탐색 (에이전트 위임 아님):
   - 이미 구현된 파일/함수 확인
   - 해당 항목은 ✅ 완료로 마킹 (Task 생성 스킵)
3. 미완료 항목만 Task 로 만든다(도구가 있으면 TaskCreate, 없으면 진행표의 행):

**분리 기준:**

- 독립적으로 구현 가능한 항목 → 별도 Task
- 다른 항목에 의존하는 항목 → `addBlockedBy` 설정 (도구가 없으면 진행표의 선행 칸)

**Task 네이밍:** `[Dev] {구현 항목명}`

**예시 구조:**

```
T-dev-1: [Dev] 데이터 모델 정의       ← 독립
T-dev-2: [Dev] API 엔드포인트 구현    ← blockedBy: T-dev-1
T-dev-3: [Dev] 프론트엔드 컴포넌트   ← blockedBy: T-dev-1
T-dev-4: [Dev] 테스트 작성            ← blockedBy: T-dev-2, T-dev-3
```

**항목별 완료 명령**: `## 완료 조건` 의 명령 중 그 항목을 증명하는 것을 Task 에 함께 적는다. 명령은
계획에서 **파생**한다 — 실행자가 새로 지어내지 않는다. 걸 명령이 없으면 무엇을 보고 확인할지 적는다.

---

## Step 2: Development 실행

각 Task의 구현 역할은 `implement-code` 계약을 따른다. 이 에이전트는 사용자의 작업 트리에서 고치고
커밋하지 않는다. 같은 트리를 함께 고치지 않도록 **한 번에 하나씩** 맡긴다. 서브에이전트가 없거나 위임할
이득이 없으면 이 세션이 같은 계약으로 직접 구현한다.

**바뀐 파일 확인:** 위임하기 **전에** 저장소 루트에서 아래 출력을 저장소 밖 임시 파일에 남기고, 돌아온 뒤 같은 명령의 출력과
비교한다(사용자가 이미 고치던 변경과 구분된다). 보고에 없는 변경이 있으면 되돌리지 말고 사용자에게 알린다.

```bash
git status --porcelain -uall
git diff HEAD
git ls-files -z --others --exclude-standard | xargs -0 cksum   # 새 파일의 내용 — 위 둘에는 나오지 않는다
```

**순서:** unblocked Task 하나를 고른다 → 실행 → 바뀐 파일과 명령 결과 확인 → 다음. 같은 파일에서 두 번
되돌아가면 청크 분해가 틀린 것이다 — 멈추고 계획 단계로 돌아간다.

**Large 라우팅:** 계획이 `size: large` 이고 남은 항목이 **10개 이상**이면 순차 실행이 오래 걸린다. 사용자에게
알리고 몇 번에 나눠 진행할지 묻는다.

**Task 완료 시 매번 의무:**

1. 그 항목의 완료 명령을 실행한다 — exit 0 일 때만 완료다
2. 완료 마킹(태스크 도구가 **있으면** `TaskUpdate(id, status="completed")`, 없으면 진행표에 명령과 rc)
3. unblocked Task 확인 → 다음 하나 실행

**장기·다세션 실행 규율:**

- **미완 1항목/iteration**: 한 번에 여러 항목을 "완료"로 몰아 찍지 않는다 — 검증 없는 일괄 통과를 막는다.
- **명령 통과 전 완료 금지**: 모델 판단으로 completed 를 self-mark 하지 않는다.
- **상태 쓰기는 메인 세션 소유**: `plan.md` 는 **메인 세션**만 쓴다. 서브에이전트는 코드만 바꾼다.

모든 Dev Task 완료 후 Step 3 으로 간다.

---

## Step 3: Validation Tasks 생성 및 실행

Dev 완료 직후 Validation을 3단계로 실행합니다. 아래 역할 이름은 특정 도구의 존재를
보장하지 않는다. 독립 리뷰 수단이 없으면
자가 점검으로 대체했다는 한계를 보고하고, 필수 독립 리뷰를 통과한 것으로 마킹하지 않는다:

```
T-spec   (스펙 준수 확인, 단독 선행)
  ↓ 통과 후
T-review + T-security (병렬)
  ↓ 완료 후
T-merge  (결과 통합)
```

### T-spec: 스펙 준수 확인 (선행 실행)

Task 생성(도구가 있을 때 — 없으면 대화창 진행표의 한 행):
```
T-spec: [Validation/C] 스펙 준수 확인   — blockedBy: 모든 Dev Tasks
```

**T-spec 실행 내용:**
1. `plan.md` 의 `## 구현 계획` 항목 목록화
2. 실제 변경된 코드(`git diff <계획 시작 커밋>` 과, 거기 나오지 않는 새 파일 — `git ls-files --others --exclude-standard`)와 대조:
   - 모든 항목 구현 확인 → T-review + T-security 병렬 실행으로 진행
   - 누락/불일치 항목 발견 → **T-spec 실패 흐름** 실행
3. **역방향 대조 — 계획 밖 변경 (보고만, 실패 아님):** 거꾸로 실제 diff 에서 출발해 계획에 없는 것을 찾는다.
   - **계획 밖 파일**: `git diff --name-only <계획 시작 커밋>` 의 파일 중 `## 구현 계획` 어느 항목에도 없는 것.
     커밋 전 새 파일은 `git diff` 에 나오지 않는다 — `git ls-files --others --exclude-standard` 도 함께 본다
   - **계획 밖 동작**: 계획에 있는 파일 안에서 어느 항목에도 해당하지 않는 새 공개 함수·엔드포인트·설정 키·CLI 옵션
   - 결과는 `계획 밖 변경` 표(파일 · 무엇이 바뀜 · 추정 사유)로 사용자 보고와 `## 검증 결과` 에 남긴다.
     리네임·포맷·import 정리 같은 부수 변경도 걸리므로 **파이프라인을 멈추지 않는다** — 판단은 사용자가 한다.
   - `## 구현 계획` 에 파일 단위 정보가 없으면 *"계획에 파일 정보 없음 — 범위 초과 판정 불가"* 로 보고한다.
     "계획 밖 변경 0건"으로 적지 않는다(보지 못한 것을 통과로 적는 것이다).

**T-spec 실패 흐름:**
1. 누락/불일치 항목 목록을 사용자에게 보고
2. 누락 항목에 대한 추가 Dev Task만 생성 (기존 완료 Task 유지)
3. 추가 Dev Task 완료 후 T-spec 재실행
4. **최대 2회 재시도** — 초과 시 사용자에게 판단 요청 후 파이프라인 중단

T-spec 통과 후 아래 T-review, T-security를 동시 생성(도구가 없으면 진행표에 두 행 추가) 후 **병렬 실행**:

```
T-review:   [Validation/A] 코드 리뷰   — blockedBy: T-spec
T-security: [Validation/B] 보안 스캔   — blockedBy: T-spec
```

**병렬 실행:**

- `T-review` → `review-code` 에이전트. **호출 규칙은 `skills/review/SKILL.md` 2단계가 소유한다**
  (`review-code` 에는 Bash 가 없어 diff 를 프롬프트에 **인라인으로 붙이거나** 읽을 파일 경로를
  명시해야 하고, 비교 기준은 HEAD 가 아니라 계획 시작 커밋이고(중간에
  커밋한 부분도 리뷰 대상이다), 커밋 전 새 파일은 diff 에 없으니 경로를 따로 넘기고, 대상이 **6개를 넘으면 배치로 쪼개며**, 리포트가 `## 완료:` 줄로 끝나지 않으면
  잘린 것으로 취급해 더 작게 다시 부른다). 여기에 복제하지 않는다 — 안 지키면 빈 리뷰가 "결함 0건"
  으로 읽혀 T-merge 를 통과한다.
- `T-security` → `security-scan` 에이전트 (Bash 가 있어 위 제약이 없다)

두 Task 모두 완료 후 결과 통합 Task 생성(도구가 없으면 진행표에 행 추가):

```
T-merge: [Validation] 결과 통합   — blockedBy: T-review, T-security
```

### T-merge 판정 기준 [건너뛰기 금지]

#### Iron Law — 완료 주장 전 필수 실행

```
완료를 주장하기 전:
1. 어떤 명령이 이 주장을 증명하는가?
2. 지금 그 명령을 실행한다 (fresh run)
3. 출력 전체를 읽는다
4. 출력이 주장을 확인하는가?
   → NO: 실제 상태를 증거와 함께 보고
   → YES: 증거와 함께 주장
명령을 실행하지 않고 완료를 주장하는 것은 오류다.
```

T-review, T-security 결과를 구조적으로 검증:
- `## 완료 조건` 명령을 **지금** 전부 실행했고 전부 rc 0 인가(경계 검사 명령 포함 — 파이프로 rc 를 삼키지 않는다)?
- 게이트를 약화하지 않았는가 — 테스트 삭제·skip 추가·assert 완화·`## 완료 조건` 수정이 0 인가
  (확인 명령: `skills/plan-task/references/elicitation.md` §5 짝 확인). 걸린 것이 `## 결정` 에 승인 근거와 함께
  있지 않으면 미충족이다.
- review-code 리포트의 `## 판정:` 이 `[ACCEPT]` 인가 (CRITICAL·HIGH 0건)?
- 리포트가 `## 완료:` 줄로 끝나는가?
- security-scan 결과에 CRITICAL/HIGH == 0 인가?

→ 모두 충족 시에만 `T-merge` 실행 ("이슈 없음" 판정)
→ 하나라도 미충족 시 이슈 목록과 권고사항을 사용자에게 보고, 파이프라인 중단

`T-merge` 실행:

0. **[Guard]** 판정 기준 미충족 시: 미충족 항목 + 이슈 목록 + 권고사항을 사용자에게 보고하고 파이프라인을 중단한다. 태스크 도구가 있으면 `TaskUpdate(T-merge, status="failed")`, 없으면 진행표의 T-merge 행에 실패와 사유를 적는다. 아래 단계를 실행하지 않는다.
1. T-review, T-security 결과와 `## 완료 조건` 명령의 실행 결과(명령·rc)를 `plan.md` 끝의
   `## 검증 결과` 절에 추가하고 frontmatter `status: done` 으로 바꾼다
   (Small 이면 대화창에 출력)
2. **태스크 도구가 있으면** `TaskUpdate(T-merge, status="completed")` + `TaskList`로 이번 계획의 잔존
   in_progress/pending 태스크가 없는지 확인해 정리한다. **없으면** 진행표를 마지막 상태(전 행 done +
   근거)로 한 번 출력하는 것이 이 단계다 — `TaskList` 확인은 해당 없다.
   (T-merge = 검증 **결과 통합** 태스크 — 브랜치 머지가 아니다. 머지 여부는 옵션
   선택의 몫이다 — 계획 `status` 와 무관하다.)
   **반드시 사용자 보고(다음 단계)보다 먼저** — 단발 실행에선 보고 후 턴이 사용자
   입력 대기로 끝나 마킹이 증발한다(태스크 잔존 버그의 근원). 배치 모드(Step 5)에선
   턴이 안 끝나지만 마킹-우선 순서는 동일하게 적용한다.
   마킹 규율의 SSOT는 `rules/definition-of-done.md#task-마감-규율`.
3. 사용자에게 완료 보고 후 브랜치 처리 옵션 제시. 변경은 아직 커밋되지 않았다 — 1·2 를 고르면 커밋할 파일과
   메시지를 먼저 보여 주고, 승인받아 커밋한 뒤 진행한다:

   ```
   Validation 통과. 다음 단계를 선택하세요:
   1. 로컬 머지 (현재 브랜치 → main)
   2. PR 생성
   3. 킷의 `review` 스킬로 코드 리뷰 먼저
   4. 브랜치 유지 (나중에 처리)
   ```

   옵션 3은 킷의 `review` 스킬 결과에 따라 옵션 1 또는 2 로 이어진다.

---

## Step 4: Small — 계획 파일 없이

plan-task 가 Small 로 판정해 계획 파일이 없는 경우, 태스크·상태 파일·위임 없이 가볍게 실행한다
(Small 의 기준·완료 조건 정본: `skills/plan-task/references/elicitation.md` §6):

1. **구현**: 대화창의 계획대로 직접 코드 작성 (위임은 선택 — 별도 컨텍스트가 이득일 때만)
2. **테스트**: 동작이 바뀌었으면 테스트를 추가·수정한다
3. **검증**: 완료 조건 명령을 실행하고 변경분을 스스로 리뷰한다. 보안 스캔은 인증·입력
   처리·시크릿·권한처럼 **보안에 닿는 변경일 때만** 돌린다
4. **보고**: 결과(명령·rc)를 대화창에 출력

---

## Step 5: 배치 모드 — 자율 완주 [opt-in]

여러 계획이 배치로 실행 요청된 경우(예: `/auto-dev docs/plans/A docs/plans/B`,
또는 "활성 계획 전부 진행"), **설계 게이트 통과 후에는 P0·완료·가드 전까지 멈추지
않고** 자율 완주합니다. (Loop Engineering — `rules/loop-engineering.md`)

활성 계획 = `docs/plans/*/plan.md` 중 `status` 가 `done` 이 아닌 것(`plan-format.md`).

**시작하기 전에 한 번 확인받는다:** 실행할 계획의 목록과 순서, 그리고 계획이 끝날 때마다 그 계획의 변경을
커밋해도 되는지 묻는다. 커밋하지 않으면 다음 계획의 diff 에 앞 계획의 변경이 섞여 범위 확인이 틀어지므로,
커밋을 승인받지 못했으면 첫 계획만 하고 멈춘다. 작업 트리에 이미 변경이 있으면 그 목록을 보여 주고, 사용자가
커밋하거나 치운 뒤에 시작한다 — 계획 커밋에 섞인다. 실행할 계획의 `plan.md` 는 예외다: 그 계획의 커밋에 함께
넣는다.

```
배치 드라이버 (검증된 Task 시스템 + 스킬 루프, 자체 데몬 없음):
  while (활성 계획 존재):
    1. 요청된 순서대로 다음 활성 계획 선택 (선행 계획이 적혀 있으면 그것이 done 인 것만)
    2. 그 plan.md 원문을 다시 읽고 Step 0~3 (Development → Validation) 실행
    3. validation 통과 → `## 검증 결과` 추가 + `status: done` → 그 계획의 변경만 커밋
    4. 종료 가드 점검 → 다음 계획으로 사람 확인 없이 전진
  → 배치 완료 보고
```

**종료 가드 (필수):**
- P0 모호함 → 즉시 사용자에게 질문(호스트 수단으로), 루프 탈출
- validation 실패가 재시도 상한 뒤에도 잔존 → 보고 후 해당 계획 정지
- 동일 계획에서 진전 없는 반복(2회+) → 에스컬레이션
- 배치 전체 완료 → 종합 보고

**단발 실행**(계획 하나)은 기존 동작 유지 — 배치 드라이버 미발동.

---

## 참고 문서

플러그인 안의 경로다(소비자 프로젝트 cwd 기준이 아니다):
계획 파일 규약 `skills/plan-task/references/plan-format.md` · Planning 프로토콜 `rules/planning-protocol.md`.
