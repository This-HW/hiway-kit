---
status: current
as_of: 2026-12-14
---

# 트랙 I — 설치·제거·채널 전환 재실측 (Claude Code 2.1.346, 격리 설정)

기준 커밋 `c05c112`(5.10.0 후보). 이전 실측은 Claude Code 2.1.330(2026-11-21)이었고, 이번에 실측한 버전은
`claude --version` → `2.1.346 (Claude Code)` 다. 로그인과 모델 호출은 하지 않았다.

## 요약

| 구분 | 건수 | 항목 |
| --- | --- | --- |
| 확인됨(문서와 어긋남) | 3 | I-1 로컬 마켓플레이스가 작업 트리를 설치하지 않음 · I-2 `harnesses.md` 캐시 경로에 `-<sha>` 가 빠짐 · I-3 `marketplace add` 가 출처를 선언하고, 출처 표기가 다르면 rc 1 로 실패(2.1.330 에서 바뀐 동작) |
| 확인됨(참고, 결함 아님) | 2 | N-1 `plugin validate` 에 `network.hosts` 안내가 새로 생김(통과) · N-2 `setup.sh` 는 `CLAUDE_CONFIG_DIR` 를 무시하고 `$HOME/.claude` 에 상태를 씀 |
| 의심 | 0 | — |
| 결함 없음(재현으로 확인) | — | `installed_plugins.json` 형식(`version: 2`)·`enabledPlugins` 모양·채널 전환 A↔B·전임 정리·`setup.sh --uninstall`·`session-check.py` 이중 설치 판정(양성·음성 모두 해당 분기에 도달함을 증명) |

## 격리 방법과 그 한계

- 모든 `claude` 호출은 `env -i HOME=<임시>/home CLAUDE_CONFIG_DIR=<임시>/cfg PATH=/usr/bin:/bin:<claude 디렉토리>` 로 감쌌다.
  `env -i` 로 Orca 가 넣는 `CLAUDE_CODE_PLUGIN_DIRS` 같은 변수도 걷어냈다. 걷어내지 않으면 `plugin list` 에
  세션 전용 플러그인(`orca-agent-view@inline`)이 섞여 «빈 설정»이 아니게 된다.
- **격리가 실제로 먹는지 먼저 확인했다.** 빈 `cfg` 에서 `plugin list`·`marketplace list` 를 실행하면 `<scratch>/cfg/.claude.json`·`<scratch>/cfg/backups/` 가
  생긴다. 실행 전후로 실제 `~/.claude/plugins/*.json`·`~/.claude/settings.json` 의 mtime 을 `stat` 했는데 바뀌지 않았다.
- 끝난 뒤 다시 확인: `installed_plugins.json`·`settings.json` 은 그대로였다. `known_marketplaces.json` 은 바뀌었는데,
  갱신된 항목(`lastUpdated` 12:14Z)은 **이 실측이 한 번도 다루지 않은 마켓플레이스 둘**뿐이었다. 이 파일 안에 임시 경로나 워크트리 경로가 있는지
  찾아봤고 0건이었다. 동시 로컬 작업에서 발생한 백그라운드 마켓 갱신으로 추정한다.
  이 실측의 쓰기는 아니다(근거는 항목명과 경로 0건).
- 한계: GitHub 클론은 SSH(`git@github.com:…`)로 돌았다. OpenSSH 는 `HOME` 이 아니라 passwd 의 홈 디렉토리에서 `~/.ssh` 를 찾으므로,
  키와 known_hosts 는 실제 사용자의 것을 **읽었다**. `HOME` 을 바꿔도 막히지 않는 경로다.
- `setup.sh` 의 «templateDir 을 심을까요? [y/N]» 질문은 tty 가 있을 때만 뜬다. `script` 로 pty 를 붙여 `y` 를 넣어 봤지만,
  그 입력을 앞단의 `claude plugin install` 이 먹어 버려 실패했다. 그래서 y 분기는 `setup.sh:376-378` 의 세 명령을 그대로 손으로 실행해 재현했다(아래 3c).

## 1. 로컬 마켓플레이스 추가 + 설치

```
$ claude plugin marketplace add <worktree>                 rc=0
✔ Successfully added marketplace: hiway-kit (declared in user settings)
$ claude plugin install hiway-kit@hiway-kit                rc=0
✔ Successfully installed plugin: hiway-kit@hiway-kit (scope: user)
```

`<scratch>/cfg/plugins/installed_plugins.json`:

```json
{ "version": 2, "plugins": { "hiway-kit@hiway-kit": [ {
    "scope": "user", "installPath": "<cfg>/plugins/cache/hiway-kit/hiway-kit/5.9.1",
    "version": "5.9.1", "installedAt": "…", "lastUpdated": "…",
    "gitCommitSha": "19ad9e6f805aa07c7b064e769e901066c85892b3",
    "entryDeclarations": { "strict": true, "sourceIsExternal": true } } ] } }
```

`<scratch>/cfg/settings.json`:

```json
{ "extraKnownMarketplaces": { "hiway-kit": { "source": { "source": "directory", "path": "<worktree>" } } },
  "enabledPlugins": { "hiway-kit@hiway-kit": true } }
```

- 형식은 2.1.330 과 같다: `version: 2`, ID → 항목 배열, 항목마다 `scope`, `enabledPlugins[ID]: true`.
  새로 생긴 필드 `entryDeclarations` 는 `session-check.py` 가 읽지 않으므로 영향이 없다.
- **I-1 (확인됨)** 작업 트리를 마켓플레이스로 추가해도 **설치되는 것은 작업 트리가 아니다.** 워크트리의 `plugin.json` 은
  `5.10.0`(c05c112)인데, 설치된 것은 `5.9.1`, `gitCommitSha 19ad9e6`(= `origin/main`)이다. 원인은 `.claude-plugin/marketplace.json`
  의 플러그인 출처가 `git-subdir`(`https://github.com/This-HW/hiway-kit`, `plugins/common`)라는 데 있다. 마켓플레이스 목록만 로컬에서 읽고,
  플러그인 본체는 GitHub main 에서 받는다.
  어긋나는 곳: `CLAUDE.md:164-166`. 거기에는 «정의 변경을 실제로 돌려 보려면 … 또는 scratch install 을 작업 트리에 가리켜라»라고 적혀 있다.
  로컬 마켓플레이스 추가로 이 지시를 따르면 조용히 main 판을 돌리게 된다. 작업 트리를 확실히 로드하는 방법은
  `--plugin-dir <worktree>/plugins/common` 이다(`claude --help` 에 `--plugin-dir <path>` 로 있음. 세션을 띄워야 해서 이번에는 실행하지 않았다).
  수정 제안: 그 문장을 `--plugin-dir` 로 명시한다.

## 2. 읽기 명령 — validate · list · details

```
$ claude plugin validate <worktree>                 rc=0   ✔ Validation passed   (marketplace.json)
$ claude plugin validate <worktree>/plugins/common  rc=0   ✔ Validation passed
  Provides: hooks 5개 명령(SessionStart×2, PreToolUse, PostToolUse, Stop) · skills 17 · agents 15
  Hosts not read for: hooks (4), skills (17)
  Hosts not declared: list what these parts reach under "network.hosts" in plugin.json
  Plugin directory checks …: ✔ These checks found nothing to report
$ claude plugin details hiway-kit@hiway-kit         rc=0   Skills (17) Agents (15) Hooks (4) · Always-on ~1,710 tok
$ claude plugin list   → hiway-kit@hiway-kit  Version: 5.9.1  Scope: user  Status: ✔ enabled
```

- 개수는 CLAUDE.md 서술(15 에이전트·17 스킬)과 같다.
- **N-1 (확인됨, 참고)** `network.hosts` 안내가 새로 생겼다. 경고나 실패가 아니라 안내문이고, 검증은 통과한다.
  선언할지는 디렉토리 제출 트랙에서 정한다.

## 3. 채널 전환 · 전임 정리 · `setup.sh --uninstall` (`docs/harnesses.md:16-80`)

각 단계 뒤에 `installed_plugins.json`·`enabledPlugins`·`known_marketplaces.json`·캐시 목록을 다시 읽었다.

### 3a. 경로 A ↔ B

| 단계 (문서 순서) | rc / outcome | 상태 |
| --- | --- | --- |
| 이중 상태 만들기: `install hiway-kit@anthropic-plugin-directory` | 0 | installed 2개, enabled 둘 다 true |
| A→B: `uninstall hiway-kit@anthropic-plugin-directory --json` | 0 / ok | B 만 남음, A 의 `enabledPlugins` 항목 삭제, A 캐시는 남음 |
| A→B: `marketplace add This-HW/hiway-kit --json` | **1 / failed** `failureCode:"declared"` | I-3 참고(이번 실측은 같은 이름의 마켓을 로컬 경로로 먼저 넣어 둔 탓) |
| A→B: `install hiway-kit@hiway-kit --json` | 0 / ok «already installed» | — |
| B→A: `marketplace remove hiway-kit` | 0 | «Also uninstalled 1 plugin from this marketplace: hiway-kit@hiway-kit». installed·enabled·`extraKnownMarketplaces` 전부 비고, 캐시는 남음 |
| B→A: `install hiway-kit@anthropic-plugin-directory --json` | 0 / ok | `Version: 5.5.1-102853ec8a13` |
| A→B(깨끗한 상태에서 다시): uninstall → `marketplace add This-HW/hiway-kit` → install | 0/ok · 0/ok · 0/ok | `extraKnownMarketplaces.hiway-kit = {source: github, repo: This-HW/hiway-kit}` |
| 같은 출처로 다시 add | 0 / ok «already on disk» | — |
| `disable hiway-kit@hiway-kit` | 0 | 설치는 유지되고 `enabledPlugins` 가 `false` |

`marketplace remove` 의 메시지, 전후 상태, `disable` 은 `false` 를 남긴다는 점, 캐시는 지워지지 않는다는 점(`harnesses.md:73-80`)은 전부 2.1.330 서술 그대로다.
`marketplace remove` 출력에는 «The removal also deletes their saved options, secrets and data where it can» 이라는 줄이 새로 붙었다(동작 차이는 없음).

**I-3 (확인됨, 2.1.330 에서 바뀜)** 2.1.346 의 `marketplace add` 는 출처를 **user settings 의 `extraKnownMarketplaces` 에 선언**하고
(«declared in user settings»), 같은 이름의 마켓을 **다른 출처 표기**로 다시 추가하면 거부한다. 빈 설정에서 따로 재현한 결과:

```
$ claude plugin marketplace add https://github.com/This-HW/hiway-kit.git --json   rc=0  ok
$ claude plugin marketplace add This-HW/hiway-kit --json                           rc=1
{"command":"marketplace-add","outcome":"failed","message":"Cannot add marketplace \"hiway-kit\": its source doesn't match its
 extraKnownMarketplaces entry in user or managed settings; …","failureCode":"declared"}
```

같은 저장소라도 `https://….git` 과 `owner/repo` 는 다른 출처로 친다. 영향은 다음과 같다.
- `docs/harnesses.md:43`(A→B 의 `marketplace add`): 사용자가 예전에 같은 이름의 마켓을 다른 표기(https URL·로컬 클론 경로)로 넣어 둔 적이 있으면 이 단계가 rc 1 로 실패한다.
  바로 다음 `install` 은 이미 있는 마켓으로 성공하므로 막히지는 않는다. 하지만 «위 명령을 그대로 따르면 된다»는 서술과는 어긋난다.
- `setup.sh:289` 은 `marketplace add … 2>/dev/null || true` 로 이 실패를 **삼킨다.** 그러면 그 뒤의 install 은 원래 선언돼 있던 출처에서 설치된다.
  같은 저장소라 실해는 작지만, 사용자는 출처가 바뀌지 않았다는 사실을 알 수 없다.
- 수정 제안: `harnesses.md` 에 «이미 `hiway-kit` 마켓이 있으면 add 는 건너뛰어도 된다. rc 1 `declared` 는 출처 표기가 다르다는 뜻»이라는 한 줄을 넣는다.

### 3b. 전임 플러그인

```
$ marketplace add This-HW/claude-code-kit --json ; install claude-code-kit@claude-code-kit --json   0/ok · 0/ok (캐시 2.21.0)
$ (문서) uninstall claude-code-kit@claude-code-kit --json      rc=0 ok   → installed 에서 빠짐, enabled 항목 삭제
$ (문서) marketplace remove claude-code-kit --json             rc=0 ok   → known·extraKnown 에서 빠짐, 캐시는 남음
```

문서(`harnesses.md:65-70`)와 같다.

### 3c. `setup.sh` 설치 → `--uninstall` (임시 HOME + 임시 git 레포, `claude` 는 격리 래퍼)

```
$ setup.sh </dev/null      rc=0   [1/3] 플러그인(이미 설치됨) · [2/3] 비대화형이라 건너뜀 · [3/3] ✓ pre-commit 설치됨
  state: {"completed":["plugin-common"]}
(y 분기 재현: setup.sh:376-378 세 명령) → .gitconfig [init] templateDir = $HOME/.claude/git-templates
$ setup.sh --uninstall --dry-run   rc=0   할 일 4개 출력, 아무것도 바뀌지 않음
$ setup.sh --uninstall             rc=0   ✓ pre-commit 삭제 · ✓ templateDir 해제 · ✓ 템플릿 pre-commit 삭제 · ✓ 상태 파일 삭제
                                          [4/4] 플러그인 명령 3줄만 출력, 실행하지 않음 · 다른 레포 사본 안내
  after: .git/hooks/pre-commit 없음, .gitconfig 비어 있음, $HOME/.claude 비어 있음, 플러그인 설치는 그대로
$ (출력된 명령) plugin uninstall hiway-kit@hiway-kit → marketplace remove hiway-kit    0/ok · 0/ok
```

`harnesses.md:58-63` 서술(바이트가 같은 사본만 지운다, templateDir 해제, 상태 파일 삭제, 플러그인 명령은 출력만 한다, `--dry-run`)과 같다.

**N-2 (확인됨, 참고)** `setup.sh:10`·`:85`·`:346` 은 상태 파일과 템플릿을 `$HOME/.claude/…` 에 고정한다. `CLAUDE_CONFIG_DIR` 를 바꿔 둔 사용자에게서는
Claude Code 설정과 `setup.sh` 산출물이 서로 다른 디렉토리에 생긴다. Claude Code 는 이 파일들을 읽지 않으므로 동작에는 영향이 없다. 결함이라기보다 위치 서술 문제다.

## 4. `session-check.py` 이중 설치 판정 (워크트리 c05c112 사본 + 설치된 5.9.1 캐시 사본)

`CLAUDE_CONFIG_DIR=<cfg> CLAUDE_PROJECT_DIR=<임시 프로젝트>` 로 `/usr/bin/python3 -I session-check.py` 를 직접 실행했다.
음성 결과가 판정 분기에 실제로 도달했는지는 프로브(파일 끝의 `main()` 만 떼고 exec 한 뒤 `find_kit_installs()` 를 직접 호출)로 따로 증명했다.

| 상태 | 훅 출력 | 프로브 |
| --- | --- | --- |
| B 하나(user) | `systemMessage` 없음, rc 0 | `format_version: 2` · `find_kit_installs: ['hiway-kit@hiway-kit']` ← 분기 도달, 1개 |
| A + B (둘 다 user) | ⚠ «이 킷이 설치 ID 2개로 겹쳐 켜져 있습니다 (hiway-kit@anthropic-plugin-directory, hiway-kit@hiway-kit) …» + 해결 문서 URL | 2개 |
| 같은 A+B 상태에서 **설치된 5.9.1 캐시 사본**으로 실행 | 같은 경고 | — |
| 전임 + B | ⚠ «… (claude-code-kit@claude-code-kit, hiway-kit@hiway-kit) …» | — |
| B(user) + A(project, 이 프로젝트) | ⚠ 2개 경고 | — |
| 같은 상태, **다른 프로젝트** 디렉토리에서 | 경고 없음(A 의 `projectPath` 불일치) | — |
| B(user) + B(project) — 같은 ID | 경고 없음(ID 1개) | — |
| A·B 전환 뒤 각 단계(B만 / A만) | 경고 없음 | — |

2.1.346 에서 설치 기록 형식이 판정을 조용히 죽이지 않았다. 양성은 4가지 조합에서 발화했고, 음성은 «1개를 찾았다»로 분기 도달을 증명했다.
`docs/harnesses.md:36-40`·`session-check.py:257-277` docstring 의 서술은 현행과 일치한다.

## 5. 플러그인 캐시 키

| 설치 | 캐시 디렉토리 |
| --- | --- |
| 직접 마켓(`hiway-kit@hiway-kit`) | `cache/hiway-kit/hiway-kit/5.9.1` |
| 디렉토리(`…@anthropic-plugin-directory`) | `cache/anthropic-plugin-directory/hiway-kit/5.5.1-102853ec8a13` |
| 전임 | `cache/claude-code-kit/claude-code-kit/2.21.0` |

- `CLAUDE.md:152`·`docs/conventions/release-process.md:13` 의 `<marketplace>/hiway-kit/<version>[-<sha>]` 와 같다(디렉토리판만 sha 12자리가 붙는다).
- **I-2 (확인됨)** `docs/harnesses.md:79` 는 캐시 경로를 `plugins/cache/<marketplace>/<name>/<version>` 으로 적어 `[-<sha>]` 가 빠져 있다.
  디렉토리판은 `5.5.1-102853ec8a13` 이므로 이 서술과 다르다. 수정 제안: `<version>[-<sha>]` 로 맞춘다.
- `CLAUDE.md:33` «심사 통과 전엔 공개본 5.5.1»: 오늘 디렉토리 설치가 받은 것은 `5.5.1-102853ec8a13` 으로 일치한다.

## 2.1.330 실측과 달라진 점

1. `marketplace add` 가 user settings 에 `extraKnownMarketplaces` 를 선언하고, 출처 표기가 다르면 다시 추가하지 못한다(I-3).
2. `installed_plugins.json` 항목에 `entryDeclarations` 필드가 새로 생겼다. 형식 버전은 그대로 2 이고 판정에는 영향이 없다.
3. `plugin validate` 에 `network.hosts` 안내가 새로 생겼다(N-1). `marketplace remove` 출력에 데이터 삭제 안내 한 줄이 붙었다.
4. 그 밖의 서술(remove 가 플러그인도 지운다, disable 은 `false` 를 남긴다, 캐시는 남는다, 같은 ID 를 두 범위에 깐 것은 한 설치다)은 변화가 없다.

## 보지 않은 것

- 세션 안에서 훅·스킬·에이전트가 어떻게 섞여 로드되는지(`--debug` 표, `harnesses.md:24-28`)는 다시 재지 않았다. 세션을 띄워야 하는데 로그인과 모델 호출이 금지라서다.
- in-session 슬래시 형태(`/plugin …`)와 관리형(managed) 설정.
