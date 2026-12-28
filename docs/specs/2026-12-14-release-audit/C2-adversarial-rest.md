---
status: current
as_of: 2026-12-14
---

# 트랙 C2 — 배포 코드 적대적 리뷰 나머지 (기준 `c05c112`)

트랙 C(`C-adversarial.md`)가 **미검토**로 남긴 범위만 본 읽기·재현 전용 감사다. 코드는 고치지 않았다.
재현은 전부 임시 디렉토리(아래 `<scratch>`)의 임시 git 저장소에서 했다. `<kit>` 는 `plugins/common` 이다.
일회성 실행은 `/usr/bin/python3 -I`(레포 스크립트 중 형제 모듈을 import 하는 것만 `-I` 없이),
기존 테스트는 레포 고정 venv 로 돌렸다. «확인됨»은 재현 명령과 rc·출력이 있는 것이고,
«의심»은 읽기만으로 추정한 것이다. 트랙 C 의 C-1~C-8 과 겹치는 것은 다시 올리지 않았다.

## 요약 (확인됨 high → 의심 순)

high 등급으로 확인된 결함은 없다.

| # | 심각도 | 상태 | 위치 | 한 줄 |
| --- | --- | --- | --- | --- |
| C2-1 | medium | 확인됨 | `<kit>/setup/pre-commit:170`, `:188-189` | `.private-names` 검사가 스테이징된 내용이 아니라 **작업 트리 파일**을 grep 한다. 이름을 스테이징한 뒤 작업 트리에서 지우면 그 이름이 커밋된다 |
| C2-2 | medium | 확인됨 | `<kit>/setup/pre-commit:34`, `:101`, `:122`, `:170` | 모든 검사가 `--diff-filter=ACM` 이라 **이름 바꾸기(R)** 가 빠진다. `git mv` 하면서 내용을 더하면 비공개 이름·JSON·ruff·frontmatter 검사를 전부 건너뛴다 |
| C2-3 | medium | 확인됨 | `<kit>/tools/checklist.py:249-285` | `status` 만 경로 봉쇄를 거치지 않는다. `checklist.json` 이 레포 밖 파일을 가리키는 심링크면 그 파일 내용으로 rc 0(전부 통과)을 낸다. 완료 게이트(verify-done §8)가 이 명령을 쓴다 |
| C2-4 | medium | 확인됨 | `<kit>/hooks/protect-sensitive.py:25`, `:115`, `:132` | 독스트링은 `.env*` 차단을 약속하지만 `.envrc`·`.env-local`·`.env_prod` 는 통과한다. Yarn 2+ 의 토큰 파일 `.yarnrc.yml` 도 통과한다. 한계 절에 적혀 있지 않다 |
| C2-5 | low | 확인됨 | `<kit>/tools/checklist.py:364-378` | `verify` 는 손상 파일·`[]` 를 «부재»(rc 3)로 돌려준다. `status` 가 고친 거짓 green 과 같은 결함이 재증명 경로에 남아 있다 |
| C2-6 | low | 확인됨 | `<kit>/hooks/protect-sensitive.py:115`, `:120-123`, `:195-201`, `:314-315` | 오탐: 디렉토리 이름의 키워드(`credential-helper/go.mod`), 소스·문서 이름 속 `id_rsa`·`known_hosts`, 소스 이름 속 `.env.`(`app.env.ts`)가 막힌다 |
| C2-7 | low | 확인됨 | `scripts/build-targets.py:762` | 스킬 디렉토리가 레포 밖을 가리키는 심링크면 raw traceback 으로 죽는다(쓰기 탈출은 없다). 그 전에 레포 밖 `SKILL.md` 를 읽는다 |
| C2-8 | low | 확인됨 | `<kit>/tools/feedback_ledger.py:297`, `:658` | SessionStart 의 digest 가 작업 트리의 구 원장을 크기 상한 없이 읽는다. 30 MB 에 CPU 1.94초. 트랙 C 의 C-2 와 같은 갈래다 |
| C2-9 | low | 의심 | `<kit>/tools/checklist.py:94-102` | 락 디렉토리의 소유자·권한을 확인하지 않는다(`feedback_ledger._lock_dir_is_safe` 와 다르다). 공용 `/tmp` 리눅스에서는 다른 사용자가 락을 선점해 5초 대기 뒤 무락으로 진행시킬 수 있다 |

확인됨 8건, 의심 1건.

---

## C2-1 — `.private-names` 가드가 작업 트리를 본다 (medium, 확인됨)

- **위치**: `pre-commit:170` 에서 스테이징된 **경로 목록**을 얻고, `:188-189` 의 `xargs -0 grep -lFI -- "$name"` 이
  그 경로의 **작업 트리 파일**을 읽는다. 커밋되는 것은 인덱스의 blob 이다. 둘이 다르면 검사가 엉뚱한 바이트를 본다.
  같은 파일의 JSON 검사(`:108`)와 frontmatter 검사(`:135-138`)도 작업 트리를 읽는다.
- **재현** (`<scratch>/pc`: 킷 `pre-commit` 설치, `.private-names` 에 자리표시 이름 하나, 기준 커밋 하나):

  ```
  $ printf 'hello zorbix\n' > b.md; git add b.md; printf 'hello\n' > b.md
  $ git commit -qm c1; echo rc=$?
  rc=0
  $ git show HEAD:b.md
  hello zorbix
  ```

  대조(새 파일에 이름을 넣고 그대로 커밋)는 `✗ 비공개 이름이 … z…(6자) → d.md`, rc 1 로 막혔다.
- **영향**: 이 가드는 이름을 커밋하지 않는다는 설계상 CI 에 대응물이 없는 **유일한** 방어다. `git add -p`
  처럼 일부만 스테이징했거나, 스테이징한 뒤 작업 트리만 고친 사람은 막힌 줄 알지만 실제로는 통과한다.
- **최소 수정 방향**: `git grep --cached -lFI -e "$name" -- <스테이징 경로>` 로 인덱스를 읽는다(JSON·frontmatter 는 `git show :<path>`).

## C2-2 — 이름 바꾸기가 pre-commit 의 모든 검사를 빠져나간다 (medium, 확인됨)

- **위치**: 네 곳의 `git diff --cached --name-only --diff-filter=ACM`(`:34`, `:101`, `:122`, `:170`).
  git 은 `diff.renames` 기본값으로 이름 바꾸기를 `R` 로 보고하므로, 유사도 50% 이상의 이동은 목록에서 빠진다.
- **재현** (C2-1 과 같은 저장소):

  ```
  $ git mv a.md c.md; echo "zorbix" >> c.md; git add c.md
  $ git diff --cached --name-status
  R092	a.md	c.md
  $ git commit -qm c2; echo rc=$?
  rc=0
  $ git show HEAD:c.md | tail -1
  zorbix
  ```

- **영향**: 파일을 옮기면서 고치는 흔한 리팩터링에서 비공개 이름·깨진 JSON·ruff·에이전트 frontmatter 검사가
  전부 조용히 꺼진다. 경고도 없다.
- **최소 수정 방향**: `--diff-filter=ACMR`(또는 `--no-renames`)로 바꾼다. C2-1 과 같이 고치면 된다.

## C2-3 — `checklist.py status` 가 레포 밖 심링크를 따라가 green 을 낸다 (medium, 확인됨)

- **위치**: `cmd_status`(`:249-285`)는 `path.read_text()` 를 바로 부른다. `_read`·`_write` 가 거치는
  `_contained`(심링크 거부·레포 밖 거부, `:144-162`)를 거치지 않는다. `docs/conventions/path-containment.md`
  규칙 3(«읽기 경로도 봉쇄한다»)의 다섯 번째 인스턴스다. 같은 파일 안에서 `show`·`verify` 는 거부한다.
- **재현** (`<scratch>/ck`: 빈 git 저장소, 레포 밖 `<scratch>/ckout/evil.json` 에 `"passes": true` 항목 하나):

  ```
  $ ln -s <scratch>/ckout/evil.json docs/plans/p/checklist.json
  $ checklist.py status docs/plans/p; echo rc=$?
  rc=0
  $ checklist.py verify docs/plans/p; echo rc=$?
  [checklist] error: checklist 가 심링크다 — 따라가지 않는다: docs/plans/p/checklist.json
  rc=2
  ```

- **영향**: verify-done §8(`scripts/verify-done.sh:386`)과 킷이 소비자에게 권하는 완료 게이트가 `status` 의
  rc 만 본다. git 은 심링크를 커밋할 수 있으므로, 레포 안에 없는 체크리스트로 «전 항목 pass»가 된다.
  같은 파일의 `show`/`verify` 와 판정이 갈린다.
- **테스트 공백**: 심링크 거부 테스트(`tests/hooks/test_consumer_footprint.py:203`, `:240`)는 쓰기 경로만 본다. `status` 케이스가 없다.
- **최소 수정 방향**: `cmd_status` 첫머리에서 `_contained(path)` 를 부르고, 거부는 rc 1 로 낸다.

## C2-4 — `protect-sensitive` 의 문서화되지 않은 이름 우회 (medium, 확인됨)

- **위치**: 독스트링 `:25` 는 «`.env*` (환경 변수)»를 차단 목록에 둔다. 실제 패턴 `:115` `\.env($|\.)` 는
  `.env` 뒤에 끝이나 `.` 이 와야 한다. `:132` `\.yarnrc$` 은 Yarn 1 의 이름만 막는다. Yarn 2+ 는 레지스트리
  토큰(`npmAuthToken`)을 `.yarnrc.yml` 에 둔다. 한계 절(`:58-76`)에는 둘 다 없다.
- **재현** (`Read` 페이로드를 훅에 직접 넣었다):

  ```
  rc=0 :: /p/.envrc
  rc=0 :: /p/.env-local
  rc=0 :: /p/.env_prod
  rc=0 :: /p/.yarnrc.yml
  rc=2 :: /p/.yarnrc        🔒 차단됨 … 패키지 관리자 인증 파일은 보호됩니다.
  ```

  `.envrc`(direnv — 보통 `export SECRET=…`)·`.env-local`·`.env_prod` 는 실무에서 쓰는 이름이다.
- **영향**: 사용자는 독스트링과 CLAUDE.md 요약(«`.env`, keys»)을 보고 이 파일들이 보호된다고 믿는다.
  Read·Edit·Write 모두 통과한다.
- **테스트 공백**: `tests/hooks/test_protect_sensitive.py` 에 `.envrc`·`.env-*`·`.env_*`·`.yarnrc.yml` 케이스가 없다(`grep` 0건).
- **최소 수정 방향**: `\.env($|[._-]|rc$)` 와 `\.yarnrc(\.ya?ml)?$` 로 넓힌다. 넓히지 않겠다면 독스트링과 한계 절에 적는다.

## C2-5 — `checklist.py verify` 가 손상을 «부재»로 본다 (low, 확인됨)

- **위치**: `cmd_verify` 는 파일이 있으면 `_read` 를 부른다. `_read` 는 파싱 실패와 비 리스트를 `[]` 로
  뭉개고(`:136-141`), `:376-378` 이 그것을 «비어있음/부재» rc 3 으로 돌려준다. `cmd_status` 는 같은 입력을 rc 1 로
  낸다(독스트링이 이 거짓 green 을 «적대적 리뷰» 결함으로 적어 두었다).
- **재현**:

  ```
  $ echo '{broken' > docs/plans/p/checklist.json
  $ checklist.py status docs/plans/p; echo rc=$?   → rc=1 (파싱 실패 → FAIL(손상))
  $ checklist.py verify docs/plans/p; echo rc=$?   → rc=3 ([checklist] verify: 비어있음/부재)
  $ echo '[]' > docs/plans/p/checklist.json
  $ checklist.py verify docs/plans/p; echo rc=$?   → rc=3
  ```

- **영향**: `verify` 는 opt-in 재증명이다(`skills/plan-task/references/task-tools-fallback.md:118`). 3 을 «스킵»으로
  읽는 호출자는 손상된 체크리스트를 재증명 통과처럼 다룬다. 기본 게이트는 `status` 라서 low 다.
- **최소 수정 방향**: `verify` 도 `status` 와 같은 판정(존재하면 비어 있지 않은 리스트여야 함, 아니면 rc 1)을 쓴다.

## C2-6 — `protect-sensitive` 오탐 세 갈래 (low, 확인됨)

- **위치와 원인**:
  1. `NAME_KEYWORD_PATTERNS`(`:195-201`)의 `credential`·`secrets?` 는 **경로 전체**에 걸린다. 소스·문서 예외(`:314`)는
     파일 확장자만 보므로, 키워드가 디렉토리 이름에 있으면 그 안의 `go.mod`·`Dockerfile`·`Makefile`·`values.yaml` 이 막힌다.
     주석(`:167-168`)은 `credential_collector` 같은 복합어를 통과시키는 것이 의도라고 적었다.
  2. `id_rsa`·`known_hosts`(`:120-123`)는 부분 문자열이고 소스·문서 예외를 받지 않는다.
  3. `\.env($|\.)`(`:115`)는 소스 이름 속 `.env.` 에도 걸린다.
- **재현**:

  ```
  rc=2 :: /p/credential-helper/go.mod           인증 정보 파일은 보호됩니다.
  rc=2 :: /p/aws-secrets-manager/Makefile       시크릿 파일/디렉토리는 보호됩니다.
  rc=2 :: /p/charts/credential-provider/values.yaml
  rc=2 :: /p/tests/test_known_hosts.py          이 파일은 보안상 보호됩니다.
  rc=2 :: /p/docs/id_rsa_rotation.md            SSH 키는 보호됩니다.
  rc=2 :: /p/src/app.env.ts                     환경 변수 파일(.env)은 보호됩니다 …
  ```

- **영향**: 이 훅의 주석(`:156-159`)이 직접 적었듯 오탐은 에이전트를 Bash `cat` 우회로 밀어 보호를 오히려 약하게 한다.
- **최소 수정 방향**: 이름 키워드는 마지막 경로 조각에만 걸고, `id_rsa`·`known_hosts` 는 파일 이름 앵커(`(^|/)id_rsa(\.pub)?$` 등)로 좁힌다.

## C2-7 — `build-targets.py` 가 심링크 스킬 디렉토리에서 traceback 으로 죽는다 (low, 확인됨)

- **위치**: `artifacts_for` 의 스킬 루프. `skills_dir.glob("*/SKILL.md")` 는 심링크 디렉토리를 따라간다.
  `_policy_path(skill_md.parent, …)` 는 **링크 너머**를 컨테이너로 삼아 통과시킨다. 그다음 `:762`
  `out_path.relative_to(root_real)` 가 `ValueError` 를 던지는데, `PolicyError` 가 아니라서 잡히지 않는다.
- **재현** (`git archive c05c112` 를 `<scratch>/bt` 에 풀고 레포 밖 디렉토리를 `plugins/common/skills/evil` 로 링크):

  ```
  $ python3 -I scripts/build-targets.py --check
    File ".../pathlib.py", line 929, in relative_to
  ValueError: '<scratch>/outside/evil/agents/openai.yaml' is not in the subpath of '<scratch>/bt' …
  rc=1
  $ python3 -I scripts/build-targets.py --write   → 같은 traceback
  $ ls <scratch>/outside/evil/agents             → (비어 있음 — 쓰기 탈출 없음)
  ```

- **영향**: 쓰기 봉쇄는 지켜진다. 다만 모듈 docstring 원칙 4(«raw traceback 금지»)를 어긴다. 또 레포 밖
  `SKILL.md` 를 먼저 읽는다(봉쇄 규칙 3). 메인테이너 전용 스크립트라 low 다.
- **최소 수정 방향**: 스킬 디렉토리를 `_policy_path(skills_dir, name)` 로 레포 안에서 먼저 봉쇄하고, `relative_to` 실패를 `PolicyError` 로 바꾼다.

## C2-8 — digest 가 작업 트리 구 원장을 크기 상한 없이 읽는다 (low, 확인됨)

- **위치**: `load_digest`(`:658`)는 작업 트리의 구 Work 원장(클론에 실려 올 수 있다)이 일반 파일이면
  `parse_ledger`(`:297` `Path.read_text`)로 전부 읽는다. 심링크와 FIFO 는 거부되므로 트랙 C 의 C-2(`/dev/zero` 심링크)처럼
  무한히 커지지는 않는다. 남는 것은 큰 정규 파일이다.
- **재현** (`<scratch>/fl`: 40만 행·30,177,869 바이트 구 원장):

  ```
  $ echo '{}' | CLAUDE_PROJECT_DIR=$PWD CLAUDE_PLUGIN_ROOT=<kit> time -p timeout 30 python3 -I <kit>/hooks/session-start.py
  rc=0   real 16.30   user 1.94
  ```

  실측한 기계의 부하 평균이 약 280이라 real 값은 판정에 쓰지 않는다. CPU 는 30 MB 에 1.94초이고 크기에 선형이다.
  hooks.json 의 session-start `timeout` 10초에 닿으려면 CPU 기준 약 150 MB 가 필요하다. git 호스팅 한도(100 MB) 근처라서 low 다.
- **영향**: 부하가 큰 기기에서는 더 작은 파일로도 타임아웃이 날 수 있다. 타임아웃이 나면 C-2 처럼 RULES·LESSONS 주입이 통째로 빠진다.
- **최소 수정 방향**: 구 원장은 앞 N KB(예: 64 KB)만 읽는다. 원장 상한이 50행이라 정상 파일은 그 안에 든다.

## C2-9 — `checklist.py` 락 디렉토리 검증 없음 (low, 의심)

- `_lock`(`:94-102`)은 `<tmp>/claude-<uid>` 를 `mkdir(exist_ok=True)` 로 쓰고, 소유자·`0700`·심링크 여부를 확인하지 않는다.
  같은 킷의 `feedback_ledger._lock_dir_is_safe`(`:410`)와 stop-validator 는 확인한다. macOS 는 `tempfile.gettempdir()`
  가 사용자별 `$TMPDIR` 라 해당하지 않는다. 리눅스 공용 `/tmp` 에서는 다른 사용자가 그 디렉토리를 먼저 만들고 락 파일을 쥘 수
  있다. 그러면 `complete` 가 5초 기다린 뒤 «proceeding unlocked» 로 진행한다. 데이터 손상까지 가려면 동시 쓰기가 필요하다.
  리눅스 다중 사용자 환경이 없어 재현하지 않았다.

---

## 결함을 찾지 못한 곳 (본 범위와 시도)

**`setup/git-hooks/reference-transaction`**: sha1·sha256 저장소 양쪽에서 bare `git stash`(여러 줄 제목의 HEAD 포함)는
rc 128 로 막혔고, `-m` 태그 stash 와 `drop` 은 통과했다. sha256 저장소에서 `ZERO` 상수(40자)가 삭제와 맞지 않지만,
그 경우 `git log` 가 실패해 `continue` 로 빠지므로 동작은 같다.

**`setup/git-hooks/pre-push`**: 읽기만 했다. 마커 판정이 파서·폴백 양쪽에서 fail-open 이라는 것은 문서에 적혀 있다.
`"schema": true` 가 Python 에서 `== 1` 이라 자식으로 판정되지만, 막는 방향이라 결함으로 올리지 않았다.

**`scripts/edition_tree.write_branch` 되돌림 방지** (디렉토리판·Hermes 판 공용): 레포 복제본에서 `--write --source c05c112` 다음에
더 오래된 플러그인 변경 커밋으로 `--write` 를 했더니 «직전 원본의 조상 — 건너뜀»이었고, 브랜치 끝은 그대로였다. `--depth 1`
얕은 클론에서는 `merge-base --is-ancestor` 가 거짓을 내지만, 먼저 도는 `in_lineage` 도 같은 이유로 거부해서 되돌림 경로가 없다.

**`build-directory-branch.py`·`build-hermes-branch.py`**: 생성물 판정(`_assert_directory_safe`·`_assert_hermes_edition`)과
`--out` 봉쇄(`_out_dir`: 모든 워크트리·공용 gitdir·inode 대조, 임시 디렉토리 → `rename`)를 읽었다. 대문자 확장자 `.MD` 는
변환에서 빠지지만 판정이 확장자를 소문자로 보아 exit 1 로 막는다(fail-closed). 마커 블록 손상은 `_frontmatter_span` 이 정확한
`---` 줄만 받고 나머지는 exit 1 이다.

**`build-targets.py` 훅 명령 조립**: `_quote_hook_path`(역슬래시·달러·백틱·큰따옴표 이스케이프)와 `_HOOK_ARG_RE`·`_HOOK_INTERPRETER_RE` 를 읽었다.
쓰기 경로는 `_resolve_in_repo` 결과를 그대로 쓴다. C2-7 밖의 결함은 찾지 못했다.

**`tools/export_harness.py`**: Windows 체크아웃을 흉내 낸 CRLF `AGENTS.md` 에서 `--check` rc 0, 쓰기 «변경 없음», begin/end 각 1개였다.
`read_text` 의 universal newline 이 `\r\n` 을 정규화하므로 마커 정규식이 깨지지 않는다(가설 기각). 다만 다시 쓰면 줄바꿈이 LF 로 바뀐다.

**`tools/install_doctor.py`·`install_doctor_io.py`**: `write_snapshot` 에 상대 경로를 직접 넘기면 `unsafe_path` 로 거부된다.
CLI 는 `.absolute()` 를 거쳐 부르므로(`install_doctor.py:465`) 도달하지 않는다. 디스크립터 기반 읽기(`O_NOFOLLOW` 단계 이동,
크기·시간 예산, 읽는 동안 변경 감지)에서 결함을 찾지 못했다.

**`tools/intel_runtime.py`**: 환경 변수 필터(거부 → 허용 순서)와 PATH 정제를 읽었다. `GOPROXY` 에 URL 자격 증명이 들어 있을 수 있지만,
그것은 그 도구(gopls)가 쓰라고 사용자가 둔 값이라 결함으로 올리지 않았다.

**`tools/hidden_chars.py`**: U+FE00–FE0F 를 빼는 것은 «범위 밖» 절에 적힌 한계다. 참고로, 이 16개만으로도 니블 단위
인코딩은 된다. 소음 없이 막으려면 «이모지 기저 문자 없이 이어지는 변형 선택자 열»을 따로 세는 방법이 있다.

**`hooks/protect-sensitive.py` Grep 판정**: `glob` 의 클래스·부정·범위(`[,-/]env`, `[!a]env`, `.e?v`), 중괄호 펼침, 와일드카드
대표 이름을 시도했고 전부 막혔다. 기존 테스트 `TestGrep::test_grep_glob_judging_time_is_bounded` 가 1.5초 상한을 넘겨 실패했지만,
같은 입력의 CPU 시간은 0.20–0.22초이고 실제 시간(1.8–3.0초)은 부하 평균 약 280의 스케줄링 지연이다. 결함이 아니라 환경으로 판정했다.

## 재현 환경

- macOS, `/usr/bin/python3`(시스템 3.9), git 2.54, 레포 고정 venv 의 pytest·ruff. 실측 내내 부하 평균이 약 250–280이었다.
- 기존 테스트(고정 venv): 대상 도구·훅·판 빌더 테스트 10개 파일 → `1 failed, 1115 passed`. 실패한 하나는 위 시간 상한 테스트다.
- 사용자 전역 설정은 읽지도 쓰지도 않았다. 모든 픽스처는 `<scratch>` 아래의 임시 저장소다.
