---
title: "Hermes 판 — H0 문서·비활성 타겟, 판 빌더, H1 격리 실측"
status: done
execution_status: done
as_of: 2026-12-01
created: 2026-11-24
size: large
---

## 요구사항

설계 SSOT: `docs/specs/2026-11-24-hermes-edition/design-verdict.md`(3자 토론 판정)와
`docs/specs/2026-11-24-hermes-edition/research-integrated.md`.

- **범위**: H0 + 빌더 + H1 실측. H2(게시·`enabled:true`·README 지원 표기)는 실측 보고 뒤 다시 묻는다
  `[confirmed: 사용자 "H0+빌더+H1 실측 (추천)", 2026-11-24]`
- **배포 단위**: 생성 브랜치 `hermes` 의 Agent Plugins v1 축소판을 커밋 sha 고정으로 설치한다 `[confirmed: 판정 D1]`
  - `--ref` 는 40자 sha 만 받는다 `[researched: hermes_cli/plugins_cmd_git.py:104-108 @352b249, 2]`
- **`plugins/common` 은 이번 작업에서 한 바이트도 바꾸지 않는다** `[confirmed: 판정 D3 H0]`
  - 바꾸면 `directory` 에 새 커밋이 생겨, 사람 심사 중인 v5.9.1 이 대체된다

    > [정정 2026-12-02] 11월 24일 [포털 기록](../../marketplace-submission.md#현재-상태--채널별-요약-배포-상태의-정본)에는 두 버전의 심사 상태가 함께 표시됐다.
    > 새 버전이 v5.9.1 심사나 대기 순번에 미치는 영향은 미확인이다.

  - 그래서 플러그인 버전 올림도 CHANGELOG 릴리스 항목도 이번에는 없다. 스크립트·문서 변경은 다음 릴리스의 CHANGELOG 에 묶는다
- **Hermes 판 내용** `[confirmed: 판정 D2]`
  - 싣는 것: 스킬 15종(`harness-export`·`skill-forge` 제외), `agents/`·`rules/`·`tools/`·`.claude-plugin/plugin.json`
  - 빼는 것: `hooks/`·`setup/`
  - 판 변환:
    - 루트 `plugin.json` 을 AP v1 매니페스트로 바꾼다(`build_manifest` 가 생성)
    - `using-hiway-kit` description 꼬리를 교체한다(정확 일치일 때만, 아니면 exit 1)
    - 에이전트·뺀 경로 참조 문서에 Hermes 머리말을 단다
    - 수정 에이전트 4종과 호출부의 "격리 확보" 서술을 고친다
    - 판 README 를 다시 쓴다
- **H1 실측 원칙** `[confirmed: 헌장 기준 7, 메모리 sandbox-agent-fs-isolation]`
  - 쓰기를 거부한 샌드박스에서만 한다. `install.sh | bash` 는 쓰지 않는다
  - Hermes 고정 sha 소스(`352b249`, stable `caafe53`)를 임시 venv 에 설치한다. Python 3.11 이상이 필요하다.
- **H1 결정 변수**: P0·P1·P2·P3·P4·P5′·P6 + 내장 기능 공존(판정 D3 H1 절). 측정 기록에는 측정한 **트리 sha** 를 남긴다.

## 결정

- **사용자 결정**: 진행 범위는 "H0+빌더+H1 실측 (추천)" 이다(2026-11-24 응답 원문). H2 는 실측 보고 뒤에 다시 묻는다.
- **판 매니페스트 경로**: `targets.json` 에 `delivery: "edition"` 키를 두고, 경로는 빌더 상수로 둔다.
  - 두 리뷰어의 작은 불합의를 판정문에서 controller 가 이렇게 정했다
  - 경로 충돌 검사는 정규화한 경로로 한다
- **P5′(sha 설치 → `--force --ref` 이동) 실측 방법** `[unresolved]` — 기본값은 아래 순서다:
  - 레포 밖 임시 bare 저장소를 `file://` URL 로 쓴다(Hermes 가 받으면)
  - 받지 않으면 P5′ 를 H2 게시 직전 단계로 미루고, 그 사실을 기록한다
  - 공개 `hermes` 브랜치 push 는 H2(사용자 재승인) 몫이다
- **완료 조건 "skip 추가 0" 의 예외(승인, controller 2026-11-24)**: `scripts/tests/test_build_targets.py` 의 Hermes 원문 재대조 선택 테스트 2건은 `HERMES_AGENT_CLONE` 이 없으면 사유를 명시하고 skip 한다(W-A 재리뷰 ATK-R04).
  - 이 조건은 기존 테스트를 skip 해서 게이트를 통과시키는 약화를 막으려는 것이다
  - 이 테스트는 **새로 추가한 opt-in 검사**다. 클론이 없는 환경에서는 원문 일치를 원리상 탐지할 수 없다
  - 상시 검사(발췌 fixture ↔ 상수 대조)는 skip 없이 돈다
  - 그래서 약화가 아니다
- **"skip 추가 0" 의 두 번째 예외(승인, controller 2026-11-24)**: `test_build_hermes_branch.py::test_out_refuses_case_variant_of_the_repo` 는 대소문자 변형 경로가 같은 디렉토리가 아니면 skip 한다(W-C 리뷰 ATK-004).
  - 대소문자를 구분하는 FS(Linux CI)에서는 변형 경로가 실제로 다른 디렉토리다. 막을 우회 자체가 존재하지 않는다
  - 대소문자를 무시하는 FS(macOS 개발 환경)에서는 실제로 실행된다
  - 기존 게이트를 약화하는 skip 이 아니다
- **스펙 변경에 따른 테스트 수정(승인, controller 2026-11-24)**:
  - `test_real_repo_hermes_policy_and_check` 가 기대하는 `verificationLevel` 을 `researched-only` 에서 `runtime-verified` 로 바꿨다
  - H1 에서 실물 CLI 로 install→list→remove 왕복을 마쳐, 정책의 3단계 정의상 상태가 바뀌었기 때문이다
  - 게이트 약화가 아니라 스펙 변경이다. `enabled:false` 단언은 그대로 둔다
- **디렉토리판 기대 트리 갱신(2026-12-28)**: v5.11.0 이 «Needs a person’s approval» 로 거부돼 변환 자체를 바꿨다(다른 설치 안내 제거, README·매니페스트 설명 교체).
  - 실레포 오라클의 원본을 v5.9.1(`ab468bf`)에서 v5.11.0(`cb798e9`)으로 옮겼다. 5.9.1 은 더 이상 심사 중이 아니고, 그 README 는 새 절 규칙과 맞출 이유가 없다
  - 아래 W-B 의 `364f51e6…` 는 그때 변환의 값이다. 지금 값은 `scripts/tests/test_build_directory_branch.py` 가 소유한다
  - 같은 날 두 번째 갱신: 설치 안내를 뺀 `9ab5bf5` 도 같은 문구로 거부됐다. 머리말을 없애고 이 판에서 동작하지 않는 본문을 직접 지웠다(`scripts/directory_edits.py`). 다른 하네스용 매니페스트·Codex 스킬 설정·훅 전용 규칙 6종·`using-hiway-kit` 도 뺐다. 원인은 여전히 모른다
  - 세 번째 갱신(2026-12-29): `4d05417` 도 같은 문구로 거부됐다. 다른 세션·다른 제공자에 일을 보내는 스킬 3종과 그 규칙 2종을 빼고, 외부 도구·패키지 이름과 웹 주소를 본문에서 지웠다. 같은 거부가 풀린 외부 사례를 따른 추정이고, 원인으로 확인된 것은 아니다
  - 네 번째 갱신(2026-12-29): `daeff74` 도 같은 문구로 거부됐다. 사용자 결정으로 웹·설정 파일·git 을 다루는 스킬 4종과 에이전트 2종을 더 뺀 판으로 이의 신청한다. 같은 구성의 시험판 `0cd426a` 에서 그 사유가 나오지 않았다(대신 이력 사유가 나왔다)
- **`rules/VERSION` 오분류(controller 지시서 결함)**: H1 P4 와 W-C 리뷰가 각각 잡았다. 판에 다시 넣었고, 판 도구를 실제로 실행하는 회귀 테스트를 더했다
- **모호함 탐색** — 네 자리를 다 훑었다:
  - **상태 전이**: `enabled:false→true` 일 때 `--write` 만 enabled 를 요구한다(판정 쟁점 4-4). `hermes` 브랜치가 처음 생길 때는 부모 없이 커밋한다. 디렉토리 빌더 관례를 따른다
  - **두 규칙 동시 적용**: build-targets 원칙 "enabled = main 에 생성" 과 `delivery: edition` 이 겹친다. edition 은 main 에 파일을 만들지 않고 계산 검사만 한다(판정 쟁점 4-1·2)
  - **경계값 포함 여부**: description 교체는 정확 일치일 때만 한다. 트리 sha 는 완전 일치로 비교한다
  - **실패 후 롤백**: 판 빌더는 임시 인덱스와 ref 갱신 한 번으로 원자적이다(디렉토리 빌더 배관 재사용). Hermes 게시 실패가 directory 게시를 막지 않는다
  - 결과: **P0 없음**

## 구현 계획

유형: **리팩터(1단계) → 신규 기능(2~5단계)**. 리팩터는 기존 테스트가 green 인지 먼저 확인하고 golden 테스트로 고정한 뒤 옮긴다.

**배치 1 — 병렬(파일이 겹치지 않음)**

1. **W-B 디렉토리 빌더 배관 공통화**(리팩터, Codex 워커)
   - 바꿀 파일: `scripts/tests/test_build_directory_branch.py`, `scripts/edition_tree.py`(신규), `scripts/build-directory-branch.py` <!-- doc-ref-ok: 이 계획이 만들 파일 -->
   - 1a. 추출 **전** 커밋: golden 테스트를 넣는다
     - 픽스처 레포의 결과 트리 sha 를 고정한다
     - 실레포 오라클 `derive_tree(ab468bf):plugins/common == 364f51e6d4ef8ba952ae91301a935a3d5e70689c` 를 고정한다
     - 되돌려-FAIL 로 이 테스트가 실제로 잡는지 확인한다
   - 1b. 정책과 무관한 배관만 원문 그대로 `scripts/edition_tree.py` 로 옮긴다 <!-- doc-ref-ok: 이 계획이 만들 파일 -->
     - 대상: `_git`·`_git_bytes`·`_rev`·`_entries`·`_frontmatter_span`·`_strip_keys`·`_with_note`·커밋 체인
     - `derive_tree`·`_transform`·`_assert_*`·상수·머리말 문구는 디렉토리 빌더에 남긴다
   - 1c. `--check` 출력에 플러그인 하위 트리 sha 를 덧붙인다
2. **W-A 타겟 정책 + build-targets**(신규 기능, Claude 워커)
   - 바꿀 파일: `packaging/targets.json`, `scripts/build-targets.py`, `scripts/tests/test_build_targets.py`
   - `hermes` 타겟을 추가한다: `enabled:false`, `delivery:"edition"`, `verificationLevel:"researched-only"`, AP v1 `schemaUrl`·필드 정책, `_disabledReason`, 미확인 목록
   - `delivery:"edition"` 이면 main 에 파일을 만들지 않고 `build_manifest` 계산 + AP v1 정적 판정만 한다
     - 판정 항목: `$schema` 일치, 허용 최상위 필드, `name` 정규식, `author` 문자열 필드
   - `manifestPath`·출력 경로 충돌은 정규화한 경로로 exit 1 한다
   - edition 타겟에 `--only` 를 주면 판 빌더로 안내하는 오류를 낸다
   - `artifacts_for` 의 `manifestPath` 무조건 인덱싱(KeyError)을 막는다
   - fail-closed 불변식의 정적 대리 검사를 둔다: `plugins/common/plugin.json` 의 `$schema` ≠ AP URL, 그리고 `plugins/common/plugin.yaml` 없음 <!-- doc-ref-ok: 없어야 한다는 불변식의 대상 경로 -->
3. **W-D H0 문서**(controller 직접)
   - 바꿀 파일: `docs/harnesses.md`
   - Hermes 절을 쓴다: 지원 상태(researched-only), `AGENTS.md` 경로와 가림, 컨텍스트 기본 20,000자, `skills.external_dirs` 평가 경로(읽기 전용 클론·manual-only 노출), 이중 로드 경고, "지원 표기는 실측 뒤"

**배치 2 — 1·2 병합 뒤**

4. **W-C Hermes 판 빌더**(신규 기능, 워커 1)
   - 바꿀 파일: `scripts/build-hermes-branch.py`(신규), `scripts/tests/test_build_hermes_branch.py`(신규) <!-- doc-ref-ok: 이 계획이 만들 파일 -->
   - `edition_tree` 배관과 `build-targets.build_manifest` 를 쓴다(매핑을 두 벌 두지 않는다)
   - 판 변환과 fail-closed 판정:
     - 결과 트리에 `hooks/`·`setup/`·빼기로 한 스킬 2종이 없어야 한다
     - AP v1 매니페스트, 스킬 frontmatter 의 AP 제약을 지킨다
     - 패키지 루트 밖을 가리키는 심링크가 없어야 한다
     - 머리말이 필요한 문서에 머리말이 있어야 한다
     - description 교체가 정확 일치로 이뤄져야 한다
   - 출력 동작:
     - `--check` 는 `enabled` 와 무관하게 돌고 트리 sha 를 출력한다
     - `--write` 는 `enabled:true` 를 요구한다(이번 범위에서는 쓰지 않는다)
     - `--out <dir>` 은 로컬에 내보낸다(H1 설치 입력)
   - 실레포 `--check` 를 pytest 에 넣는다(병합 전에 돈다)
   - CI 게시 job 은 H2 에서 추가한다(이번 범위 밖)

**배치 3 — 4 병합 뒤**

5. **W-E H1 격리 실측**(워커 1, 결과는 controller 가 대조)
   - 바꿀 파일: `docs/specs/2026-11-24-hermes-edition/h1-measurement.md`(신규), `scripts/hermes-sandbox.sb`(신규 — `sandbox-exec` 프로필, 호스트 홈을 -D HOME="$HOME"으로 전달하고 픽스처 밖 쓰기를 거부) <!-- doc-ref-ok: 이 계획이 만들 파일 -->
   - 할 일: 고정 sha Hermes 를 임시 venv 에 설치한다. `build-hermes-branch.py --out` 의 트리로 P0~P6·공존을 측정하고, 원 출력과 트리 sha 를 기록한다
   - 사용자 홈·레포·`~/.claude` 에 쓰지 않는다. 측정 전후에 홈 디렉토리 변경 목록을 대조한다

## 완료 조건

- `python3 -m pytest scripts/tests/test_build_directory_branch.py scripts/tests/test_build_targets.py scripts/tests/test_build_hermes_branch.py -q` (exit 0)
- `python3 -m pytest scripts/tests -q -k "oracle or golden"` (exit 0, 1건 이상 수집)
  - 디렉토리판 오라클 `364f51e6d4ef8ba952ae91301a935a3d5e70689c` 를 재현해야 한다
- `python3 scripts/build-targets.py --check` (exit 0)
- `python3 scripts/build-directory-branch.py --check --source HEAD` (exit 0)
- `python3 scripts/build-hermes-branch.py --check --source HEAD` (exit 0)
- `git diff --quiet ab468bf3ff576ac349f1af1de6d21009626d3faa HEAD -- plugins/common` (exit 0 — 플러그인 폴더 무변경)
- `grep -q "tree_sha:" docs/specs/2026-11-24-hermes-edition/h1-measurement.md && grep -q "P6:" docs/specs/2026-11-24-hermes-edition/h1-measurement.md` (exit 0)
- `ruff check scripts/` (exit 0)
- 게이트 약화 0 (`BASE=` in-progress 전환 시 커밋):
  - `git diff --name-only --diff-filter=D "$BASE" -- scripts/tests tests` 빈 출력
  - `scripts/tests`·`tests` 에 skip·xfail 추가 0
  - 이 절의 변경 0

## 검증 결과

범위 H0 + 빌더 + H1 완료(2026-11-24). **H2(게시)는 범위 밖이며, 사용자 재승인을 기다린다.**

- **배치 1**:
  - W-B 디렉토리 빌더 배관 공통화 — 리뷰 ACCEPT 후 보강
  - W-A `hermes` 타겟·`build-targets` edition 지원 — 리뷰 CONDITIONAL → 수정 → 재리뷰 ACCEPT → 보강
  - W-D H0 문서
  - W-E1 H1 1단계
- **배치 2**: W-C 판 빌더 — 리뷰 CONDITIONAL → 수정 4회. 그중 하나는 디렉토리 빌더 몫의 `--write` 계보 검사
- **배치 3**: W-E2 H1 2단계와 재측정 2회
- **게시 후보**: 판 트리 `plugins/common=392f203d028b201c6f5044daf148964921749843`(원본 `20dd2c8`, 파일 83, 스킬 15). H1 최종 측정과 같은 트리다
- **디렉토리판 무회귀**: plugin tree `364f51e6d4ef8ba952ae91301a935a3d5e70689c` 불변이다. main push 뒤에도 `directory` 는 `df4fa43` 그대로다
- **미측정**: Hermes 내장 기능 공존(모델 실행 필요), 게시된 GitHub `hermes` 브랜치 sha 설치
- 완료 조건 명령과 전체 게이트 결과는 병합 커밋 메시지와 heartbeat 기록에 남는다

### H2 게시 (사용자 승인 2026-11-24 "지금 게시 (추천)")

- `88b9f8b`: `hermes` 타겟 `enabled:true` + CI `hermes-branch` job(디렉토리와 별도 job·concurrency)
  - CI 45357326404 green 4/4
  - `hermes`=`5dda1c9` 게시, plugins/common=`392f203d`(H1 최종 측정 트리와 동일)
  - `directory`=`df4fa43` 불변
- W-E3 GitHub 실측(같은 격리 환경): sha 고정 설치(`--force` 전 rc 1 caution, 후 rc 0, pinned=true), enable 후 15, 설치본 export_harness → AGENTS.md rc 0, disable·remove 정리, ref 없는 설치 거부, 실제 홈 보호 파일 변경 0
- 이후 판 README 의 "게시 후 확인" 두 줄만 실측 문구로 바꿨다(새 판 트리 `05d48056`, 나머지 82 파일 동일). 문서 반영:
  - `docs/harnesses.md` 설치·갱신·제거 명령
  - README "Where it runs" 의 Hermes 열
  - `targets.json` `_observations20261124GitHub`

