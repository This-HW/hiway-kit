---
status: current
as_of: 2026-12-14
---

# 5.10.0 릴리스 후보 통합

작업 브랜치는 `This-HW/rl-int`다. 시작 HEAD `72805a6`에는 FX6과 그 기반인 FX2(`0833f8c`), FX4(`0a8e3ea`), FX3(`19f08ff`)가 들어 있었다. 아래 11개 브랜치는 각각 `git merge --no-ff`로 병합했다. 제품 코드와 CHANGELOG를 검증한 커밋은 `c63ec04`다.

## 병합 기록

브랜치 이름의 공통 접두사는 `This-HW/`다.

| 브랜치 | 원본 끝 커밋 | 병합 커밋 | 충돌·처리 |
| --- | --- | --- | --- |
| rl-fx1-hooks | f320b50 | d6b82f2 | 체크리스트 구현·테스트 2파일. 아래의 판정 및 테스트 기록 참조 |
| rl-fx5-docs | 710632c | a1b6ca8 | 없음. FX3 위의 후속 변경 |
| rl-a-gate | 4153937 | fd90c2e | 없음 |
| rl-b-native | 32ea824 | 61fe67d | 없음 |
| rl-c-adv | d54f203 | d27b731 | 없음 |
| rl-c2-adv | 83c689a | 067ca20 | 없음 |
| rl-d-docs | a5cd87a | 6ddb204 | 없음 |
| rl-g-harness | b207667 | 6a0fb9a | 없음 |
| rl-g2-measure | 59b0229 | 5fd6a5a | 없음 |
| rl-h-cost | e35ad48 | 7af7231 | 없음. 측정 원본 JSON 포함 |
| rl-i-install | 85dbe52 | 148c032 | 없음 |

FX4의 공용 로더로 `status`와 `verify`의 경로 봉쇄·손상 판정을 유지했다. FX1의 비정규 파일 처리는 공용 읽기 함수에 넣었다. 경로를 검사한 뒤 비차단으로 열고, 열린 파일 디스크립터가 정규 파일일 때만 JSON을 읽는다. 두 브랜치의 테스트를 모두 보존했다. `pytest -q tests/hooks/test_checklist.py`는 rc 0(36건)이다. [FX1](FX1-hooks.md) · [FX4](FX4-precommit-tools.md)

감사 9개 브랜치에서 추가된 문서 9개와 원본 JSON 1개를 병합 전에 임시 인덱스에 모았다. 예외가 비어 있는 정책으로 `check_local_traces.py --root <scratch>`는 rc 0(정책 포함 11파일), gitleaks 8.30.1의 디렉토리 스캔은 rc 0(발견 0)이었다. 워크트리에 별도 개인 이름 사전이 없어 사전 기반 훅 검사는 건너뛰었다.

## 통합 수정과 개별 검증

| 항목 | 명령·관찰 | 판정 |
| --- | --- | --- |
| G2 D-2 | UTF-8 24,000B와 24,001B 경계 테스트. 기존 구현은 초과 경고가 비어 rc 1, 수정 뒤 내보내기 파일 전체 rc 0(86건), 이전 구현과 새 테스트를 임시 사본에 놓으면 같은 단언에서 다시 rc 1 | 내보낸 파일 크기로 경고한다. Antigravity가 include를 확장한 후 적용하는 파일 한도와 실제 세션의 합산 토큰 예산은 별도다. [G2](G2-codex-cursor-measure.md) |
| 문서 참조 | 병합 직후 `check_doc_refs.py` rc 1, 5개 보고서에서 13건. 외부 설정, 임시 픽스처, 표준 라이브러리 메서드를 출처에 맞게 표시한 뒤 rc 0 | 문서 127개와 도식 1개 검사. 예외 정책 변경 없음 |
| 문서 지위 | `check_doc_status.py` rc 1. A·H의 머리말 누락, D의 비표준 지위, C2의 구 Work 경로 표기를 바로잡은 뒤 rc 0 | `26502af`. 지위 스키마 141개, 토큰·표 124개 검사 |
| 문서 개수 | `check_doc_counts.py` rc 0 | 에이전트 15종, 스킬 17종, 규칙 12종 |
| 주입 예산 | `check_injection_budget.py` rc 0 | 프로젝트 지침 42,907 / 43,008B. 빈 세션 7,050 / 7,168B. AGENTS.md 18,388B, GEMINI.md 18,294B로 둘 다 새 24,000B 상한 이내 |
| Antigravity 경고 | 매니페스트에 version 5.10.0과 logo가 있다. FX5가 현행 문서에 남은 경고를 `hooks/hooks.json: never loaded`로 정리했다 | 기존 버전을 측정한 감사 기록에는 당시 관측값을 유지했다. [FX2](FX2-gate-setup-agy.md) · [FX5](FX5-docs-followup.md) |

## CHANGELOG 주장과 근거

2026-12-14자 5.10.0절은 설치 경로별 변화로 시작한다. Git 훅은 설치할 때 복사되므로 기존 사본을 갱신할 사용자를 명시했다. 일반 재실행은 기존 사본을 건너뛰므로 실제 교체 명령인 `./setup.sh --force`를 적고 로컬 편집 확인을 안내했다.

| 사용자에게 알린 변화 | 확인 근거 |
| --- | --- |
| Codex·Hermes 선택적 라우팅, 필수 모델·effort 조합을 보낼 수 없는 경우의 위임 보류, Codex 플러그인 루트 해석 | 기존 5.10.0의 라우팅 계약, 호스트별 설정과 제한, FX3 S-2. [호스트 가이드](../../harnesses.md#per-task-model-routing-on-each-host) · [FX3](FX3-docs.md) |
| Stop 검사, 세션 입력 크기·시간 제한, 심링크 디렉토리 아래 포맷, 체크리스트 입력과 잠금, 레슨 원장 읽기 | [FX1](FX1-hooks.md) · [FX4](FX4-precommit-tools.md) |
| 민감 경로 범위와 오탐 조정, 스테이징 내용과 특수 파일명 검사, 설치 사본 교체 | 설치 스크립트의 기존 파일 및 강제 교체 분기. [FX4](FX4-precommit-tools.md) · [FX6](FX6-review-fixes.md) |
| 설치 도움말·마켓 등록 확인, Antigravity 매니페스트, 경로·메일 검사, pytest 진단 | [FX2](FX2-gate-setup-agy.md) · [FX3](FX3-docs.md) · [FX6](FX6-review-fixes.md) |
| 디렉토리의 실측 버전과 심사 중 축소판, Claude 명령 이름·작업 사본 실행, Codex·Cursor의 탐색, Antigravity 모델 노출 14종 | [설치 실측](I-install-smoke.md) · [FX3](FX3-docs.md) · [FX5](FX5-docs-followup.md) |

## 생성물과 전체 검증

| 실행 | rc | 결과 |
| --- | ---: | --- |
| `scripts/build-targets.py --write`, 이어서 `--check` | 0, 0 | 생성물 22개 일치, Hermes AP v1 계산 검증. 재생성 후 Git diff 없음 |
| `scripts/export-harness.sh --check` | 0 | 두 진입점의 규범·규약 마커 일치. 규칙 원본과 인라인 규약 변경이 없어 체크섬·미러 재생성 대상 없음 |
| `scripts/build-directory-branch.py --check --source HEAD` | 0 | 원본 c63ec04, plugin tree `4fbd7f6a412b065d0340c665528be17b2f6a068b` |
| `scripts/build-hermes-branch.py --check --source HEAD` | 0 | 같은 원본, 스킬 15개, plugin tree `6a5a0486ddbe5c8fbe4941a0357adffbb81fe772` |

Control의 실행 허가 후 고정 venv(pytest 9.1.1, Ruff 0.16.1)로 `PATH="$PWD/.venv/bin:$PATH" bash scripts/verify-done.sh`를 한 번 실행했다. **rc 0, 41 pass / 0 fail, pytest 3,778 passed**. 시간 예산 테스트도 첫 실행에서 통과했다.

| 2026-12-14 KST | load average (1분 / 5분 / 15분) |
| --- | --- |
| 실행 직전 22:42 | 5.11 / 11.52 / 88.85 |
| 종료 직후 22:51 | 28.90 / 82.21 / 101.76 |

게이트에서 추적 텍스트 668개에 대한 로컬 흔적 검사가 통과했고, origin/main 이후 커밋의 gitleaks 발견은 0건이었다. 릴리스 범위는 별도로 핀 버전 8.30.1로 `gitleaks git --redact --log-opts=c05c112..HEAD`도 실행했다(rc 0, 발견 0). 기존 이름 검사는 바이너리 2개를 제외했고 설치된 pre-commit은 킷 소유 마커가 없어 사본 대조 대상에서 제외됐다.

INT에서 확인하고 수정한 항목은 3종(내보내기 경고 경계, 감사 문서 참조, 문서 지위·구경로 표기)이다. 이번 통합에서 새로 발견해 의심으로 남긴 건은 0건이다. 병합 대상·생성물·CHANGELOG를 브리프와 대조했다. 설계·구현의 기존 감사와 R2 지적은 위 표에 연결했고, 활성 계획의 미완 체크리스트는 없었다.

## 5.11.0 이후 이관

- E context-audit는 `This-HW/rl-e-ctx`의 `13be309`에, F hermes-unify는 `This-HW/rl-f-hermes`의 `bb2f4ae`에 보존한다. F의 U-B는 통합 트리에서 다시 측정한다.
- Antigravity용 규칙 12종의 trigger, 에이전트 15종의 모델 tier, CHECKSUMS·VERSION까지 규칙 14종으로 세는 패키징 구조를 함께 설계한다. include 확장 후 절단과 합산 20,000토큰에서의 동작은 런타임 미측정이다. [G](G-harness-editions.md) · [G2](G2-codex-cursor-measure.md)
- Cursor D-1은 실제 폴더 탐색을 측정한 뒤 빈 배열을 명시할지 결정한다. Codex D-3a는 전용 매니페스트 누락 시 다른 호스트의 훅을 등록하는 경로를 구조적으로 방지한다. Antigravity D-4의 모델 노출 추정은 1.5.30 실측으로 기각했다. [FX5](FX5-docs-followup.md)
- B의 fable 라우팅, onFailure 차단, network.hosts 선언, Agent Plugins 1.1.0 훅을 호스트별로 검토한다. [B](B-native-watch.md)
- H의 W2는 FX1에 포함했다. W1의 Stop Git 조회 통합은 rename·미추적 파일·검증 마커의 의미가 같은지 확인한 뒤 결정한다. W3~W10의 훅·규범 비용과 빈 세션의 118B 여유를 다시 측정한다. [H](H-hook-cost.md) · [FX1](FX1-hooks.md)
- 고부하 시간 예산 테스트 4건을 결정적으로 전환한다. bounded-process의 요청 기한·리더 종료 후 자손 정리 2건, LSP round1의 중복 응답 1건, protect-sensitive의 Grep glob 소요 시간 1건이다. 기존 시간 예산을 유지한다. A8의 code-intel 공유 예산 실패 원인은 별도 미확인 건으로 추적한다. [FX2](FX2-gate-setup-agy.md) · [FX4](FX4-precommit-tools.md)

통합 작업은 로컬 후보 브랜치까지다. 변경 스킬 행동 eval, R3 최종 리뷰, 공개 직전 사이트 문구 대조와 발행 판단은 Control의 릴리스 단계에서 다룬다.
