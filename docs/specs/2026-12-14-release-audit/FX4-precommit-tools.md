---
status: current
as_of: 2026-12-14
---

# FX4 — pre-commit·checklist·protect-sensitive·도구 결함 수정 (기준 `c05c112`)

입력은 트랙 C2 보고서(`C2-adversarial-rest`)의 «확인됨» 8건과 «의심» 1건이다. 결함마다 먼저 실패하는 테스트를 쓰고,
고친 뒤 통과를 확인하고, 정본을 `c05c112` 판으로 되돌려 다시 실패하는지(되돌려-FAIL) 확인했다.
모든 재현은 임시 저장소·고정 venv(pytest·ruff 핀)로 했다.

## 결과 요약

| # | 결함 | 커밋 | 먼저 FAIL | 수정 후 | 되돌려-FAIL |
| --- | --- | --- | --- | --- | --- |
| C2-1 | `.private-names`·JSON·frontmatter 가 작업 트리를 읽음 | `7db67b4` | 8 failed / 2 passed(통제) | 10 passed | 8 failed / 2 passed |
| C2-2 | `--diff-filter=ACM` 이 이름 바꾸기(R)를 건너뜀 | `7db67b4` | 위에 포함(R 3건) | 위에 포함 | 위에 포함 |
| C2-3 | `checklist.py status` 가 심링크·레포 밖을 따라감 | `197e19f` | 4 failed | 34 passed | 7 failed(아래 합산) |
| C2-5 | `verify` 가 손상·`[]` 를 «부재»(rc 3)로 보고 | `197e19f` | 1 failed | 통과 | 위에 포함 |
| C2-9 | 락 디렉토리 소유자·권한·심링크 미검사 | `197e19f` | 2 failed | 통과 | 위에 포함 |
| C2-4 | `.envrc`·`.env-local`·`.env_prod`·`~/.yarnrc.yml` 통과 | `49d6bb6` | 18 failed | 282 passed | 18 failed / 264 passed |
| C2-6 | protect-sensitive 오탐 세 갈래 | `49d6bb6` | 위에 포함 | 위에 포함 | 위에 포함 |
| C2-8 | digest 가 구 원장을 상한 없이 읽음 | `3df6ed2` | 1 failed | 통과 | 1 failed |
| C2-7 | `build-targets.py` 심링크 스킬 디렉토리에서 traceback | `10c6df5` | 2 failed(check·write) | 71 passed | 2 failed |

«의심» C2-9 는 macOS 에서는 재현 대상이 아니었다(`$TMPDIR` 가 사용자별). 대신 **공용 `/tmp` 상황을 흉내 낸 단위 테스트**
(권한 0777 디렉토리·심링크 디렉토리를 `gettempdir` 로 주입)로 재현했다 — 이 재현은 다중 사용자 리눅스가 아니라 입력을 주입한
것이므로 «확인됨»이 아니라 «주입 재현»이다. 수정은 `feedback_ledger._lock_dir_is_safe` 와 같은 기준이다.

## 핵심 4건

### 1·2. `setup/pre-commit` (C2-1·C2-2)

- 원인: 경로 목록은 인덱스에서 얻고 내용은 작업 트리에서 읽었다. 목록은 `ACM` 이라 R 이 빠졌다.
- 수정: `.private-names` 는 `git grep --cached -lFI -e <이름> -- <경로>`(+`--literal-pathspecs`)로 인덱스를 읽는다.
  JSON·frontmatter 는 `git show :<경로>` 를 읽는다. 네 곳의 필터를 `ACMR` 로 바꿨다. 훅의 출력 규칙(이름 비노출,
  첫 글자+길이)은 그대로이고 테스트가 이름이 출력에 없음을 확인한다.
- 테스트(`tests/hooks/test_pre_commit_staged.py`, 10건): 스테이징 뒤 작업 트리에서 이름을 지움(막힘) · 작업 트리에만 이름이
  있음(안 막힘) · 평범한 스테이징(막힘, 양성 대조) · 스테이징 안 한 추적 파일의 이름은 보고하지 않음 · JSON 두 방향 ·
  frontmatter · R 세 종류(비공개 이름·깨진 JSON·frontmatter). R 케이스는 픽스처가 정말 `R` 로 보고되는지 먼저 단언한다
  (JSON 픽스처가 작아 `D`+`A` 로 보고된 것을 이 단언이 잡아 키웠다).
- 결과: 수정판 10 passed(`bash`), 기존 `test_consumer_footprint.py` 38건 통과. `/bin/bash`(macOS 3.2)로도 10 passed.
  `scripts/lint-shell.sh` rc 0.
- 한계: 훅은 `git show` 가 NUL·비-UTF-8 바이트를 담은 JSON 을 임시 파일로 받아 읽는다. 바이너리 `.json` 은 예전에도 실패 처리였다.

### 3. `checklist.py status` (C2-3, +C2-5·C2-9)

- `path-containment.md` 네 규칙: 경로를 `_contained()` 로 **한 번만** 해석해 그 결과를 읽고, 심링크·레포 밖은 거부(rc 1),
  읽기 경로에도, 검사 전용 명령(`status`)에도 건다.
- `status`·`verify` 가 `_load_strict` 하나를 공유한다. rc 3 은 **아무것도 놓여 있지 않을 때만**이다 — 끊긴 심링크도
  «무언가 있음»이라 rc 1. 손상·`[]`·비 리스트는 두 명령 모두 rc 1.
- 락: 디렉토리가 내 소유가 아니거나 group/other 쓰기 가능이거나 심링크면 락 파일을 열지 않고 «무락 진행»(stderr 에 사유)으로 간다.
  기존 동작(락 실패 시 무락 진행)과 같은 방향이라 게이트가 새로 막히지 않는다.
- 문서: `task-tools-fallback.md` 의 `status` 설명(«0=전부 완료 1=미완·손상 3=원장 없음»)은 여전히 참이라 고치지 않았다.
  도구 독스트링의 `status` 줄에 «심링크·레포 밖»을 보탰다.

### 4. `protect-sensitive.py` (C2-4) — 막는 것과 안 막는 것

판정은 `tests/hooks/test_protect_sensitive.py` 의 표(`ENV_FAMILY_BLOCKED`·`ENV_FAMILY_ALLOWED`·`FALSE_POSITIVES_FIXED`·
`STILL_BLOCKED_AFTER_NARROWING`)로 고정했다. 요약:

| 이름 | 판정 | 이유 |
| --- | --- | --- |
| `.env` `.env.local` `.env.production` | 막음 | 기존 |
| `.envrc` `.env-local` `.env_prod` `.env.local.bak` | **막음(신규)** | `.env*` 약속. direnv 는 `export SECRET=…` |
| `prod.env` `deploy/app.env` | **막음(신규)** | 이름이 `.env` 로 끝나는 데이터 |
| `.env.example` `.sample` `.template` `.dist` `.env.local.example` | 통과 | 템플릿 예외 유지 |
| `<fixture>/src/app.env.ts` `<fixture>/docs/prod.env.md` | 통과 | 소스·문서(오탐 수정) |
| `<fixture>/src/environment.ts` `.environment` `<fixture>/env.py` | 통과 | `.env` 로 시작하는 낱말이 아니다 |
| `~/.yarnrc.yml` (홈) | **막음(신규)** | `yarn npm login` 이 토큰을 쓰는 자리 |
| 프로젝트의 `.yarnrc.yml` | 통과 | 아래 판단 |
| `.yarnrc` `.npmrc` `.pypirc` `.netrc` | 막음 | 기존 |

**`.yarnrc.yml` 판단.** C2 의 제안은 `\.yarnrc(\.ya?ml)?$` 로 넓히는 것이었다. 프로젝트의 `.yarnrc.yml` 은 Yarn 2+ 프로젝트가
커밋하는 설정(`nodeLinker`·`yarnPath`·`plugins`)이다. 이름으로 막으면 그 프로젝트의 정상 설정 편집·읽기가 전부 막히고,
오탐은 에이전트를 Bash `cat` 우회로 밀어 보호를 약하게 한다(이 훅 주석이 이미 적은 논리). 반면 `yarn npm login` 과
`yarn config set --home` 이 토큰을 쓰는 자리는 **홈의 `~/.yarnrc.yml`**(Yarn 문서: `Configuration.find` 가 홈 폴더의 rc 를
읽고 프로젝트 rc 가 우선한다)이다. 그래서 홈의 것만 막고(realpath 비교, 심링크도 따라감), 프로젝트 파일에 토큰을 직접 적은 경우는
독스트링 «탐지할 수 없는 것»과 `CLAUDE.md` Hooks 절에 한계로 적었다. 토큰은 `YARN_NPM_AUTH_TOKEN` 환경 변수로 줄 수도 있어 파일 자체가
유일한 위치도 아니다.

### 오탐 세 갈래 (C2-6)

1. 이름 키워드(`credential`·`secret`)를 **파일 이름에만** 건다. 디렉토리는 이름 그대로인 보관소(`secrets/`·`credentials/`)와
   낱말이 키워드·수식어뿐인 디렉토리(`prod-secrets/`·`app_credentials/`)만 막는다. `credential-helper/go.mod` 통과.
2. `id_rsa`·`id_ed25519`·`id_ecdsa`·`known_hosts` 를 소스·문서 확장자에는 걸지 않는다(`<fixture>/tests/test_known_hosts.py` 통과).
   `id_rsa.pub`·`keys/id_rsa_work`·`known_hosts.bak` 은 계속 막는다. `.ssh/` 아래는 별도 패턴이 전부 막는다.
3. 이름 중간의 `.env.` 는 소스·문서에 걸지 않는다(`app.env.ts` 통과, `app.env.local` 은 막음).

문서 반영: `CLAUDE.md` Hooks 절(`.env*` 가족·프로젝트 `.yarnrc.yml` 한계)과 `README.md`(차단 목록·디렉토리 예외).
`docs/doc-refs` 게이트는 rc 0.

## 나머지 (하)

- **C2-5**(`verify` 손상 → rc 3): 위 3번에서 같이 고쳤다.
- **C2-7**(`build-targets.py`): 스킬 루프 안에서 `_policy_path(skills_dir, skill, …)` 한 줄로 스킬 디렉토리를 먼저 봉쇄한다.
  기존 `PolicyError` → exit 1 경로가 메시지(`경로 탈출 차단`)를 낸다. 매니페스트 생성 로직(FX2 영역)은 건드리지 않았다.
- **C2-8**(digest 무제한 read): `parse_ledger(path, max_bytes=…)` 를 추가하고 `load_digest` 만 64 KB 를 넘긴다. 잘린 마지막 줄은 버린다.
  쓰기 경로(`upsert`·`migrate`)는 전체를 읽는다 — 자른 내용으로 다시 쓰면 원장이 유실되므로 테스트로 고정했다. 상한(64 KB)은
  CAP 50행 원장(약 5 KB)의 12배 이상이다.

## §21(설치된 훅 대조 게이트)가 pre-commit 변경을 어떻게 보고하나

`scripts/check_installed_hooks.py` 를 `core.hooksPath` 를 임시 디렉토리로 돌려 실측했다.

| 설치본 | 출력 | rc |
| --- | --- | --- |
| `c05c112` 판(킷 마커 있음) | 노란 줄 `설치된 pre-commit 가 repo 정본과 다르다 (정본 11952 B / 설치본 11010 B)` | 0 |
| 이 브랜치의 새 정본 | `✓ 설치된 pre-commit = repo 정본` | 0 |
| 이 머신의 실제 설치본 | `pre-commit 이 킷 소유가 아니다(마커 없음) — 대조 생략` | 0 |

즉 경고(노랑)일 뿐 red 가 아니다(설계: 훅을 고치는 동안 정본이 앞선 것은 정상). **메인테이너는 병합·릴리스 뒤 `./setup.sh` 로
설치본을 갱신해야 새 검사가 실제로 돈다** — 소비자 쪽 설치본은 `setup.sh` 를 다시 돌려야 바뀐다(자동 갱신 없음, 설계).
이 머신의 설치본은 마커가 없어 이 게이트가 대조하지 않으므로, 갱신 필요 여부는 별도로 확인해야 한다.

## 게이트

`scripts/verify-done.sh` 전체(고정 venv, 5개 수정 커밋 위): **rc 1 — 기계 검사 40 pass / 1 fail.** 실패한 한 줄은
`4. pytest (hook tests)` 의 «pytest failed» 이다. 게이트는 어느 테스트인지 인쇄하지 않고, 그 직후 Control 의 부하 제한
(23:30 KST 까지 새 pytest·게이트 금지)이 와서 **실패한 테스트를 특정하지 못했다.** 따라서 이 보고서는 «게이트 green»을 주장하지 않는다.

확인한 것과 못 한 것:

- 이 작업이 건드린 테스트는 개별로 전부 통과했다: `test_pre_commit_staged.py` 10, `test_consumer_footprint.py`,
  `test_checklist.py` 34, `test_protect_sensitive.py` 282, `test_feedback_ledger.py`, `scripts/tests/test_build_targets.py` 71.
  `ruff check .`·`scripts/lint-shell.sh` 는 rc 0, §21 은 노랑(위 표)이고 red 가 아니다.
- 입력 보고서(C2)가 기준 커밋에서 이미 `TestGrep::test_grep_glob_judging_time_is_bounded`(1.5초 상한) 한 건이 부하 때문에 실패한다고
  적었다. 이번 실행의 부하 평균은 185~343 이었고, 그 테스트를 단독으로 다시 돌리니 통과했다. 이것이 게이트의 실패 한 건이라는
  **추정**은 가능하지만 확인하지 못했다 — «의심»이다.
- 남은 일: 부하 제한이 풀리고 Control 이 게이트 차례를 주면 `.venv/bin/python -m pytest -q` 를 한 번 돌려 실패 테스트를 특정하고
  `verify-done.sh` 를 다시 돌린다.

## CHANGELOG 조각

### Fixed

- `pre-commit`: the `.private-names`, JSON and agent-frontmatter checks now judge the staged content instead of the working-tree file, and renamed files (`git mv` plus an edit) are checked like any other. Re-run `./setup.sh` to refresh an installed copy.
- `checklist.py status` no longer follows a symlink out of the repo (or any `checklist.json` symlink) and reports it as a failure; `verify` reports a corrupt or empty checklist as a failure (rc 1) instead of "absent" (rc 3). The lock directory is only reused when it is private and owned by you.
- `protect-sensitive`: `.envrc`, `.env-local`, `.env_prod` and `~/.yarnrc.yml` are now blocked, matching the documented `.env*` protection; a project's own `.yarnrc.yml` stays readable (documented limit).
- `protect-sensitive`: fewer false positives — files under a directory merely named like `credential-helper/`, source and docs named after `id_rsa`/`known_hosts`, and source files such as `app.env.ts` are no longer blocked.
- `build-targets.py` reports a skill directory that is a symlink outside the repo as a normal error instead of a traceback.
- The SessionStart lesson digest reads at most 64 KB of a ledger file.
