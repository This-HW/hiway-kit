---
status: historical
as_of: 2026-12-14
---

# 트랙 D — 문서의 약속 대 실물 감사 (release-1214, 기준 `c05c112`)

읽기·실측 전용 감사다. 문서는 고치지 않았고, 아래 «고칠 문장 제안»은 제안일 뿐이다.
`git rev-parse --short HEAD` → `c05c112` 를 확인한 뒤 시작했다.

표기:

- **확인됨**: 재현 명령, rc, 출력 발췌가 있다.
- **의심**: 읽기만으로 추정했다.
- 심각도 **중**: 소비자가 잘못된 행동이나 잘못된 기대를 하게 된다.
- 심각도 **하**: 부정확하지만 피해가 작다.
- 심각도 **정보**: 결함은 아니고 기록만 남긴다.

로컬 경로는 `<repo>`, `<scratch>` 로 바꿔 적었다.

## 0. 범위와 결과 요약

| 구분 | 건수 |
| --- | --- |
| 확인됨 결함 | 7 (중 2 · 하 5) |
| 의심 결함 | 4 (하 4) |
| 결함 없음으로 확인한 항목 | 아래 §6 |

이번에 본 문서: `README.md`, `plugins/common/README.md`, `CLAUDE.md`, `AGENTS.md`·`GEMINI.md`(생성물),
`docs/harnesses.md`(전문), `docs/control-loop-transport.md`(Codex 설정 절),
`docs/marketplace-submission.md`(상단 요약표), `docs/native-absorption.md`(머리말),
`docs/conventions/*.md`(명령·경로 참조), `CHANGELOG.md` 5.10.0 절, `site/README.md`, 스킬 17종의 `SKILL.md`·`README.md`·`references/*.md`.
그중 전문을 읽은 것은 `harness-export/SKILL.md` 뿐이고, 나머지 스킬은 링크와 경로만 기계 검사했다.

브리프 대상 가운데 `docs/model-routing*.md` 는 `c05c112` 에 **없다**
(`git grep model-routing c05c112` 를 돌리면 `harnesses.md#per-task-model-routing-on-each-host` 앵커만 나온다).
라우팅 문서는 `docs/harnesses.md` §Per-task model routing 에 있어서 그 절을 대신 감사했다.

이 기기에서 쓴 호스트 버전은 다음과 같다.

| 명령 | 출력 |
| --- | --- |
| `claude --version` | `2.1.346 (Claude Code)` |
| `codex --version` | `codex-cli 0.177.4` |
| `agy --version` | `1.5.30` |

## 1. 확인됨 결함

### D-1 [중] README 가 path A(디렉토리판)를 «축소 footprint» 라고 단정하지만, 지금 실제로 받는 판은 훅·도구가 다 든 5.5.1 이다

- **문서**:
  - `README.md:350` — *"The directory edition on path A has a reduced footprint."*
  - `README.md:48-54` 문단 — *"from 5.9.1 it is a reduced edition … no Python tools … agents run without worktree isolation"* 로 시작한다.
  - 같은 문단 55행에 가서야 *"Until a newer version passes the directory's review, path A serves 5.5.1"* 이 나온다.
- **실물** (빈 `CLAUDE_CONFIG_DIR`, 로그인 없음, 2026-12-14):
  ```
  CLAUDE_CONFIG_DIR=<scratch>/ccconf claude plugin install hiway-kit@anthropic-plugin-directory
  → ✔ Successfully installed plugin: hiway-kit@anthropic-plugin-directory (scope: user)   rc=0
  ls <scratch>/ccconf/plugins/cache/*/hiway-kit/
  → 5.5.1-102853ec8a13
  ls …/5.5.1-102853ec8a13/
  → agents assets evals hooks plugin.json README.md rules setup skills tools
  ```
- **영향**: 오늘 path A 를 설치한 사용자는 `hooks/`·`tools/` 가 있는 전체판을 받는다. 그래서 훅이 돌고 보안 절의 훅 설명도 그대로 적용된다.
  - 그런데 README 보안 절은 path A 를 «축소» 라고 한 줄로 단정한다.
  - Quick Install 문단도 «없는 것» 목록을 먼저 읽게 만든다.
  - 5.9.1 축소판이 심사를 통과하는 순간 같은 문장이 반대로 참이 된다. 상태에 따라 뒤집히는 문장인데 상태 조건이 붙어 있지 않다.
- **고칠 문장 제안**:
  - 350행: *"Path A currently serves 5.5.1, which includes the hooks above. Once the reduced 5.9.1+ edition passes review, path A will have no hooks — see Quick Install."*
  - 48행 문단: 첫 문장을 *"Path A serves 5.5.1 today (full hooks and tools). The next version under review, 5.9.1+, is a reduced edition: …"* 순서로 바꾼다.

### D-2 [중] Codex 의 `AGENTS.override.md` 가 export 된 `AGENTS.md` 를 가린다는 사실이 소비자 문서에 없다 (Hermes 절에만 있다)

- **문서**:
  - `plugins/common/skills/harness-export/SKILL.md:18` — Codex 는 신뢰 승인 전과 ZIP 설치에서 `AGENTS.md` 가 *"유일한 경로"* 라고 한다.
  - `README.md:170`, `README.md:180` — Codex 셀은 *"`AGENTS.md` is the fallback"* 이다.
  - `docs/harnesses.md:166-170` — *"the norms still reach Codex through the entrypoint file (`AGENTS.md`)"*.
  - 가림 경고는 Hermes 에만 붙어 있다 (`README.md:170` Hermes 셀, `docs/harnesses.md:280-283`).
- **실물 1 — 공식 문서**: `learn.chatgpt.com/docs/agent-configuration/agents-md` 를 2026-12-14 에 추출했다.
  - *"In each directory along the path, it checks for `AGENTS.override.md`, then `AGENTS.md` … Codex includes at most one file per directory."*
  - 전역(`CODEX_HOME`)도 같다: *"reads `AGENTS.override.md` if it exists. Otherwise, Codex reads `AGENTS.md`."*
- **실물 2 — 레포 grep**:
  ```
  grep -rn "AGENTS.override" --include=*.md . | grep -v docs/specs|docs/research|CHANGELOG|docs/plans
  → README.md:170 (Hermes 셀), docs/harnesses.md:280 (Hermes 절) — 2건, 둘 다 Hermes
  ```
- 이 결함은 2026-10-05 감사(`docs/specs/2026-10-05-audit-remediation/audit/C-research.md` X7)에서 이미 *"문서: 하위 `override` 가 킷 블록을 가리는 점"* 으로 권고됐다. 그런데 반영되지 않았다.
- **영향**: 프로젝트나 `~/.codex` 에 `AGENTS.override.md` 가 있으면 Codex 는 `/harness-export` 가 쓴 블록을 **조용히 읽지 않는다**.
  - ZIP 설치나 훅 미승인 상태에서는 규범 도달 경로가 0이 된다.
  - 그런데도 `--check` 는 green 이다. 파일 자체는 최신이기 때문이다.
- **고칠 문장 제안**: harness-export 표의 Codex 행에 다음을 덧붙이고, harnesses.md §Codex 의 «Hooks are the better path» 단락에도 같은 한 줄을 넣는다.
  > Codex reads at most one file per directory and prefers `AGENTS.override.md` (also in `CODEX_HOME`). If one exists there, export into it with `--entrypoints AGENTS.override.md` (the exporter writes only between its markers) or the block is not read.

### D-3 [하] Claude Code 가 `AGENTS.md` 를 읽는 조건을 «`CLAUDE.md` 없는 프로젝트» 로만 적었다

- **문서**: `harness-export/SKILL.md:17`, `:39` — *"Claude Code 2.1.277+ — `CLAUDE.md` 가 없는 프로젝트에서는 `AGENTS.md` 를 직접 읽는다"*.
- **실물**: `code.claude.com/docs/en/memory` 추출, 2026-12-14.
  - 판정에 들어가는 파일: *"a `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` in your working directory or any directory above it"*.
  - 들어가지 않는 파일: *"your `~/.claude/CLAUDE.md`, your organization's managed `CLAUDE.md`, and `.claude/rules/` files"*.
  - 내장 플러그인을 끄면 읽지 않는다는 예외도 있다.
- **영향**: 버전 하한(2.1.277)은 맞다. 다만 `CLAUDE.local.md` 나 `.claude/CLAUDE.md` 만 있는 프로젝트라면 실제로는 중복이 없는데, 사용자는 중복이 있다고 판단하게 된다. 반대 방향의 오판도 생길 수 있다.
- **고칠 문장 제안**: *"작업 디렉토리나 그 상위에 `CLAUDE.md`·`.claude/CLAUDE.md`·`CLAUDE.local.md` 가 하나도 없으면(사용자 전역 `~/.claude/CLAUDE.md` 는 세지 않는다)"*.

### D-4 [하] README 프로젝트 구조가 생성 매니페스트 중 Cursor 것을 빠뜨렸다

- **문서**: `README.md:327` — *"`.codex-plugin/plugin.json`, `plugin.json` — generated Codex/Antigravity manifests"*.
- **실물**:
  - `ls -a plugins/common` 결과에 `.cursor-plugin` 이 있다.
  - `cat plugins/common/.cursor-plugin/plugin.json` 으로 보면 `"version": "5.10.0"`, `"skills": "./skills/"` 가 들어 있다.
  - `build-targets.py --check` 결과: *"생성물 22개 모두 SSOT와 일치"*.
  - `CLAUDE.md` 의 Structure 절은 셋 다 적고 있다.
- **고칠 문장 제안**: *"`.codex-plugin/plugin.json`, `plugin.json`, `.cursor-plugin/plugin.json` — generated Codex/Antigravity/Cursor manifests (don't hand-edit)"*.

### D-5 [하] README 첫 화면의 지원 하네스 목록이 서로 다르고, 가리키는 표와도 다르다

- **문서**:
  - `README.md:5` — *"for Claude Code, Codex and Antigravity"*.
  - `README.md:23` — *"Codex, Antigravity and Gemini CLI get the partial support measured in [Where it runs]"*.
- **실물**:
  - `README.md:167` 의 표 열은 Codex · Antigravity · Hermes Agent 다. Gemini CLI 열은 없고, Hermes 는 23행 목록에 없다.
  - `docs/harnesses.md:233` 은 *"Gemini CLI is not a supported target beyond that file"* 이라고 한다.
- **고칠 문장 제안** (23행): *"Codex, Antigravity and Hermes Agent get the partial support measured in Where it runs; Gemini CLI and Cursor get only the entrypoint file or skills described in docs/harnesses.md."*

### D-6 [하] Codex 공식 설정 문서 링크가 옛 도메인에 남아 있다 (리다이렉트로 동작은 한다)

- **문서**: `docs/control-loop-transport.md:228` — `https://developers.openai.com/codex/config-reference`.
- **실물**:
  ```
  curl -sIL -o /dev/null -w '%{http_code} %{url_effective}' https://developers.openai.com/codex/config-reference
  → 200 https://learn.chatgpt.com/docs/config-file/config-reference
  ```
- 이 링크는 5.10.0 에서 새로 들어간 것이 아니다. `e38bc20`(main, 2026-12-02)에서 들어왔다.
- 5.10.0 에서 새로 넣은 Codex 문서 링크(`docs/harnesses.md:466` `learn.chatgpt.com/docs/agent-configuration/subagents`)는 새 도메인이고 200을 돌려준다.
- 소비자 문서가 아닌 `packaging/targets.json:128` 에는 `github.com/openai/codex/blob/main/...` 처럼 고정되지 않은 링크가 3건 있다. 같은 파일의 다른 근거는 커밋 sha 로 고정되어 있다.
- **고칠 문장 제안**: 링크를 `https://learn.chatgpt.com/docs/config-file/config-reference` 로 바꾼다.

### D-7 [하] «Codex 는 `~/.agents/skills` 를 읽는다» 고만 적어서 레포 `.agents/skills` 탐색이 빠졌다

- **문서**: `docs/harnesses.md:580-581` — *"Codex and Gemini CLI read `~/.agents/skills`, Antigravity a workspace `.agents/skills`"*.
- **실물**: `learn.chatgpt.com/docs/build-skills` 추출, 2026-12-14.
  - *"Codex scans `.agents/skills` in every directory from your current working directory up to the repository root"*.
  - 그 밖에 `$HOME/.agents/skills` 와 `/etc/codex/skills` 도 읽는다.
  - *"If two skills share the same `name`, Codex doesn't merge them; both can appear"* — 문서의 «두 번 로드» 경고와 맞는다.
- **영향**: 레포에 킷 스킬을 심볼릭 링크로 걸어 두고 플러그인도 설치하면 Codex 에서 두 번 로드된다. 문서는 이 경우를 다루지 않는다.
- **고칠 문장 제안**: *"Codex reads `.agents/skills` from the working directory up to the repository root and `~/.agents/skills`; Gemini CLI reads `~/.agents/skills`; Antigravity a workspace `.agents/skills`."*

## 2. 의심 결함 (읽기만으로 추정, 재현 안 함)

### S-1 [하] `install_doctor.py` 예시 경로가 레포 클론 경로처럼 읽힌다

- `docs/harnesses.md:125` — `python3 -B /path/to/hiway-kit/tools/install_doctor.py`.
- 바로 위 `:97` 에서 `/path/to/hiway-kit` 는 «local clone» 을 가리킨다. 그런데 레포 루트에는 `tools/` 가 없다. 실제 경로는 `plugins/common/tools/install_doctor.py` 다.
- 문장은 *"run the installed tool"* 이라서 «설치 루트» 를 뜻했을 수 있다. 클론 경로로 읽으면 파일이 없다.
- 제안: `python3 -B <installed plugin root>/tools/install_doctor.py` 또는 `/path/to/hiway-kit/plugins/common/tools/install_doctor.py`.

### S-2 [하] CHANGELOG 5.10.0 절이 같은 날 뒤이어 들어간 라우팅 동작 변경을 반영하지 않았다

- CHANGELOG 커밋은 `5433e1b` 다. 그 뒤 `fb896f5` 가 `plugins/common/tools/model_route.py`(90줄 변경)·`model_resolve.py` 를 바꿨다.
- 문서상 계약도 늘었다. «필수 pair 를 지킬 수 없으면 위임을 보류», `fork_turns: "none"` 필요, V1 도구에서는 pair 를 전달하지 않음 (`docs/harnesses.md:407-440`).
- 5.10.0 절에는 «위임이 보류될 수 있다» 는 소비자 가시 동작이 없다. 아직 출시 전이라서 의심으로 둔다.
- 제안: Added 아래에 한 줄 추가 — *"When a required model/effort pair cannot be passed (no `fork_turns`, V1 tools, role override), the delegation is held and the reason reported instead of silently running on the default."*

### S-3 [하] 측정 근거가 옛 호스트 버전뿐인데 «현재도 참» 으로 읽히는 서술

현재 버전은 claude 2.1.346, codex 0.177.4, agy 1.5.30 이다. 이번에 다시 측정한 것은 §6 에 따로 적었다.

| 위치 | 서술 | 근거 버전 | 이번 재측정 |
| --- | --- | --- | --- |
| `docs/harnesses.md:21-29` | 두 ID 동시 활성 시 스킬 32개, 훅은 한쪽, 에이전트는 한쪽 | Claude Code 2.1.330 | 안 함 (`--debug` 세션 필요) |
| `docs/harnesses.md:58-80` | `marketplace remove` 가 플러그인까지 제거, 캐시는 남음 | 2.1.330 | 안 함 |
| `docs/harnesses.md:320,374` / `:353-367` | 서브에이전트 모델 우선순위, FORCE 동작 | docs 2026-12-01 + CLI 2.1.333 | 안 함 |
| `docs/harnesses.md:113-115` | Codex 는 2,500 토큰을 넘는 훅 출력을 자르고, 신뢰는 해시마다 다시 묻는다 | targets.json 기록 (0.15x대) | 안 함 |
| `docs/harnesses.md:321,446,465` | `spawn_agent` 스키마, V1/V2 선택, «0.172.0 exposes no response…» | Codex 0.172.0 | 안 함 (모델 호출 필요) |
| `README.md:185`, `AGENTS.md:54` | Codex `PreToolUse` 차단 동작 | codex 0.159.3 | 안 함 |
| `docs/harnesses.md:238-265` | Hermes 판 설치·스캐너 «caution»·`--ref` 40자 | Hermes `352b249` | 안 함 (규칙상 Hermes CLI 실행 금지) |
| `docs/harnesses.md:589` | `skills` CLI 가 `metadata.internal` 을 건너뜀 | skills 1.7.2 | 안 함 |
| `docs/native-absorption.md` 머리말 | 네이티브 흡수표 `as_of: 2026-10-05` | Claude Code 10월 판 | 트랙 B 몫 |
| `docs/marketplace-submission.md` 상단 | 채널 상태표 `as_of: 2026-11-24` | — | 디렉토리 live 5.5.1 은 오늘도 맞다 (§6). 11-24 이후 상태 변화가 표에 들어갔는지는 이 감사 범위 밖이다 |

대부분은 측정 버전과 날짜를 본문에 적어 두어서 «약속» 이 아니라 «기록» 으로 읽힌다. 다음 둘은 예외다.

- `harnesses.md:113-115` 의 Codex 훅 출력 절단·신뢰 재질문 문장은 버전 표기 없이 현재형이다.
- `harnesses.md:353-363` 의 Claude Code 우선순위 문단도 버전 표기 없이 현재형이다. 마지막에 «Checked against 2.1.333» 이 붙어 있을 뿐이다.

제안: 두 문단 앞에 *"(Codex 0.172.0)"*, *"(Claude Code 2.1.333)"* 같은 버전 꼬리표를 붙이거나, 다음 릴리스 전에 다시 측정한다.

### S-4 [하] 설치 직후 «동작 확인» 단계가 Claude Code 경로에만 없다

- 첫 5분에 막히는 지점을 보면, Codex·Antigravity·Hermes 절에는 모두 `# Verify`(`codex plugin list`, `agy plugin list`, …)가 있다.
- README Quick Install(`README.md:38-46`)에는 설치 명령만 있다. 설치가 됐는지, 훅이 도는지 확인하는 한 줄이 없다.
- `claude plugin list` 는 harnesses.md 의 채널 전환 절에만 나온다.
- 훅이 실제로 돌았는지는 «`=== WORKFLOW ===` 블록이 새 세션 컨텍스트에 보인다» 같은 관찰로만 알 수 있다. 그런데 이것이 어디에도 적혀 있지 않다.
- 제안 (README 46행 뒤): *"Verify: `claude plugin list` shows exactly one `hiway-kit` entry. With path B, a new session starts with the kit's rules injected (look for `=== RULES ===` in `/context` or the session-start output)."* 문구는 실측한 뒤 확정한다.

## 3. 링크·앵커 (확인 3)

- **방법**: 스크래치 스크립트로 대상 문서 51개(README·CLAUDE·AGENTS·GEMINI·harnesses·transport·marketplace·native-absorption·conventions 전부·스킬 SKILL/README/references·packaging/site README·concepts.ko)의 상대 링크 실재와 `.md` 앵커(GFM slug, 중복 `-n`)를 검사했다.
- **양성 대조**: 일부러 깨뜨린 링크 3종(없는 파일, 없는 자기 앵커, 없는 타 파일 앵커)을 모두 잡았다.
- **결과**: 0건이다. 레포 게이트 `scripts/check_doc_refs.py` 도 rc 0 이다(*"참조 실재 — 문서 112개 검사 (86개는 지위로 제외)"*).
- 문서에 적힌 `scripts/…`·`plugins/common/{tools,hooks,setup}/…` 경로를 전부 `test -e` 로 확인했다. 누락 0건이다.
- **외부 링크**:
  - 5.10.0 에서 새로 넣은 Codex 링크는 새 도메인이다.
  - 커밋 고정 GitHub 링크들(`openai/codex@3d86e43`, `gemini-cli@5d402f8`, `hermes-agent@352b249`, `hermes-official-plugins@8002533`)은 sha 로 고정되어 있다. 내용 대조는 하지 않았다.
  - 옛 도메인 잔존은 D-6 1건이다.

## 4. 하네스별 로딩 규칙 대조 (브리프 5번)

| 규칙 (브리프 요약) | 공식 근거 확인 | 문서 상태 |
| --- | --- | --- |
| Codex: 디렉토리마다 `AGENTS.override.md` 를 `AGENTS.md` 보다 먼저 보고, 하나만 읽는다 | 확인 (agents-md 문서) | **누락** → D-2 |
| Codex: 스킬은 `.agents/skills`(cwd→루트)와 `$HOME/.agents/skills` | 확인 (build-skills 문서) | 부분 누락 → D-7 |
| Codex: 프로필은 `$CODEX_HOME/<name>.config.toml` | 확인 — `codex --help`: *"-p, --profile … Layer $CODEX_HOME/<name>.config.toml on top of the base user config"* (0.177.4). 공식 config-reference: *"Config profile files live next to `config.toml` as `$CODEX_HOME/profile-name.config.toml`"* | **일치** (`docs/control-loop-transport.md:229`) |
| Antigravity: `rules/*.md` 에 `trigger` 가 없으면 규칙을 버린다 | 확인 — 공식 rules 문서 *"Every `.md` file inside `rules/` must start with YAML frontmatter declaring a valid `trigger`"*. agy 1.5.30 validate 결과 12개 규칙 모두 *"no valid trigger … the rule never applies"* | **일치** (`README.md:170`, `docs/harnesses.md:209-211`) |
| Antigravity: `AGENTS.md`·`GEMINI.md` 는 frontmatter 없이 늘 켜진다 | 확인 (같은 문서) | 일치 — «둘 다 읽어 두 번 로드» 서술(`harnesses.md:205-207`)과 맞는다 |
| Hermes: `.hermes.md`→`AGENTS.override.md`→`AGENTS.md`→`CLAUDE.md` 중 처음 것만 읽는다 | 레포의 실측 기록(`docs/specs/2026-11-24-hermes-edition/h1-measurement.md:331` — `.hermes.md` loaded, AGENTS.md shadowed)으로만 확인했다. 공식 소스는 다시 확인하지 않았다 | 일치 (`harnesses.md:280-283`, `HERMES.md` 와 Cursor rules 까지 적혀 있다) |
| Claude Code: `CLAUDE.md` 가 없을 때만 `AGENTS.md` | 확인 (memory 문서, 2.1.277+) | 대체로 일치하지만 조건이 부정확하다 → D-3 |

## 5. 수치·목록 (브리프 1번)

| 항목 | 실물 | 문서 | 판정 |
| --- | --- | --- | --- |
| 에이전트 | `ls plugins/common/agents \| wc -l` → 15 | CLAUDE.md 15, README 표 15, common/README 15 | 일치 (`check_doc_counts.py` rc 0) |
| 스킬 | 17 디렉토리 | CLAUDE.md 17, README 표 17·스킬 표 17행 | 일치 |
| 규칙 | `rules/*.md` 12 | CLAUDE.md 12 | 일치 |
| 훅 | `hooks.json`: SessionStart(session-check, session-start), PreToolUse `Edit\|MultiEdit\|Write\|NotebookEdit\|Read\|Grep`(protect-sensitive), PostToolUse(auto-format), Stop(stop-validator) | README:390 끄기 이름 5종, CLAUDE.md Hooks 절 | 일치. 5종 모두 `hook_disabled(<name>)` 를 쓰는 것도 grep 으로 확인 |
| Codex 훅 | `hooks-codex.json`: session-start `--portable-only` + auto-format, `additionalContextLimit: 0` | README:172, harnesses:113 | 일치 |
| repo 전용 스킬 | `.claude/skills/` = eval-forge, native-watch, self-improve | CLAUDE.md Key Skills 표 | 일치 |
| 생성 매니페스트 | `.codex-plugin`·`plugin.json`·`.cursor-plugin` | README:327 은 둘만 적음 | → D-4 |
| 생성물 드리프트 | `./scripts/export-harness.sh --check` rc 0, `build-targets.py --check` rc 0 | — | 일치 |

## 6. 결함 없음으로 확인한 것 (재측정)

- **Codex 설치 경로** (`docs/harnesses.md:93-108`, codex 0.177.4, 임시 `CODEX_HOME`, 전역 무변경):
  `marketplace add <로컬 클론>` → `plugin add hiway-kit@hiway-kit-marketplace` → `plugin list` 결과는 *"installed, enabled 5.10.0"* 이다. `plugin remove` 와 `marketplace remove` 는 모두 rc 0 이다.
  설치 루트 `$CODEX_HOME/plugins/cache/hiway-kit-marketplace/hiway-kit/5.10.0` 은 `task-tools-fallback.md:20` 의 탐색 패턴 `${CODEX_HOME:-$HOME/.codex}/plugins/cache/*/hiway-kit/*/` 와 맞는다.
- **Claude 디렉토리판**: 빈 설정에서 `claude plugin install hiway-kit@anthropic-plugin-directory` 결과는 rc 0, 버전 `5.5.1-102853ec8a13` 이다. README:55·marketplace-submission 의 «live 5.5.1» 과 맞는다. 다만 이 판이 전체판이라는 점은 D-1 을 보라.
- **agy 1.5.30 validate** (`agy plugin validate plugins/common`): 15 *"Invalid model tier"*, 12 *"no valid trigger"*, *"skills 17 · agents 0 · rules 0 · hooks 0"*.
  1.5.21 기준 서술(`README.md:170-171`, `harnesses.md:209-211`)은 1.5.30 에서도 참이다.
  새로 생긴 경고 2종(*"hooks/hooks.json: never loaded…"*, *"plugin.json: no version…"*)은 결함이 아니다. 후자는 `packaging/targets.json:203` 에 이미 기록되어 있다.
- **명령·플래그 실재**:
  - `codex plugin {add,list,remove,marketplace {add,list,upgrade,remove}}`
  - `agy plugin {list,import,install,uninstall,validate,link}`
  - `agy --model/--effort`, `claude --model/--effort`, `codex exec -m`
  - `claude plugin {uninstall,install,list,marketplace}`
  - `setup.sh --status/--migrate/--force/--uninstall/--dry-run` (`setup.sh:51-55`)
  - `model_route.py --agent/--check/--host/--codex-home`
  - `install_doctor.py --codex-home/--plugin/--source-checkout/--plugin-store/--installed-path/--snapshot/--capture-snapshot`
  - `export_harness.py --plugin-root/--target/--entrypoints/--check/--stdout` — `--help` 에 exit code 표가 들어 있다. harness-export SKILL.md:122 의 «표는 `--help` 가 소유» 와 맞는다.
  - `feedback_ledger.py digest` rc 0
  - `session_history.py --root/--query/--limit`
- **실행하지 않고 존재만 본 명령**: `npx skills add`(설치 동작), `agy plugin install`(전역 쓰기), `hermes …`(규칙상 금지), `/plugin …` 슬래시 형식.
- **`hermes` 브랜치**: `git ls-remote` 결과 `refs/heads/hermes` = `d08e1b9`(*"hermes: v5.9.1 from db8a7dd"*, 2026-11-24). main 도 아직 5.9.1 이라서 판이 낡았다고 볼 근거는 없다. main CI 최근 5회도 모두 success 다.

## 7. 재현에 쓴 스크래치 자산

이 문서에 남지 않는 일회성 자산이다. 경로는 세션 스크래치다.

- 링크 검사 스크립트 (`<scratch>/links.py`) — `/usr/bin/python3 -I` 로 실행했다.
- 임시 `CODEX_HOME`, 임시 `CLAUDE_CONFIG_DIR` — 측정 뒤 삭제했다.
