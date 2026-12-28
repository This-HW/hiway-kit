---
status: current
as_of: 2026-12-14
base: c05c112
track: B (native-watch, 읽기 전용 감사)
---

# 트랙 B — 호스트 최신 변경 흡수 감사

`/native-watch` 절차(`.claude/skills/native-watch/SKILL.md`)를 `docs/native-absorption.md` 에 적용했다.
플러그인은 수정하지 않았다. 원장 수정은 맨 아래 §5 에 **diff 제안**으로만 둔다.

## 0. 범위와 근거

| 호스트 | 기준(문서에 못 박힌 버전) | 이번 대조 대상 | 1차 자료 |
| --- | --- | --- | --- |
| Claude Code | 원장 마지막 전수 검토 2.1.289 (2026-10-05) | 2.1.290 ~ 2.1.346(이 기기 `claude --version`) | [CHANGELOG.md](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md), [sub-agents](https://code.claude.com/docs/en/sub-agents), [model-config](https://code.claude.com/docs/en/model-config), [hooks](https://code.claude.com/docs/en/hooks), [skills](https://code.claude.com/docs/en/skills), [commands](https://code.claude.com/docs/en/commands), [plugins-reference](https://code.claude.com/docs/en/plugins-reference), [tools-reference](https://code.claude.com/docs/en/tools-reference) |
| Codex CLI | `docs/harnesses.md` 의 0.172.0 | rust-v0.173.0 ~ v0.177.4(`codex --version` = 0.177.4) | [openai/codex releases](https://github.com/openai/codex/releases), [PR #65357](https://github.com/openai/codex/pull/65357) |
| Antigravity | `docs/harnesses.md` 의 agy 1.5.21 | agy 1.5.30(`agy --version`) | [rules](https://antigravity.google/docs/rules), [build-plugins](https://antigravity.google/docs/build-plugins), [subagents](https://antigravity.google/docs/subagents) |

CHANGELOG 범위는 5,234줄이다. 전문을 읽지 않고 키워드(hook·model·alias·fable·frontmatter·plugin·marketplace·skill·
`/review`·`/debug`·`/code-review`·workflow·Task)로 걸러 읽었다. 키워드에 걸리지 않은 항목은 보지 못했을 수 있다.
self-hosted runner·VS Code·Windows·mod(JS 훅) 전용 항목은 킷과 무관하다고 보고 걸렀다.

분류: **깨짐**(지금 결함) / **낡음**(서술이 틀려짐) / **기회**(활용 제안).
근거 등급: **확인됨**(재현 명령 + rc + 출력 발췌) / **의심**(문서·코드만 읽고 추정).

## 1. 요약

| # | 분류 | 등급 | 한 줄 |
| --- | --- | --- | --- |
| B-1 | 깨짐 | 의심 | 맨 `/review`·`/debug` 는 네이티브 명령이 먼저 잡는다. 킷 문서가 안내하는 진입점이 다른 것을 실행한다 |
| B-2 | 낡음 | 확인됨 | Codex `-c/--config` 가 0.175.0 에서 deprecated 됐다. `docs/harnesses.md:387` 의 안내는 아직 동작하지만 표기가 없다 |
| B-3 | 낡음 | 의심 | `check_skill_frontmatter.py` 의 근거 문장 «세션 끝까지»가 현재 공식 문서(«현재 턴의 나머지»)와 다르다. 게이트 판정은 유효 |
| B-4 | 낡음 | 의심 | 원장 행 4개(`/schedule (routines)`, `verify` 관례, 코드 리뷰, 워크플로)의 서술이 지금 호스트와 어긋난다 |
| B-5 | 낡음 | 확인됨 | agy 1.5.30 재측정 결과가 1.5.21 과 같다(tier 15·trigger 12). 문서 버전 표기만 갱신 대상 |
| B-6 | 기회 | 확인됨 | 새 별칭 `fable`. 킷 게이트는 거부하지 않고, `model_route.py` 는 고정 사유로 생략한다(fail-open) |
| B-7 | 기회 | 의심 | 훅 계약 추가분: `onFailure: "block"`, Stop 연속 계속 상한 8, `Interrupt`·`PreSkillShellCommand` 이벤트, Stop 입력 `model` |
| B-8 | 기회 | 확인됨 | 매니페스트 `network.hosts`(2.1.328). `claude plugin validate` 가 미선언을 알린다 |
| B-9 | 기회 | 의심 | Agent Plugins 1.1.0 portable hooks(agy)와 Codex 0.175.0 Agent Plugins 훅 선언. Hermes 판(AP v1.0)에 훅을 싣는 경로가 생겼다 |

결함 판정 건수: **확인됨 2건**(B-2·B-5 낡음), **의심 3건**(B-1 깨짐, B-3·B-4 낡음). 기회 4건(B-6~B-9)은 결함이 아니다.
그 밖에 «결함 없음»을 확인한 항목은 §3 에 적었다.

## 2. 발견

### B-1 — 맨 `/review`·`/debug` 가 네이티브로 간다 · 깨짐 · 의심

- 근거
  - [commands](https://code.claude.com/docs/en/commands): `/review` 는 «Alias of `/code-review`», `/debug` 는 bundled skill
    («Enable debug logging … troubleshoot issues by reading the session debug log»).
  - CHANGELOG 2.1.223: «Changed `/review` to be an alias of `/code-review`».
  - [skills](https://code.claude.com/docs/en/skills) «How a skill gets its command name»: 플러그인 스킬은 `/plugin-name:skill-name` 이고,
    «The bare `/fancy` also invokes the skill **unless another command already uses that name**».
  - 따라서 Claude Code 에서 사용자가 `/review`·`/debug` 를 치면 네이티브 `/code-review`·`/debug` 가 돈다.
    킷 스킬은 `/hiway-kit:review`·`/hiway-kit:debug` 로만 호출된다. `/test` 는 네이티브 명령 목록에 없다.
- 킷 위치. 아래 문서들이 맨 이름을 진입점으로 안내한다.
  - `CLAUDE.md:66`(`/review`), `CLAUDE.md:68`(`/debug`)
  - `README.md:220`, `README.md:222`
  - `plugins/common/README.md:38`, `plugins/common/README.md:39`
  - `plugins/common/skills/auto-dev/SKILL.md:286`, `:290`(«코드 리뷰 먼저 (`/review`)»). 모델이 이 문장을 보고 맨 `/review` 를
    제안하면 사용자는 킷 리뷰가 아니라 네이티브 리뷰를 받는다.
  - `plugins/common/skills/review/SKILL.md:223-225`(예시가 맨 `/review`)
- 재현하지 못한 이유. 대화형 세션에서 `/review` 를 쳐서 어느 쪽이 도는지 보려면 모델 호출이 필요하고, `/debug` 는 세션 디버그
  로깅을 켠다. 이번에는 문서만 근거로 둔다. 원장 «코드 리뷰» 행은 «Claude Code 사용자에게는 네이티브가 우선»이라고 적지만,
  이름이 가려진다는 사실은 적지 않는다.
- 제안. 문서의 진입점을 `/hiway-kit:review`·`/hiway-kit:debug` 로 바꾸거나, Claude Code 에서는 맨 이름이 네이티브로 간다고 한 줄 적는다.
  스킬 이름 변경은 Codex 쪽 호출과 eval 계약에 닿으므로 별도로 결정한다. 확인 방법: 플러그인을 켠 대화형 세션에서
  `/` 메뉴에 맨 `review` 가 어느 출처로 표시되는지 본다(모델 호출 없음).

### B-2 — Codex `-c/--config` deprecated · 낡음 · 확인됨

- 근거: rust-v0.175.0 Chores «Deprecated `-c` and `--config` and restricted them to legacy configuration keys»,
  [PR #65357](https://github.com/openai/codex/pull/65357) «Reject unknown keys even without `--strict-config`».
- 재현(0.177.4, 빈 임시 `CODEX_HOME`, 모델 호출 없음):
  ```
  CODEX_HOME=<빈 임시 디렉토리> codex -c 'model_reasoning_effort="low"' mcp list  → rc 0  "No MCP servers configured yet."
  CODEX_HOME=<빈 임시 디렉토리> codex -c 'bogus_key_xyz="1"' mcp list            → rc 1  "Error: unknown configuration field `bogus_key_xyz` for -c/--config."
  codex --help  → "-c, --config <key=value>  Deprecated. Override a legacy configuration key."
  ```
- 킷 위치: `docs/harnesses.md:387` «A separate run takes `codex exec -m <model-id> -c 'model_reasoning_effort="<level>"'`».
  지금은 legacy 키라 동작한다. `codex exec --help` 에 effort 전용 플래그는 없다. deprecated 라는 표기와 대안(`config.toml`·
  `--profile`)을 덧붙이면 된다. 킷 코드(`plugins/`·`scripts/`)에는 `codex -c` 호출이 없다(`git grep` 0건).
- 같은 릴리스가 `codex cloud`·`codex apply` 를 제거했다. 킷 문서·코드에 사용처 0건이라 영향이 없다.

### B-3 — `check_skill_frontmatter.py` 근거 문장 · 낡음 · 의심

- 근거: [skills](https://code.claude.com/docs/en/skills) frontmatter 표. `effort` 는 «Effort level for the rest of the current turn».
  `model` 은 «Model for the turn when you run this skill with `/name` … When Claude runs the skill, the session keeps its model».
- 킷 위치: `scripts/check_skill_frontmatter.py:11`·`:14`(«세션 끝까지»), `:102`(실패 메시지 «세션 끝까지 덮어쓴다»).
  근거는 2026-09-27 실측(`[confirmed]`)이다. 그 뒤 호스트 동작이 바뀌었는지, 원래 측정이 한 턴짜리였는지는 이번에 가르지 못했다.
- 게이트 판정(스킬에 `model`·`effort` 금지)은 그대로 유효하다. 한 턴이라도 사용자 설정을 덮어쓰기 때문이다. 바꿀 것은 근거 서술과
  메시지뿐이다. 재측정 방법은 docstring 의 양성 대조와 같다. 같은 프롬프트로 스킬을 로드한 뒤 **다음 턴**의 effort 를 본다.

### B-4 — 원장 서술 어긋남 · 낡음 · 의심

| 원장 행 | 지금 사실 | 근거 |
| --- | --- | --- |
| 주기 실행/스케줄링 `/schedule (routines)` | 2.1.332 부터 «cloud scheduled task» 로 부른다. `/routines` 는 여전히 동작 | CHANGELOG 2.1.332 |
| 완료 직전 검증 습관 — «`verify` 스킬 관례(2.1.286)» | `/verify` 는 이제 **bundled skill** 이다(앱을 빌드·실행해 관찰). 원장의 «소비자가 프로젝트 `.claude/skills/verify` 를 직접 둬야 발동» 전제가 낡았다 | [commands](https://code.claude.com/docs/en/commands) `/verify` 행, CHANGELOG 2.1.312 |
| 코드 리뷰 `/code-review`(effort·`--fix`·`ultra`) | 2.1.328 부터 버그·CLAUDE.md 위반만 보고(Important/Pre-existing/Nit). 정리는 `/simplify`. 2.1.333~2.1.334 에 REVIEW.md 지원. 맨 `/review` 가 그 별칭(B-1) | CHANGELOG 2.1.328·2.1.333·2.1.334 |
| 대규모 병렬 오케스트레이션 | 2.1.345 에 `/workflows` 에서 실패·중단 워크플로 재개(`p`) 추가. opt-in 게이트는 그대로 | CHANGELOG 2.1.345 |

`/doctor prompt-audit`·`/skill-doctor` 는 아직 존재한다([commands](https://code.claude.com/docs/en/commands)). «주입 예산» 행은 유효하다.
2.1.335 의 `/claude-api harness-audit` 는 Claude API 앱 코드 대상이라 킷 스킬과 겹치지 않는다.

### B-5 — agy 1.5.30 재측정 · 낡음(버전 표기만) · 확인됨

```
agy plugin validate plugins/common   → rc 1
  "skills 17 · agents 0 · rules 0 · hooks 0 · mcpServers 0 · sidecars 0"
  "Invalid model tier" 15행, "trigger" 12행
  ⚠ hooks/hooks.json: never loaded: plugin hooks are read only from hooks.json at the plugin root
  ⚠ plugin.json: no version …
  · plugin.json: no logo …
  "Error: validation failed: 27 errors, 2 warnings"
```

- `docs/harnesses.md:209`(«On agy 1.5.21 … 15 invalid agent tiers and 12 plugin rules missing the required `trigger`»)과 결과가 같다.
  표기 버전만 1.5.30 으로 올리면 된다(`README.md:170-171`, `docs/harnesses.md:322`·`:487`·`:491` 같은 표기도 포함).
- `no version` 은 이미 `packaging/targets.json` 의 `version` 메모에 적혀 있다. `no logo` 와 `hooks/hooks.json never loaded` 는
  킷 문서에 없다. 킷은 Antigravity 에 훅을 의도적으로 싣지 않으므로 앞의 경고는 정상이다. 다만 경고가 «상시 참»이므로
  validate 결과를 읽는 문서가 이 경고를 예상치로 적어 두는 편이 좋다.
- [rules](https://antigravity.google/docs/rules) 문서는 지금도 «Every .md file inside rules/ must start with YAML frontmatter declaring
  a valid `trigger`»(camelCase `alwaysOn` 등은 «silently discards»), 파일당 **24,000 바이트** 절단, 상시 규칙 합계 **20,000 토큰**
  예산(초과 시 큰 파일부터 포인터로 강등)을 적는다. `packaging/targets.json:193` 의 «파일당 24 KB·합계 20,000 토큰»과 일치한다.
- [subagents](https://antigravity.google/docs/subagents) 의 `model` 값은 지금도 `inherit`·`flash`·`pro` 다. 킷의 `opus|sonnet|haiku` 가
  거부되는 원인(`packaging/targets.json` `_recognizedDirsNote`)은 그대로다. 스킬 `description` 상한은 1–1,024자다. 킷 최장은
  377자(`debug`)라 여유가 있다.

### B-6 — 새 모델 별칭 `fable` · 기회 · 확인됨

- 근거: [sub-agents](https://code.claude.com/docs/en/sub-agents) `model` 필드 «`sonnet`, `opus`, `haiku`, `fable`, a full model ID …, or
  `inherit`». [model-config](https://code.claude.com/docs/en/model-config) 별칭 표에 `fable`(가장 어렵고 오래 걸리는 작업)과 `best`
  (= `opus`, 2.1.321~)가 있다. 2.1.321 에서 Fable 5.2 가 기본 Fable 이 됐고, 2.1.293 에서 `haiku` 가 Anthropic API 에서 Haiku 5.5 로 바뀌었다.
- 킷이 새 별칭을 만나면(재현):
  ```
  # check_agent_frontmatter.check() 에 review-code.md 사본(model: fable)을 넣음
  → violations: []  rc 0          (값을 검사하지 않는다 — 거부·오판 없음)
  # model_resolve.resolve_pair(policy, tier='fable', effort='high', pins={'astra': …}, opt_in_codex=True)
  → {'omit': True, 'reason': 'The agent tier is outside the tier policy.'}   rc 0
  # 대조: tier='opus' → {'model': …, 'reasoning_effort': 'high', 'verified_by': 'spawn'}
  ```
  `fable` 에이전트가 생기면 Codex·Hermes 라우팅은 고정 사유로 생략되고 기본 모델로 돈다(fail-open). 지금 킷 에이전트는
  `fable` 을 쓰지 않으므로 결함은 아니다. `evals/run.py:478` 은 `model` 문자열을 그대로 넘기므로 별칭이 추가돼도 깨지지 않는다.
  `evals/policy.json` 에는 모델 값 열거가 없다.
- 제안. `fable` 등급을 킷 정책에 넣을지는 정하지 않는다(비용 등급 결정). 다만 `CLAUDE.md` «Model Selection» 표와
  `plugins/common/rules/agent-system.md:34` 의 «opus/sonnet/haiku» 서술 옆에 «`fable` 은 킷 정책 밖이고 라우팅은 생략된다»를
  한 줄 적어 두면, 기여자가 `fable` 을 넣었을 때 조용한 생략을 예상할 수 있다.
- 참고: Task 도구 기본 제공 모델 목록은 변하지 않았다([tools-reference](https://code.claude.com/docs/en/tools-reference) «Opus 4.7,
  Sonnet 4.6, Haiku 4.5, and earlier»). 원장 «계획 파일» 행의 2026-10-05 정정은 유효하다.

### B-7 — 훅 계약 추가분 · 기회 · 의심

깨지는 변경은 찾지 못했다(§3). 활용 후보는 아래와 같다.

| 변경 | 버전 | 킷과의 관계 |
| --- | --- | --- |
| `onFailure: "block"`(command·HTTP·mcp_tool) | 2.1.295·2.1.328 | `protect-sensitive.py` 는 «훅 자체 오류는 fail-open»이 설계다. 시간 초과·기동 실패 때 막으려면 이 필드를 쓰면 된다. 다만 fail-open 원칙과 부딪히므로 결정 사항이다 |
| Stop 연속 계속 상한 8회(그다음 block 무시) | [hooks](https://code.claude.com/docs/en/hooks) Stop 절 | `stop-validator.py` 는 자체 재시도 상한과 `stop_hook_active` 가드(`:745`)를 갖는다. 네이티브 상한은 이중 안전망일 뿐 충돌하지 않는다 |
| `"decision": "block"` 이 더 많은 경우에 유지됨 | 2.1.326 | 항상 block 을 찍는 훅은 새로 막기 시작할 수 있다. 킷 훅은 실패 때만 block 을 낸다(`stop-validator.py:250`). 다른 훅은 `decision` 을 쓰지 않고 exit 2 로 막는다. 영향 없음(읽기 판정) |
| Stop 입력에 `model`·`context_window.context_window_size` | 2.1.345 | 원장 «eval 측정 축» 행의 미흡수 잔여(실제 응답 모델 되읽기)를 훅 쪽에서 볼 수 있는 단서다. eval 러너는 `claude -p` 결과로 `resolved_models` 를 이미 기록하므로 우선순위는 낮다 |
| `Interrupt` 이벤트, `PreSkillShellCommand` 이벤트 | 2.1.335·2.1.332 | 지금 쓸 곳은 없다. `PreSkillShellCommand` 를 설정 파일에 적으면 2.1.331 이하에서 시작 대화상자가 뜬다(호환 주의) |
| `/status` 가 깨진 agent·skill 파일과 안 맞는 훅 matcher 를 나열 | 2.1.327 | 출시 전 수동 점검 절차에 넣을 만하다 |

### B-8 — 매니페스트 `network.hosts` · 기회 · 확인됨

```
claude plugin validate plugins/common --strict   (2.1.346)  → rc 0  "✔ Validation passed"
  "Hosts not read for: hooks (4), skills (17)"
  "Hosts not declared: list what these parts reach under \"network.hosts\" in plugin.json"
```

[plugins-reference](https://code.claude.com/docs/en/plugins-reference): `network` 은 플러그인이 닿는 호스트를 적는 필드다. 허용·차단은
하지 않으며 v2.1.328 이상이 필요하다. 킷 훅은 네트워크에 닿지 않는다(auto-format 은 `npx` 를 금지한다). 웹 조사 스킬은 사용자 도구를
쓴다. 선언 여부는 디렉토리 심사 문구와 함께 결정하면 된다. `--strict` 를 막지 않으므로 지금 결함은 아니다.

같은 기간 매니페스트 변경 중 킷과 관계없는 것: `optionalDependencies`(2.1.331), `bin/` 경고(2.1.336, 킷에 `bin/` 없음),
`plugin.json` 표시 필드 오류 시 로드 허용(2.1.326), 프런트매터 64 KB 초과 시 미로드(2.1.340, 킷 최대치와 거리가 멀다).

### B-9 — Agent Plugins 1.1.0 portable hooks · 기회 · 의심

- [build-plugins](https://antigravity.google/docs/build-plugins): Agent Plugins 1.0.0 은 agy CLI v1.5.9+, 1.1.0 은 `<plugin-root>/hooks.json`
  (`https://agent-plugins.org/schemas/1.1.0/hooks.schema.json`, `${PLUGIN_ROOT}` 확장)을 더한다.
- Codex rust-v0.175.0: «Agent Plugins can now declare hooks in `plugin.json` using the existing hook approval flow»(#65316).
- 킷의 Hermes 판 정책은 AP **1.0.0** 스키마를 쓴다(`packaging/targets.json:242`). 그래서 Hermes 판에는 훅이 없다. 1.1.0 으로 올리면 훅을
  싣는 이식 경로가 생긴다. 다만 Hermes 쪽 1.1.0 지원은 확인하지 않았다(`hermes_agent_plugins_352b249.txt` 오라클은 1.0.0 기준).
  Hermes 판 통합(활성 계획 `2026-11-25-hermes-unify`)과 함께 `watch` 로 둔다.

## 3. 결함 없음을 확인한 것

| 항목 | 확인 방법 | 결과 |
| --- | --- | --- |
| 플러그인 매니페스트·훅 exec form(2.1.346) | `claude plugin validate plugins/common --strict` | rc 0, 훅 5종·스킬 17·에이전트 15 인식(위 B-8 발췌) |
| 서브에이전트 frontmatter 키 | [sub-agents](https://code.claude.com/docs/en/sub-agents) 필드 목록 | `model`·`effort`·`maxTurns`·`isolation`·`tools`·`disallowedTools` 모두 지원. 새 키 `autoCompactWindow`(2.1.296)는 선택 |
| 스킬 frontmatter 키·description 절단 | [skills](https://code.claude.com/docs/en/skills) 표, 로컬 측정 | `disable-model-invocation`·`metadata` 지원. `description`+`when_to_use` 1,536자 절단. 킷 최장 377자(`debug`). `when_to_use` 미사용 |
| Stop 훅 `decision` 형식 | [hooks](https://code.claude.com/docs/en/hooks) | `{"decision":"block","reason":…}` 유지, `stop_hook_active` 유지 |
| 훅 timeout | hooks 문서, `plugins/common/hooks/hooks.json` | 킷은 모든 훅에 명시값(10·10·30·120). command 기본값 600초 변화와 무관 |
| `../` 로 플러그인 밖을 가리키는 훅(2.1.335 클라우드 실패) | `grep '\.\./' hooks.json hooks-codex.json` | 0건 |
| Codex 설치(0.177.4) | 빈 임시 `CODEX_HOME` 에 `codex plugin marketplace add <워킹트리>` → `codex plugin add hiway-kit@hiway-kit-marketplace` | 둘 다 rc 0, `installed, enabled 5.10.0`, 캐시에 스킬 `SKILL.md` 17개, 스킬별 openai.yaml 17개, `plugins/common/hooks/hooks-codex.json` 사본 |
| Codex 프로필 | `codex --help` | `-p, --profile` = «Layer $CODEX_HOME/<name>.config.toml». `docs/control-loop-transport.md:229` 와 일치 |
| Codex 계열 slug | rust-v0.177.3 «GPT-6.3 Astra is now the default» | `model_tiers.json` 의 `slug_pattern` 이 `gpt-6.3-astra` 형식을 받는다 |
| Antigravity rules `trigger`·크기 상한 | rules 문서 | 1.5.21 때 기록과 같음(B-5) |

세션 실측이 필요한 것(이번에 하지 않음): Codex 0.177.4 세션에서 스킬 목록·SessionStart 주입이 실제로 뜨는지(모델 호출 필요).
설치 단계까지만 확인했다.

## 4. Native Watch 리포트 (2026-12-14)

- 흡수 후보: 완료 직전 검증 습관 — bundled `/verify`(앱 실행 관찰형). DoD 게이트(명령 출력)를 대체하지 않고 보완한다. `watch` 유지
- 호환성 경고: 코드 리뷰 — 맨 `/review` 는 네이티브 `/code-review` 의 별칭이다(B-1). `/debug` 도 같다
- 호환성 경고: Codex `-c` deprecated(B-2)
- 대조표 누락: 새 모델 별칭 `fable` 과 킷 tier 정책의 관계(B-6). Agent Plugins 1.1.0 훅(B-9)
- 변경 없음: 대조표 38행 중 위 5행(코드 리뷰·스케줄링·verify·워크플로·다중 하네스)을 뺀 33행 확인(상태 변경 없음)

## 5. 원장 갱신 제안 (diff — 적용하지 않음)

```diff
--- a/docs/native-absorption.md
+++ b/docs/native-absorption.md
@@ frontmatter
-as_of: 2026-10-05
+as_of: 2026-12-14
@@ 코드 리뷰 행 (근거 칸 끝에 덧붙임)
-… Claude Code 사용자에게는 네이티브가 우선 |
+… Claude Code 사용자에게는 네이티브가 우선 **2026-12-14 갱신**: 맨 `/review` 는 2.1.223 부터 네이티브 `/code-review` 의 별칭이고, 플러그인 스킬의 맨 이름은 다른 명령이 쓰면 가려진다(docs/en/skills «How a skill gets its command name»). Claude Code 에서 킷 리뷰는 `/hiway-kit:review` 로만 호출된다. `/debug` 도 bundled skill 이라 같다. 2.1.328 부터 `/code-review` 는 버그·CLAUDE.md 위반만 보고하고 REVIEW.md 를 따른다(2.1.333~) |
@@ 주기 실행/스케줄링 행
-| 주기 실행/스케줄링 | `/schedule` (routines) | `native-adopted` | …
+| 주기 실행/스케줄링 | `/schedule` (cloud scheduled task — 2.1.332 에 명칭 변경, `/routines` 호환) | `native-adopted` | …
@@ 완료 직전 검증 습관 행 (근거 칸 끝에 덧붙임)
+ **2026-12-14 갱신**: `/verify` 는 이제 bundled skill 이다(앱을 빌드·실행해 관찰, docs/en/commands). 소비자가 프로젝트 스킬을 둘 필요가 없어졌다. 명령 출력 게이트(`verify-done.sh`)를 대체하지 않는 보완 관계는 그대로
@@ 대규모 병렬 오케스트레이션 행 (근거 칸 끝에 덧붙임)
+ 2026-12-14: 2.1.345 에서 `/workflows` 가 실패·중단 워크플로 재개를 지원한다. opt-in 게이트 불변
@@ 다중 하네스 패키지 배포 행 (근거 칸 끝에 덧붙임)
+ **2026-12-14 재측정(codex 0.177.4·agy 1.5.30)**: Codex 빈 홈 설치 rc 0, 스킬 17. agy validate 결과는 1.5.21 과 같다(tier 15·trigger 12). Agent Plugins 1.1.0 이 portable `hooks.json` 을 더했고(agy 문서), Codex 0.175.0 이 Agent Plugins 훅 선언을 받는다 — Hermes 판(AP 1.0.0)에 훅을 싣는 경로 후보, `watch`
@@ 대조표 끝에 행 추가
+| 에이전트 모델 등급 (`model: opus\|sonnet\|haiku`, `tools/model_tiers.json`) | 별칭 `fable`·`best`(docs/en/model-config) | `watch` | 2026-12-14: 서브에이전트 `model` 이 `fable` 을 받는다(docs/en/sub-agents). 킷 게이트는 값을 검사하지 않아 거부하지 않고, `model_route.py` 는 «outside the tier policy» 로 생략한다(fail-open). 킷은 `fable` 등급을 정의하지 않는다 — 비용 등급 결정이 생기면 재검토 |
+| 훅 실패 시 차단 (`protect-sensitive.py` 의 fail-open) | 훅 `onFailure: "block"`(2.1.295·2.1.328) | `decide` | 2026-12-14: 시간 초과·기동 실패를 차단으로 바꾸는 네이티브 필드. 킷의 «훅 자체 오류는 fail-open» 원칙과 충돌하므로 방침 결정 전에는 배포물을 바꾸지 않는다 |
+| 매니페스트 `network.hosts` | `claude plugin validate` 호스트 목록(2.1.328) | `watch` | 2026-12-14: `--strict` 를 막지 않는 안내. 킷 훅은 네트워크에 닿지 않는다 |
@@ 전수 검토 기록 (맨 위에 추가)
+| 2026-12-14 | release-1214 트랙 B (/native-watch 절차, 기준 c05c112) | Claude Code 2.1.290~2.1.346·Codex 0.173~0.177.4·agy 1.5.30 대조(`docs/specs/2026-12-14-release-audit/B-native-watch.md`). 갱신 5행(코드 리뷰·스케줄링·verify·워크플로·다중 하네스), 신규 3행(모델 등급 `fable`, `onFailure` 차단 `decide`, `network.hosts`). 상태 변경 없음 |
```

원장 밖에서 고칠 곳은 B-1(`CLAUDE.md:66,68`, `README.md:220,222`, `plugins/common/README.md:38-39`, `auto-dev/SKILL.md:286,290`,
`review/SKILL.md:223-225`), B-2(`docs/harnesses.md:387`), B-3(`scripts/check_skill_frontmatter.py:11,14,102`), B-5(agy 버전 표기)다.
배포물(`plugins/`)을 바꾸는 항목은 버전 범프 대상이다.
