---
name: debug
description: Investigate a failure whose cause is not evident from the error itself - flaky or intermittent failures, failures that only happen in CI or one environment, or errors with several plausible causes across files - by reproducing, isolating, fixing and verifying. Skip it when the message already shows the fix (a missing variable, a typo, a wrong import); just fix that directly.
---

# 디버깅 실행

> 4-Phase Debugging
> Reproduce → Isolate → Fix → Verify

호출되면 바로 파이프라인을 시작한다. 단계가 바뀔 때 한 줄로 진행을 알린다.

에러 정보: $ARGUMENTS

원인이 여러 개인 실패는 `references/hypothesis-evidence.md`를 읽고 가설별 구분 실험을 기록한다.
코드 구조/정의/참조가 필요하면 사용 가능한 호스트 도구로 확인한다.

---

## 파이프라인 구조

```
Phase 1 Reproduce → Phase 2 Isolate → Phase 3 Fix → (바뀐 파일 확인) → Phase 4 Verify
└─ fix-bugs (진단 전용) ─┘            fix-bugs                           verify-code
```

---

## 서브에이전트를 쓸 수 없을 때

아래 `subagent_type:` 블록에서 지킬 것은 `prompt:` 계약(검사 항목·출력 형식·완료 선언)이다.
서브에이전트가 없으면 **이 세션에서 같은 계약을 직접 수행한다.** 수단이 없다고 단계를 건너뛰거나
하지 않은 위임을 했다고 보고하지 않는다.
판정은 서술이 아니라 재현 명령의 실제 출력으로 하고, 기각한 대안 원인을 최소 1개 적는다.

## Phase 1-2: 재현 및 격리 (Reproduce + Isolate)

> 이 단계는 읽기와 재현 명령만 한다. 프롬프트에 "수정 금지"를 명시하고, Phase 3 의
> «바뀐 파일 확인» 명령을 위임 전후에 돌려 출력이 같은지 본다. 다르면 되돌리지 말고 무엇이 바뀌었는지
> 사용자에게 알린다.

```
Task tool 사용:
subagent_type: fix-bugs
model: opus
prompt: |
  (진단 전용 — 이 단계에서는 수정하지 말고 원인·재현 명령·근거만 보고)
  다음 에러를 진단해주세요:
  $ARGUMENTS

  ### Phase 1: Reproduce (재현)
  - 에러를 재현하는 최소 단계 식별
  - 재현 조건 및 환경 확인
  - 에러 발생 빈도 (항상/간헐적)

  ### Phase 2: Isolate (격리)
  - 에러 유형 (문법/타입/런타임/빌드/외부API)
  - 파일 위치 및 라인 번호
  - 스택 트레이스 분석
  - 루트 원인 파악
  - 영향 범위 (단일 함수/모듈/시스템 전체)

  ### 수정 방안 제안
  - 옵션 A: [빠른 수정]
  - 옵션 B: [근본 해결]
```

---

## Phase 3: 수정 (Fix)

```
Task tool 사용:
subagent_type: fix-bugs
model: sonnet
prompt: |
  [Phase 1-2 진단 결과 포함]

  진단 결과를 바탕으로 버그를 수정해주세요.

  수정 원칙:
  - 수정 전에 기존 테스트 파일에 실패하는 회귀 테스트를 넣어 버그를 증명한다 (없으면 새 파일 대신
    보고, 환경 의존·간헐 결함은 사유를 적고 면제 — fix-bugs 4단계)
  - 최소 변경 원칙
  - exc_info=True 포함 (Python 로깅)
  - 에러 핸들링 추가 (필요시)
  - 같은 패턴의 버그가 다른 곳에 없는지 확인
```

**바뀐 파일 확인 [건너뛰기 금지]:** `fix-bugs` 는 이 작업 트리를 직접 고치고 커밋하지 않는다.
위임하기 **전에** 저장소 루트에서 아래 출력을 저장소 밖 임시 파일에 남기고, 돌아온 뒤 같은 명령의 출력과
비교한다(사용자가 이미 고치던 변경과 구분된다). 보고에 없는 변경이 있으면 되돌리지 말고 사용자에게 알린다.
비교가 끝나면 그 임시 파일을 지운다.

```bash
git status --porcelain -uall
git diff HEAD
git ls-files -z --others --exclude-standard | xargs -0 cksum   # 새 파일의 내용 — 위 둘에는 나오지 않는다
```

확인한 다음 Phase 4 로 간다. 커밋은 사용자가 정한다.

**재시도 상한:** Phase 3→4 를 **최대 3회**까지만 돈다. 3회째에도 재현이 남거나, **무진전 2회**(연속
두 번의 검증에서 실패 항목이 줄지 않음)이면 멈추고 현재까지의 원인 가설·시도·남은 실패를 사용자에게
보고한다. 같은 수정안을 반복해 시도하지 않는다.

---

## Phase 4: 검증 (Verify)

```
Task tool 사용:
subagent_type: verify-code
model: haiku
prompt: |
  수정된 코드를 검증해주세요:
  [변경된 파일 목록]

  검증 항목:
  1. 에러 재현 → 해결 확인 (회귀 테스트가 있으면 수정 후 그 테스트 통과 — 수정 전 실패는 Phase 3 보고로 확인)
  2. 빌드/컴파일 성공
  3. 타입 체크 통과
  4. 관련 테스트 통과
  5. 엣지 케이스 확인
```

---

## 출력 형식

### Phase 1-2: 재현 및 격리

| 항목      | 내용                       |
| --------- | -------------------------- |
| 유형      | [타입/런타임/빌드/외부API] |
| 위치      | [파일:라인]                |
| 재현 조건 | [최소 재현 단계]           |
| 루트 원인 | [원인 설명]                |
| 영향 범위 | [함수/모듈/시스템]         |

### Phase 3: 수정

[변경사항 diff 또는 설명]

### Phase 4: 검증

[테스트/빌드 통과 여부 · 회귀 테스트 수정 전 RED / 수정 후 GREEN, 또는 면제 사유]

### 예방 권장

[재발 방지를 위한 제안]

- 테스트 추가
- 타입 강화
- 에러 핸들링 개선
