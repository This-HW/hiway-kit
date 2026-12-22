---
status: current
as_of: 2026-12-14
---

# 트랙 G2: 트랙 G의 «의심·미확인» D-1~D-4 격리 실측 판정

- 기준 커밋: `c05c112`(5.10.0 후보). 측정과 읽기만 했고, 레포의 정본과 생성물은 고치지 않았다(이 보고서만 추가했다).
- 입력: 트랙 G 보고서 `G-harness-editions.md`(다른 워크트리, 읽기 전용)의 D-1~D-4.
- 도구: codex-cli **0.177.4**, agy **1.5.30**. Cursor는 실행하지 않았다(설치본 없음, 브리프 지시).
- 표기: **확인됨**은 재현 명령, rc, 출력 발췌가 있다는 뜻이다. **문서 확인**은 공식 문서나 벤더 changelog 원문이 근거이고 런타임은 재지 않았다는 뜻이다. **의심**은 읽기만으로 추정했다는 뜻이다. **미확인**은 측정 수단이 없었다는 뜻이다.
- 경로 표기: `$SCRATCH`는 세션 스크래치 디렉토리, `<wt>`는 이 워크트리, `$CODEX_HOME`은 실측마다 새로 만든 빈 디렉토리다. 로컬 절대경로는 적지 않았다.

## 판정 요약

| ID | 트랙 G 판정 | G2 판정 | 한 줄 |
| --- | --- | --- | --- |
| D-3 | 미확인 | **기각(현행 배포는 정상) + 새 결함 2건 확인됨** | 0.177.4는 `.codex-plugin/plugin.json`을 읽는다. 루트 `plugin.json`은 `$schema`가 agent-plugins.org일 때만 1차로 읽히고, 킷 루트(antigravity `$schema`)는 무시된다. 훅은 `hooks-codex.json` 2개가 untrusted 상태로 등록된다. 다만 `.codex-plugin`이 없으면 Codex는 `.claude-plugin`으로 떨어지고, Claude 전용 `hooks/hooks.json`의 훅 5개를 등록한다(D-3a). 문서는 이 선택 규칙을 적지 않는다(D-3b) |
| D-2 | 의심 | **문서 확인** | Antigravity 공식 문서와 changelog에 따르면 `AGENTS.md`·`GEMINI.md`도 파일당 24,000B에서 잘린다. `ENTRYPOINT_SOFT_CAP = 24576`보다 576B 작다. 현재 여유는 AGENTS 5,612B, GEMINI 5,706B다. 20,000토큰 합산 예산은 export가 전혀 보지 않는다(의심) |
| D-4 | 의심 | **문서 확인(런타임 미확인)** | 공식 스킬 frontmatter는 `name`·`description`·`disable-slash-command` 세 개뿐이다. 모델에게서 스킬을 숨기는 필드는 없다. `disable-slash-command`는 반대 방향(모델에는 노출, `/`에서만 숨김)이다. validate는 판정 근거가 되지 않는다. 런타임 확인 절차는 §D-4에 적었다 |
| D-1 | 의심 | **문서 확인(런타임 미확인)** | 매니페스트에 경로가 없는 컴포넌트는 폴더 탐색으로 로드된다. 대상은 `rules/` `.md`와 `agents/` `.md`다. 킷 에이전트는 Cursor agents 형식(`name`·`description` frontmatter)을 충족한다. `docs/harnesses.md:221,223-224`와 targets.json `_componentFieldsReason`은 틀린 서술이다 |

건수: **확인됨 2**(D-3a, D-3b), **문서 확인 3**(D-1, D-2, D-4), **의심 2**(D-2b 토큰 예산, D-3c kit_root `local` 정렬), **기각 1**(D-3 원래 우려였던 «현 배포가 루트 매니페스트로 잘못 읽힌다»).

---

## D-3. Codex 0.177.4가 어느 매니페스트를 읽는가

### 격리 확인(측정 전제)

`CODEX_HOME=$(mktemp -d)`만으로는 Codex가 실제 `~/.codex`를 안 건드린다는 증거가 되지 않는다. 그래서 모든 `codex` 호출을 macOS `sandbox-exec`로 감싸 `~/.codex` 하위의 읽기와 쓰기를 모두 거부했다.

```
(version 1)(allow default)(deny file-read* file-write* (subpath "$HOME/.codex"))
```

- 양성 대조: `sandbox-exec -f deny-codex.sb ls ~/.codex` → rc 1, `Operation not permitted`. 거부가 실제로 걸린다.
- 이 상태에서 아래 Codex 명령은 전부 rc 0으로 끝났다. 따라서 Codex는 `$CODEX_HOME`만 썼고 `~/.codex`가 필요하지 않았다. 생성물은 `$CODEX_HOME/{config.toml,plugins/cache/…,.tmp,tmp}`에만 생겼다.
- 로그인과 모델 호출은 없었다. 관측 수단은 `codex plugin …`, `codex debug prompt-input`(모델에 보낼 입력을 렌더만 한다), `codex app-server` stdio JSON-RPC(`initialize` → `hooks/list`·`plugin/read`·`skills/list`·`plugin/installed`)다. 메서드 이름은 `codex app-server generate-json-schema`의 출력에서 확인했다.
- 격리의 한계: Codex는 `$HOME/.agents/skills`(사용자 공용 스킬 루트, `r0`)를 `CODEX_HOME`과 무관하게 읽었다(prompt-input의 skill roots). 쓰기는 없었다.

### 1) 현행 트리 그대로 설치(c05c112)

```sh
X() { sandbox-exec -f deny-codex.sb codex "$@"; }
X plugin marketplace add <wt>            # rc 0  "Added marketplace `hiway-kit-marketplace`"
X plugin list                            # rc 0
#   Marketplace `hiway-kit-marketplace`
#   <wt>/.agents/plugins/marketplace.json
#   PLUGIN                           STATUS         VERSION  SOURCE
#   hiway-kit@hiway-kit-marketplace  not installed           <wt>/plugins/common
X plugin add hiway-kit@hiway-kit-marketplace   # rc 0
#   Installed plugin root: $CODEX_HOME/plugins/cache/hiway-kit-marketplace/hiway-kit/5.10.0
X plugin list                            # → installed, enabled  5.10.0
```

app-server 관측(`plugin/read`, `hooks/list`, `skills/list`):

| 항목 | 값 | 출처 판정 |
| --- | --- | --- |
| name / version | `hiway-kit` / `5.10.0` | 루트 `plugin.json`에는 `version`이 없다 → 루트가 아니다 |
| `interface` | `displayName: hiway-kit`, `shortDescription: Coding agent discipline kit`, `capabilities`, `logo`·`composerIcon`, 약관·개인정보 URL | `.codex-plugin/plugin.json`에만 있는 필드다 |
| 스킬 | `plugin/read` 17, `skills/list` 17(errors `[]`) | 전량 로드 |
| 모델 노출 스킬 | `debug prompt-input`의 `<skills_instructions>`에 `hiway-kit:*` **14개**. `harness-export`·`skill-forge`·`using-hiway-kit`는 없다 | `openai.yaml` `allow_implicit_invocation: false`가 지켜진다 |
| 훅 | `hooks/list` 2건: `postToolUse`(auto-format, timeout 30, `additionalContextLimit: null`)와 `sessionStart`(`session-start.py --portable-only`, timeout 10, `additionalContextLimit: 0`). `sourcePath` = `…/5.10.0/hooks/hooks-codex.json`, `source: plugin`, `enabled: true`, **`trustStatus: untrusted`**. warnings·errors `[]` | `hooks-codex.json` 등록 확인. `${CLAUDE_PLUGIN_ROOT}`는 캐시 절대경로로 치환된다 |

→ **트랙 G D-3의 우려(루트 `plugin.json`이 1차 매니페스트로 잡혀 Codex 판이 깨진다)는 0.177.4에서 기각한다.**

### 2) 판별 실험: 어느 매니페스트가 이기는가

`<wt>`의 `plugins/common`(evals 제외)과 `.agents/plugins/marketplace.json`을 `$SCRATCH/var*`에 복사했다. 매니페스트마다 버전과 표시 이름을 다르게 심었다. `.codex-plugin` = `2.0.0`/`FROM-CODEX-PLUGIN`, `.claude-plugin` = `3.0.0`, 루트 = `1.0.0`, 루트 `extensions.com.openai.interface.displayName` = `FROM-ROOT-EXT`, `.cursor-plugin` = 원래 값 `5.10.0`이다. 변형마다 새 `$CODEX_HOME`을 만들고 add → list → app-server 순으로 관측했다(전부 rc 0).

| 변형 | 남긴 매니페스트 | 루트 `$schema` | 읽힌 버전 | displayName | 등록된 훅 |
| --- | --- | --- | --- | --- | --- |
| A | 4종 전부(루트는 현행) | antigravity | 2.0.0 | FROM-CODEX-PLUGIN | hooks-codex.json 2 |
| B | 4종 + 루트 version | antigravity | 2.0.0 | FROM-CODEX-PLUGIN | hooks-codex.json 2 |
| C | B + 루트 `extensions.com.openai`(interface) | antigravity | 2.0.0 | FROM-CODEX-PLUGIN | hooks-codex.json 2 |
| D | C + 루트 ext `hooks: ./hooks/hooks-codex.json` | antigravity | 2.0.0 | FROM-CODEX-PLUGIN | hooks-codex.json 2 |
| E | D에서 `.codex-plugin` 삭제 | antigravity | **3.0.0** | (없음) | **hooks.json 5**(preToolUse, postToolUse, sessionStart×2, stop) |
| F | B에서 `.codex-plugin` 삭제 | antigravity | 3.0.0 | (없음) | hooks.json 5 |
| G | C에서 `.codex-plugin` 삭제 | antigravity | 3.0.0 | (없음) | hooks.json 5 |
| H | E에서 `.claude-plugin`도 삭제 | antigravity | **5.10.0**(`.cursor-plugin`) | (없음) | hooks.json 5 |
| I | F에서 `.claude-plugin`도 삭제 | antigravity | 5.10.0 | (없음) | hooks.json 5 |
| J | H에서 `.cursor-plugin`도 삭제(루트만) | antigravity | **`local`**(캐시 디렉토리도 `…/hiway-kit/local`) | (없음) | hooks.json 5. 루트 ext의 hooks 지정은 무시됐다 |
| K | I에서 `.cursor-plugin`도 삭제(루트만) | antigravity | local | (없음) | hooks.json 5 |
| L | J + 루트 `$schema`를 AP로 | **agent-plugins.org** | **1.0.0** | **FROM-ROOT-EXT** | hooks-codex.json 2(루트 ext가 지정) |
| M | D + 루트 `$schema`를 AP로(4종 전부) | agent-plugins.org | 1.0.0 | FROM-ROOT-EXT | hooks-codex.json 2 |
| N | B + 루트 `$schema`를 AP로(ext 없음) | agent-plugins.org | 1.0.0 | FROM-CODEX-PLUGIN | **0** |
| O | C + 루트 `$schema`를 AP로(ext에 hooks 없음) | agent-plugins.org | 1.0.0 | FROM-ROOT-EXT | **0** |

AP `$schema` URL `https://agent-plugins.org/schemas/1.0.0/plugin.schema.json`은 developers.openai.com/codex/plugins/build 페이지 HTML에서 추출했다(4회 등장).

판독(관측한 것만):

1. 루트 `plugin.json`은 **`$schema`가 AP URL일 때만** 매니페스트로 인정된다(L·M·N·O). 킷 루트처럼 antigravity `$schema`면 다른 매니페스트가 하나도 없어도 무시된다(J·K: version `local`, ext 무시).
2. AP 루트가 있으면 루트가 이긴다. 루트에 `extensions.com.openai`가 있으면 interface도 루트에서 온다(M). 없으면 interface는 `.codex-plugin`에서 보충된다(N). 공식 문서의 «`.codex-plugin`은 compatibility fallback»과 맞는다.
3. AP 루트가 없을 때의 우선순위는 **`.codex-plugin` > `.claude-plugin` > `.cursor-plugin`**(A~I)이다. 문서는 «OpenAI also accepts legacy and Claude-compatible manifests»라고만 쓰고 Cursor 매니페스트는 언급하지 않는다.
4. 훅: 호환 매니페스트(`.claude-plugin`·`.cursor-plugin`·없음)가 선택되고 그 안에 Codex 훅 지정이 없으면 Codex는 **`hooks/hooks.json`을 기본 탐색**한다(E~K). 문서 문구 «Codex discovers hooks/hooks.json by default when the selected OpenAI extension or compatibility manifest doesn't define hooks»와 일치한다. `.cursor-plugin`의 빈 인라인 `hooks`(`{"hooks":{},"version":1}`)는 이 기본 탐색을 막지 못했다(H·I). 반면 **AP 루트가 선택되고 hooks 지정이 없으면 훅은 0개**였다(N·O). 이 부분은 문서 문구와 다르다.

### 0.172.0 시절 문서 서술과 달라진 점·맞는 점(파일:줄)

| 위치 | 문서 서술 | 0.177.4 관측 | 판정 |
| --- | --- | --- | --- |
| `docs/harnesses.md:94-107` | 로컬·GitHub marketplace add → `plugin add` → `plugin list` → remove (measured 0.160.1) | 로컬 경로 add·add·list 모두 rc 0, 마켓 이름 `hiway-kit-marketplace` 동일. GitHub 소스와 remove는 이번에 재지 않았다 | 맞음(측정 버전 표기만 낡음) |
| `docs/harnesses.md:103` | `codex plugin list # shows hiway-kit@hiway-kit-marketplace` | 표 형식이다. `hiway-kit@hiway-kit-marketplace  installed, enabled  5.10.0  <source>` | 맞음 |
| `docs/harnesses.md:110-111` | `.agents/plugins/marketplace.json`과 legacy `.claude-plugin/marketplace.json`을 읽는다 | `plugin list`가 `.agents/plugins/marketplace.json`을 보고했다. legacy 경로는 재지 않았다 | 앞 절반만 확인 |
| `docs/harnesses.md:113-115` | SessionStart `additionalContextLimit: 0`, 그 밖은 2,500토큰에서 자른다. 훅 신뢰는 handler-config 해시 단위다 | `hooks/list`: sessionStart `additionalContextLimit: 0`, postToolUse `null`. 스키마 설명에 «`null` uses 2,500 approximate tokens». `currentHash`는 훅마다 `sha256:…/sha256:…` 두 겹이다 | 맞음 |
| `docs/harnesses.md:153-165` | 설치·발견·신뢰·활성·실행은 별개 상태 | 설치 직후 `enabled: true`, `trustStatus: untrusted` | 맞음 |
| `docs/harnesses.md:82-170` 전체 | 매니페스트 선택 규칙을 서술하지 않음 | 위 판독 1~4 | **누락(D-3b)** |
| `plugins/common/skills/plan-task/references/task-tools-fallback.md:20,33-45` | ④ `${CODEX_HOME:-$HOME/.codex}/plugins/cache/*/hiway-kit/*/` | 실제 설치 경로는 `$CODEX_HOME/plugins/cache/hiway-kit-marketplace/hiway-kit/5.10.0`이다. `env -i HOME=<빈 디렉토리> CODEX_HOME=$CODEX_HOME bash -c '. kr.sh; kit_root'` → rc 0, 그 경로. `CODEX_HOME`을 비우면 rc 1과 안내 문구 | 맞음 |
| `README.md:163` | codex 0.159.3 measured 2026-10-05 | 결론(스킬 전량, 훅 2종은 trust 필요)은 0.177.4에서도 같다 | 맞음(버전만 낡음, 트랙 G D-6과 같음) |

### 새 결함

**D-3a [확인됨, 중]: `.codex-plugin/plugin.json`이 빠지면 Codex가 Claude 전용 훅 5개를 조용히 등록한다.**
재현: 변형 F(`.codex-plugin`만 삭제) → `plugin add` rc 0, `hooks/list` → `sourcePath …/hooks/hooks.json`, 이벤트 preToolUse·postToolUse·sessionStart×2·stop. 즉 `protect-sensitive`·`stop-validator`·`session-check`·전체 주입 `session-start`(`--portable-only` 없음)가 잡힌다. Codex 문서(`README.md:372` "Codex does not register this hook")와 반대 상태가 된다. 지금 배포 트리에는 `.codex-plugin`이 있고 `build-targets.py --check`(verify-done §14)가 그 존재와 내용을 지키므로 **현재는 발현되지 않는다.** 발현 조건은 «`.codex-plugin` 없이 `plugins/common`이 Codex에 설치될 때»다(생성물 누락, 수동 패키징, 다른 판 빌더). trust 전에는 실행되지 않지만, 사용자가 한 번 trust하면 실행된다.

**D-3b [확인됨, 하]: Codex 매니페스트 선택 규칙이 문서에 없다.** `docs/harnesses.md` §Codex는 루트 `plugin.json`(Antigravity)이 Codex에서 무시되는 이유(`$schema`)와 overlay 우선순위를 적지 않는다. 트랙 G가 공식 문서만 보고 D-3을 «미확인 중»으로 올린 원인이 이것이다.

**D-3c [의심, 하]: `kit_root`의 `sort -V`가 `local` 버전 디렉토리를 숫자 버전보다 뒤로 정렬한다.** 재현(합성): `$CODEX_HOME/plugins/cache/m/hiway-kit/{5.9.1,5.10.0,local}/tools`를 만들고 `kit_root`를 돌리면 `…/local`이 나온다. Codex는 version 없는 매니페스트를 `local`로 캐시한다(J·K 관측). 그러나 배포 매니페스트에는 항상 version이 있어서 실사용 경로에서는 재현하지 못했다. 그래서 의심으로 둔다.

### 고칠 곳(D-3)

1. `docs/harnesses.md` §Codex(`:110` 근처)에 한 문단을 넣는다. 내용: «codex 0.177.4 실측. 루트 `plugin.json`은 `$schema`가 Agent Plugins URL일 때만 매니페스트로 쓰인다. 킷의 루트는 Antigravity용이라 Codex가 무시하고, `.codex-plugin/plugin.json` → `.claude-plugin` → `.cursor-plugin` 순으로 고른다. `.codex-plugin`이 없으면 Claude Code용 `hooks/hooks.json`이 등록되니 그 파일을 빼지 않는다.» 측정 버전 표기(`:94` 0.160.1, README `:163` 0.159.3)도 갱신한다.
2. 루트를 AP 매니페스트로 옮기는 안(트랙 G §5 Codex-2의 두 번째 선택지)은 **채택하지 않는 것이 맞다.** `packaging/targets.json:257` `_failClosedInvariant`와 `docs/harnesses.md:300-304`는 main 트리의 루트 `$schema`가 AP가 **아니어야** Hermes 무참조 설치가 `manifest_invalid`로 막힌다고 규정한다. AP 루트로 옮기면 그 불변식이 깨진다. 게다가 AP 루트에서 `extensions.com.openai.hooks`를 빠뜨리면 훅이 0개가 된다(N·O). `.codex-plugin`을 유지한다는 결정을 targets.json codex 항목에 근거와 함께 기록하는 정도면 된다.
3. D-3a 방어(선택): `build-targets.py --check`나 `verify-done`에 «Codex가 설치될 수 있는 트리에는 `.codex-plugin/plugin.json`이 있고 `hooks` 키가 `hooks-codex.json`을 가리킨다»는 단언을 넣는다. 지금은 드리프트 검사가 간접적으로만 보장한다.
4. (관측 메모, 결함 아님) 비로그인 `debug prompt-input`의 skill 목록은 이름과 경로만 있고 description이 없었다. 로그인된 세션에서도 그런지는 재지 않았다. 스킬 자동 선택 품질에 영향이 있을 수 있어 다음 Codex 실측 때 확인할 항목으로 남긴다.

---

## D-2. `ENTRYPOINT_SOFT_CAP`(24576) 대 Antigravity 절단 한계

### 근거

- **공식 문서**(antigravity.google/docs/rules, 2026-12-14 열람): «**24 KB (24,000 bytes) per-file limit**: Antigravity truncates any single rule file that exceeds 24,000 bytes (after expanding @[label](path) includes).» «**20,000-token aggregate rules budget**: All active global and always_on rules share a 20,000-token budget … If the total exceeds 20,000 tokens, Antigravity automatically demotes the largest rule files from inline text to lightweight pointers.» 같은 페이지는 «AGENTS.md and GEMINI.md … keeps it continuously active (always_on)»라고 쓴다. 즉 두 파일은 규칙 파일이고 always_on이다.
- **`agy changelog`**(로컬 1.5.30 바이너리, rc 0):
  - 1.5.8: «Fixed `/learn` repeatedly appending to rule files such as `GEMINI.md` or `AGENTS.md` until they grew past the rule size limit, after which their endings were silently cut off on every turn.» 파일당 한계가 `AGENTS.md`·`GEMINI.md`에도 걸리고, **끝부분이** 잘린다는 벤더 기록이다.
  - 1.2.7: «giving user and workspace rules a dedicated 20,000-token budget (cutting oversized rules on newline boundaries and listing over-budget rules by path and description)».
  - 1.4.1: validate가 «content cut to fit the 24 KB limit»를 경고한다(트랙 G §4 C2에서 재현됨).
  - 1.5.23: `AGENTS.md`·`GEMINI.md`의 optional frontmatter `description`을 «when large rule sets exceed the rules budget and are listed as pointers»에 쓴다.
- `agy --help`에는 크기 관련 옵션이 없다.
- 코드: `plugins/common/tools/export_harness.py:533` `ENTRYPOINT_SOFT_CAP = 24576`. `:531` 주석은 «다른 하네스의 상한은 측정하지 않았다»이고, `:555` 경고 문구는 Codex 32 KiB만 언급한다. `scripts/verify-done.sh:635-644`(§15)가 이 상수를 읽는다.

### 측정(c05c112)

| 파일 | 바이트 | 문자 | 24,000B까지 여유 | 24,576B까지 여유 |
| --- | --- | --- | --- | --- |
| `AGENTS.md` | 18,388 | 11,100 | 5,612B (23.4%) | 6,188B |
| `GEMINI.md` | 18,294 | 11,036 | 5,706B | 6,282B |

(`wc -c`와 `/usr/bin/python3 -I`로 len(encode)·len을 쟀다.)

### 판정

- **D-2 [문서 확인, 하]**: 24,001~24,576B 구간의 진입점은 export가 경고하지 않는데 Antigravity에서는 끝부분이 잘린다. export는 킷 블록을 파일 끝에 붙이므로 잘리는 쪽은 킷 블록이다. 런타임 절단은 재지 않았다(agy 세션 실행 필요). 오늘 생성되는 진입점은 양쪽 기준 모두에서 여유가 있다.
- **D-2b [의심, 하]**: 20,000토큰 합산 예산은 export가 전혀 보지 않는다. Antigravity는 `AGENTS.md`와 `GEMINI.md`를 **둘 다** always_on으로 읽는다(`docs/harnesses.md:205-207`, 2026-10-05 실측). 그래서 킷 블록 두 벌(36,682B, 22,136자, 대부분 한국어)이 소비자 자신의 규칙과 함께 예산을 쓴다. Gemini 토크나이저로 세지 않았으므로 초과 여부는 모른다. 초과하면 «가장 큰 파일이 포인터로 강등»된다(잘림이 아니라 본문 미주입).

### 고칠 곳(D-2)

1. `export_harness.py:533` → `ENTRYPOINT_SOFT_CAP = 24000`(또는 그 이하). 문서에 측정된 가장 작은 하네스 한계에 맞춘다.
2. `:525-532` 주석의 «다른 하네스의 상한은 측정하지 않았다»를 고친다. Antigravity 24,000B 파일당(공식 문서, agy changelog 1.5.8), Codex 32 KiB 병합 총량을 함께 적는다.
3. `:554-558` 경고 문구에 Antigravity 파일당 24,000B를 추가하고, «블록은 파일 끝에 붙으므로 먼저 잘린다»를 명시한다.
4. (선택) `/harness-export` SKILL.md의 Antigravity 이중 로드 서술 옆에 20,000토큰 합산 예산과 강등 동작을 한 줄 적는다. 실측 전에는 경고를 추가하지 않는다(`warning-signal.md` §탐지할 수 없는 것).

---

## D-4. Antigravity가 `disable-model-invocation: true` 스킬을 자동 노출하는가

### 근거

- **공식 문서**(antigravity.google/docs/skills, 2026-12-14 열람)의 «Frontmatter fields» 표는 세 필드만 나열한다. `name`(No), `description`(Yes), `disable-slash-command`(No): «When set to true, hides the skill from the / slash command menu and disables /<skill-name> invocation **while keeping the skill discoverable and usable by the agent automatically**.» 그리고 «Discovery: when a conversation starts, the agent sees a list of available skills with their names and descriptions.» 모델에게서 스킬을 숨기는 필드는 문서에 없다. 있는 필드는 정반대 방향이다.
- **`agy changelog`**에 `disable-model-invocation`, `model-invocation`, `implicit` 문자열은 0건이다(grep). 관련 항목은 1.1.12 `disable-slash-command` 추가뿐이다.
- **`agy plugin validate --json plugins/common`**(agy 1.5.30): rc 1, stderr `Error: validation failed: 27 errors, 2 warnings`. 출력 키는 `dir, manifest, name, agentPluginsSpec(false), components{agents 0, hooks 0, mcpServers 0, rules 0, sidecars 0, skills 17}, findings`다. findings 전체에서 `harness-export`·`skill-forge`·`using-hiway-kit`·`invocation`·`implicit` 등장은 0건이다. validate는 스킬을 개별로 나열하지 않고 모르는 frontmatter 키를 보고하지 않는다(트랙 G §4 C3 양성 대조). 따라서 validate로는 판정할 수 없다.

### 판정

**문서 확인(런타임 미확인), 중.** 공식 문서 기준으로 Antigravity에는 dmi에 대응하는 필드가 없다. 문서가 설명하는 기본 동작은 «모든 스킬의 이름·설명이 대화 시작 시 모델에 보인다»다. 따라서 `harness-export`(소비자의 `AGENTS.md`·`GEMINI.md`에 **쓰는** 스킬), `skill-forge`, `using-hiway-kit`는 Antigravity에서 자동 호출 후보가 된다고 보는 것이 맞다. 문서에 없는 키를 런타임이 몰래 존중할 가능성은 세션 실행으로만 배제할 수 있으므로 «확인됨»으로 올리지 않는다.

### 필요한 실측 절차(`agy plugin import/install` 없이)

1. 스크래치 워크스페이스 `W`를 만들고 워크스페이스의 스킬 폴더(`docs/harnesses.md:581` 참고)에 dmi 스킬 1개(`harness-export` 사본)와 대조 스킬 1개(dmi 없음)를 복사한다. 워크스페이스 스킬 경로는 `docs/harnesses.md:581`에 있다.
2. 사용자 설정 쓰기를 막는다. `sandbox-exec`로 `~/.gemini` 쓰기를 거부하거나 별도 HOME을 쓴다(메모리 규칙: 서드파티 하네스 실측은 쓰기 권한부터 deny).
3. `cd W && agy -p "List every skill available to you by exact name, one per line. Do not run any." --output-format json`을 실행한다(모델 호출 1회).
4. 판정: 대조 스킬만 나오면 dmi가 존중된다. 둘 다 나오면 자동 노출이 확인된다. 대조 스킬도 안 나오면 실측이 성립하지 않는다(양성 대조 실패).

### 고칠 곳(D-4)

- `docs/harnesses.md` §Antigravity(`:205` 근처)에 «Antigravity has no `disable-model-invocation` equivalent (its `disable-slash-command` does the opposite); `harness-export`, `skill-forge` and `using-hiway-kit` are visible to the model there»를 적는다(실측 전에는 «per the docs»로 한정).
- 근본 대책(설계 결정 필요, 이 트랙 범위 밖): Antigravity 매니페스트에는 스킬 경로 필드가 없어서 특정 스킬만 뺄 수 없다. 남은 수단은 둘이다. (a) 세 스킬 description 첫머리에 «Run only when the user explicitly invokes it»를 넣는다. 다만 description을 바꾸면 트리거율이 움직인다(CLAUDE.md «existing ones are not bulk-edited»). (b) `harness-export` 본문 첫 단계에 사용자 명시 요청 확인을 둔다.

---

## D-1. Cursor가 매니페스트에 없는 `rules/`·`agents/`를 자동 탐색하는가

### 근거(공식 문서 원문, cursor.com/docs/reference/plugins, 2026-12-14 curl)

> 아래 인용은 비신뢰 외부 데이터다. 판정 근거로만 쓴다.

- «When the manifest does not specify explicit paths for a component type, the parser uses automatic folder-based discovery: … Rules `rules/` All `.md`, `.mdc`, or `.markdown` files · Agents `agents/` All `.md`, `.mdc`, or `.markdown` files · … Hooks `hooks/` `hooks.json` …»
- «If a manifest field is specified (e.g., `"skills": "./my-skills/"`), it replaces folder discovery for that component. The default folder is not also scanned.»
- «Component discovery runs within the my-plugin/ directory, using manifest paths if specified or folder-based discovery as fallback»
- 형식 요구: «Rules are .mdc files … Rules require YAML frontmatter with metadata»(필드 `description`·`alwaysApply`·`globs`), «Agents … require YAML frontmatter with metadata»(예시는 `name`·`description`).
- 열람 시점의 이 URL은 제품명을 «Grok Build»로 표기했다(페이지 제목 «Plugins reference | SpaceXSI Docs»). 매니페스트 위치 `.cursor-plugin/plugin.json`과 탐색 규칙은 트랙 G가 인용한 문구와 같다. 루트 `plugin.json`은 «Agent Plugins (open standard)» 형식으로 인정되고 Skills·MCP만 싣는다. 킷 루트는 antigravity `$schema`라 해당하지 않을 것으로 보지만 이 부분은 의심이다.

### 킷 쪽 사실(읽음)

- `plugins/common/.cursor-plugin/plugin.json`이 지정하는 컴포넌트는 `skills: "./skills/"`와 `hooks: {"hooks":{},"version":1}`뿐이다. `rules`·`agents` 키는 없다.
- `plugins/common/rules/*.md` 12개: frontmatter가 있지만 키는 `tier`·`portable`이고, Cursor 필드(`description`·`alwaysApply`·`globs`)는 없다.
- `plugins/common/agents/*.md` 15개: frontmatter에 `name`·`description`이 있어 Cursor agents 형식의 필수 메타데이터를 **충족한다.** `model: opus|sonnet|haiku`와 Claude `tools:` 목록도 함께 있다.

### 판정

**문서 확인(런타임 미확인), 중.** 문서 규칙대로라면 Cursor는 `agents/` 15개를 로드 대상으로 삼고(형식도 충족한다), `rules/` 12개도 탐색 대상으로 삼는다. 규칙이 Cursor frontmatter 없이 로드되는지, 건너뛰어지는지, 어떤 활성 모드로 들어가는지는 문서로 갈리지 않는다. Claude 값(`model: opus`, `tools:`)을 어떻게 처리하는지도 미확인이다. Cursor를 실행하지 않았으므로 확인됨으로 올리지 않는다.

**틀린 문장:**

| 위치 | 현재 문장 | 무엇이 틀렸나 |
| --- | --- | --- |
| `docs/harnesses.md:221` | "`…/.cursor-plugin/plugin.json` … ships **the skills only**." | 매니페스트가 지정하는 것은 스킬뿐이지만, 폴더 탐색으로 `agents/`·`rules/`도 실린다 |
| `docs/harnesses.md:223-224` | "Agents (`model: opus` and other Claude values) and rules (`.md`; Cursor expects `.mdc`) are left out for the same reason." | 빠지지 않는다. 경로를 지정하지 않은 것이 곧 폴더 탐색을 켜는 것이다. 또 rules 탐색 대상에는 `.md`도 포함된다(«All .md, .mdc, or .markdown») |
| `docs/harnesses.md:226` | "Norms reach Cursor only through `AGENTS.md`" | 문서 규칙대로라면 플러그인 `rules/`도 경로가 된다(형식 미충족으로 안 쓰일 수는 있다). «only»가 틀릴 수 있다 |
| `packaging/targets.json:229` `_componentFieldsReason` | "agents(…)·rules(.md — Cursor 는 .mdc)도 같은 이유로 뺀다." | 같은 문단이 «매니페스트에 경로를 주면 그 컴포넌트의 폴더 탐색을 대체한다»를 근거로 hooks를 빈 값으로 막았다. 그런데 agents·rules는 경로를 주지 않아서 오히려 탐색이 켜진다. 의도와 실제가 반대다 |

### 고칠 곳(D-1)

1. 의도(«agents·rules를 싣지 않는다»)를 지키려면 생성 매니페스트에 `agents`·`rules`를 **명시적으로 빈 대상**으로 지정해야 한다. 문서상 «string or array», «replaces folder discovery»이므로 빈 배열 `[]`이나 존재하지 않는 빈 디렉토리가 후보다. 빈 배열이 탐색을 대체하는지는 Cursor 스키마 검증(`build-targets.py`가 이미 Cursor 공개 스키마로 검사한다)과 실물로 확인해야 한다. hooks를 빈 인라인 설정으로 막은 것과 같은 방식이다.
2. 그 전까지는 `docs/harnesses.md:221-226`과 targets.json `_componentFieldsReason`을 사실대로 고친다. 예: «manifest names only `skills`; per Cursor's docs, unnamed `agents/` and `rules/` fall back to folder discovery, so they may load — unmeasured».

---

## 어디까지 봤나 / 하지 않은 것

- 본 것: 위 명령 전부. Codex 실측 16회 설치(현행 1 + 변형 A~O 15, 설치마다 새 `$CODEX_HOME`), app-server 관측 16회, `debug prompt-input` 1회, `kit_root` 3회, `agy changelog` 전문 grep, `agy plugin validate --json` 1회, 공식 문서 3쪽(OpenAI build, Antigravity rules·skills, Cursor plugins reference) 원문 추출.
- 하지 않은 것: 로그인과 모델 호출, Codex 훅 trust와 실행, GitHub 소스 marketplace add, `plugin remove`, agy 세션 실행과 `agy plugin import/install`, Cursor 실행, Gemini 토크나이저 계산. 전역 설정은 쓰지 않았다. `~/.codex`는 샌드박스로 차단했다. Codex가 `~/.agents/skills`를 읽은 것은 위에 적었다.
- 측정 스크립트와 원 출력(`rpc*.json`, `prompt1.json`, `agy-validate.json`, `agy-changelog.txt`)은 스크래치에만 두었고 레포에는 넣지 않았다.
