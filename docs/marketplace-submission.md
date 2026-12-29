---
status: current
as_of: 2026-12-28
---

# Marketplace Submission & Community Listing

## 현재 상태 — 채널별 요약 (배포 상태의 정본)

**이 표가 배포 채널 상태의 단일 정본이다.** `CLAUDE.md`·README·`docs/codex-submission-checklist.md`
는 이 표를 가리키기만 한다. 상태가 바뀌면 이 표를 먼저 고치고, 근거는 아래 기록 절에 날짜와 함께 남긴다.
디렉토리 경로의 전파 시간은 약속하지 않는다 — "push 후 스캔을 통과하면 반영"이라고만 쓴다.

| 채널 | 상태 | 확인일 | 다음 행동 |
| --- | --- | --- | --- |
| Claude Code 직접 마켓플레이스 (`This-HW/hiway-kit` → `hiway-kit@hiway-kit`) | 동작. `/plugin marketplace update` 시 `main` HEAD 를 즉시 반영. `setup.sh` 가 설치하는 경로. **12-28**: 빈 설정에서 5.11.0 설치·활성 확인(스킬 18) | 2026-12-28 | 없음 |
| Claude 디렉토리 (Claude Code 내장 마켓플레이스 `anthropic-plugin-directory`) | **12-29 — live 는 v5.5.1 그대로, v5.11.0 은 이의 신청으로 사람의 심사를 받는다.** 자동 심사는 네 커밋을 같은 사유로 거부했고(`c57bda9`·`9ab5bf5`·`4d05417`·`daeff74`), 웹·설정 파일·git 을 다루는 여섯(`web-research`·`research-external`·`agent-creator`·`skill-forge`·`context-audit`·`git-workflow`)을 뺀 시험판 `0cd426a` 에서는 그 사유가 사라지고 *Earlier versions didn’t pass — … the directory doesn’t accept this one automatically. If this version has the fix, appeal this decision. A new version alone may be refused too.* 가 나왔다. 여섯 중에 원인이 있었는지, 이력 때문에 먼저 막힌 것인지는 가르지 못했다. 자동 게시(*Publish new versions automatically*)는 12-29 부터 꺼 두었다. 이전 경과: v5.11.0(`c57bda9`)은 Validate(차단 0)와 보안 스캔을 통과했다. 첫 거부 사유는 *Repository ownership isn’t confirmed* 였고, 포털에서 자동 제출을 껐다 켠 뒤(GitHub App 연결) 다시 제출하니 사라졌다. 남은 사유는 `AUTO_REFUSED` *Needs a person’s approval* 로, 파일을 지목하지 않는다. 예시 중 *have Claude or the user install another plugin* 이 우리 문구(전체판 설치 안내)와 맞아 디렉토리판에서 뺐지만, 그 판(`9ab5bf5`)도 23:01 에 **같은 문구로 거부됐다** — 그 추론은 틀렸거나 전부가 아니었다. 이 판에서 동작하지 않는 본문을 지우고 승인 단계를 넣은 `4d05417` 도 23:52 에 같은 문구로 거부됐다. 원인은 **미확인**이다. 이 사유는 본인·법인 확인(Verified)과 다른 것이다 — Verified 전용 사유는 *accepted only from Verified organizations* 라고 적는다. 12-10 무렵부터 다른 제출자도 같은 문구를 받았고, 외부 도구·패키지·다른 플러그인 언급을 빼고 다시 내서 풀린 사례가 있다. 그 방향으로 줄인 판이 `daeff74` 다(`scripts/build-directory-branch.py` 머리말). 조사용 Validate(차단 0)는 이 단계(*Directory policy*)를 돌리지 않으므로 통과가 승인을 예고하지 않는다. push 감지는 이제 Claude GitHub App 이 하고, 옛 webhook `686731192` 는 *no longer used* 로 응답한다. 이전 경과: **Published**(2026-09-29, v5.0.3), live v5.5.1(`102853e`). **2026-11-04 부터 자동 게시가 꺼졌다** — 포털 *Auto-publish: Doesn’t apply for now: no version of this plugin goes live without an Anthropic reviewer*(계기: 그날 live 에 붙은 *Uses a credential from the user’s machine* 판정, 문서 *If the security scan fails a new version, later versions also wait until an Anthropic reviewer clears the plugin*). 그 전엔 push webhook 으로 스캔 통과 시 자동 공개(v5.2.2 Live 확인 · v5.4.0 은 push 후 약 25분 만에 캐시 제공, 2026-10-05 20:32 KST 실측). `claude plugin install hiway-kit@anthropic-plugin-directory` 가 로그인 없이 성공(실측). **마켓플레이스 이름 없이 `claude plugin install hiway-kit` 도 디렉토리판으로 풀린다** — 빈 `CLAUDE_CONFIG_DIR` 에서 `hiway-kit@anthropic-plugin-directory` 5.5.1(`102853e`) 설치 성공, `claude plugin marketplace list` 표기 *Source: Built in (Anthropic Directory)* (2026-11-09, Claude Code 2.1.319 실측; `/plugin` 화면·웹 Claude Code 이름 검색 노출은 사용자 관측). 게재 대상은 Claude Code 만. claude.ai 웹 검색에는 아직 안 보임. 10-18 포털: v5.4.2 Live, 아이콘 **세 번째 무심사 만료** → 재업로드, Listing URL 3종 여전히 비어 있음, 구 `claude-code-kit` 제출 2건 남음. 10-21 포털: v5.5.0 Published, 10-18 에 올린 아이콘 **네 번째 무심사 만료** → 같은 파일로 Replace 재업로드(*Icon uploaded. It's waiting for review.*). 10-26 22시 포털: 10-21 에 올린 아이콘 **다섯 번째 무심사 만료**(`Icon Uploaded by your team Expired`) → 같은 파일로 Replace 재업로드(*Waiting for review*). **10-28 원인 확정·수정**: 디렉토리는 Listing 의 아이콘과 문서·지원·개인정보·약관 링크를 `plugin.json` 의 `icon`·`documentationUrl`·`supportUrl`·`privacyPolicyUrl`·`termsOfServiceUrl` 에서 읽는다(code.claude.com/docs/en/plugins/manifest-reference §Directory listing fields) — 이 필드가 없어서 URL 4종이 *No value* 였고 포털 업로드 아이콘만 있었다. **v5.5.1**(`0d9bef8`)에 5종 추가 → 포털 *Serving v5.5.1*(`1044347`)이지만 Listing URL 4종은 여전히 *No value*, 아이콘 *Waiting for review* — Listing 행은 **제출 생성 시점 값**이라 새 버전으로 갱신되지 않는다(문서: 공개 후에는 이름·짧은 설명만 live 버전을 따름). 10-28 00:33 KST 티켓 스레드(directory@mail.anthropic.com)로 live 버전 기준 갱신 요청. 10-29 09시 포털: 10-26 에 올린 아이콘 **여섯 번째 무심사 만료** → 같은 파일로 Replace 재업로드(*Waiting for review*). 11-03 09시 포털: 10-29 에 올린 아이콘 **일곱 번째 무심사 만료** → 같은 파일로 Replace 재업로드(*Icon uploaded. It's waiting for review.*), Listing URL 4종 여전히 *No value*(티켓 회신 없음). **11-04 23시 포털: live v5.5.1(`102853e`)에 *The live version no longer meets directory policy — It keeps serving. Push a version that meets the rules below to replace it. Rules: Uses a credential from the user’s machine*** (`MCP_FORWARDS_CREDENTIAL_ENV`, `.claude-plugin/plugin.json` 귀속). main Validate 근거 원문: *reads the installer’s environment (`printenv / env / export -p / set`) (file `hooks/protect-sensitive.py`) and can send data off the machine (skill review body: a command assembled at run time: `$ARGUMENTS에`)* — 09-29 에 심사자 설명 후 승인된 **종전 바닥과 같은 근거**이고, 바뀐 것은 정책 판정이다(마감·비공개 요구 없음). 같은 Validate 에 새 Note *Hooks of type command accepted only from Verified organizations*(`LOCAL_CODE_HOOK_COMMAND` — 아직 거부 아님, 추후 Verified 조직만 command 훅 허용, 신청 경로 없음). Validate 는 탭 로컬 초안만 남김(서버 제출 ID 없음). 공개 표면은 **Claude Code 전용** — claude.ai 디렉토리·claude.com/plugins 검색 `hiway` 0건(10-28). `claude-plugins-official`(Anthropic 큐레이션, 포털 제출 안 받음)에는 없음 | 2026-12-29 | **다음**: 스킬 7종·에이전트 13종만 담은 판으로 이의 신청(최신 버전에만, 버전마다 한 번)하고 답을 기다린다. 기다리는 동안 디렉토리판 트리를 바꾸는 `main` push 는 하지 않는다 — 새 버전이 올라가면 신청이 닫힐 수 있다(`--check` 의 plugin tree sha 가 그대로인지 먼저 본다). 승인되면 게시하고, 뺀 기능은 그 뒤에 하나씩 되돌린다. 이전 기록: **12-22 — v5.9.1 거부, live 는 v5.5.1 그대로.** 포털: *Directory policy refused v5.9.1 · df4fa43 … Reason: Not accepted by the automated review*(판정 주체 *An automatic check*, 활동 기록 12-18 경). 차단 finding 은 정책 위반이 아니라 *Review didn’t finish* — *Select “Submit latest version” to try again. You can also push or upload a new version, or appeal this decision*. 이의 신청은 한 번, 2027-06-18 까지이고 새 버전을 push 하면 닫힌다(같은 사유로 다시 거부되면 새로 낼 수 있다). 5.10.0 은 `DIRECTORY_HOLD` 로 `directory` 를 5.9.1 에 둔 채 `main` 에만 낸다 — 재제출·새 버전·이의 신청 중 무엇을 할지는 사용자 결정. — 이하 이전 기록: **11-24 — 경고·보류 모두 포털 원문상 «조치 불필요», 다음 차례는 Anthropic.** v5.9.1 을 펼쳐 읽은 원문: 보류 `DP_TAG_FILES_GAP` *No action is needed unless you’re asked* · 경고 *Unrecognized field in plugin.json*(URL 4종) *remove it, unless it’s a listing field that only the directory reads, such as privacyPolicyUrl* · 경고 *Field from another tool’s manifest*(`icon`) *The plugin directory reads 'icon' for the listing … No action needed* · 참고 `ASSETS_PASSED_UNREAD`(아이콘). 그래서 목록 필드는 **지우지 않는다**. `DP_TAG_FILES_GAP` 은 더 크고 많던 구버전(99~126 파일, 0.7~1.1 MB — v5.5.1·5.7.1·5.8.0·5.9.0)에는 한 번도 없었다 → 크기 한도 문제가 아니라 그 스캔의 우발로 본다(83 파일·439.8 kB, 문서 한도 512 파일·파일당 256 KiB 의 한참 아래). 상태 문서(claude.com/docs/directory/submission-status): *In review — Who acts next: Anthropic*. 헤더의 **Submit latest version** 은 대화상자 없이 «최신 커밋 재검사 요청»이다(누르면 *A check of the latest version was requested*) — 새 커밋이 없어 버전 목록은 그대로였다. 같은 대기열의 v5.7.1(`7355879`)은 11-06 부터 *In review*. 아이콘은 여덟 번째 무심사 만료 → 같은 파일로 Replace(*Uploaded icon. It’s waiting for review.*) — 사용자 지정 아이콘은 Verified 혜택 목록에 있다. — 이하 이전 기록: **11-22 02시 — v5.9.1 축소판, 처음으로 사람 심사까지.** 포털 규칙 원문(*LOCAL_CODE_FILE_TYPE*: Markdown·text·JSON·YAML·PNG/JPEG/GIF/WebP/ICO 외 파일, `#!` 시작 파일, 패키지 설정 금지 — 라이선스·readme·`.gitignore`·아이콘 예외 / *LOCAL_CODE_FRONTMATTER_KEY*: 허용 목록 비공개)을 읽고 조사용 브랜치 Validate 로 확정했다: `hooks/`·`setup/`·`tools/`·`rules/CHECKSUMS.sha256`·`rules/VERSION`·도구 의존 스킬 3종(code-intel·session-history·harness-export)을 빼고 에이전트 `isolation` 을 지운 트리는 **차단 0·보류 0**(거부 키는 `isolation` 하나 — `model`·`effort`·`maxTurns`·`tools`·`disallowedTools`·`disable-model-invocation` 통과; 자격증명 보류도 근거 파일과 함께 사라짐). `scripts/build-directory-branch.py` 를 그 축소판 빌더로 바꾸고(뺀 것에 기대는 문서에 디렉토리판 머리말, 받지 않는 파일·남은 키·허용 목록 밖 참조는 fail) **v5.9.1**(`4e44383`, 태그·CI green) → `directory`=`df4fa43`(플러그인 트리 = 검증한 `probe-dir-3`). 포털: Validation 통과(note 1)·보안 스캔 통과 → *Held by directory policy* — 보류 `DP_TAG_FILES_GAP`(*Files the policy review couldn't cover* — 자동 정책 검토가 일부 파일을 못 읽음, *No action is needed unless you're asked*) → **Review: With a reviewer: Content policy review**. *Compared with v5.9.0 · 691cf8c: 1 new finding, 4 fixed*. live 는 v5.5.1 그대로, 이 플러그인은 모든 버전이 사람 심사를 거친다(*no version of this plugin goes live without an Anthropic reviewer*). Verified 경로(thishw.com TXT)는 DNS 추가 대기 — 승인되면 축소를 되돌린다. — 이하 이전 기록: **11-21 23시 — v5.9.0 도 같은 두 차단, Verified 도메인 증명 착수.** v5.9.0(`5735ecd`, 태그·CI green) push 후 `directory`=`691cf8c` 포털 *Failed* — *Compared with v5.8.0 · 5082df3: no new findings, none fixed*(차단 `LOCAL_CODE_FILE_TYPE`·`LOCAL_CODE_FRONTMATTER_KEY`, 보류 `MCP_FORWARDS_CREDENTIAL_ENV`). live v5.5.1·v5.7.1(`7355879`) In review 그대로. 사용자 결정으로 **Verified 경로 착수**: Help and appeals → Ownership proof → Domain 에 `thishw.com` 추가, DNS TXT(`@`) 값 발급(기한 2026-12-21 22:14 KST — 지나면 제거 후 재발급). DNS(Cloudflare)는 제품 사이트 운영 세션 소관이라 사용자 승인 후 추가 → 포털 Check → Verified 요청(사람 심사: 법인명·웹사이트와 도메인 일치, 12개월 내 게재 내림·이의 기각 없음). — 이하 이전 기록: **11-21 18시 — 비 Verified 조직 규칙 강화 확인, Verified 신청 경로 생김.** v5.8.0(`1378338`, 태그·CI green) push 후 `directory`=`5082df3` Validate: **차단 2건** — `LOCAL_CODE_FILE_TYPE`(*Files outside the allowed list accepted only from Verified organizations*, 첫 파일 `hooks/auto-format.py` — Markdown·text·JSON·YAML·이미지 외 파일과 `#!` 로 시작하는 파일 전부: 배포물의 `.py`·셸 스크립트 32개)·`LOCAL_CODE_FRONTMATTER_KEY`(*Frontmatter keys outside the allowed list accepted only from Verified organizations*, 첫 항목 `agents/fix-bugs.md · isolation` — 허용 키 목록은 포털에 공개되지 않음). 같은 날 `v5.7.1` 태그 대조군 Validate 에도 같은 두 차단이 나와 **5.8.0 이 만든 것이 아니라 11-06 이후 신설된 규칙**이다(11-06 `7355879` Validate 는 차단 0). 보류 2건(`UNREAD_ASSET_REFERENCED`·`MCP_FORWARDS_CREDENTIAL_ENV`)은 근거 문구까지 대조군과 같다. 따라서 무훅 `directory` 브랜치도 새 버전은 거부될 것으로 보이며, live v5.5.1·심사 중 v5.7.1(`7355879`, 11-06 부터 *Content policy review*)은 그대로다. 포털 **Help and appeals** 에 Verified 신청 요건이 생겼다: *A paid plan (met)* · *A proven domain (not met)* — 도메인 증명은 *Add a DNS TXT record to a domain your organization owns*, 이후 사람 심사(법인명·웹사이트가 도메인과 일치, 최근 12개월 게재 내림·이의 기각 없음). Verified 혜택: command 훅·로컬 코드 허용, Verified 배지, **사용자 지정 아이콘**(9월부터 반복된 아이콘 무심사 만료의 원인 후보), 자기 브랜드 이름. 다음 행동(사용자 결정): 도메인 증명·Verified 요청, 또는 비 Verified 용 문서 전용 빌드, 또는 v5.5.1 동결 수용. — 이하 이전 기록: **11-11 14시 티켓 후속 발송**(directory@mail.anthropic.com 기존 스레드, 사용자 위임): 11-06 부터 *With a reviewer: Content policy review*(규칙 *Uses a credential from the user’s machine*)로 보류 중인 v5.7.1(`7355879`)에 더 필요한 것이 있는지 문의 — 회신 대기(포털은 11-11 에도 In review, live v5.5.1). **무훅 `directory` 브랜치로 전환 — 심사 대기.** 11-06 사용자 결정: 디렉토리용으로 `hooks/hooks.json` 만 뺀 트리를 `directory` 브랜치로 두고(`scripts/build-directory-branch.py`, CI `directory-branch` 작업이 검증 통과한 `main` push 마다 갱신 — 플러그인 폴더가 바뀔 때만 새 커밋), **v5.7.1**(`984ac73`, 태그·CI green)에 *디렉토리 설치는 훅 없음* 안내를 싣고, 포털 Settings 의 추적 브랜치를 빈 값(기본 `main`) → `directory` 로 저장(*Now tracking directory*). 조사용 Validate(같은 날): `hooks/hooks.json` 만 뺀 트리는 blocking 0 · 보류 2(`UNREAD_ASSET_REFERENCED`·`MCP_FORWARDS_CREDENTIAL_ENV` — 승인 때와 같은 종류), `hooks/` 통째 제거는 자격증명 보류의 근거만 `setup/git-hooks/pre-push`·`rules/child-marker.md` 로 옮겼다. `directory`(`7355879`) Validate 도 blocking 0 · 보류 2. 같은 날 directory@mail.anthropic.com 티켓 스레드로 Verified 조직 경로·v5.5.1 유지 여부·추적 브랜치 변경 가부를 문의(사용자 승인). **16시 포털**: 전환 2분 전에 감지된 `main` 커밋 v5.7.1·`984ac73`(훅 포함)은 command 훅 규칙으로 *Failed*, `directory` 의 v5.7.1·`7355879` 는 *Scan passed → Held by directory policy → **In review*** — 보류 규칙은 *Uses a credential from the user’s machine* 1건, command 훅 규칙 없음. live 는 v5.5.1 유지. 다음: 심사자 판정 대기, 공개되면 무훅 설치 실측. — 이하 전환 전 기록: **새 버전 거부.** 11-06 14:50 KST 포털: v5.6.0 *Update failed · Failed* — 거부 규칙 *"Hooks of type command accepted only from Verified organizations"*: *"The directory accepts command hooks only from Verified organizations, and your organization isn’t one, so this version is refused. Remove every hook of type command, then push a new commit. Hooks of type prompt can stay."* (11-04 에는 Note 였던 `LOCAL_CODE_HOOK_COMMAND` 가 거부로 승격). 보류 `MCP_FORWARDS_CREDENTIAL_ENV` 도 남음, *Review: No reviewer action recorded for this version*. live 는 v5.5.1(`102853e`) 계속 서비스. 공개 문서(claude.com/docs pre-submission-checklist·submit·submission-status)에는 이 규칙도 Verified 조직 신청 경로도 없음 (*"There's no separate application for the Verified label"*). 같은 날 **v5.7.0**(`9d797ce`) main push·태그·CI green — command 훅이 그대로라 같은 거부가 예상된다. 킷의 핵심 훅(SessionStart 규칙 주입·protect-sensitive·auto-format·stop-validator)이 전부 command 형이므로 대응(디렉토리용 무훅 빌드를 별도 추적 브랜치로 · v5.5.1 동결 수용 · Verified 문의)은 사용자 결정. 이하 11-05 기록 — **심사자 확인 대기** — **v5.6.0**(`07ca59e`, 11-05 06시 push, CI green)이 포털에 *Update in review · Held back from going live by directory policy* 로 올라왔다 — live 는 v5.5.1 그대로, 아래 보류 2건의 심사자 판정 대기. 11-05 조사용 브랜치 Validate: review 스킬의 `$ARGUMENTS` 를 "호출 인자" 서술로 바꾼 `probe-a1`(`29eaaee`)에서도 보류는 남고 근거가 `hooks/protect-sensitive.py` 의 `BLOCK_MESSAGES["ssh"]`(메시지 라벨)로 옮겨 갔다 = 종전 바닥. 보안 기능이라 코드 유지, 포털 안내의 *unrelated → a reviewer confirms* 경로로 11-05 04시 티켓 스레드에 근거와 함께 확인 요청. 문구 변경은 별도 핫픽스 없이 5.6.0 에 싣는다. 5.6 후보(`probe-560`, `9371dab`)는 새 보류 *Image or font file that the plugin's code could run*(`UNREAD_ASSET_REFERENCED` — 5.6 에 새로 들어가는 설치 진단 도구가 `.codex-plugin/plugin.json` 을 JSON 으로 읽고 그 매니페스트가 아이콘을 이름으로 참조)이 더해진다 — 실행 경로 없음, 같이 심사자 확인. 조사용 브랜치 2개는 판정 뒤 삭제. v5.5.1 스캔·자동 공개 후 Listing 의 URL 4종·아이콘 표시 확인. 티켓 4건 중 목록 URL·아이콘은 자체 해결 경로 확보, 웹 노출·전임 정리는 회신 대기 |
| OpenAI 디렉토리 (Codex) | **Published — 5.11.0**(2026-12-28 22:22 KST). skills-only 접수 제한이 이 플러그인에 더는 걸리지 않았다. 5.11.0 ZIP 은 지적 0건(스킬 18/18), 사용자가 확인한 선언 6개에 동의하고 제출하자 바로 *Approved* 가 됐고, 게시를 눌러 공개했다. 공개 페이지 [chatgpt.com/plugins/…](https://chatgpt.com/plugins/plugins_6abc67995c388191977668e2923ed962) 가 로그인 없이 5.11.0 을 보여 준다. 설치해서 쓰는 것은 아직 실측하지 않았다. 이전 경과: 5.2.0 **Changes required**(2026-09-30 제출 → 10-12~10-16 사이 판정, 사유 메일·포털 문구 없음). **2026-10-16 초안 실측**(같은 플러그인에 5.4.1-probe.1 업로드, 제출 안 함): 스킬 15개 전부 `Checks passed`, 약관 URL 사유는 `LICENSE` URL 로 해소(5.4.2 매니페스트 반영), **남은 차단은 하나** — `We are not accepting more skills-only submissions at this time.`(포털이 링크하는 plugin-guidelines 는 "skills-only 는 추가 자격 요건이 있을 수 있다"만 적음, 재개 시점 공지 없음). 킷 ZIP 은 `hooks/` 를 빼므로 skills-only 이고, 기존 skills-only 플러그인에 MCP 추가는 문서상 미지원. **10-18 재확인**: 5.4.2 ZIP 을 초안으로 올림(`5.4.2 · Draft`, 제출 안 함) — 약관·홈페이지·개인정보 URL 반영, 차단은 여전히 skills-only 접수 중단 1건. **11-11 공개 답변**: 같은 증상의 OpenAI 커뮤니티 스레드(t/1400892)에 `OpenAI_Support` 가 11-10 15:52 UTC *"public directory submission remains limited to selected publishers, so an approved Business identity alone does not guarantee access to that submission path"* — 일시 중단이 아니라 **선택된 게시자 한정**이라는 공식 설명. 11-10 조사: 10-08~11-07 공개 GitHub 저장소 약 17곳이 같은 문구를 기록했고 그 뒤 skills-only 접수 성공 보고는 찾지 못함 | 2026-12-28 | **다음**: 디렉토리에서 설치해 쓰는 것을 실측한다. 새 버전은 새 ZIP 업로드 → 제출 → 게시(각각 사용자 승인). 이전 기록(아래 초안·재개 안내는 끝난 일이다): **11-22 01시 — 5.9.1 초안 업로드, 케이스 후속 문의.** 5.9.1 ZIP(`scripts/build-codex-zip.py`)을 새 버전으로 올림 → `5.9.1 · Draft`(기존 `5.4.2 · Draft` 는 목록에서 사라짐 — 초안은 하나만 유지되는 것으로 보임). 스킬 17개 전부 *Checks passed*, finding 은 Metadata 1건 *We are not accepting more skills-only submissions at this time.* — **Blocking 필터에 잡힘**. *Submit for review* 버튼은 활성이지만 차단 표시된 초안이라 **제출하지 않음**. 같은 날 01:26 KST 케이스 19674515 스레드(support@openai.com, 게시자 계정)로 후속 문의: 5.9.1 초안 상태와 11-12 스페셜리스트 상신 결과(5.2.0 판정 근거·skills-only 게시 대상 여부), 그대로 제출하면 심사되는지. — 이하 이전 기록: 케이스 17442948(15960350 에서 전환, 10-16 스페셜리스트 에스컬레이션)에 10-18 21:31 KST 초안 상태 회신. **10-20 09:32 KST 지원팀 회신(사람)**: skills-only 재개 시점 미정·권할 대체 제출 경로 없음, 5.2.0 사유·당시 요건 적용 여부는 담당 팀 확인 중, 추가 정보 불필요. **10-20 18:55 KST 후속 질문 2건 발송**(remote MCP 를 포함한 새 플러그인에도 skills-only 제한이 걸리는지 · local MCP 승인 파트너 allowlist 를 개인 개발자가 요청할 경로). **10-21 08:55 KST 회신**: MCP 포함 제출은 skills-only 와 다른 심사 경로지만 remote MCP 를 넣으면 접수 가능한지는 확인 불가, local MCP 는 승인 파트너 한정·개인 allowlist 경로 없음, 확인 질문 3건(With MCP 시도 여부·오류·local MCP 접근 제한 여부), 5.2.0 질문은 스페셜리스트 검토 중. **10-21 09:39 KST 답장 발송**(사실만: With MCP 미시도·자격 확인 중, 오류 없음, local MCP 미시도·allowlist 신청 가능 여부 문의). **10-22 09:36 KST 회신**: 내용 확인, 5.2.0 질문은 스페셜리스트 검토 중으로 결과 없음, allowlist 문의는 기록만, 추가 정보·조치 불필요. **11-11 02:11 KST 후속 문의 발송**(같은 스레드, support@openai.com): 선택 게시자 자격 기준과 개인 개발자의 신청·검토 가능 여부, 5.2.0 판정 질문 재확인. **02:12 자동 응답**: *"OpenAI doesn’t publish eligibility criteria or an application process for becoming a “selected publisher” for public directory access"*(OpenAI Verified 프로그램처럼 OpenAI 가 고른 개발자와 일한다는 안내뿐), 5.2.0 은 심사자 메모 원문을 달라고 함 → 포털 5.2.0 화면 재확인(메모·피드백·finding 모두 없음) 후 **03:10 KST 사실 회신**(붙일 메모가 없음, 개인 개발자 검토 가능 여부만 다시 요청). 이에 대한 자동 응답(케이스 번호 19674515 로 표기)이 플러그인 이름·제출 ID·5.2.0 검토 상태 화면 스크린샷을 요청 → **11-11 14:4x KST 회신**(사용자 위임): 플러그인 ID·5.2.0 버전 ID 와 5.2.0 화면 스크린샷(*5.2.0 · Changes required*, Findings 패널 비어 있음) 첨부. **14:40 자동 응답**: 화면 상태를 확인했다며 강력 새로고침·재로그인 뒤와 다른 브라우저 프로필에서도 재현되는지 물음 → 강력 새로고침으로 같은 화면 재확인(Findings 의 *Metadata checks* 문구가 *"Choose or upload a draft to check metadata."* — 초안 전용 검사라 제출본에는 원래 비어 보일 수 있음) 후 **14:58 KST 사실 회신**(재로그인·다른 프로필은 미확인, 5.2.0 판정 근거를 심사팀 사람에게 전달해 달라고 요청). **14:59 KST 회신**: *"Escalated to a support specialist; You can expect a response in the coming days."* — 스페셜리스트 회신 대기. **11-12 04:36 KST 지원팀 회신(케이스 19674515)**: *"The empty Findings panel does not establish that reason, and we have not yet obtained the underlying reviewer feedback."* — 빈 Findings 패널로는 5.2.0 사유가 서지 않으며 심사자 피드백 원문을 아직 확보하지 못했다고 명시. *"I’m referring both outstanding questions for specialist review: the basis for the 5.2.0 decision and any required changes, and whether your organization can be considered for skills-only publishing given the restriction blocking draft 5.4.2."* — **두 질문(5.2.0 판정 근거·요구 변경, 그리고 5.4.2 를 막는 skills-only 제한 하에서 우리 조직이 skills-only 게시 대상이 될 수 있는지)을 모두 스페셜리스트 검토로 상신**. *"We have your plugin ID, submission ID, screenshot, and hard-refresh result. No additional browser troubleshooting or resubmission of those details is needed at this stage. We also understand that hiway-kit contains skills without an MCP server."* — 플러그인 ID·제출 ID·스크린샷·강력 새로고침 결과를 확보했고 추가 조치 불필요, 킷이 MCP 없는 skills-only 임을 인지. *"We cannot yet confirm publishing eligibility, organization enablement, or a review completion date."* — 게시 자격·조직 활성화·검토 완료일은 아직 확정 불가, 진전 시 같은 케이스로 후속 회신. **정보 요청 아님 → 답장 없이 대기.** **With MCP 새 플러그인은 보류**(11-11 사용자 위임 판단 — MCP 서버를 올리지 않는 경로를 먼저 기다리고, 사람 회신 뒤 재검토). `openai/community-plugins`(OpenAI CDE 팀 운영 Codex repo 마켓플레이스, 디렉토리와 별개)는 외부 기여 PR 이 9-29 이후 하나도 병합되지 않아(유지보수자 PR 만 병합) 경로로 보지 않음. 비교 근거: 개인 개발자 `ChanMeng666/archlang` 이 skills-only 초안을 두고 **새 플러그인을 With MCP**(원격 HTTPS MCP, 도메인 검증, 리뷰 양식 5+3 케이스·영상)로 10-14 무렵 제출해 **11-01 공개**(1.50.1) — MCP 경로는 개인에게도 열려 있다. 재개되면 이 초안을 Submit(10-19 시도 — 차단 finding 이 있으면 Submit 버튼 비활성) |
| Codex 직접 마켓플레이스 (`codex plugin marketplace add This-HW/hiway-kit`) | 동작 — 스킬 인식 + 훅 신뢰 승인 후 SessionStart 주입(2026-10-05 감사 A 실측, codex 0.159.3). GitHub 형식 `This-HW/hiway-kit` 으로 빈 `CODEX_HOME` 설치 5.4.2 installed, enabled(codex-cli 0.160.1, 2026-10-19) **11-22**: codex-cli 0.170.0, 빈 `CODEX_HOME` 에 `codex plugin marketplace add This-HW/hiway-kit` → `codex plugin add hiway-kit@hiway-kit-marketplace` 로 **5.9.0 installed, enabled**(설치 루트 `plugins/cache/hiway-kit-marketplace/hiway-kit/5.9.0`). **12-28**: codex-cli 0.179.0, 빈 `CODEX_HOME` 에서 5.11.0 installed, enabled | 2026-12-28 | 없음 |
| awesome-codex-plugins (`hashgraph-online/awesome-codex-plugins`) | **등재** — [#697](https://github.com/hashgraph-online/awesome-codex-plugins/pull/697) 2026-11-11 15:14 KST 병합(기여 게이트·중앙 스캔 75/100 기준 통과, 관리자 승인). `plugins.json`·`.agents/plugins/marketplace.json` 에 `hiway-kit` 항목, 미러 번들 `plugins/This-HW/hiway-kit` = 5.7.1(`hooks/` 포함 — 원본 `plugins/common` 그대로). 제출: This-HW 포크, README *Development & Workflow* 에 1줄(사용자 위임). 생성기가 원본 저장소의 번들(`plugins/common`)을 가져와 자체 `marketplace.json`·hol.org 목록에 반영하며, 등재 조건은 카탈로그 측 HOL 스캐너 정규화 점수 75/100 이상과 리뷰 통과. 선행 조건 `SECURITY.md` 를 레포 루트에 추가(`48b45b3`, GitHub 비공개 취약점 신고 켬) — `plugins/common` 무변경이라 `directory` 브랜치는 `7355879` 그대로 **11-22**: 미러 번들이 원본을 따라 **5.8.0** 으로 자동 갱신된 것을 확인(카탈로그 생성기 주기 — 5.9.x 는 다음 주기). **12-28**: 미러는 5.9.1 | 2026-12-28 | hol.org 소유자 claim(무료, GitHub 로그인)은 사용자 선택, 유료 체크마크는 쓰지 않음. 새 버전이 미러에 반영되는지는 다음 릴리스 때 확인 |
| 커뮤니티 카탈로그 (`claude-community`, `anthropics/claude-plugins-community`) | `marketplace.json` 자동 동기화는 2026-08-13 이 마지막, 이후 수동 커밋만(최근 10-13 항목 삭제). 2,283개 중 hiway-kit 없음. 전임 `claude-code-kit` 항목이 v2.12.3(`292ba07e`) pin 으로 남아 있음 | 2026-11-06 | 조치 없음(읽기 전용 미러, PR 자동 종료). 구 `claude-code-kit` 항목 삭제는 **추진하지 않음**(11-06 사용자 결정 — 이미 보낸 10-18 문의는 철회하지 않고, 후속 독촉도 하지 않는다) |
| Antigravity | 공식 마켓플레이스는 **큐레이션** — 공개 레지스트리·커스텀 마켓플레이스 없음(`agy plugin install x@<mp>` 는 등록된 마켓플레이스만, 임의 이름은 `unknown marketplace`, agy 1.3.1 실측). 등재는 관심 신청 폼(antigravity.google/docs/marketplace)만 — **2026-10-07 제출**(신청자 thishw · 지원 창구 GitHub Issues · 문서 hiway.thishw.com/docs). 설치 경로: **GitHub URL**(`agy plugin install https://github.com/This-HW/hiway-kit` — 저장소의 `plugins/` 를 찾아 설치, `…/tree/main/plugins/common` 도 동작, agy 1.4.2 빈 HOME 실측 2026-10-18) 또는 로컬 디렉토리 — 스킬 15, 에이전트 0(`skipped`) | 2026-10-18 | 심사 회신 대기(폼 응답 이메일, 10-07 제출 후 0건). 등재 연락이 오면 README 설치 절에 반영 |
| skills.sh (Vercel `skills` CLI) | **등재** — [skills.sh/this-hw/hiway-kit](https://skills.sh/this-hw/hiway-kit), 스킬 15개(설치 텔레메트리로 자동 생성, 2026-10-19 첫 설치 후 확인). 레포 전용 스킬 3종에 `metadata.internal` 을 붙여 페이지의 설치 명령 `npx skills add this-hw/hiway-kit` 이 15개를 찾게 함(c7710ec, 전에는 3개만) | 2026-10-19 | 없음 |
| buildwithclaude.com (`davepoon/buildwithclaude` 마켓플레이스) | **등재** — PR [#488](https://github.com/davepoon/buildwithclaude/pull/488) 2026-10-19 19:51 KST 병합(관리자가 v5.4.2 `2315253` 의 훅·데이터 취급을 읽고 승인), 페이지 [buildwithclaude.com/plugin/hiway-kit](https://buildwithclaude.com/plugin/hiway-kit). 항목은 커밋 고정이라 새 버전은 반영되지 않는다. **10-27 갱신 PR [#575](https://github.com/davepoon/buildwithclaude/pull/575)**, 10-28 에 v5.5.1(`0d9bef8`)로 올림 — `version`·`source.sha` 만 변경. **10-28 16:16 KST 병합**(관리자 davepoon: *"5.5.1 matches plugin.json at the pinned commit, and the hooks still point at the plugin's own scripts."*), 페이지에 5.5.1 표시 확인, `plugins/common` 차이는 Cursor 매니페스트 추가·버전 표기뿐, Schema Validation·Integration Tests 통과. **12-28**: 페이지는 5.5.1, 5.11.0 갱신 PR [#1271](https://github.com/davepoon/buildwithclaude/pull/1271) 열림(CI 통과) | 2026-12-28 | #1271 관리자 병합 대기 |
| Cursor — cursor.directory(커뮤니티) · 공식 Marketplace | **제출**(2026-10-23 02:3x KST, GitHub OAuth `Email addresses (read-only)` 만 승인, 사용자 지시). 페이지 [cursor.directory/plugins/hiway-kit](https://cursor.directory/plugins/hiway-kit) — *"Scanning your plugin… it will appear publicly once the security agent finishes. This plugin is unpublished and hidden from the directory."*  **03:3x KST 재확인**: 스캔 배너 사라지고 페이지 표시(*Agents (15) · Skills (15) · Hooks (1)*) — 단 `/plugins` 검색 `hiway` 는 *"No plugins to show yet."*, 익명 요청은 Vercel 확인 화면(429)에 막혀 비로그인 공개 여부 미검증. **05:5x KST 소유자 메뉴 확인**: `Edit · Submit for verification · Unpublish · Delete` — 즉 **게시됨**(Publish 버튼 없음). 검색 `hiway` 는 여전히 미노출(같은 검색 `review` 는 결과 있음 — 검색 자체는 동작). 같은 시각 **Submit for verification 요청**(무료, 사용자 지시): *"Verification requested. We'll review it shortly."* **공식 Cursor Marketplace(큐레이션, cursor.directory 와 별개 큐) 신청 — 2026-10-27 23:3x KST**,  [cursor.com/marketplace/publish](https://cursor.com/marketplace/publish) — 연락처 게시자 연락 메일, 조직명 This-HW·핸들 `this-hw`, 로고 `plugins/common/assets/icon.png`(raw URL). 동의 체크박스 없이 제출 시 Publisher Terms(2026-05-06 판) 동의 — 수수료·독점·소유권 이전 없음, 플러그인은 무료여야 함, 배상(indemnity)·중재 조항, Anysphere 에 호스팅·배포·홍보용 비독점 라이선스. 확인 문구: *"Thanks for applying. We've received your submission. We'll follow up at marketplace-publishing@cursor.com once we review your plugin."* (상태 페이지 없음, 결과는 메일) | 2026-10-27 | cursor.directory 검증 결과·검색 노출 확인, 공식 마켓플레이스 심사 메일(게시자 연락 메일) 대기 |
| mcpmarket.com (Agent Skills) | **제출**(2026-10-23, 무료 대기열 — 유료 즉시 등록 미선택): *"Submitted! You're in the free queue — current wait is ~4–6 weeks. We'll email you when it's live."* | 2026-10-23 | 게시 메일 대기 |
| claudemarketplace.net | **제출**(2026-10-23 02:44 KST, 운영 계정 → 사이트가 안내한 제출 메일). **16:36 KST 회신**(정형 답장 — hiway-kit 을 "MCP server", "Creative category" 로 지칭): 무료 등재는 *"a contextual link back to ClaudeMarketplace from your website, blog, or documentation"* 조건, Featured $20/월, One-Time $30 | 2026-10-27 | **건너뜀**(10-27 사용자 결정) — 개인 운영 제3자 사이트라 역링크 조건(링크 교환)·유료 모두 수용 안 함. 회신 안 함 |
| skillsmp.com | **인덱싱됨**(GitHub 자동 인덱싱, 제출 폼 없음) — 10-23 `claude-code-skill` topic 추가 후, 10-27 브라우저 검색 `hiway` 에 `using-hiway-kit` 이 나오고 저장소 페이지 [skillsmp.com/creators/this-hw/hiway-kit](https://skillsmp.com/creators/this-hw/hiway-kit) 존재(익명 curl 은 403) | 2026-10-27 | 없음 |
| claudemarketplaces.com | 미등재 — GitHub 자동 인덱싱(제출 폼 없음). 10-27 검색 `hiway` 는 무관 MCP 1건만 | 2026-10-27 | 인덱싱 확인 |
| claude-plugins.dev (`Kamalnrf/claude-plugins`) | 미등재 — 레지스트리가 공개 GitHub 플러그인·스킬을 자동 수집(제출 폼 없음). 10-27 API `api/plugins?q=hiway`·`api/skills?q=hiway` 0건, `api/resolve/This-HW/hiway-kit/hiway-kit` 은 not found. 수동 경로는 "Index request" 이슈뿐인데 최근 것 대부분이 댓글 0·열린 채 | 2026-10-27 | 인덱싱 확인(요청 이슈는 효과 근거가 없어 보류) |
| VoltAgent/awesome-agent-skills | 미제출 — 규칙이 *"Skill must have real community usage … Brand new skills that were just created are not accepted"* (CONTRIBUTING.md). 10-27 기준 스타 3 | 2026-10-27 | 사용 실적이 쌓이면 재검토 |
| aitmpl.com (`davila7/claude-code-templates`) | 미제출 — 개별 컴포넌트(에이전트·명령) 단위 카탈로그라 킷 전체 등재 형식이 없음, 최근 병합은 관리자 본인 PR 뿐 | 2026-10-23 | 보류 |
| awesome-claude-code (`hesreallyhim/awesome-claude-code`) | 미제출 — 규칙상 **사람이 웹 이슈 폼으로만** 제출(자동화·`gh` 금지) | 2026-10-19 | 사용자가 recommend-resource 폼 제출(카테고리 Agent Orchestration > SDLC) |

Claude 디렉토리 제출 포털: claude.ai → Directory → Submissions(개인 저자는 `platform.claude.com/plugins/submit`).

## (기록) 2026-09-28 ~ 10-05 — `hiway-kit` 을 Claude 디렉토리 포털에 제출한 경과

> 아래 절들은 시점별 기록이다. 현재 상태는 위 요약표가 정본이다. 2026-09-25 이전의 "외부 제출 =
> community 카탈로그 등재" 전제는 포털 공개로 대체됐다.

2026-09-25 Anthropic 이 디렉토리 제출 포털을 공개했다
([공지](https://claude.com/blog/build-plugins-for-claude) · [문서](https://claude.com/docs/plugins/submit)).
아래 "커뮤니티 카탈로그" 절들은 그 이전 경로의 기록이다.

| 항목 | 값 |
| --- | --- |
| 제출 경로 | claude.ai → Directory → **Submissions** → 새 제출 → 플러그인 번들 (Max 플랜 게시자 계정) |
| 소스 | `This-HW/hiway-kit` · 경로 `plugins/common` · 브랜치 `main`(추적) · 제출 시점 `393e124` |
| 포털 검증 | **통과** — 7 checks, 경고 3, 정책 보류 3 |
| 게재 대상 | **Claude Code 만** (Cowork·채팅 앱 해제 — 훅·에이전트·Python 스크립트가 그 표면에서 검증된 적 없음) |
| 데이터 처리 답 | 개인정보 읽기/저장 No · 선언 외 전송 No · 보존 없음 · 18세 미만 대상 No (근거: README "Data handling") |
| 업데이트 | **GitHub push webhook 연결**(hook id `686731192`, ping 200) · 자동 게시 on(첫 버전은 심사자 승인 필요) |
| 상태 | **Published — Claude Code 에 공개(2026-09-29, v5.0.3)**. 이후 버전은 Auto-publish(스캔 통과 시 자동 공개) — **2026-11-04 부터는 모든 버전이 심사자를 거친다**(요약표) |

**정책 보류 3건과 판단** (포털 원문 요지):

1. *사용자 머신의 자격증명 사용* — `skills/mcp-builder/SKILL.md` 가 <!-- doc-ref-ok: 전임 킷의 파일(포털 거부 기록) --> MCP 서버 예시 코드에서 `API_KEY`
   환경변수와 `modelcontextprotocol.io` 링크를 함께 담는다. 스캐폴딩 **설명 예시**다. 문구를 정리하면
   보류가 사라진다(후속 후보).
2. *같은 항목의 교차 판정* — `auto-dev` 의 `checklist pass <id>` 를 비밀번호 도구 `pass` 로, `review` 의
   `$ARGUMENTS` 를 외부 전송으로 읽었다. **오탐.**
3. *검증기가 따라가지 못한 스크립트* — Python 훅 5개. 훅 플러그인의 필연이다. 포털 안내대로 심사자가 읽는다.

경고 "내려받아 바로 실행" 2건(`eval-forge`, `hooks/examples/README.md`)은 `*verify*.sh` 같은 **파일명 패턴
표기**를 오인한 것 — 실제 다운로드·실행 명령은 없다. 경고 "아이콘 없음"은 GitHub 아바타로 대체된다.

**v4.0.4 재스캔(2026-09-28 21:0x KST, `5c9c72d`)** — 보안 스캔 통과, "Version passed, ready to publish", 사람 심사
대기. 남은 발견: 경고 *사용자 머신의 자격증명 사용*(이번엔 `.claude-plugin/plugin.json` 에 귀속 — 플러그인 안에서
환경변수 자격증명을 읽는 코드는 grep 0건이고, 자격증명 이름은 `protect-sensitive` 훅의 탐지 패턴과 그 테스트
픽스처에만 있다), 경고 *내려받아 바로 실행* 2건(위와 같은 오인, 문서 전용이라 포털 안내상 조치 불요), 정보 *훅 사용*,
정보 *이미지 무검사 통과*(4.0.4 의 `assets/icon.png`).

**v5.0.0 재스캔(2026-09-29 00:1x KST, `3f9d191`)** — 보안 스캔 통과, 사람 심사 대기. 남은 발견: 경고 *사용자 머신의
자격증명 사용*(여전히 `.claude-plugin/plugin.json` 귀속 — v5 에서 가짜 키 테스트 픽스처를 배포물 밖 `tests/hooks/` 로
옮겼는데도 남았으므로 **그 픽스처가 원인이 아니었다**), 경고 *내려받아 바로 실행* 1건(2건→1건: `eval-forge` 가 레포 전용으로
빠지며 사라졌고 `hooks/examples/README.md` 만 남음 — 그 문서의 `uv run`·`npm publish`·`docker push` 같은 **명령 이름 표기**
로 보인다. 포털 안내상 문서 전용이면 조치 불요라 추측으로 문구를 바꾸지 않았다), 정보 *훅 사용*·*이미지 무검사 통과*.

**공개(2026-09-29)** — v5.0.3(`59f1c06`)을 디렉토리 팀이 10:19 KST 무렵 **승인**, 10:42 KST Publish 요청 → **Published,
Listed in Claude Code, "Live in the directory"**(포털 표기). 포털 안내상 새 목록이 디렉토리에 보이기까지 최대 1시간 —
공개 직후 `claude.ai/directory` 검색과 `anthropics/claude-plugins-official` 카탈로그에는 아직 없었다. **설치 명령은
소비자 쪽 카탈로그에서 실제로 확인한 뒤에만** CLAUDE.md·README 에 적는다. 이후 버전은 Auto-publish On(스캔 통과 시 자동 공개).

**공개 후 소비자 쪽 반영 확인(2026-09-29 11:57·13:41 KST)** — 포털은 "Live in the directory"(최대 1시간 안내)지만 3시간이 지나도
소비자 쪽 어디에도 없다: `claude.ai/directory` 검색(Code 모드 포함) 결과 없음, `anthropics/claude-plugins-official` 의
`marketplace.json` 314개 중 0, 그 저장소 마지막 커밋 2026-09-28T13:14Z·관련 PR 없음. `claude plugin marketplace list --json`
에는 claude.ai 디렉토리가 마켓플레이스로 잡히지 않는다("Anthropic Directory — browse on claude.ai" 로만 표시). 문서상 Claude
Code 는 이 디렉토리를 `claude-plugins-official` 로 노출하므로 그 카탈로그 갱신을 기다린다. 설치 명령은 반영 확인 전까지 쓰지 않는다.
16:43 KST(공개 후 6시간) 재확인도 같음. 포털은 이후 문서 커밋(`7335bc1`)을 Auto-publish 로 반영했다 — 자동 공개는 동작한다.
16:46 KST 기존 티켓(#139370002) 스레드로 디렉토리 팀에 "Claude Code 전용 목록의 추가 반영 단계가 있는가, 어디서 보이는가"를
사실만 적어 문의했다.
19:47 KST(공개 후 9시간) 재확인도 같음 — 검색 결과 없음, 카탈로그 314개 중 0·새 커밋 없음, 디렉토리 팀 회신 없음(스팸·휴지통 포함).
22:49 KST(공개 후 12시간) 재확인도 같음. 다음 확인은 09-30 오전.
09-30 09:50 KST(공개 후 약 하루) 재확인도 같음 — 카탈로그 저장소는 09-29 21:00Z·21:28Z 에 다른 플러그인 경로 변경으로 갱신됐지만
hiway-kit 은 없다(314개 중 0). 이후 버전은 계속 자동 공개(현재 v5.1.x). 10:02 KST 같은 티켓 스레드에 후속 문의.
09-30 15:04 KST 재확인도 같음 — 검색 "No results match “hiway”", 카탈로그 314개 중 0(마지막 커밋 09-29 21:28Z), 포털은 v5.2.0 까지
자동 공개, 10:02 이후 디렉토리 팀 회신 없음. 다음 확인은 10-01 오전 10시경.
10-02 17:50 KST 재확인 — 여전히 미노출(검색 결과 없음, 카탈로그 315개 중 0 — 마지막 커밋 09-30 20:11Z), 포털은 **v5.2.2 Live**(자동 공개 정상),
티켓 회신 없음. **추적 공백**: 매시간 추적을 걸어 둔 세션이 10-01 02:42 KST 께 종료돼 약 40시간 추적이 멈췄다(cron 은 세션 한정) — 10-02 에
plan-control 세션이 v2 지시문으로 다시 걸었다.

**정정 — 소비자 노출 경로(2026-10-02, 공식 문서 확인)**: 위 기록은 "Claude Code 는 이 디렉토리를 `claude-plugins-official` 로 노출"을
전제로 그 카탈로그를 감시했는데 **틀렸다.** code.claude.com/docs/en/plugins/publish 원문: *"Anthropic's official marketplace,
`claude-plugins-official`, doesn't take submissions through the directory portal."* · *"A person who installs your plugin from the directory on
claude.ai has it on their account, and Claude Code loads it as `<name>@synced`."* anthropic-marketplaces 문서는 커뮤니티 마켓플레이스
(`anthropics/claude-plugins-community`, 이름 `claude-community`)를 *"Third-party plugins that their authors submitted to Anthropic"* 로 정의하고,
그 레포 README 는 *"synced nightly from Anthropic's internal review pipeline"* 이라 적는다. 그래서 노출 확인 대상은 ① claude.ai 디렉토리 검색
② 커뮤니티 미러 `marketplace.json` 이다. 실측(10-02): ① 결과 없음 ② 2,283개 중 hiway-kit 0 — `marketplace.json` 의 자동 동기화 커밋은
2026-08-13 이 마지막이고 이후는 수동 추가(08-21·08-24·10-01)뿐이다. 구 `claude-code-kit`(`292ba07e` 고정)이 아직 남아 있다(삭제 요청 미처리).
소비자 설치 안내는 노출 확인 뒤 "claude.ai 디렉토리에서 추가 → Claude Code 에 `hiway-kit@synced`" 형태로 쓴다(CLI 설치 명령이 아니다).

**목록 정보 갱신(2026-10-02)** — 제품 사이트 https://hiway.thishw.com/ 공개(v5.2.2 에서 plugin.json homepage 교체)에 맞춰 반영을 시도했다.
Listing 탭의 Homepage·Documentation·Support·Privacy 행은 **편집기가 아니다**(*"Nothing was kept for this detail when the submission was
created"* — 제출 시점 `plugin.json` 값을 보여 줄 뿐, 상단 Edit 은 Settings). **아이콘만** 포털에서 올릴 수 있어 `plugins/common/assets/icon.png`
(512×512)를 업로드했다 → *"Icon uploaded. It's waiting for review."* URL 4종(Homepage·Documentation `/docs/`·Support GitHub issues·Privacy
`/privacy/`)은 18:04 KST 같은 티켓 스레드로 디렉토리 팀에 갱신을 요청했고, 노출 문의도 다시 적었다.

**결론 — 이미 설치된다(2026-10-05 실측)**: Claude Code 에는 문서에 이름이 없는 **내장 마켓플레이스 `anthropic-plugin-directory`**
(`claude plugin marketplace list` → *"Source: Built in (Anthropic Directory)"*)가 있고, `claude plugin install hiway-kit@anthropic-plugin-directory`
가 **성공**한다 — 임시 폴더 local 범위, 그리고 **claude.ai 로그인 없는 빈 `CLAUDE_CONFIG_DIR`** 에서도. 음성 대조(`no-such-plugin-zz9@…`)는
`not_found` 로 실패해 판별력이 있다. 설치본은 v5.2.2(`5.2.2-79cbfe860780` = 그날 main HEAD — 자동 공개 정상). 검사용 설치는 즉시 제거.
그동안 "미노출"로 본 것은 **틀린 곳을 본 것**이다: 공식 카탈로그(포털 제출을 안 받음)·커뮤니티 미러(동기화 정지)·claude.ai 웹 검색(아직 안 보임)
만 확인했다. README·CLAUDE.md 설치 안내에 이 경로를 추가했다(직접 마켓플레이스와 **둘 중 하나만** — 둘 다 설치하면 스킬·훅이 두 번 로드).
참고: `claude plugin details` 는 두 설치 모두 *Agents (0)* 로 표시하지만 캐시엔 `agents/{dev,meta,planning}/` 15개가 있고 세션에서 로드된다
— 하위 폴더를 세지 않는 표시 문제로 본다. **→ 5.3.0 에서 `agents/<name>.md` 로 평탄화해 우회했다**(Claude Code 가 하위 폴더 에이전트를 집계·표시하지 않음 — 세션 로드는 정상).

**10-05 재확인** — 여전히 미노출(claude.ai 디렉토리·claude.com/marketplace 검색 결과 없음, 커뮤니티 미러 2,283개 중 0·`marketplace.json`
마지막 커밋 10-01 수동 추가), 포털 v5.2.2 Live, 10-02 18:04 이후 디렉토리 팀 회신 없음. 10-02 에 올린 아이콘은 *"This icon wasn't
reviewed in time, so its image was deleted"* — **심사 없이 만료**됐다(Anthropic 쪽 심사 정체로 보임). 같은 파일로 Replace 재업로드
(*"waiting for review"*), 17:37 KST 같은 티켓 스레드로 상태 확인·목록 URL 갱신 재요청. 추적 cron 은 세션이 쉬는 동안만 돌아
10-04 10:44 ~ 10-05 17:25 사이 약 31시간 실행되지 않았다.

**10-12 재확인** — 포털 v5.4.1 Live. 10-05 에 다시 올린 아이콘이 **또 Expired**(심사 없이 만료, 두 번째) → 같은 파일로 Replace 재업로드,
*"Waiting for review"*. Listing URL 4종은 여전히 제출 시점 값(Homepage github·나머지 No value), 디렉토리 팀 회신 없음(10-05 17:37 이후 메일 0건),
claude.ai 디렉토리 'hiway' 검색 미노출.

**10-16 OpenAI 재확인** — 5.2.0 이 *Changes required* 로 바뀌어 있었다(언제 바뀌었는지 모른다 — 두 Gmail 계정 어디에도 심사 결과 메일이 없고 버전 페이지에도 사유가 없다). 페이지의 *Upload plugin to make changes* 가 다시 활성이라 10-12 에 만든 probe ZIP(5.4.1, 약관=LICENSE URL)을 초안으로 올렸다 — 이 버튼은 `<input type=file>` 이 없어 자동화의 파일 선택이 안 열리고, 버튼의 `drop` 핸들러에 파일을 떨어뜨리면 된다. 판정: 메타데이터 차단 **1건** `We are not accepting more skills-only submissions at this time.` · 스킬 15/15 `Checks passed`. 다른 개발자도 같은 문구를 받았다(github.com/bompus/swarmail PR #118, 10-09 — 그쪽은 "다른 AI 어시스턴트 이름을 리스팅에 씀"도 받았지만 킷은 받지 않았다). 지원 케이스 15960350 의 09-30 회신(ChatGPT 워크스페이스 Skills 일반 안내 — 질문과 어긋남)에 그동안 답하지 않았던 것을 이번에 구체 질문 3개로 회신했다. 추적 공백: 10-12 이후 추적 cron 을 다시 걸지 않아 4일간 확인이 없었다.

**10-18 전 채널 재점검** — 10-16 이후 매시간 추적에서 메일·포털 변화 0건. 그날 한 일:
- OpenAI: 5.4.2 ZIP(`build-codex-zip.py --out`, 약관=LICENSE URL)을 같은 플러그인에 **초안으로 재업로드**(대화상자 이름이 이미 초안이 있으면
  *Create draft from ZIP* 대신 *Reupload draft* 다). 결과 `5.4.2 · Draft`, Review status *Needs attention*, 메타데이터에 홈페이지
  `hiway.thishw.com`·개인정보 `/privacy/`·약관 LICENSE URL 반영, 차단 1건 그대로 — *We are not accepting more skills-only submissions at this time.*
  케이스 17442948 스레드에 초안 상태를 21:31 KST 회신. 10-19 사용자 승인으로 *Submit for review* 를 눌렀으나 대화상자의 **Submit 이 비활성**
  — *Required for submission · Resolve the issues shown for this plugin before submitting.* 차단 finding 이 있으면 포털이 제출을 받지 않는다(동의 6항목은 체크 전 중단).
- Claude: 포털 v5.4.2 Live. 10-12 에 올린 아이콘이 **세 번째로 무심사 만료**(*This icon wasn't reviewed in time, so its image was deleted*)
  → Replace 재업로드(*waiting for review*). Listing 의 Documentation·Support·Privacy 는 여전히 *No value*. claude.ai/directory 'hiway' 검색 미노출.
  관리 목록에 전임 `claude-code-kit` 제출 2건(*Scan passed*·*Needs changes*) 잔존. 이 넷을 21:34 KST 티켓 스레드로 후속 문의.
  `claude-plugins-official` 315개에 hiway-kit 없음 — 이 카탈로그는 Anthropic 큐레이션이라 포털 제출로 들어가지 않는다(10-02 정정 절).
- Antigravity: agy **1.4.2** 에서 GitHub URL 설치가 된다 — `agy plugin install https://github.com/This-HW/hiway-kit` 이
  *Found bulk plugins directory … plugins* 로 `plugins/common` 을 찾아 hiway-kit 5.4.2 를 설치(스킬 15·규칙 14, 에이전트·훅 *skipped*),
  `…/tree/main/plugins/common` 도 같은 결과(빈 HOME, 검사 후 삭제). README 설치 절에 반영. 관심 신청 폼 회신은 10-07 이후 0건.

**11-11 OpenAI skills-only 차단의 성격** — 10-16 부터 받은 *We are not accepting more skills-only submissions at this time.* 를
"접수 일시 중단"으로 읽어 왔다. 11-10 15:52 UTC 커뮤니티 스레드 [t/1400892](https://community.openai.com/t/1400892)
(*"Skills only" missing from Create plugin — verified Business identity available*)에 `OpenAI_Support` 가 답했다:
*"Skills-only plugins do not require an MCP server. However, public directory submission remains limited to selected publishers,
so an approved Business identity alone does not guarantee access to that submission path. The Plugin guidelines also note that
Skills-only listings may have additional eligibility requirements."* — 재개 대기만으로 풀린다는 근거가 없어졌다.
같은 날 공개 저장소 조사에서 10-08~11-07 사이 약 17곳이 같은 문구를 기록했고, 반응은 대기 또는 remote MCP 를 붙여
*With MCP* 로 새 플러그인 제출 두 갈래였다(skills-only 접수 성공 보고는 찾지 못함). 킷의 Codex 설치는 직접 마켓플레이스로 이미 된다.

**스캔 경고 원인 실측(2026-09-29, v5.0.1~5.0.3)** — 포털의 **Validate**(Submit new → Plugin bundle → 저장소 칸에
`https://github.com/<owner>/<repo>/tree/<branch>/<path>` → Validate, 저장·제출 없이 검사만)를 조사용 브랜치에 돌리면
**근거 파일·문구까지** 나온다(Review 탭은 제목만 보여 준다). 이걸로 이분 탐색했다(브랜치 16개, 끝나고 전부 삭제):
- *내려받아 바로 실행* = `hooks/examples/README.md` 의 단어 `` `eval` `` → 5.0.2 에서 제거, 재검증으로 소멸 확인.
  (5.0.1 의 `uv run` 추정은 틀렸다.)
- *사용자 머신의 자격증명 사용*(정책 보류) = "환경 읽기"+"밖으로 보내기" 두 표면의 결합. 표기를 걷어낼 때마다 근거가 옮겨 가
  최종적으로 `protect-sensitive` 의 **차단 경로 목록**(`~/.ssh`·`~/.aws`) 하나로 양쪽이 성립 → 보안 기능이라 코드 유지.
  배포 README 에 경로를 **글자 그대로** 적으면 근거가 하나 더 생긴다(5.0.2 에서 밟고 5.0.3 에서 되돌림).
  포털 안내("무관하면 제출에 밝혀라")에 따라 2026-09-29 00:40 KST `directory@anthropic.com` 에 근거와 함께 설명 메일.
- *검증기가 따라가지 못한 스크립트*(정책 보류) = Python 훅 5개. 포털 안내상 심사자가 읽는 항목.

**v5.4.0 사전 검증(2026-10-05, `probe-v540`)** — 플러그인 루트에 `evals/`(`claude plugin eval` 케이스 5개)가 처음 실리는
릴리스라 Validate 를 먼저 돌렸다. 1차(`d40846b`): *자격증명 사용* 보류의 근거가 **`evals/debug-fires/case.yaml` 의
트레이스백 픽스처 문자열 `os.environ["DATABASE_URL"]`** 로 옮겨 가 있었다 — 피할 수 있는 근거라 `LOG_LEVEL` 로 바꿨다(`13ed522`).
2차: 근거가 종전 바닥(`protect-sensitive` 의 `printenv/env/export -p/set` 탐지 패턴)으로 돌아왔고 그 외 변화 없음 —
*검증기가 따라가지 못한 스크립트*(훅 5개)·노트 2건(아이콘 무검사·기존 제출 존재)은 종전과 같다. `evals/` 자체는 아무
발견도 내지 않았다. 교훈: **픽스처 문자열도 스캔 표면이다** — 자격증명처럼 보이는 환경변수 이름은 배포물 안 픽스처에 넣지 않는다.

**v5.7.2 사전 검증(2026-11-09, `probe-572` ~ `probe-572m`)** — 후보 `7707e0d` 의 무훅 트리 Validate 는 통과·경고 5·보류 2로
`directory`(`7355879`, v5.7.1)와 개수가 같았지만, *자격증명 사용* 보류의 "send data" 근거가 종전 바닥(`protect-sensitive.py` 의
`"ssh"]`)에서 **`agent write-tests body: a command assembled at run time: ·$`** 로 옮겨 갔다. 이분 탐색(변형 13개): write-tests 를
v5.7.1 원문으로 되돌리면 바닥 복귀, 새 "테스트 위치" 절의 항목 1 **첫 줄만** 넣어도 재현 — 원인은
`` `pyproject.toml`·`pytest.ini`·`setup.cfg` 의 `testpaths` `` 처럼 **에이전트 본문에서 코드 스팬을 `·` 로 잇는 줄**이다(백틱 명령
치환을 이어 붙인 명령으로 읽는 것으로 보인다). 자리표시자·글롭·줄 끝 `·`·다른 문장은 무관했다. 항목 1 을 코드 스팬 없이 다시 쓴
판(`probe-572m`)에서 근거가 바닥으로 돌아오고 경고·보류 구성이 v5.7.1 과 같음을 확인 — 그 문구로 5.7.2 에 싣는다. 조사용
브랜치는 판정 후 전부 삭제.

**목록 정보는 제출 시점에 고정된다.** Listing 탭이 각 행의 출처를 `plugin.json key:` 로 밝힌다 — `icon`,
`documentationUrl`, `supportUrl`, `privacyPolicyUrl` 이 비어 있어 아이콘은 GitHub 아바타로 대체됐다. 그러나 포털 원문이
*"Newer versions don't update them here"*, 문서가 *"name and short description follow the live version"* 이므로 지금
키를 더해도 이 제출의 목록은 바뀌지 않는다. **그래서 넣지 않았다** — 공개 후 목록 편집 수단이 생기면 그때 채운다.
(당시 두 번째 근거였던 "스키마에 없는 키라 `claude plugin validate` 가 경고하고 로드 시 제거한다"는 낡았다 — Claude Code
2.1.281(2026-09-23)부터 listing 키를 경고하지 않고, 로컬 2.1.289 `validate --strict` 가 rc=0 이다(2026-10-05 감사 C). 첫 근거는 유효하다.)
5.2.2 에서 `homepage` 를 제품 사이트(`https://hiway.thishw.com/`)로 바꿨지만 이 목록 정보는 위 이유로 **제출 시점 값 그대로**다 —
새 홈페이지는 직접 마켓플레이스·Codex 매니페스트(다음 업로드부터)에 반영된다.

**전임 킷 정리(2026-09-28)**: 관리 화면에 `claude-code-kit` 제출 2건(`597867fb-…` needs changes,
`bc35fcf0-…` 검사 통과·미공개)이 남아 있었다. 포털엔 셀프 삭제가 없어(메뉴는 "Contact Anthropic" =
`mailto:directory@anthropic.com` 뿐) **삭제 요청 메일을 보냈다** — 두 제출 철회·삭제, 미공개 건 공개 금지,
구 커뮤니티 카탈로그의 `claude-code-kit` 항목(v2.12.3 `292ba07e` 고정) 제거. 처리 결과는 연락 메일로 온다.

**필수 동의 4개 중 "선언된 구성 밖에서 자격증명 유출·코드 실행 없음"** 은 포털이 스스로 요약에
"Runs code locally: 5 hooks" 로 훅을 선언된 로컬 실행으로 표시하므로, 선언되지 않은 실행·유출에 관한
진술로 판단하고 확인했다(배포 훅 네트워크 호출 0 — grep 확인).

## (역사) Status — 구 커뮤니티 카탈로그, 전임 킷 기록

- **v2.7.0** tagged and ready — 2026-06-14 (core-only consolidation + native foundation + git-subdir distribution)
- Recovery point before consolidation: tag `v2.6.0-with-domains`
- [x] Submit via web form — 2026-06-14
- [x] **등재 확인** — 2026-07-07: `anthropics/claude-plugins-community` 카탈로그
  (당시 2,199개)에 `claude-code-kit` 등재 확인.
- [x] **pin 자동 전진 메커니즘 실측 확정** — 2026-07-07, 카탈로그 레포 커밋 히스토리 분석:
  - 카탈로그는 `bump(<plugin>): old → new` 커밋(자동 PR)으로 기존 항목 pin을 전진시킨다.
    우리 항목 실례: `bump(claude-code-kit): 0a5629e0 → d7f80c92` (2026-07-03T17:58Z, #754).
  - 배치 주기(2026-07 관측): 매일 ~17:00–18:30 UTC (07-02·03·04·06 관측; 07-05 스킵).
    **이 관측은 2026-09-08 재실측에서 무너졌다 — 아래 절 참고.**
  - 버전 무변경 커밋(예: chore)은 bump되지 않는 것으로 관측됨 — 릴리스 체크리스트의
    버전 범프 규율이 카탈로그 전파의 전제.
  - 재제출 불필요. 즉시성이 필요하면 직접 마켓플레이스 경로(당시 `This-HW/claude-code-kit`).

> 확인 방법: 아래 raw 카탈로그에서 `claude-code-kit` 검색.
> https://raw.githubusercontent.com/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json

## (역사) 2026-09-08 재실측 — pin 자동 전진을 **신뢰할 수 없다**

위 2026-07 관측(매일 배치, 재제출 불필요)은 **더 이상 성립하지 않는다.** 전임 킷
`claude-code-kit` 항목을 기준으로 실측했다:

| 관측 | 값 |
| --- | --- |
| 그 항목 마지막 bump | **2026-08-09** — `d0a5752c → 292ba07e` (#1961), 즉 **v2.12.3** |
| 그 이후 미반영 릴리스 | 2.13.0 → **2.20.0** (164 커밋) |
| `marketplace.json` 커밋 **300개** 중 그 항목 bump | **1건**(위 8/9 건) |
| 카탈로그 미러 레포 최종 커밋(경로 무관) | **2026-08-24** — 이후 전체가 조용 |
| 카탈로그 README 의 서술 | 여전히 *"synced nightly"* |

**두 가지가 겹쳐 있다.** 8/9~8/24 사이 카탈로그는 다른 항목(`qodo`·`inkbox` 등)을 bump
하고 있었으므로 **그 구간엔 그 항목만 누락**됐고, 8/24 이후로는 **미러 전체가 멈췄다.**

**근본 원인을 특정했다.** pin 전진 워크플로 `Bump Plugin SHAs` 가
**`disabled_manually`** 이고 **2026-08-13 이후 0회 실행**됐다. 우리 항목은
`freeze-shas.txt` 에 없고 막힌 bump PR 도 없다.

**정지 범위는 카탈로그 전체다** `[researched: GitHub API, n=60 무작위 표본]`:
업스트림이 2026-08-14 이후 움직인 항목 **11건 중 bump 된 것 0건**
(`tavily` 3개월·`email-assistant` 5개월 뒤처짐). 신규 등재도 8/21 이 마지막이고,
`Add referodesign` PR(#2355)이 **8/11부터 열린 채**다. 레포 전체 커밋이 8/24 이후 0건.

**자매 카탈로그는 정상이다** — `claude-plugins-official`·`knowledge-work-plugins` 는
2026-09-04 에도 bump 를 머지했다. **community 카탈로그만 멈췄다.**

왜 멈췄는지는 `[unresolved]` — 정책 변경인지 일시 중단인지 밖에서 구분할 근거가 없다.
전수 근거와 재현 명령: **`docs/research/2026-09-08-plugin-directory-status.md`**

**`hiway-kit` 제출에 대한 함의 — 두 가지.**

1. **제출이 승인돼도 즉시 보이지 않을 수 있다.** 등재 확인을 "제출 다음 날" 로 잡지 마라.
2. **등재 후에도 pin 은 크게 뒤처질 수 있다.** 릴리스 안내에서 카탈로그 경로를 "최신" 이라
   부르지 않는다. 즉시성이 필요한 사용자는 직접 마켓플레이스로 보낸다.

**뜻밖의 부수 관측**: 전임 킷의 pin 이 크게 뒤처져 있던 덕에, 2026-09-07 그 레포의 플러그인
이름이 일시적으로 `hiway-kit` 이었던 구간이 **카탈로그 사용자에게 노출되지 않았다.**
등재명과 실물이 어긋난 상태였는데 아무도 그것을 받지 못했다 — **운이지 설계가 아니다.**
레포 분리(`docs/specs/2026-09-07-hiway-program-design.md`)는 이 운에 기대지 않기 위한 결정이다.

## (역사) Submission Info — 전임 킷 `claude-code-kit` 의 등재 기록

> 아래 표는 **2026-06-14 제출 당시의 고정 기록**이다. 현재 킷(`hiway-kit`)의 제출은
> 맨 아래 "개명 — 재제출" 절이 다룬다. 두 항목은 카탈로그에서 별개 리스팅이다.

| Field | Value |
|---|---|
| Plugin Name | `claude-code-kit` |
| Submitted Version | `2.7.0` (제출 시점 고정 기록 — 현재 버전은 CHANGELOG 참조) |
| Description | Turn any task into production-ready code. Specialized agents automatically handle planning, implementation, code review, and security scanning for any stack. |
| Source Type | `git-subdir` |
| Repository | `This-HW/claude-code-kit` |
| Path | `plugins/common` |
| Ref | `main` (tag: `v2.7.0`) |
| Category | `development` |
| Homepage | https://github.com/This-HW/claude-code-kit |
| License | MIT |
| Author | This-HW (연락 메일은 매니페스트의 `author` 참조) |

> 참고: `marketplace.json`의 source가 이미 `git-subdir`로 설정되어 있어, 제출 정보와
> 실제 배포 구성이 일치한다.

## Install Commands

`@` 뒤는 마켓플레이스 `name` 필드다(repo 이름이 아니다 — community 카탈로그의 name 은
`claude-community` 로 실측 확인, 2026-07-07).

**현재 킷 `hiway-kit`** — 두 경로 중 **하나만** 쓴다(둘 다 설치하면 스킬·훅이 두 번 로드된다):

```bash
# Claude 디렉토리 (내장 마켓플레이스 — 추가 불필요)
/plugin install hiway-kit@anthropic-plugin-directory
# 또는 직접 마켓플레이스
/plugin marketplace add This-HW/hiway-kit
/plugin install hiway-kit@hiway-kit
/plugin marketplace update hiway-kit
```

**전임 킷 `claude-code-kit`** (기록용) — 카탈로그 pin 이 v2.12.3(`292ba07e`)에 멈춰 있다. 전임 레포의 최종본은
v2.21.0 이지만 카탈로그는 그것을 서빙하지 않는다:

```bash
/plugin marketplace add anthropics/claude-plugins-community
/plugin install claude-code-kit@claude-community
```

## What Gets Installed

`plugins/common` 서브디렉토리 (git-subdir로 sparse-clone):

- **agents** — `plugins/common/agents/*.md` (5.3.0 부터 최상위 평탄 — 카테고리 폴더 없음)
- **skills** — `plugins/common/skills/` (디렉토리에서 자동 발견 — 매니페스트에 등록부 없음)
- **rules** — `plugins/common/rules/` (session-start 가 티어에 따라 주입)
- **Hooks** (4 events): SessionStart, PreToolUse, PostToolUse, Stop (`hooks/hooks.json`)
- **unit tests** — `pytest` (수치는 CHANGELOG)

> 개수를 여기에 적지 않는다. 이 문서는 `scripts/check_doc_counts.py` 의 검사 대상이
> **아니므로**, 손으로 적은 개수는 조용히 낡는다 — 실제로 그렇게 낡아 있었다
> (16 skills / 13 rules). 검사받지 않는 숫자는 쓰지 않는 것이 유일한 zero-debt 해법이다.

> 단일 core 플러그인. 도메인 플러그인(frontend/infra/ops/data/integration)은 2.7.0에서
> 제거됨 (테스트 0·동결). 필요 시 `v2.6.0-with-domains` 태그에서 복원 가능.

## (역사) v2.7.0 Registry Compliance Checklist

- [x] `homepage`, `repository`, `license`, `author.email` in plugin.json
- [x] No forbidden frontmatter fields in any agent
- [x] All skill descriptions in English
- [x] All agents have `model` and `maxTurns` fields
- [x] `hooks/hooks.json` uses exec form (`command` + `args[]`) with `${CLAUDE_PLUGIN_ROOT}` paths
- [x] unit tests passing (v2.7.0 제출 시점 112 — 현재 수치는 CHANGELOG 참조)
- [x] CI validates manifest fields + forbidden fields + pytest (PRs to main + stable)
- [x] CHANGELOG.md documents all changes
- [x] README.md updated (single-plugin, 2-tier)
- [x] `marketplace.json` source = `git-subdir` (remote/versioned distribution)
- [x] `scripts/verify-done.sh` green (definition-of-done gate)

## (역사) 개명 — 재제출이 필요했다 (2026-09-08 판단, 09-28 제출로 해소)

> 위 "재제출 불필요"는 **버전 갱신**에 대한 것이다. **이름 변경은 다르다.**

카탈로그 항목은 `claude-code-kit` 이라는 **이름으로 등재**돼 있고, pin 자동 전진은
`bump(<plugin>): old → new` 로 **같은 이름 항목의 커밋만** 옮긴다. 이름이 바뀌면
자동 전진 대상이 아니므로 **새 리스팅으로 제출해야 한다.**

### 사람이 해야 하는 것 (자동화 불가 — 웹 폼)

1. **제출 폼은 둘이고 자격이 다르다** `[researched: code.claude.com/docs/en/plugins, 2026-09-08]`

   | 경로 | URL | 자격 |
   | --- | --- | --- |
   | Console | `platform.claude.com/plugins/submit` | **조직에 속하지 않은 개인 저자** ← 우리 경우 |
   | claude.ai | `claude.ai/admin-settings/directory/submissions/plugins/new` | Team/Enterprise 조직 + 디렉토리 관리 권한 |

   **제출 전 `claude plugin validate ./plugins/common` 을 돌린다** — 공식 문서가
   *"리뷰 파이프라인이 제출마다 같은 검사를 돌린다"* 고 명시한다. 우리는 게이트 §19 가
   `--strict` 로 항상 돌리므로 이미 충족돼 있다.

   `hiway-kit` 으로 **신규 제출**한다 (→ 2026-09-28 포털로 제출, 09-29 공개 — 위 요약표):
   - 저장소: `This-HW/hiway-kit` (**새 레포다** — 전임 킷은 `This-HW/claude-code-kit` 에 그대로 남는다)
   - 플러그인 이름: `hiway-kit`
   - 경로: `plugins/common`
2. 구 항목(`claude-code-kit`)은 **지우지 않는다** — 이 판단은 2026-09-28 에 바뀌었다: 포털 제출과 함께
   디렉토리 팀에 구 항목 삭제를 요청했다(위 "전임 킷 정리"). 당시 근거는 전임 레포에 v2.21.0 최종본이 있고
   등재명이 일치한다는 것이었으나, 카탈로그 pin 은 v2.12.3 이라 그 최종본이 서빙되지도 않는다.
   (카탈로그는 읽기 전용 미러라 어차피 직접 PR 로 지울 수 없다 — 직접 PR 은 자동 close 된다.)

### 그때까지의 상태 (2026-09-08 기준)

- **직접 마켓플레이스**(`This-HW/hiway-kit` → `@hiway-kit`)는 **즉시** 동작한다.
  `main` HEAD 를 반영하므로 재설치하면 v3.0.0 이 온다.
- **커뮤니티 카탈로그**는 구 이름 `claude-code-kit` 을 계속 서빙한다 — pin 은 v2.12.3(`292ba07e`)이다.
  전임 레포의 최종본은 **v2.21.0**(게이트 green 인 유지보수 완료본)이지만 pin 이 전진하지 않아 카탈로그 사용자에게는 닿지 않는다.
  v2.21.0 은 **버그 하나만** 담은 최종 패치다 — 훅이 최초 설치 판에서 영구 동결되던
  결함(이 킷 v3.8.0 과 같은 것)의 수정. `.private-names` 비공개 이름 가드는
  **이식되지 않았다** — 그건 후속 킷 기능이고 전임 킷은 버그 수정만으로 닫혔다.
  그 경로로 설치한 사용자는 개명을 **자동으로 알 수 없다** — 전임 레포 README 최상단
  배너와 CHANGELOG 의 재설치 절차가 유일한 안내다.
- 이 비대칭은 개명의 **불가피한 비용**이다. 프로브(Q3)가 확인한 대로 `enabledPlugins` 이행이
  수동이므로, 어떤 경로로도 자동 승계는 없다.

### 왜 별칭을 두지 않았나

`docs/specs/2026-09-07-hiway-program-design.md`·`docs/specs/2026-09-07-rename-probe.md` 참조. 프로브 실측: 구·신 이름이 공존하면 스킬이 **경고 없이 중복 로드**된다.
"기한 있는 폐기 별칭"은 그 중복을 기간만큼 보장하는 것이므로 설계로 성립하지 않는다.
