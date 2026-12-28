---
status: current
as_of: 2026-12-14
---

# 트랙 G — 비 Claude 판(Codex·Antigravity·Cursor·Hermes) 정합 감사

- 기준 커밋: `c05c112` (5.10.0 후보). 읽기·격리 실측 전용 — 레포의 정본·생성물은 고치지 않았다.
- 실측 도구: codex-cli **0.177.4**, agy **1.5.30**. Cursor CLI 없음. Hermes CLI는 실행하지 않았다(규칙).
- 공식 문서 열람: 2026-12-14. 출처는 각 항목에 URL로 적었다.
- 표기: **확인됨** = 재현 명령 + rc + 출력 발췌가 있다. **의심** = 문서·코드를 읽고 추정했다. **미확인** = 측정 수단이 없거나 규칙상 측정하지 않았다.

## 0. 어디까지 봤나

| 대상 | 방법 |
| --- | --- |
| `packaging/targets.json` (codex·antigravity·cursor·hermes 항목과 관측 기록 전부) | 읽음 |
| 생성 매니페스트 3종 (`.codex-plugin/plugin.json`, 루트 `plugin.json`, `.cursor-plugin/plugin.json`), `hooks/hooks-codex.json`, `skills/*/agents/openai.yaml` 17개 | 읽음. `scripts/build-targets.py --check` → rc 0, "생성물 22개 모두 SSOT와 일치" |
| `plugins/common/tools/export_harness.py`, `/harness-export` SKILL.md, `AGENTS.md`·`GEMINI.md` | 읽음. 크기 측정 |
| `scripts/build-hermes-branch.py` (EXCLUDED·dmi 처리), `docs/harnesses.md` §Codex~§Hermes, README "Where it runs" | 읽음 |
| 스킬 17개 description 길이, frontmatter 키, 규칙 12개 크기·`trigger` 유무 | 스크립트로 측정(§3) |
| `agy plugin validate` | 레포 트리 실측 + 스크래치 양성 대조(§4) |
| `codex --help`, `codex plugin --help` | 읽기 전용 도움말 |

하지 않은 것: `agy plugin install/import`, Codex 설치·인증·설정 변경, 모델 호출, Hermes CLI 실행, Cursor 실측(설치본 없음).

## 1. 대조 표 — 구성요소 × 하네스

각 칸에는 판정과 근거를 적었다. «조용히 버려짐»은 사용자에게 아무 신호 없이 로더가 건너뛰는 경우다. «조용히 실림»은 킷이 싣지 않는다고 적었는데 하네스 규칙상 로드되는 경우다.

| 구성요소 | Codex (0.177.4) | Antigravity (agy 1.5.30) | Cursor | Hermes (edition) |
| --- | --- | --- | --- | --- |
| 스킬 17 | **로드됨(과거 실측)**: 0.159.3에서 마켓플레이스 설치 후 15종 전량 확인(targets.json `_observations20261005.skills`, 당시 스킬 수 기준). 0.177.4는 **미확인**. 3개 manual-only 스킬은 `openai.yaml`에 `allow_implicit_invocation: false`가 있다(문서 일치) | **로드됨(확인)**: validate `skills 17`. 단 `disable-model-invocation` 준수 여부는 **미확인** — 공식 문서의 스킬 frontmatter는 `name`·`description`만 나열한다(D-4) | **의심(로드됨)**: 매니페스트 `skills: "./skills/"`. `disable-model-invocation`을 공식 지원한다(cursor.com/docs/context/skills) | **로드됨(과거 실측)**: 15종(H1·H2, 2026-11-24). `harness-export`·`skill-forge` 제외는 의도된 결정. `using-hiway-kit`은 dmi를 Hermes가 읽지 않아 판 빌더가 description을 바꿔 싣는다(의도됨) |
| 에이전트 15 | 로드 안 됨(플러그인 필드 없음, `omit.agents`). 파일은 brief로 실림 | **조용히 버려짐(확인)**: validate가 15건 모두 `Invalid model tier haiku/sonnet/opus. The loader skips this agent` → `agents 0` | **조용히 실림(의심, D-1)**: 매니페스트에 `agents` 경로가 없으면 Cursor가 `agents/*.md`를 폴더 탐색으로 읽는다(공식 문서). `model: opus`·Claude `tools:` 목록의 처리는 미확인 | 로드 안 됨. brief로 실림(`delegate_task`) |
| 규칙 12 | 플러그인 경로 없음 → SessionStart 훅(`--portable-only`, 훅 신뢰 후) 또는 `AGENTS.md`. 둘 다 있으면 이중 로드(스킬 문서에 이미 적혀 있다) | **조용히 버려짐(확인)**: 12건 모두 `no valid trigger in the frontmatter, so the rule never applies` → `rules 0`. 크기는 최대 6,398B로 24,000B 상한보다 작다 | **조용히 실림(의심, D-1)**: 매니페스트에 `rules` 경로가 없으면 Cursor가 `rules/*.md`(12개)를 폴더 탐색으로 읽는다. Cursor 형식 frontmatter(`description`·`alwaysApply`·`globs`)가 없다 | 플러그인 경로 없음 → 판의 `tools/export_harness.py`로 `AGENTS.md`(과거 실측). `.hermes.md`·`AGENTS.override.md`가 있으면 가려진다(문서에 적혀 있다) |
| 훅 | `session-start`·`auto-format`을 `hooks-codex.json`으로 실음. 훅 신뢰 전에는 조용히 건너뜀(과거 실측, 문서화됨). 0.177.4는 **미확인**. 공식 문서 문구 변화는 D-3 참고 | 로드 안 됨(확인): validate 경고 `hooks/hooks.json: never loaded: plugin hooks are read only from hooks.json at the plugin root` (의도된 미탑재와 일치) | 로드 안 됨(의심): 빈 인라인 `hooks` 설정이 폴더 탐색을 대체한다(공식 문서) | 판에 없음(EXCLUDED) |
| 도구 `tools/` | 실림. 모델 셸에는 `CLAUDE_PLUGIN_ROOT`가 없다(과거 실측) → 스킬은 탐색 규약에 의존 | 실림(파일 복사). 실행은 미확인 | 실림. 실행은 미확인 | 실림. 설치본에서 `export_harness.py` 실행됨(과거 실측) |
| 진입점 `AGENTS.md` 18,388B / `GEMINI.md` 18,294B | `AGENTS.md`를 읽음(과거 실측). 병합 상한 `project_doc_max_bytes` 32 KiB(공식 문서) — 킷 블록이 56%를 쓴다. 블록은 파일 끝에 붙고, 넘으면 export가 경고한다 | 둘 다 읽음(과거 실측) → 이중 로드(문서화됨). 파일당 24,000B·상시 규칙 합계 20,000토큰(공식 문서). 경고 기준선 불일치는 D-2 | `AGENTS.md`(스킬 문서 표) | `AGENTS.md`. 파일당 20,000자 — 킷 블록은 11,100자 |

## 2. 결함 목록

| ID | 심각도 | 판정 | 내용 | 근거 |
| --- | --- | --- | --- | --- |
| D-1 | 중 | 의심 | **Cursor 판이 `rules/`·`agents/`를 실제로는 싣는다.** 생성 매니페스트는 `skills`와 빈 `hooks`만 지정한다. Cursor는 경로가 지정되지 않은 컴포넌트에 폴더 탐색을 쓴다. 그래서 `rules/*.md` 12개와 `agents/*.md` 15개가 로드 대상이 된다. 그런데 `docs/harnesses.md:223-224`와 targets.json `_componentFieldsReason`은 "left out"이라고 적는다. 규칙에는 Cursor frontmatter가 없고 `<킷 루트>` 경로를 가리키며, 에이전트에는 Claude 전용 `model:`·`tools:` 값이 있다 | cursor.com/docs/reference/plugins: "When the manifest does not specify explicit paths for a component type, the parser uses automatic folder-based discovery … Rules `rules/` All `.md`, `.mdc` … Agents `agents/` All `.md` …", "using manifest paths if specified or folder-based discovery as fallback". Cursor 설치본이 없어 런타임은 재지 못했다 |
| D-2 | 하 | 의심 (상수 값은 확인됨) | **`export_harness.py`의 크기 경고 기준이 Antigravity 상한보다 크다.** `ENTRYPOINT_SOFT_CAP = 24576`(export_harness.py:533)이고 Antigravity는 규칙 파일을 24,000B에서 자른다. 그래서 24,001~24,576B짜리 진입점은 경고 없이 잘린다. 블록이 파일 끝에 붙으므로 잘리는 쪽이 킷 블록이다. 경고 문구도 Codex 32 KiB만 언급한다 | antigravity.google/docs/rules: "Antigravity truncates any single rule file that exceeds 24,000 bytes". 스크래치 플러그인의 25,000B 규칙에 validate가 `the content is cut by 25000 bytes to fit the 24000-byte limit`를 냈다(§4 C2). 이 상한이 `AGENTS.md`에도 적용되는지는 런타임으로 재지 않았다 |
| D-3 | 중 | 미확인 (재측정 필요) | **Codex 패키징 문서의 기준이 바뀌었다.** 현행 문서는 AP `$schema`를 선언한 **루트 `plugin.json`**을 주 매니페스트로 두고, `.codex-plugin/plugin.json`은 "compatibility fallback when that object [`extensions.com.openai`] is absent"라고 적는다. 훅은 "Lifecycle hooks (manually installed Codex desktop plugins only)"라고 적는다. 킷의 루트 `plugin.json`은 Antigravity 매니페스트($schema가 antigravity URL이고 `extensions` 없음)다. 문구대로라면 폴백이 선택되지만 0.177.4에서 (a) 설치 성공 (b) 마켓플레이스 설치본에서 훅이 실제로 도는지는 재지 않았다. 마지막 실측은 0.159.3(훅)과 0.160.1(설치)이다 | developers.openai.com/codex/plugins/build (2026-12-14 열람) |
| D-4 | 중 | 의심 | **Antigravity에서 manual-only 스킬 3개(`harness-export`·`skill-forge`·`using-hiway-kit`)가 자동 호출될 수 있다.** 공식 스킬 frontmatter 표는 `name`·`description`만 나열하고, Antigravity에는 `openai.yaml` 같은 대응물이 없다. `harness-export`는 소비자의 `AGENTS.md`·`GEMINI.md`에 **쓰는** 스킬이다. validate는 모르는 키를 보고하지 않으므로(§4 C3) validate 통과는 근거가 되지 않는다 | antigravity.google/docs/skills; §4 C3 양성 대조 |
| D-5 | 하 | 확인됨 | **Antigravity 매니페스트에 `version`이 없다** → validate 경고 `the plugin marketplace in Antigravity doesn't list a plugin without one`. targets.json `_observations20261121.version`에 이미 기록돼 있고, 게재 경로가 없어 보류된 상태다. 공식 문서 예시에는 `version`·`logo`가 있고, 킷에는 `assets/icon.png`가 이미 있다 | §4 C1 |
| D-6 | 하 | 확인됨 | **문서가 측정 버전에 머물러 있다.** README 표와 harnesses.md는 agy 1.5.21·codex 0.159.3 기준이다. 1.5.30에서 결론(규칙 12·에이전트 15 skip, hooks never loaded)은 같다 → 내용은 맞고 날짜만 낡았다. 다만 Codex 칸의 "all recognized"는 0.177.4에서 재측정되지 않았다 | §4 C1 |
| D-7 | 하 | 확인됨 | **`harness-export` SKILL.md:177-179의 Antigravity 규칙 미도착 원인이 낡았다.** "공식 문서는 `rules/`를 나열하지만 런타임과 다르다"라고 적혀 있지만, 11-21 관측 이후 원인은 `trigger` 부재다(README:170·harnesses.md:209-211은 이미 갱신됨). 같은 레포 안에서 설명이 둘로 갈렸다 | `grep -n` 결과, §4 C1 |
| D-8 | 하 | 확인됨 | **README가 판을 나열할 때 Cursor·Hermes가 빠지거나 일관되지 않다.** README:5 "for Claude Code, Codex and Antigravity", README:23 "Codex, Antigravity and Gemini CLI get the partial support"(Hermes·Cursor 없음). 능력 표(README:167-173)에는 Cursor 열이 없다. 그런데 Cursor 매니페스트는 `enabled: true`로 배포된다(README:158은 언급한다). `harness-export` description의 하네스 목록에도 Antigravity·Cursor가 없다 | 파일 읽기 |

**결함이 아닌 것(확인했고 문서와 일치)**: 스킬 description 최대 377자(debug)로 Agent Skills 1,024자 상한보다 작다. 규칙 파일 최대 6,398B로 Antigravity 24,000B보다 작다. `openai.yaml` 17개는 비어 있지 않은 `display_name`·`short_description`을 갖는다. dmi 3개는 `allow_implicit_invocation: false`로 생성된다. Codex 이중 주입(훅 + AGENTS.md)과 Antigravity 이중 로드는 `/harness-export` 문서에 이미 적혀 있다. Hermes 지침 파일 first-match 순서는 harnesses.md:284가 공개 문서와 일치한다(1차 자료는 킷의 352b249 소스 발췌이고, 이번에 본 것은 2차 문서다). Codex `AGENTS.override.md` 우선순위도 공식 문서와 일치한다.

## 3. 측정값

스킬 17개(측정 스크립트는 스크래치에 두었고 레포에는 없다):

| 스킬 | desc 자수 | dmi | openai.yaml policy |
| --- | --- | --- | --- |
| agent-creator 168 · auto-dev 112 · brainstorming 244 · child-session 276 · code-intel 236 · control-loop 280 · cross-engine-review 256 · debug 377 · multi-perspective-review 186 · plan-task 239 · review 168 · session-history 191 · test 114 · web-research 286 | — | false | default |
| harness-export 313 · skill-forge 239 · using-hiway-kit 81 | — | true | `allow_implicit_invocation: false` |

frontmatter 키는 전부 `name`·`description`(+dmi)이다. 지원 밖 키 때문에 건너뛰는 스킬은 없다.

규칙 12개: 976~6,398B, 합계 31,247B. `trigger` 키는 12개 모두 없다(`tier:`만 있음).
진입점: `AGENTS.md` 18,388B(11,100자), `GEMINI.md` 18,294B(11,036자).

## 4. 실측 기록

- **C1** `agy plugin validate --json plugins/common` (agy 1.5.30) → rc 1, stderr `validation failed: 27 errors, 2 warnings`; `components: {agents 0, hooks 0, rules 0, skills 17}`, `agentPluginsSpec: false`. 에러: 에이전트 15 `Invalid model tier … The loader skips this agent`, 규칙 12 `no valid trigger in the frontmatter, so the rule never applies`. 경고: `hooks/hooks.json: never loaded …`, `plugin.json: no version …`. 노트: `no logo`.
- **C2** 스크래치 플러그인(`trigger: always_on` 규칙 2개, 그중 하나는 본문 25,000B) → `rules 2`이고 `⚠ rules/big.md: the content is cut by 25000 bytes to fit the 24000-byte limit`. `trigger`가 있으면 규칙이 집계된다는 양성 대조이고, 크기 검사가 동작한다는 확인이다.
- **C3** 같은 스크래치 플러그인에서 스킬 `a`에 `bogus-key: 1`, 스킬 `b`에 `disable-model-invocation: true`를 넣음 → 스킬에 대한 지적 0건(`skills 2`). validate는 모르는 스킬 키를 보고하지 않는다. 따라서 dmi 준수 여부는 validate로 가릴 수 없다.
- **C4** `codex --version` → `codex-cli 0.177.4`. `codex plugin --help` → 하위 명령 `add/list/marketplace/remove`. `--dangerously-bypass-hook-trust` 존재(도움말 "Run enabled hooks without requiring persisted hook trust").
- **C5** `scripts/build-targets.py --check` → rc 0.

## 5. 하네스별 가장 값싼 개선 3개

**Codex**
1. 격리 `CODEX_HOME`으로 0.177.4 왕복(marketplace add → add → 스킬 나열 → 훅 발화)을 재측정하고 README 칸의 날짜·버전을 갱신한다(D-3·D-6).
2. 루트 `plugin.json`(Antigravity)이 Codex 주 매니페스트 자리와 겹친다. 결정을 기록해 둔다 — `.codex-plugin` 폴백에 계속 기대거나, `extensions.com.openai`를 가진 AP 루트로 옮기거나(D-3).
3. `export_harness.py`의 경고 문구에 Codex 32 KiB 병합 상한과 함께 "킷 블록은 파일 끝에 붙으므로 먼저 잘린다"를 명시한다(D-2와 같은 줄).

**Antigravity**
1. `ENTRYPOINT_SOFT_CAP`을 24,000 이하로 내리고 경고에 Antigravity 상한을 같이 적는다 — 한 줄짜리 변경이다(D-2).
2. 생성 매니페스트에 `version`(SSOT 통과)과 `logo`(`assets/icon.png`)를 싣는다 → validate 경고 1·노트 1이 사라진다(D-5). Antigravity 매니페스트 스키마는 이 둘을 받는다(공식 문서 예시).
3. manual-only 스킬 3개가 agy에서 자동 호출되는지 한 번 재고(모델 호출 필요), 그 전까지 harnesses.md §Antigravity에 "dmi 미준수 가능"을 적는다(D-4).

**Cursor**
1. 매니페스트에 `rules`·`agents`를 명시적으로 빈 값(또는 빈 디렉토리 경로)으로 두어 폴더 탐색을 끈다. 빈 배열이 탐색을 대체하는지는 Cursor 스키마·실물로 확인해야 한다(D-1).
2. 그 전까지 `docs/harnesses.md:221-224`의 "ships the skills only / left out" 문구를 "manifest names only skills; Cursor's folder discovery may still load `rules/`·`agents/`"로 고친다(D-1).
3. README 능력 표에 Cursor 열(spec-verified, 런타임 미측정)을 추가한다(D-8).

**Hermes**
1. README:5·23의 하네스 나열에 Hermes(와 Cursor)를 넣는다(D-8).
2. H1 이후 미측정으로 남은 공존(verify-on-stop·스킬 생성·메모리) 항목을 README Hermes 칸에도 한 줄로 노출한다. 지금은 harnesses.md에만 있다.
3. 판의 `AGENTS.md`가 Hermes 파일당 20,000자 한도에 닿는지 export 경고에 문자 수 기준을 추가한다(현재는 바이트 기준 24,576B만 본다. 한국어 블록은 바이트 기준이 먼저 걸려 지금은 안전하지만, 영어 위주 소비자 파일이면 자 기준이 먼저 걸릴 수 있다 — 의심).

## 6. 요약

확인됨 4건(D-5·D-6·D-7·D-8, 모두 하), 의심 3건(D-1 중·D-2 하·D-4 중), 미확인 1건(D-3 중). 브리프가 지목한 «조용히 버려지는 것»은 Antigravity에서 확인됐다. 규칙 12개는 `trigger`가 없어서, 에이전트 15개는 `model:` 값 때문에 로더가 버린다. 둘 다 이미 문서화된 판정이고 1.5.30에서도 재현된다. 새로 찾은 것은 그 반대 방향(D-1: Cursor가 킷이 뺐다고 적은 rules/agents를 폴더 탐색으로 실을 수 있다)과 크기 경고 기준선 불일치(D-2)다.
