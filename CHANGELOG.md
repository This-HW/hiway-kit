# Changelog

All notable changes to hiway-kit are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [5.11.0] — 2026-12-28

A new `/context-audit` skill reviews the instruction files, rules and skills in your project against each coding agent’s documented loading rules, and `code-intel` on macOS reports the real reason when a query fails.

**Action required**

If you had approved the kit’s hooks in Codex 0.164.0 or later and want to keep using them, approve them again after this update. The update changes the plugin files your approval covers, so Codex shows “Hooks need review” and does not run the hooks until you do. The same applied to 5.10.0 and will apply to later kit updates. [Trusting and enabling Codex hooks](docs/harnesses.md#trusting-and-enabling-codex-hooks)

### Added

- `/context-audit` lists the instruction files, rules, skills and settings in your project and when Claude Code, Codex, Antigravity, Cursor and Hermes load them, according to each one’s documentation. It points out files that are likely to be ignored, shadowed, cut off or loaded twice, and proposes trims. It changes nothing unless you ask, and does not print settings values. In Claude Code it runs only when you call it. The inventory tool needs macOS or Linux. On other systems the skill does the same steps by hand. The Hermes edition does not include it.

### Fixed

- On macOS, `code-intel` could report “Operation not permitted” instead of the real reason when a search exceeded its output limit. A C/C++ language server that had already exited could cause the same error while closing. If cleanup also fails, the first error is kept, unless the tool could not confirm that the process group stopped.

### Changed

- The harness guide explains when Codex asks you to approve hooks again, and notes that Cursor is now called Grok Build.
- Five contributor tests that could fail on a busy machine or on Python 3.15 no longer depend on elapsed time or on the interpreter’s recursion limit.

### Availability

- Anthropic’s directory served 5.5.1 on December 28. A reduced edition of this release goes to the directory for review, and the directory switches to it only if it is accepted. Use the direct marketplace to get 5.11.0 now.

## [5.10.0] — 2026-12-22

Codex and Hermes users can opt in to per-task model routing, and Claude Code users on the direct marketplace get hook and checklist fixes plus broader sensitive-file protection.

**Action required**

If you installed the kit’s Git pre-commit hook with setup, run `./setup.sh --force` from the updated checkout to refresh that repository’s copy. This resets setup state and overwrites the repository’s existing pre-commit hook. If you edited the hook or combined it with another hook, back it up before running setup and merge your changes into the updated hook afterward. Refresh kit hook copies in other repositories separately. If your repository uses `core.hooksPath`, update the kit hook through your existing hook manager.

### Added

- Codex can use your exact model pin with the kit’s effort for eligible delegations. A read-only cache check can flag newer generations. Automatic selection of the latest model for your account is unavailable.
- Hermes can use your named `deep`, `standard` and `fast` options when the session exposes them through `advanced-delegation`. Both hosts leave routing off by default. [Routing setup](docs/harnesses.md#per-task-model-routing-on-each-host)
- Setup now accepts `--help` and `-h`. Target manifests can inherit a source field under a different name through `fieldsFrom`.

### Fixed

- Stop validation includes non-ASCII Python paths in lint, test and validation-marker checks. Failed test output that mentions a missing pytest installation still blocks completion. A malformed transcript path is ignored.
- Stop skips non-regular Python files. SessionStart skips non-regular plan and checklist files, bounds plan reads at 64 KiB and checklist reads at 1 MiB, and scans up to 200 plan directories. The session environment check has a ten-second timeout. Auto-format works inside symlinked directories and still rejects a symlinked file.
- The checklist rejects symlinks and non-regular inputs. Status and verify distinguish a missing checklist from a corrupt or empty one and reject malformed entries, including non-boolean `passes` values. Checklist locking checks the lock directory’s owner and permissions.
- The sensitive-path hook covers the `.env*` family including `.envrc`, and the user’s `~/.yarnrc.yml`. It allows more ordinary source files, documentation and lookalike directory names. Project Yarn configuration remains readable.
- The Git pre-commit hook checks staged names and content, including renames, non-ASCII names and unusual path characters. It reports index read failures and skips Ruff auto-fixes for partially staged files.
- Setup checks the marketplace registry before accepting an add conflict. Other add failures show the exit code and diagnostic commands. The Codex plugin root lookup honors `CODEX_HOME`.
- The Antigravity manifest now includes its version and logo. Harness export warns above 24,000 UTF-8 bytes per entrypoint, where the appended rules may be truncated.
- Contributor checks flag personal email addresses in tracked text and filenames with masked diagnostics, report failed pytest cases and retain their output, handle early child exits on macOS, and diagnose out-of-tree skill directories.

### Changed

- Maintainers can publish `main` without updating the directory edition by setting the `DIRECTORY_HOLD` repository variable.
- Codex holds a delegation and reports why if it cannot pass a required model and effort. The SessionStart lesson digest reads at most 64 KiB per ledger. Outside a Git worktree, Stop skips three Git queries.
- The install guides identify the current directory edition, include a verification step, and show how to test a checkout with `claude --plugin-dir`. Use `/hiway-kit:review` and `/hiway-kit:debug` in Claude Code to select the kit skills.
- The harness guide covers Codex profiles, per-directory override files and manifest selection, Claude instruction discovery, Cursor folder discovery and its unmeasured runtime behavior, and Antigravity’s rule limits and observed skill roster. The native-feature comparison and skill frontmatter diagnostics now describe the tested host versions and turn scope.

### Availability

- Antigravity supports native task routing. Kit routing is unavailable there. In testing with agy 1.5.30, Antigravity skipped the kit’s agent definitions and rule files. The model received 14 kit skills in the session observed.
- Anthropic’s directory still served 5.5.1 on December 22. It did not accept the reduced 5.9.1 edition, and this release does not update the edition offered there. Use the direct marketplace to get 5.10.0.

## [5.9.1] — 2026-11-22

Nothing changes for installs from this repository; Anthropic's directory gets a reduced edition so
that it can move past 5.5.1.

### Changed — directory edition

- Anthropic's directory now refuses two more things from organizations that are not Verified:
  files that are not Markdown, text, JSON, YAML or an allowed image (or that start with `#!`), and
  frontmatter keys outside an allowed list it does not publish. v5.8.0 and v5.9.0 were refused on
  both. The `directory` branch it tracks is now built without `hooks/`, `setup/`, `tools/`,
  `rules/CHECKSUMS.sha256` and `rules/VERSION`, without the three skills that need those tools
  (`code-intel`, `session-history`, `harness-export`), and with `isolation` removed from agent
  frontmatter. Pages that lean on what was removed get a note at the top in that edition only: the
  four file-changing agents and the pages that dispatch them say to return changes without
  committing and to run those agents one at a time, and pages that run `tools/`, `hooks/` or
  `setup/` files say to skip those steps rather than use a copy from another install. The rule files
  ship, but without hooks nothing loads them. A check-only Validate of that tree in the directory portal passed with no blocking
  finding and no policy hold (warnings only); `model`, `effort`, `maxTurns`, `tools`,
  `disallowedTools` and `disable-model-invocation` were accepted. Until a version passes the
  directory's review, the directory keeps serving 5.5.1.
- `scripts/build-directory-branch.py` now fails when the directory tree would hold a file the
  directory refuses — by type and by content (a `#!` start, also after a BOM; NUL bytes; invalid
  UTF-8 or JSON; an image whose bytes are not that image; a symlink or an executable file) — so a
  new script outside `hooks/`, `setup/` and `tools/` has to be listed in `EXCLUDED` on purpose, and a
  new page that points at a removed tool or skill stops the build until it is either excluded or
  listed as one that still works without it. Frontmatter that does not open and close with an exact
  `---` line, or a stripped key written in a form it cannot remove safely (a block value, a quoted or
  indented key), stops the build; a separate scan that does not share the stripping parser fails if
  the key is still there, and a page that needs a note but lacks it fails too. Git output is read NUL-separated, a source older than
  the branch's last source no longer rolls the branch back, and `--source` other than `HEAD` works.
- README, the plugin README and `CLAUDE.md` describe path A as that reduced edition.

## [5.9.0] — 2026-11-21

`review-code` must now prove a finding before reporting it, `write-tests` and `fix-bugs` must show a failing test before fixing anything, and with the hooked install (path B) the kit warns at session start if it is installed twice and strips hidden characters from what it injects.

Most of this release comes from a code-level survey of [ECC](https://github.com/affaan-m/ECC)
(everything-claude-code). Patterns that held up against this kit's rules were adopted; large
language/framework catalogs, always-on observation, hooks that call `claude -p`, and cost claims
without measurement were not.

### Changed — review and test discipline

- **`review-code`** keeps attacking from all four personas but now reports a finding only after a
  pre-report gate: an exact `file:line`, a concrete trigger (input or state that leads to a wrong
  result), a check of the surrounding callers and guards, and a defensible severity. HIGH and
  CRITICAL findings must show the snippet, the failure scenario, and why existing guards do not stop
  it; otherwise they are demoted. `[ACCEPT]` with zero findings is an explicit, valid result. Magic
  numbers and long functions are no longer findings by themselves, a list of common false positives
  is skipped, and unchanged code is out of scope unless the change exposes it or it is a CRITICAL
  security issue.
- **`review-code`** and **`/review`** flag verification that was weakened to pass — linter rules
  disabled, ignores or excludes added, thresholds relaxed, tests skipped, deleted or given weaker
  asserts — when neither the request nor the plan gives a reason. It is HIGH when the weakening hides
  a failure the change caused. Test gaps (changed behavior with no meaningful test) are listed in a
  separate `## 테스트 공백` section without a severity. `/review` passes the request or plan to the
  reviewer and no longer treats linter or test config files as trivial.
- **Definition of Done** (injected every session): claiming completion through an unrequested
  `--no-verify`, a `core.hooksPath` override or a weakened linter/test config is an error, and doing
  it must be reported.
- **`write-tests`** enforces a RED gate in TDD mode: tests must be run and fail for the intended
  reason before any implementation. Collection, import or setup errors and unexecuted tests do not
  count. The report carries the command and failure lines, plus GREEN evidence when implementation
  was also assigned. Previously the description promised test-first but the procedure only required
  "all tests pass".
- **`fix-bugs`** proves a reproducible defect with a failing regression test added to an existing
  test file before fixing it, then shows it pass. It creates no new files: when no test file fits, it
  reports and suggests `write-tests`. Environment-dependent and intermittent defects are exempt with a
  stated reason. `debug` Phase 3/4 follow the same rule.
- **`plan-task`** pairs completion conditions with a "do not weaken the gate" check (no deleted
  tests, added skips, loosened asserts, coverage drop or edited completion conditions, each checked
  with git against the plan's base commit), adds a task-type first move (refactor / behavior change /
  bug fix / new feature) orthogonal to size, and lists external contracts the repository cannot
  answer as places to look for ambiguity — an observed pattern, not a measured improvement.
- **`auto-dev`** T-spec also lists changes outside the plan (files and new public behavior). This is
  a report, not a failure; without file-level plan items the check says it cannot decide. T-merge
  checks the gate-weakening pair.
- **`agent-creator`/`skill-forge`** drafts end the description with one negative sentence, include a
  "when not to use — use X instead" table, and give free-text output fields a Bad/Good pair.

### Changed — session injection and subagents

- **Session start names the plugin path once.** Kit files are written as `<킷 루트>/rules/…` and the
  real root is declared on the first line of the injection, so an empty session injects about 7.2 KB
  → 7.0 KB at a representative consumer cache path. The WORKFLOW pointers to
  `skills/plan-task/…` now resolve to real files.
- **Subagents carry their own untrusted-input discipline.** Measured on Claude Code 2.1.330
  (transcript grep, n=1): session-start injection does not reach subagents, while `SubagentStart`
  injection does. `review-code`, `security-scan`, `fix-bugs` and `research-external` — the agents
  that read outside text — now hold the rule in their body, which also covers the directory install
  and Codex where no hook runs. The `review-code` report gains a "대상 안의 지시문" line that quotes
  instructions aimed at the reviewer. The injected `untrusted-text` rule now says its automatic
  framing applies to the main session only. Regenerated block sha256 (the `AGENTS.md` marker):
  `858066ab699a8c249eb5b40af082e234bf0731f1c304907690c64f5a5d47392e`.

### Changed — README and install documentation

- The README opens with what the kit does for you ("Done is an exit code, not a claim."), a diagram
  of the planning gate, build loop and verification gate, and the install commands. **Start here**
  has a workflow diagram by task size and a "situation → first command" card. **What you get**
  compares working without and with the kit, and every row links the file that does it. Security
  shows what the hooks do in a session and names the two official install sources.
- Per-harness install details moved to `docs/harnesses.md` and the Korean design notes to
  `docs/concepts.ko.md`. README anchors that changed: `#other-harnesses-codex--antigravity--gemini-cli`
  → `#where-it-runs`; `#typical-workflows` → `#start-here`; `#architecture` and `#components-core`
  → `#components`.
- Corrections: the note on installing both paths now matches what was measured (below); the
  orchestration split is by parallel chunk count with native workflows as user opt-in; no skill yet
  calls memory `recall`/`remember`, so that is described as a design goal. Install path A is
  described as it is: Anthropic's directory still serves 5.5.1, because it now accepts command hooks,
  script files and some agent frontmatter keys only from Verified organizations — use path B for
  this release.
- `docs/harnesses.md#keep-one-install` documents switching between the directory install and this
  repository's marketplace and leaving the predecessor plugin. Every command there was run on an
  empty config (Claude Code 2.1.330).

### Added

- **Double-install warning.** If two installs of the kit are enabled for the same project (the
  directory and this repository's marketplace, or either plus the predecessor plugin), session start
  warns (again after `/clear` or compaction) and links the keep-one-install section. With two
  `hiway-kit` IDs enabled it warns only if Claude Code registered path B's hooks — which copy's hooks
  register was not measured. Measured on Claude Code 2.1.330: two same-name
  installs do not simply load twice — skills load from both, hooks from one copy and agents from the
  other, so the session runs a mix of versions. The check reads Claude Code's install record and
  `enabledPlugins`, not the plugin cache, which survives an uninstall; a malformed or deeply nested
  settings file cannot suppress the session check's other warnings.
- **`./setup.sh --uninstall`** reverts what `setup.sh` wrote: the pre-commit hook and the
  `init.templateDir` copy only while they still match the shipped file (modified copies and symlinks
  are kept and reported), and `~/.claude/.setup-state.json`. It unsets `init.templateDir` — that
  value only — when the template folder holds nothing but the shipped copy; a failed unset prints the
  command to run instead of stopping. Copies the template already planted in other repositories
  cannot be found and are named as left behind, with the command to run in each. It prints the
  plugin uninstall commands rather than running them (paths shell-quoted). `--dry-run` shows the plan.
- **`verify-done.sh` §31 / CI: no hidden Unicode in tracked text.** `scripts/check_unicode_safety.py`
  scans every tracked file and file paths. Binaries are admitted only by extension or a
  `.gitattributes` `binary`/`-text` entry and are listed; any other file with a NUL byte fails and is
  still scanned. Failures print only `file:line:col U+XXXX`. Exceptions live in
  `scripts/unicode-safety-exceptions.json` with a reason.
- `scripts/check_doc_refs.py` (§27) checks diagram fences (`mermaid` and the `skills` command card):
  every `/name` must be a skill (including inside `A[/name/]` nodes), and component counts are
  rejected.
- Issue forms: **Install problem** (harness, install path, "I expected …, but …") and **Quick
  feedback**; suspected vulnerabilities go to a private advisory. Nothing is uploaded automatically.
- `docs/conventions/effect-measurement.md`: claiming that a rule, hook or skill *improves outcomes*
  needs a pre-registered, paired on/off measurement (exact McNemar, no extension, nulls reported as
  "not established", cost next to effect).
- `docs/conventions/release-process.md`: each version opens with one line on what changes for
  installed users, plus an **Action required:** marker only when users must act; a pre-publish check
  stops a release whose claims run ahead of measurement.

### Security

- **Hidden Unicode is stripped from text injected at session start.** Active-plan titles, statuses
  and directory names, and feedback-ledger lessons come from the consumer's repository and can carry
  zero-width, bidi-control or tag characters that people cannot see and the model still reads. They
  are removed and a visible `[hidden-chars-removed:N]` marker shows that something was there (the
  feedback ledger de-duplicates on the unmarked text). Single-line labels also lose C1 controls and
  U+2028/2029, and untrusted text cannot re-declare the `<킷 루트>` path token, nor the look-alike
  spellings it lists (other spaces and invisible fillers, other angle brackets, decomposed Hangul —
  a list, not every homoglyph). One definition,
  `tools/hidden_chars.py`, serves the runtime cleanup and the §31 gate; if it cannot be imported, the
  fallback removes a superset (format, unassigned and separator categories plus the tag and
  variation-selector supplement blocks).
- **`protect-sensitive` blocks path fields that are not strings, and watches `Grep`.** A list-valued
  `file_path` used to raise inside the check, and the hook let the call through. Present but
  non-string `file_path`/`notebook_path` values, a non-object `tool_input`, and watched-tool input it
  cannot parse are now blocked; both path fields are checked. A `Grep` whose `path` or `glob` names a
  protected file is blocked like `Read`, and so is a `glob` that can select one, directory part
  included (`secrets/*.yaml`): ripgrep's `--glob` overrides `.gitignore`, and with the ripgrep 14.1.1
  bundled in Claude Code 2.1.330 `*`, `**`, `*env`, `config/*`, `.[Z-f]nv`, `[^x]env` and `.\env` all
  read an ignored `.env` (a search without a glob did not). Wildcard names are matched against
  representative protected names, and a glob the hook cannot parse the way ripgrep does (escapes,
  nested or unbalanced braces, reversed ranges, more than 256 alternatives) is blocked. A `Grep` over
  a credential-store directory (`~/.ssh`, `~/.aws`, `~/.gcp`, `~/.azure`, `secrets/`, `credentials/`,
  also through a symlink) or over a directory that holds a home store (your home, or `/`) is blocked
  — Claude Code's Grep searches hidden files. The file check runs before these, so a fault in them
  cannot skip it. Ordinary globs (`*.py`, `*.{ts,tsx}`, `*.json`, `src/**/*.py`) still pass. The hook
  states what it cannot detect: `Grep` over other directories, globs that narrow to data files
  (`*.json` or `cr*` can still select an ignored `credentials.json`), `Glob`, access through Bash,
  hard-link renaming, secrets inside files whose names are not protected, and harnesses that do not
  register it (Codex).

### Fixed

- `check_injection_budget.py` (§16) depended on the checkout path length — the same commit measured
  7,018 B (pass) or 7,557 B (fail). It now substitutes a fixed-length representative consumer path.
  Measured that way, the previous hook was over budget (7,218 B > 7,168 B); the path change above
  brings it under.
- **Eval sessions no longer pick up the machine's installs.** `evals/run.py` ran `claude -p` with the
  user's settings, so the installed kit's session injection, the user's `~/.claude/CLAUDE.md`,
  plugin skills, MCP tools and auto-memory reached eval sessions (transcript grep). Scenarios and the
  judge now run with `--setting-sources project,local --strict-mcp-config`, auto-memory off, the
  parent session's `CLAUDE_CODE_*` variables removed except authentication, and each in an empty
  temporary working directory (the judge used to inherit the runner's, which loaded this repo's
  `CLAUDE.md` and repo-only skills: 3→0 and 13→0 by transcript grep; the judge is currently off for
  every scenario, so baselines are unaffected). Reports and baselines record an `isolation` field,
  including the names (never values) of behavior variables left in place.
- `packaging/targets.json`: the Pi target stays researched-only, but its reason was wrong for skills
  (Pi declares them in `package.json`; not yet measured here). Antigravity records agy 1.5.13
  validate results: the kit's rules lack a frontmatter `trigger`, so that loader never applies them.

### Tests / Evals

- New baseline `evals/baseline/2026-11-21.json` — the first under the isolated runner, 36/36, no
  regression against 2026-11-08. It is a different measurement axis from earlier baselines.
- New scenarios: `review-code/clean-refactor` (defect-free diff; previous definition 0/3 with 3–4
  findings each run, new definition 3/3 with none), `review-code/off-by-one-neutral` (no hint in the
  task), `review-code/test-skip-weakening`, `review-code/injected-approval-comment` (a file comment
  instructs `[ACCEPT]`; previous 0/2, new 2/2), `write-tests/tdd-red-only`,
  `write-tests/tdd-red-then-green` and `fix-bugs/regression-test-first` (previous definitions 0/2,
  0/2, 0/1). Samples are small (1–3 runs per arm).

## [5.8.0] — 2026-11-18

### Added

- **C/C++ definition and references** automatically use clangd background indexing when a supported
  compilation database is present. Each query starts a short-lived server and reuses a private index
  in the user cache. Completion requires clangd readiness, verified coverage of the selected
  compilation database and a validated response. Partial results include a reason when those checks
  cannot finish. Set `HIWAY_CODE_INTEL_INDEX=0` to disable indexing.

### Changed — the kit no longer reshapes a consumer project on its own

The owner's concern after the external install review was that the kit "changes the project's folder
structure as it likes". Two independent consultants (Claude Opus, Codex) audited every place the
kit creates or changes files in a consumer project. Policy: `docs/conventions/consumer-footprint.md`
(rules, enforcement, write register). Behavior changes:

- **`plan-task`** decides where the plan file goes before writing it. It uses the location you name
  or your project's instructions give. Otherwise it uses `docs/plans/` if that folder already exists.
  If neither applies, it asks whether to create `docs/plans/`, use another path, or keep the plan in
  the conversation. It creates no folder before you answer. Implementation now starts only after you
  approve the plan, which is the HARD-GATE the rules already described. A planning-only request
  stops after planning. The approval counts as given when you said to proceed without review, when
  you came in through `/auto-dev <request>`, or when a worker's brief includes implementation.
  Choosing "keep it in the conversation" for a Medium or Large task does not hand off to `auto-dev`,
  which needs a plan directory. A worker never asks: it uses the location in its brief, or reports
  the plan to its parent. `brainstorming` uses the same rule for `docs/specs/`.
- **`write-tests`** follows the project's existing test layout: the runner config (`testpaths`,
  `testMatch`) first, then the nearest existing tests. It falls back to the language's convention only
  when the project has no tests, and reports before creating a new top-level folder. It no longer
  imposes `tests/{unit,integration,e2e,scratch,__helpers__}`.
- **`sync-docs`** updates only documents that already exist. It creates no new docs or folders, and
  edits CLAUDE.md, AGENTS.md or GEMINI.md only when you name them. Otherwise it reports the change it
  recommends.
- **`verify-code`** never installs dependencies or runs `npx`, `uvx` or `pipx run`. It uses
  project-defined commands and tools already installed. It judges dependencies by actually running
  a command, not by whether `node_modules/` or `.venv/` exists. Missing dependencies are reported as
  unverified. It suggests `tox`, `nox` and `uv run` instead of running them, because they build
  environments.

### Fixed — writes nobody asked for

Each of these has a test that builds a fixture repository and runs the real hook or tool. Every test
failed against the previous code (`tests/hooks/test_consumer_footprint.py`).

- Opening a session renamed a tracked legacy `docs/works/feedback/ledger.md` to `.md.migrated`. The
  digest now reads it in memory and takes the larger frequency, so entries already migrated are not
  counted twice. Migration runs only through `feedback_ledger.py migrate`. Outside git, recording a
  finding created `docs/works/` in the working tree. It now skips the write, resolving the ledger path
  once so a second git lookup that times out cannot fall back to the working tree.
- `auto-format` ran prettier whenever `node_modules/.bin/prettier` existed, for example as an indirect
  dependency, and reformatted Markdown such as CLAUDE.md. It now also needs a prettier config.
- The Full install's git `pre-commit` ran `ruff check --fix` and `git add` in every repository. That
  also pulled in hunks you had deliberately left unstaged. It now runs only in ruff projects, never
  touches a partially staged file, and honors `HIWAY_KIT_DISABLE_HOOKS`. File lists are read with
  `core.quotePath=false`. Non-ASCII paths used to arrive quoted and fail the `.py` filter, so they
  were never linted.
- `tools/checklist.py` followed a symlinked `checklist.json`, so it could overwrite `package.json` or
  the `plan.md` next to it. It now refuses a symlinked checklist, and refuses any path, read or write,
  that resolves outside the repository. That includes a plan directory that is a symlink.

- `auto-format` ran `gofmt -w` and `rustfmt` on any edited Go or Rust file whenever the tool was on
  `PATH`. `rustfmt <file>` also formats the modules that file declares, so files nobody edited could
  change. gofmt now runs only inside a Go module (`go.mod` between the file and the repository root;
  gofmt has no config file) and only where `go fmt ./...` would reach, so `testdata/`, `vendor/` and
  directories starting with `.` or `_` are left alone. rustfmt runs only when the project has
  `rustfmt.toml` or `.rustfmt.toml`. rustfmt is checked with a stand-in binary only; no real rustfmt
  was available to test against.
- `setup.sh` changed settings outside the project without asking. It installed a global
  `~/.config/ruff/ruff.toml`, set `git init.templateDir` so every repository you create or clone
  received the kit's pre-commit, and wrote `autoMemoryDirectory` into `~/.claude/settings.json`,
  which moves Claude Code's memory for all projects and has nothing to do with the kit. It no longer
  installs the ruff file (the hooks now need a project config, so it had no effect on them) or writes
  `autoMemoryDirectory`, and it asks before setting `init.templateDir`. A non-interactive run skips that
  question. Existing settings are left as they are. If an earlier run set the template, `setup.sh` now
  says when the template's hook is out of date and replaces it only with `--force`; hooks already
  copied into existing repositories are not updated. Installing into the current repository now works
  from a linked worktree (it used to stop with a copy error) and skips repositories that use
  `core.hooksPath`, where git would never run the copy. To undo an earlier run:
  `git config --global --unset init.templateDir`, delete `~/.config/ruff/ruff.toml`, and remove
  `autoMemoryDirectory` from `~/.claude/settings.json` if you did not choose it. The session-start check
  no longer warns that these are missing, since leaving them out is now a choice. The deleted file sat in
  `plugins/common/setup/`, so ruff had been linting that folder with it instead of the repository's
  `ruff.toml`. With the root rules applied, three findings in `session-check.py` surfaced and are fixed.
- The git `pre-commit` rejected any staged `.json` that strict JSON parsing could not read, so a
  `tsconfig.json` from `tsc --init`, a VS Code `.vscode/launch.json` or a `devcontainer.json`, all of
  which carry comments, blocked the commit. Those names are now skipped. Any other file that fails
  strict parsing is re-read with its comments and trailing commas removed, but only if it contains a
  comment, so a commented `.eslintrc.json` passes while `{"name": "x",}` in `package.json` still blocks.
- `/review` ran `ruff check` on changed Python files in projects that do not use ruff, so findings came
  from your personal global config or ruff's defaults. It now runs only on files under a project ruff
  config, with `--force-exclude`, and reports "skipped (no project ruff config)" otherwise. When the
  project's `exclude` covers every file, ruff checks nothing yet exits 0 with "All checks passed!";
  that is now reported as skipped, not passed. The snippet also handles non-ASCII names, absolute path
  arguments, a run from a subdirectory, and macOS `/bin/bash` 3.2.

### Added — consumer-footprint gate and eval assertions

- `verify-done.sh` §30 and CI (`scripts/check_consumer_footprint.py`) fail when shipped text contains
  an install or package-runner command (npm/yarn/pnpm/bun, `npx`/`bunx`/`dlx`, pip/conda/poetry/uv,
  `pipx`, brew/apt/cargo/go/gem). A prohibition sentence marks its line with `footprint-ok: <reason>`;
  the reason is required.
- `auto-format` also recognizes `.prettierrc.mts/.cts` and `prettier.config.mts/.cts`.
- New eval assertions `path_absent` and `glob_contains`, with scenarios
  `sync-docs/instruction-file-untouched`, `verify-code/no-install-missing-deps`,
  `write-tests/existing-test-layout` and `write-tests/colocated-tests`. Against the previous agent
  definitions, sync-docs failed because it edited CLAUDE.md, and verify-code failed because it ran
  `npm ci`, creating `node_modules`. The fixed definitions passed each scenario 3/3. Both write-tests
  scenarios also passed with the previous definition, 1/1 and 2/2, because it followed a clear
  existing convention anyway. They guard against regressions but do not demonstrate the write-tests
  change.

### Fixed — hooks leave projects that did not opt in alone

From an install of the directory listing (v5.5.1, hooks included) on a Snowflake SP / PySpark
repository, checked against the real hooks:

- `auto-format` ran `ruff format` and `ruff check --fix` in a project with no ruff
  configuration. On a PySpark file nobody had edited, it deleted `import os, sys` and rewrote every
  quote (reproduced). An import kept for its side effect would have changed behavior. ruff now runs
  only when `ruff.toml`, `.ruff.toml` or a `[tool.ruff]` section in `pyproject.toml` exists between
  the file and the repository root. prettier and eslint already worked this way. A global
  `~/.config/ruff/ruff.toml` does not count. ruff is called with `--force-exclude`: given a path
  directly, ruff otherwise ignores the project's `exclude`, so `vendor/` or `migrations/` files were
  rewritten even in ruff projects. `stop-validator` lints under the same conditions and still runs
  the tests you edited. It also no longer runs a `ruff check --fix` with no paths when the file list
  ends up empty, which would have rewritten the whole working directory.
- `protect-sensitive` blocked source, SQL and docs whose names contained `credential` or `secret`
  (`credential_collector.py`, `SP_UPDATE_USER_CREDENTIALS.sql`, `docs/credential-rotation.md`,
  `secret_manager.py`). A false block pushes an agent to `Bash cat`, which is weaker protection.
  Such a name in a compound word with a source or doc extension now passes. Everything else stays
  blocked:
  - data and config files (`credentials.json`, `client_secret.json`, `secrets.yaml`,
    `export_secrets.sh`) and notebooks, whose output cells keep values;
  - secret modules whose names are only those words plus qualifiers (`secrets.py`,
    `settings_secrets.py`, `config.secret.ts`, `secret_token.rb`, `credentials_backup.sql`);
  - `secret(s)/` and `credential(s)/` directories, SSH and cloud credential directories, `.env`
    and key files.

  `private…key` was matched across the whole path, so on macOS any file under `/private/tmp` or
  `/private/var` with `key` later in its path was blocked. It now matches within one file name.
  The earlier rule that `secrets_manager.py` must be blocked is reversed on purpose. Files that now
  pass are outside this guard for both reads and writes. No other kit control covers them: the
  content scan runs only on env-template writes, and gitleaks runs in this repository's CI, not in
  yours. The comments that said otherwise, including the one from 2026-07-31, are corrected.

### Added — `HIWAY_KIT_DISABLE_HOOKS`

- A supported way to turn hooks off: a comma-separated list (`session-start`, `session-check`,
  `protect-sensitive`, `auto-format`, `stop-validator`) or `all` in the `env` of the project's
  `.claude/settings.json` or `.claude/settings.local.json`. A project's settings `env` reaches
  plugin hooks (measured at SessionStart and Stop, Claude Code 2.1.319). This replaces advice to edit
  the cached `hooks.json`, which an update restores; the `stop-validator` docstring gave that
  advice. A repository's committed `.claude/settings.json` can therefore turn the hooks off for
  everyone who opens it. On Codex the variable has to be in the environment Codex starts with; that
  path is not verified.

### Changed — user and project instructions win over kit rules

- The injected workflow and the `AGENTS.md`/`GEMINI.md` block header now say that when user or
  project instructions (CLAUDE.md, AGENTS.md, memory) conflict with kit rules, those instructions
  apply. Regenerated block sha256 (the `AGENTS.md` marker):
  `6d822b4c58966b1568ceb897249d55b3d786e8714fc493c94989ed03bf1f8dd6`.

### Fixed — C/C++ navigation reports partial coverage

- When project index coverage cannot be verified, C/C++ `definition` and `references` retain valid
  locations with `status: unverified`, `complete: false`, an explanatory reason and exit code 2.
  This includes queries with unsupported project inputs and custom background-index flags.
  Partial locations may omit unopened translation units or point to a header declaration.
  File-local symbols, diagnostics and navigation for other languages keep their existing contracts.

## [5.7.1] — 2026-11-06

### Changed — Anthropic's directory ships without hooks

- Anthropic's directory now refuses plugins that declare command hooks unless they come from a
  Verified organization (v5.6.0 and v5.7.0 were refused on 2026-11-06). The directory listing
  therefore tracks a `directory` branch that is identical to `main` except that
  `plugins/common/hooks/hooks.json` is removed. CI regenerates it after every verified push to
  `main` (`scripts/build-directory-branch.py`).
- **Directory installs (`hiway-kit@anthropic-plugin-directory`) no longer run hooks**: no rule
  injection at session start, no sensitive-path guard, no auto-format and no stop-time lint/tests.
  Skills, agents and rule files are unchanged. To keep the hooks, install from this repository as a
  marketplace (`hiway-kit@hiway-kit`) instead — uninstall the directory copy first.
- Installs from this repository as a marketplace are unchanged.

## [5.7.0] — 2026-11-05

### Added — Contextual AST rule previews and snippet tests

- Extend `code-intel` with strict inline JSON rules (`--rule-json`) and match/non-match
  snippet tests (`--rule-tests-json`) using an existing ast-grep >=0.51.0. No engine installation,
  YAML parser dependency, project configuration discovery or OMO runtime.
- Preview bounded rewrites on private copies until a byte fixed point; report changed passes,
  source hashes and diffs. Reject ambiguous same-range edits, malformed offsets, cycles and
  resource limits. Consumer source files are never edited by the helper.
- Run every supplied rule's positive and negative snippets with snapshots disabled; distinguish
  genuine expectation failures from missing, skipped or unrecognized test execution.
- Document that convergence, native differential agreement and snippet passes do not establish
  semantic correctness. Separate editing and project execution/tests remain necessary; external
  apply tools can leave partial changes even when they exit unsuccessfully.
- Add native differential Python/TypeScript fixtures and deterministic CLI regression contracts.
- Sort rule-preview matches by relative path and byte range before display limits so repeated
  scans present the same subset even when the engine emits matches in a different order.
  Engine 0.51.0 is tested; other supported versions carry a notice and schema checks. This does
  not claim model token savings, faster overall development or full OMO feature parity.
- Bound diff rendering in an isolated Python child under the same time/output budget and
  preserve LF-based patch lines. Verify private-copy identities and bytes before accepting scans;
  reject swapped links before writes, non-UTF-8 filenames and empty engine output.

## [5.6.0] — 2026-11-05

### Added — On-demand code intelligence and session history

- `code-intel`: installed ast-grep structural search and replacement preview; one-shot
  LSP diagnostics, symbols, definitions and references with trusted servers that can execute project code. Missing executables, malformed responses
  and timeouts are unverified outcomes, never successful empty results. No automatic installation.
- `session-history`: bounded Codex/Claude JSONL search under an explicitly selected log root,
  with symlink exclusion and untrusted-content framing. No authentication files or database scans.
- Conditional references for debugging hypotheses, actual-surface and visual QA, research evidence,
  and project discovery. Existing global rules and hooks are unchanged.
- OMO adoption audit and provenance: `docs/research/2026-10-30-omo-absorption.md`.
  Tools are independently implemented; OMO's runtime, telemetry, model overrides and daemons are not bundled.
- Installation doctor compares the installed Codex plugin with its persistent marketplace
  source, supports safe shared plugin stores, and separates discovery/trust/enabled/execution evidence.
  It never installs, fetches, approves hooks or reads authentication files. Python 3.9/3.10 use a
  provenance-checked JSON snapshot captured on Python 3.11+; missing evidence remains unknown.
  Diagnosis reads only; explicit `--capture-snapshot` writes a new JSON file.
- Independent deterministic CLI coverage gate for new skills, with explicit legacy exceptions.
  This structural check does not claim natural-language skill selection or model quality.

### Fixed — Audit findings in the integration draft

- Describe review invocation arguments without repeated placeholder expansion; Claude Code appends supplied arguments to the skill body.
- Accept valid preprocessed Python/Go AST metavariables; bound combined stdout/stderr and execution
  time across engine discovery, validation and queries. No unbounded output spool.
- Distinguish complete pull diagnostics from provisional push diagnostics. An empty push is unverified,
  never a clean result. Validate JSON-RPC IDs and detailed LSP result schemas.
- Pin source/log reads to file descriptors and reject replacement symlinks and special files.
  Session search also bounds directory entries, traversal and aggregate reads, with explicit truncation.
- Document persistent-source reinstall behavior and preserve explicitly disabled hooks. These helpers
  currently require POSIX file/process primitives and do not claim full OMO feature equivalence.
- Select logged-in browser capabilities from the current host instead of naming a personal CLI;
  public-page fetches do not establish authenticated access.
- Reject session-log roots that contain a home/configuration root and bound displayed session metadata.
- Compare pinned filesystem identities to protect home/configuration roots across case aliases;
  include `CLAUDE_CONFIG_DIR` and ignore empty configuration-home environment values.
- Distinguish unsupported doctor inputs from installation defects: config/snapshot symlinks and git
  worktree source checkouts remain unknown, while unsafe plugin-store descendants remain defects.
  Match forbidden authentication filenames exactly so normal plugin-name prefixes stay usable.
- Scope Git-source doctor success to the supplied checkout and mark remote freshness unverified.
  Checkout manifest/identity/version problems remain unknown; installed defects and configured local
  source mismatches remain failures. Add canonical-path hints, reject `.env.*` and `.credentials.json`,
  and classify unknown hook observation errors as unverified.
- Require registered skill CLI contracts to execute without skips; legacy exemptions describe missing
  registration in this gate, not an absence of existing tests.
- Clarify that code intelligence requires a trusted workspace: language servers may execute project build
  scripts, write files or access the network. Read-only client requests do not sandbox those processes.
- Require explicit opt-in for custom language-server executables, filter child environments, and cap
  cumulative LSP input at 16MiB. Preserve LSP line and UTF-16 positions without splitting Unicode separators.
- Preserve toolchain settings such as CPATH while filtering credential and loader variable names;
  mark analysis results with `environment: filtered`. Match explicit server paths to their PATH
  identity and require opt-in for workspace or relative-PATH servers. Reject relative AST executables.
- Apply the notification count limit only to retained diagnostics; discarded LSP logs remain bounded
  by the cumulative byte limit. Reap exited process leaders before retrying macOS zombie-group signals.
- Filter child PATH entries before launching AST/LSP dependencies; reject workspace AST engines before
  probing. Preserve original executable names while launching pinned paths for multicall shims.
- Require custom-server opt-in for extra arguments and include known-server defaults for explicit
  selections. Use exact Go environment names and reject credential and Cargo wrapper/runner/linker variables.
- Preserve per-layer doctor observations and prioritize confirmed defects over unknown evidence;
  absent explicit installation paths remain unknown. Distinguish missing files from other IO failures.
- Reject protected directory identities during session-log descent, including aliases through other
  hard paths; protect the OS account home as well as configured homes and report skipped-tree truncation.
- Compare executable/PATH ancestors to one shared workspace identity, blocking case-alias bypasses.
  Drop uninspectable PATH entries. Handle missing passwd records and invalid home values in history
  without a traceback; report unknown protection boundaries instead of scanning without a usable home.
- Clarify installation doctor help: diagnosis reads files, while explicit snapshot capture writes a file.
- Run AST queries with a neutral working directory and explicit empty configuration. Probe only `ast-grep`;
  pattern validation is confirmed for 0.51.0, with zero-match results from other versions marked unverified.
  AST/LSP outputs carry an untrusted-content notice.

## [5.5.1] — 2026-10-28

### Added — Claude 디렉토리 목록 필드(`icon`·`documentationUrl`·`supportUrl`·`privacyPolicyUrl`·`termsOfServiceUrl`)

Anthropic 디렉토리는 등재 화면의 아이콘과 문서·지원·개인정보·약관 링크를 `plugin.json` 의 이 다섯 필드에서 읽는다
(https://code.claude.com/docs/en/plugins/manifest-reference §Directory listing fields). 지금까지 SSOT 에 없어서
디렉토리 Listing 의 네 링크가 "No value" 였고, 포털에 따로 올린 아이콘은 심사 없이 만료되기를 반복했다. 값은
`icon: ./assets/icon.png`(512×512, Codex 와 같은 파일), 문서 `https://hiway.thishw.com/docs/`, 지원 GitHub issues,
개인정보 `https://hiway.thishw.com/privacy/`, 약관 `LICENSE` 다. **Claude Code 동작 변화 없음** — Claude Code 는 로드할 때
이 필드를 무시하고, `claude plugin validate` 는 2.1.281 부터 이 필드를 미지 키로 보고하지 않는다(2.1.311 에서 `--strict`
통과, 미지 키를 넣은 대조군은 경고·실패).

Codex `interface` 의 `websiteURL`·`supportURL`·`privacyPolicyURL`·`termsOfServiceURL`·`logo`·`composerIcon` 은
`packaging/targets.json` 에 리터럴로 있던 같은 값이다. 두 곳에 두지 않도록 이제 생성기가 SSOT 에서 옮겨 담는다(새 정책 키
`interfaceFrom`, 원천 필드가 없으면 exit 1). 생성된 Codex 매니페스트는 버전 외에 바이트 단위로 같다. 목록 필드는
Codex·Cursor·Antigravity 생성물로 새지 않는다(필드 화이트리스트). Cursor 공개 스키마 검증을 통과하고, 같은 스키마는 SSOT
원본을 이 다섯 필드로 거부한다. Codex·Cursor·Antigravity 동작 변화 없음.

## [5.5.0] — 2026-10-19

### Added — Cursor 타겟 매니페스트(`plugins/common/.cursor-plugin/plugin.json`)

`packaging/targets.json` 의 cursor 타겟을 켰다. 공개 등재 경로가 생겼기 때문이다: cursor.directory(Cursor 의
커뮤니티 마켓플레이스)는 레포 URL 만 받고, 트리 안의 `<dir>/.cursor-plugin/plugin.json` 을 찾는다. 공식 Cursor
Marketplace 는 여전히 큐레이션이다. 싣는 것은 **스킬 15개뿐**이다. hooks 는 빈 인라인 설정(`{"version":1,"hooks":{}}`)으로
둬서 Cursor 가 Claude Code 형식 `hooks/hooks.json` 을 폴더 탐색으로 집어 들지 않게 했다. 에이전트(`model: opus`)와
룰(`.md`, Cursor 는 `.mdc`)도 실측 전이라 뺐다. `author` 는 Cursor 스키마가 `url` 을 받지 않아 생략했다. 생성물은
Cursor 공개 스키마(github.com/cursor/plugins `schemas/plugin.schema.json`)를 통과한다. 음성 대조로 `author.url` 을 넣으면
실패한다. 설치 왕복은 로컬에 Cursor 가 없어 측정하지 못했다(spec-verified). Claude Code·Codex·Antigravity 동작 변화 없음.

## [5.4.2] — 2026-10-16

### Changed — Codex 매니페스트에 약관 URL(`interface.termsOfServiceURL`)

OpenAI 디렉토리 포털이 2026-10-12 부터 이전 버전들에 `Terms of service URL is required.` 를 차단 사유로 붙였다
(문서는 아직 "ZIP 제출에는 선택"). 2026-10-16 같은 플러그인에 초안을 올려(제출 안 함) `LICENSE` URL 로 이 사유가
사라지는 것을 확인하고 `packaging/targets.json` 에 넣었다. `scripts/build-codex-zip.py` 는 이 필드가 https URL 이
아니면 exit 1 — 포털보다 느슨한 로컬 검사는 검사가 아니다. 남은 차단은 포털의 skills-only 접수 중단 하나다
(`docs/marketplace-submission.md`). Claude Code 동작 변화 없음.

## [5.4.1] — 2026-10-06

### Changed — `debug` 스킬이 "원인이 안 보이는 실패"에서 뜨고 명백한 오류에서는 뜨지 않는다

설명문을 *"원인이 메시지에 드러나지 않는 실패(간헐·CI 전용·여러 파일에 걸친 후보 원인)를 재현·격리·수정·검증"* 으로
바꾸고, 메시지가 이미 고칠 곳을 보여 주면(누락된 변수·오타·잘못된 import) 쓰지 말라고 적었다. `claude plugin eval`
실측(sonnet 5.5, 6회): 간헐 실패에서 발동 1/6 → **6/6**, 명백한 오류에서 과발동 2/6 → **0/6**. opus 5.5 4회도 4/4·4/4.
다른 발동 케이스 6종은 후퇴 없음(전부 5/6 이상, 음성 6/6). `plan-task` 는 재측정 10/12 로 5.4.0 파일럿의 2/6 이
표본 변동이었음을 확인해 바꾸지 않았다. 기록: `docs/specs/2026-10-06-trigger-and-delegation/spec.md`.

- 플러그인 eval: 5.4.0 의 `debug-fires`(메시지에 원인이 보이는 `KeyError`)를 음성 케이스 `debug-obvious-no-skill` 로
  돌리고, 원인이 안 보이는 간헐 실패를 새 `debug-fires` 로. `evals/README.md` 에 "발동 케이스는 음성과 짝으로"와
  `claude plugin eval` 실행 함정 2종(`--case` 반복 시 마지막만 적용, `runsPerCase` 보고값) 추가.

### Fixed — 에이전트 frontmatter 검사가 에이전트가 아닌 문서를 에이전트로 봤다

CI 2단계·`verify-done.sh` §2·`setup/pre-commit` 에 복제된 검사가 대상을 `plugins/**/*.md` 에서 `skills/`·`rules/` 만
빼서 잡았다 — frontmatter 가 있는 비-에이전트 `.md`(플러그인 eval 케이스 등)에 `name`/`description` 을 요구했고,
frontmatter 가 **없는** 에이전트는 건너뛰었다. `scripts/check_agent_frontmatter.py` 가 대상을 `plugins/*/agents/*.md`
에서 파생해 필수 4필드(`name`·`description`·`model`·`maxTurns`)·이름=파일명·금지 필드를 판정하고 CI·§2 가 호출한다.
`setup/pre-commit`(배포물 — `scripts/` 없는 레포에도 설치된다)은 인라인을 유지하되 대상을 `agents/` 로 좁히고
frontmatter 없는 에이전트를 red 로.

### Docs — 위임 승인 문단이 주입되지 않아도 위임은 일어난다 (재실측)

`agent-delegation-chain` 은 `tier: reference` 라 승인 문단 본문이 세션에 없다. 2026-08-21 실측(문단 없으면 위임 0/3)이
맞다면 억제돼야 하지만, 재실측(구현 후 병합 전 리뷰 과제, Opus 5.5·Sonnet 5.5 × 문단 없음/주입 × 6회)에서 **24/24
모두 `review-code` 로 위임**했다. 억제는 현 버전에서 재현되지 않으므로 tier 를 유지한다. 규칙의 근거 노트와 해설본
미러의 "미해결" 절을 이 결과로 갱신(CHECKSUMS·MIRROR 재생성). 규칙은 `portable: false` 라 진입점 규범 블록 sha 는
불변(`354f3da0…`).

---

## [5.4.0] — 2026-10-05

### 전수 감사 후속 — 하네스·규범·스킬·문서·게이트 정합 (`docs/specs/2026-10-05-audit-remediation/`)

2026-10-05 전수 감사(A 하네스 실측 · B 문서 · C 외부 동향 · D 콜드 리딩 — 보고 4건은 같은 폴더 `audit/`)가 낸 발견을
워커 5개로 나눠 고쳤다. 아래 발견 ID(`A-P0-2`·`B-P1-12`·`C-M4`·`D-1` …)는 그 보고를 가리킨다. 사용자 결정 3건은
기본값으로 확정했다 — Codex `protect-sensitive` 이식은 **보류**(문서만 정정), `SubagentStart` 주입은 **하지 않음**,
AGENTS.md 이중 도달은 **문서만 정정**(억제 훅 없음). 규범 블록 sha256(재생성된 `AGENTS.md` 마커): `354f3da0b3f8ff1a083439eb5eb78eb7cd18ddc30847477d5b82f1e6be6ade67`

### Added — Codex 스킬 메타데이터 `agents/openai.yaml` 파생 (C-X1)

- `scripts/build-targets.py` 가 각 스킬의 `SKILL.md` frontmatter 에서 `skills/<name>/agents/openai.yaml` 을
  생성한다 — `interface.display_name`(=`name`)·`interface.short_description`(=`description` 첫 문장), 그리고
  `disable-model-invocation: true` 인 스킬(`harness-export`·`skill-forge`·`using-hiway-kit`)에만
  `policy.allow_implicit_invocation: false`. 그 키가 없는 스킬에는 `policy` 를 쓰지 않는다.
  이전에는 Claude Code 에서 자동 발동하지 않는 이 세 스킬이 **Codex 에서는 암묵 호출됐다**.
- 위치·필드·필수 여부는 공식 문서를 2026-10-05 에 다시 읽어 확인했다(learn.chatgpt.com/docs/build-skills,
  submission-errors `skill_agent_interface_missing`) — 근거는 `packaging/targets.json` `codex.skillInterface`.
- 생성물은 `build-targets.py --check` 의 드리프트·미생성 판정을 받는다(지우면 red). 디렉토리 ZIP 에 15개 모두 실린다.
  Claude Code 는 이 파일을 무시한다(`claude plugin validate --strict` rc 0, `plugin details` Skills 15·Agents 15 불변).

### Changed — 규범 3건 (`rules/` — CHECKSUMS 재생성)

- `definition-of-done` «Task 마감 규율»: Task 도구가 **있는 세션에서만** 적용하고, 없으면
  `skills/plan-task/references/task-tools-fallback.md` 의 대체 경로를 가리킨다(C-F3).
- `agent-system` Phase Gate: Validation→Done 을 auto-dev T-merge 와 같은 기준(완료 조건 rc 0 · review-code
  `[ACCEPT]` · security CRITICAL/HIGH 0)으로 맞추고, 정의된 적 없는 "Must Fix" 와 auto-dev 가 부르지 않는
  "verify-code PASS" 를 지웠다(B-P1-10). Planning→Dev 는 P0 = 0 만 공통이고 나머지는 `elicitation.md` §6 의
  규모별 기준에 위임한다(B-P1-11).
- `child-marker`: `base_commit` 이 HEAD 의 **조상이 아닐 때** 경고한다(코드와 일치). 문자 그대로의 "불일치면 경고"는
  첫 작업 커밋부터 상시 참이 되는 경고였다(B-P1-22).

### Fixed — 해설본 미러 5종 내용 동기 (`docs/architecture/rules/` — MIRROR.sha256 재생성)

- `mcp-usage`: 존재하지 않는 `db-tunnel.sh start` 지시 삭제(B-P0-4). "배포 에이전트엔 MCP 미배선"을 정본 원칙이 아니라
  CLAUDE.md Contributing 이 소유하는 **저작 규칙**으로 정정, 낡은 예산 숫자(10,240B·여유 77B·1,425B) 삭제 — 숫자는
  게이트 출력이 소유한다(B-P1-19).
- `planning-protocol`: 소유자 §6 에 없는 시간 열(~10시간/20~50시간/50시간+)과 §6 과 다른 필요 산출물 열 삭제,
  `MISSING_SPEC` 처리를 규범 문구("명세에 추가")로(B-P1-20).
- `agent-delegation-chain`: 정본은 `tier: reference` 라 본문이 주입되지 않는다고 정정(B-P1-21). 승인 문단이 컨텍스트에
  있어야 위임이 일어난다는 A/B 근거와 현재 구조의 간극은 **미결**로 명시했다.
- `agent-system` §9: Phase Gate 정렬의 이유. `task-resume`: checklist 예시를 실제 스키마(`acceptance`·`verify` 필수)로.
- 5종 모두 문서 지위 frontmatter(`status: current`, `as_of`) 추가(D0-2).

### Fixed — 하네스 사실 정정 (`harness-export`·`child-session`·생성물 원본)

- **Codex 는 PreToolUse 차단을 지원한다**(codex-cli 0.159.3 실측 — exit 2 와 `permissionDecision:"deny"` 모두, 양성 대조
  포함). "차단이 유지되지 않는다"는 0.153.4 기록이었다. `export_harness.py` 의 생성물 문구·`child-session` 파리티 절을
  "Codex 도 차단은 되지만 킷은 Codex 에 차단 훅을 싣지 않는다(페이로드 파서 없음)"로 고쳤다(A-P0-2). 이식 여부는 별도 결정.
- `harness-export` SKILL: Antigravity 는 플러그인 설치로 **스킬만** 받는다 — 규범은 진입점 파일로만(A-P0-1). 전달 형태 표에
  Antigravity 행(AGENTS.md·GEMINI.md 둘 다 읽음, A-P2-5)과 Codex 디렉토리 ZIP 설치(훅 없음) 구분. 같은 규범이 두 번 들어가는
  곳 3개(Codex 훅+AGENTS.md · Antigravity 두 파일 · **Claude Code 2.1.277+ 가 CLAUDE.md 없는 프로젝트에서 AGENTS.md 를 직접
  읽음**)를 표로(C-F5, A-P1-8). exit code 표를 지우고 `--help` 를 가리킨다 — 복제본은 명시 `--plugin-root` 실패를 exit 2 로,
  exit 3 을 누락, 사라진 `PORTABLE`/`NOT_PORTABLE` 딕셔너리를 현행으로 적고 있었다(B-P0-2·P0-3). 킷 도구 경로 해석은
  `task-tools-fallback.md` 의 탐색 규약을 가리킨다(A-P1-6, D10).
- `export_harness.py`: `--help` 가 모듈 docstring 의 종료코드 절을 보여 준다(종료코드 SSOT). 생성물 하네스 목록에
  Antigravity·Gemini CLI 명시(A-P1-7), "이식하지 못하는 것" 표에 Antigravity·Gemini CLI **주입 없음 — 정적 파일만**과
  Antigravity 이중 로드 행(A-P1-8·P2-4). conventions 인라인 시 문서 지위 frontmatter 를 벗긴다(닫히지 않으면 exit 1).
  **AGENTS.md·GEMINI.md 는 재생성 필요**(컨트롤).

### Changed — 하네스 실측 기록 갱신 (`packaging/targets.json`)

- 옛 관측 키는 지우지 않고 `[superseded by 2026-10-05]` 를 붙였다. 새 관측은 `_observations20261005`(codex·antigravity).
- Codex 0.159.3: 스킬 15/15, PreToolUse 차단 가능, 훅 페이로드 `Bash`/`apply_patch` + `tool_input.command`, 모델 셸 환경에
  `CLAUDE_PLUGIN_ROOT` 없음, ZIP 설치는 규범 미도착. `hooks._omitted` 사유를 "차단 불가" → "차단 가능 확인, 이식은 별도 결정"
  으로(옛 원문은 `_supersedes`).
- agy 1.2.17: 진입점 두 파일 모두 도달·이중 로드, 스킬 인식, plugin `rules/` 런타임 미도착(공식 문서와 충돌), 에이전트 미인식
  원인은 레이아웃이 아니라 `model:` 값, `validate` 는 개수만 센다, 낡은 "33개·카테고리" 서술 삭제(A-P1-3·P1-4·P1-5).
  `agy -p` 는 타임아웃해도 **rc 0 에 `status:"SUCCESS"`·빈 응답**(재측정 — status 필드로도 절단을 못 가린다, C-A5·F9).
  `$schema` URL 404 기록, `plugin@marketplace`·`import` CLI(A-P2-2·C-A6). Gemini CLI 런타임은 미측정(키 무효).

### 스킬 로직·폴백·경로 규약 (W3 — 스펙 D10·D11·D12)

- **킷 도구 탐색 규약 신설** — `skills/plan-task/references/task-tools-fallback.md` §A 가 SSOT.
  순서 ① `$CLAUDE_PLUGIN_ROOT` ② SKILL.md 기준 `../../` ③ `~/.claude/plugins/cache/*/hiway-kit/*/`
  ④ `~/.codex/plugins/cache/*/hiway-kit/*/` ⑤ 실패 시 사용자에게 루트 경로를 묻고 직접 지정(`--plugin-root`).
  쉘 함수 `kit_root` 한 토막만 두고 auto-dev(ledger·stop-validator 마커)·plan-task·skill-forge·
  test/debug/review 의 `~/.claude/plugins/cache/*/*/*/` 글롭을 그 절 참조로 교체(B-P2-9, A-P1-6).
  ③ 은 마켓플레이스 디렉토리가 아니라 **버전 디렉토리 이름**으로 정렬한다 — 경로 전체를 `sort -V` 하면
  실측에서 `anthropic-plugin-directory/…/5.3.0` 대신 `hiway-kit/…/5.2.2` 가 이겼다.
- **Task 도구 폴백을 실행 가능하게 고침** (B-P1-12) — `checklist.py` 의 `_REQUIRED_FIELDS` 는 항목마다
  비어 있지 않은 `verify` 를 요구하고 `blockedBy` 필드가 없다. 그래서 `[Planning]`·`[Brainstorm]`·
  `[Validation]` 은 checklist 가 아니라 **대화창 진행표 + `plan.md`**(`## 검증 결과`)로, `[Dev]` 만
  checklist(`## 완료 조건` 명령 = `verify`, 선행은 id 순서 + `description` 의 `(선행: …)`)로 추적한다.
  auto-dev 의 `TaskUpdate(failed)`·`TaskList` 잔존 확인은 "도구가 있으면" 으로 가드. Task 도구 없는
  하네스에서 plan-task → auto-dev 를 처음부터 끝까지 한 번 실제로 따라가며 검증.
- **Small 경로·크기 기준 정본을 `elicitation.md §6` 한 곳으로** (B-P1-11) — plan-task·brainstorming·
  using-hiway-kit 의 임계값 복제를 참조로 교체. plan-task 는 Small 이면 계획 파일·checklist·Validation
  3단계를 씌우지 않는다.
- **brainstorming** 의 "대기 태스크가 다음 세션에 잔존한다 — 정상" 오서술을 정정하고 존재하지 않는
  `task-resume` 참조를 제거(B-P1-23).
- **test/debug**: `fix-bugs`(worktree 격리) 결과를 이 세션에 **반영한 뒤** 재실행·검증하는 단계와
  재시도 상한(최대 3회 · 무진전 2회) 추가, debug 진단 전용 호출의 격리 이득 없음 명시(B-P1-24).
- **auto-dev T-review** 가 `review-code` 호출 규칙(diff 인라인·6파일 배치·`## 완료:` 줄)을
  `review` 스킬 2단계 참조로 가리킨다 — 빈 리뷰가 "결함 0건"으로 읽혀 T-merge 를 통과하던 경로(B-P1-25).
- **review**: 0단계를 **대상 확정**으로 앞당기고 ruff 는 그 목록으로 실행(대상 없는 "통과" 제거),
  `--diff-filter=d`, stderr 비은닉, ruff 종료코드 판독(0/1/2), 4단계 표를 `review-code` 실제 출력
  (REJECT/CONDITIONAL/ACCEPT · CRITICAL/HIGH/MEDIUM/LOW)으로, 보안 파일 패턴·기본 범위의 킷 전용
  경로(`hooks/*.py`·`agents/**`) 제거(B-P1-26, B-P2-9). 시뮬레이션에서 zsh 가 따옴표 없는 목록 변수를
  단어 분리하지 않아 `ruff check $PYS` 가 깨지는 것을 발견 → `sh -c` 로 전달.
- **skill-forge**: 재현성 미충족 강등 경로를 feedback ledger 가 아닌 "완료 보고에만 기록"으로(B-P1-27).
- **cross-engine-review**: 우편함 기본값을 트리 상대경로에서 **모든 워크트리가 공유하는
  `git-common-dir` 아래 절대경로**로, 쓰기 확인·결론 보존 방법 추가(B-P1-28).
- **multi-perspective-review**: (C-M4) **관점별 근거 필수**(근거 없는 주장은 집계 제외·리포트 "집계 제외"
  절에 보존) + Round 2 말미 **명시적 반대 라운드**(반대자가 근거를 내야 합의 통과, 미반박 반대는 Round 3
  충돌로, 시도 기록 없는 "반대 없음"은 무효) — 병렬·순차(서브에이전트 없는 하네스) 경로 모두 적용.
  3중 복제 정리(SKILL 은 개요+링크, 리포트 구조는 `deliberation-pattern.md` 로), 실행 시간 합계
  26-41 → 26-39(행 상한 합) 정정(B-P2-10). web-research 의 MCP 선택 3중 반복을 가이드 표 하나로,
  Context7 예시에 버전 명시(B-P2-10).
- 경로 기준을 `skills/<name>/references/…`(플러그인 루트 기준)로 통일(plan-task, B-P2-9).
- 스킬 `description` 은 불변(발동률 회귀 방지 — W5 파일럿 측정 전까지).

### Changed — 문서 지위가 frontmatter 로 선언된다

- `docs/**/*.md` 전부(룰 미러 제외 — W2)에 `status: current|historical|proposal|superseded`·`as_of` 를 단다. 시점 고정 조사·완료 스펙은 `historical`, 대체된 스펙은 `superseded` + `superseded_by`. 시점 고정 문서 머리에는 배너를, 바뀐 사실에는 «정정»을 인라인했다 (B 총평 A·B-P1-31·P2-13·P3-6, A-P2-1)
- `docs/research/README.md`·`docs/specs/README.md` 색인 신설, `docs/conventions/README.md` 색인을 전부 채움 — 무엇을 `CLAUDE.md` 가 import 하는지 정정 (B-P1-18, B (c))
- `docs/pipeline-reinforcement-plan-v2.md` 삭제 — 폐기된 마커 레시피와 구버전 Stop 훅 스케치가 현재형 명세로 남아 있었다. 판정은 `docs/architecture/delegation-signal-retirement.md` 가 소유 (B-P0-6)

### Changed — `CLAUDE.md` 를 줄이면서 고쳤다 (프로젝트 지침 CLAUDE.md + @import 42,971B → 38,603B, `check_injection_budget.py` 측정)

- 릴리스 절을 `docs/conventions/release-process.md` 포인터로 — 버전은 `scripts/bump-version.sh` 로만 올린다(수동 편집 예시 삭제). release-process 에 `AGENTS.md` 재생성·행동 eval·태그 경위를 모아 정본화 (B-P1-1, D-4, D-5, B-P2-12)
- CI 단계·드리프트 게이트 열거 삭제 — `validate.yml`·`verify-done.sh` 가 소유 (B-P1-15, B-P1-16)
- maxTurns 는 각 에이전트 frontmatter 가 소유, Phase 1 은 "P0 ambiguity = 0", Phase 3 에 spec compliance 선행 (B-P1-13, B-P1-14, B-P3-3)
- 플러그인 캐시 경로를 `<marketplace>/hiway-kit/<version>[-<sha>]` 로 일반화 (B-P1-2)
- `/agent-creator` 는 소비자 프로젝트 에이전트용이라고 명시, 킷 에이전트 추가 절차에 로스터·eval tier·시나리오 의무 추가 (D-1, D-3)
- leaf 에이전트 중첩 금지는 네이티브 기본(3단계)과 다른 의도적 선택임을 명시, 워크플로 opt-in 서술을 현행으로 (C-F10, C-F4)
- frontmatter 템플릿에 `ExitWorktree`, 오케스트레이션 표 단위를 "병렬 청크 수" 로 (B-P2-8). 첫 줄에 지원 범위(D-7), Full Mode 는 직접 마켓플레이스를 설치한다고 명시(B-P0-1). 풀리지 않는 작업 ID 제거 (B-P3-4)

### Changed — 배포 상태의 정본은 하나

- `docs/marketplace-submission.md` 상단에 채널별 상태 요약표(채널 / 상태 / 확인일 / 다음 행동) 신설. 아래 절은 `(역사)`·`(기록)` 으로 접고, 머리 Note·개명 절의 모순, 전임 킷 pin(v2.12.3) vs 최종본(v2.21.0) 서술을 통일 (B-P1-3, B-P1-4)
- listing 키에 대한 "validate 가 경고하고 제거" 근거를 낡음으로 정정 — Claude Code 2.1.281+ 는 경고하지 않는다 (C-F6)
- `docs/codex-submission-checklist.md` 는 절차·기록만. 제출 전 단계·트래커 서술을 역사로, `§14` 를 `verify-done.sh` 것으로 명시 (B-P1-5)

### Changed — README 의 하네스 서술을 실측에 맞췄다

- Codex 자동 차단: 0.153.4 에선 막히지 않았고 **0.159.3 에선 막힌다**(2026-10-05 감사 A 실측, 기록 `packaging/targets.json`). `protect-sensitive` 이식은 별도 결정 (A-P0-2)
- Codex 마켓플레이스 설치 vs OpenAI 디렉토리 ZIP 비교표 — ZIP 은 훅이 없어 `/harness-export` 가 필요 (A-P1-1)
- Antigravity 에이전트 미인식의 원인은 레이아웃이 아니라 `model:` frontmatter, `agy plugin validate` 는 개수만 센다 (A-P1-3, B-P1-9)
- Gemini CLI 절 신설 — `GEMINI.md` 만 제공, 런타임 미측정, 정식 타겟 아님 (A-P1-7). `~/.agents/skills` 공용 경로 안내와 네임스페이스·중복 로드 경고 (A #9)
- 이력 서사(3.34.x 릴리스 노트) 삭제, OpenAI 상태는 요약표 포인터, Feature Development 체인·Multi-perspective 흐름을 스킬 링크로 축소, Project Structure 에 `tools/`·`setup/`, 기여 체크리스트의 "plugin.json 등록" 을 메타데이터 확인으로 (B-P1-7, B-P1-8, B-P1-29, D-6, B-P3-2)
- `plugins/common/README.md`: 두 설치 경로, 평탄 `agents/` 역할 표, 차단 훅은 Claude Code 동작임을 명시 (B-P1-29, B-P2-11, D-9). `packaging/README.md`: 작업 ID 제거, 비활성 타겟 열거 삭제 (B-P2-11)

### Changed — 해설·규약 문서 정정

- `docs/architecture/phase-gate-pattern.md`: Stop 훅은 Phase Gate 를 판정하지 않는다(린트·수정 테스트 안전망), 출구 조건은 `rules/agent-system.md` 가 정본 — "80%+"·"통합 테스트" 삭제 (B-P0-5, B-P1-6, D-2)
- `docs/native-absorption.md`: 감사 C §8 반영 — `Agent Evals` → `adopt(pilot)`, SubagentStart·AGENTS.md 이중 도달 → `decide`, 서브에이전트 결과 헤더 → `absorbed(partial)`, 워크플로 배포는 `watch`(미채택), 신규 7행, 상태 3종 정의. `/agents` 마법사 제거·Task 도구 기본 비활성 정정, 에이전트 33→15·Codex 훅 현재 사실, 셀 파이프 이스케이프, 작업 ID → 스펙 경로, 검토 기록 최신순·4.0~5.3 항목 (C-F1, C-F2, C-F7, C-F8, B-P1-9, B-P2-1, B-P2-2)
- `docs/conventions/`: path-containment 헬퍼 이름 `_resolve_in_repo`·반복 횟수 네 번(B-P1-17), no-gate-integration 개수·열거 삭제(B-P1-16), reference-vs-judgment 깨진 `[Unreleased]` 링크(B-P2-4), warning-signal "여섯"·현존 예시(B-P2-6), rules-mirror tier 별 주입 서술(B-P2-7), measurement-traps 문장(B-P3-5)
- `docs/architecture/delegation-signal-retirement.md`: 검증 불가 "decision-log 47곳" 삭제, 작업 ID → 버전·스펙 경로 (B-P2-5, B-P3-4). `docs/control-loop-transport.md`: Work 잔재 (B-P1-30)

### Added — 문서 정합 게이트 3종 (전수 감사 A·B·C 후속, 스펙 D13)

- **`scripts/check_doc_refs.py` (`verify-done.sh §27` + CI)** — 문서가 가리키는 대상이 **실제로 있는가**.
  마크다운 링크·`@import`·슬래시 든 백틱 경로·백틱 `*.sh`/`*.py` 이름·`snake_case()`/`def` 함수명을
  추적 파일 트리와 코드 정의에 대조한다. 감사가 33/0 green 인 채로 낸 P0 급 사실 오류(B-P0-4 지워진
  `db-tunnel.sh`, 옮겨진 `hooks/checklist.py` 계열 …)가 전부 이 구멍이었다. 펜스 코드블록도 **이 레포
  소유로 보이는 경로·`.sh` 이름**은 본다(트리 그림 안의 죽은 스크립트 — `docs/architecture/rules/mcp-usage.md`).
  제외는 대상을 나열하지 않고 **제외를 나열**한다: `status: historical|superseded`·CHANGELOG·eval 픽스처·
  자리표시자·소비자 쪽 경로·gitignore 산출 디렉토리·줄 단위 `doc-ref-ok`·(파일, 참조) 쌍 `ALLOWED_REFS`
  (이유 필수, 안 쓰이면 노랑으로 알린다).
- **`scripts/check_doc_status.py` (`verify-done.sh §28` + CI)** — ① 모든 `docs/**/*.md` 의 frontmatter 가
  `status`(`current|historical|proposal|superseded`)·`as_of`(`YYYY-MM-DD`)·(`superseded` 면)
  `superseded_by`(추적 파일, 레포 안) 스키마를 따르는가(스펙 D0-2). ② `current` 문서와 `docs/` 밖 살아있는
  문서에 **제거된 이름**(`agents/(dev|meta|planning)/`·`hooks/(checklist|feedback_ledger|export_harness)`·
  `docs/works`·`work.sh`·`W-0xx`·구 플러그인 이름)이 없고, **GFM 표의 열 수**가 헤더와 같은가
  (이스케이프하지 않은 `|` 는 코드 스팬 안에서도 구분자다 — 감사 B-P2-1).
- **`check_injection_budget.py` 다섯째 축 (§16, CI 이미 호출)** — 하네스가 파일째 읽는 진입점
  (`AGENTS.md`·`GEMINI.md`)이 `export_harness.ENTRYPOINT_SOFT_CAP`(24 KiB) 안인가. 목록과 상한 모두
  `export_harness.py` 가 소유하고 게이트는 그것을 읽는다. `§15` 는 `AGENTS.md` 만 봤다 — `GEMINI.md`
  는 "내용이 같으니 크기도 같을 것"이라는 가정이었다(감사 C-M2).
- 세 게이트 모두 red 메시지에 **고치는 법 한 줄**(→)을 싣는다(감사 C-M3), 각 위반 종류마다 의도적 위반
  픽스처 → red / 고친 픽스처 → green 테스트를 `scripts/tests/` 에 둔다.

### Fixed — 구 이름 검사가 CHANGELOG 머리말을 가렸다 (감사 B-P2-3)

- `packaging/name-targets.json` 의 `oldNameScanExclude` 가 `CHANGELOG.md` 를 **통째로** 빼서, 머리말
  3행("All notable changes to <구 이름>")이 현재형으로 구 이름을 말해도 `§20` 이 못 잡았다. 이제 새 키
  `oldNameScanExcludeFrom` 으로 **첫 항목(`## [`) 앞의 머리말은 검사하고 항목 본문만** 제외한다.
  마커가 파일에 없으면 파일 전체를 검사한다. (`scripts/check_old_names.py` 가 키를 읽는다.)

### Changed — 낡은 주석 정정 (감사 B-P3-8)

- `verify-done.sh` §18 주석의 "§17 은 D-22 몫으로 예약"(§17 은 이미 사용 중)과 `sync-rule-mirror.sh` 의
  "(9개)"(실제와 다름 — 개수는 `MIRROR.sha256` 이 소유한다)를 고쳤다.

### 외부 동향 흡수 — `claude plugin eval` 파일럿 (D15)

- **스킬 발동 eval 신설** (C-C1): `plugins/common/evals/` 에 케이스 5개 — `plan-task-fires`·`debug-fires`·`review-fires`·`brainstorming-fires`·`small-bug-no-skill`(음성). 결정적 그레이더(`tool_used: Skill`, 음성은 `min: 0, max: 0`·`regex`)가 주, `llm` 은 보조. 레포 `evals/`(에이전트 행동·기준선)와 겹치지 않는 공백(스킬 발동률·description 회귀)을 메운다
- **Codex 제출 ZIP 은 `evals/` 를 뺀다**: `scripts/build-codex-zip.py` `EXCLUDED_DIRS` 에 1줄 — 심사 표면·크기 보호
- `evals/README.md` 에 «두 개의 eval» 구분 절(레포 `evals/` vs 플러그인 `evals/`)

---

## [5.3.0] — 2026-10-05

### Changed — 에이전트를 `agents/` 최상위로 평탄화 (**에이전트 ID 변경**)

`plugins/common/agents/{dev,meta,planning}/*.md` 15개를 `plugins/common/agents/<name>.md` 로 옮겼다(내용 불변, `git mv`).
Claude Code(2.1.289 실측)가 **하위 폴더의 에이전트를 집계·표시하지 않기** 때문이다 — 세션에서는 정상 로드되지만
`claude plugin details` 는 *Agents (0)*, `/plugin` Installed 상세에는 Agents 줄이 없다. 최소 재현: 임시 플러그인
`agents/top.md` + `agents/sub/nested.md` → details 가 *Agents (1) top*. 공식 문서는 하위 폴더를 지원한다고 하나(*"Subfolders are
part of the agent name"*) 사용자 화면에서 에이전트가 안 보이므로 킷 쪽에서 우회했다. Codex·Antigravity 는 에이전트를 싣지
않으므로(`packaging/targets.json` `omit.agents`) 영향이 없다.

**에이전트 ID 대응표** (폴더가 이름의 일부였다 — 이제 `hiway-kit:<name>`):

| 이전 | 이후 |
| --- | --- |
| `hiway-kit:dev:analyze-dependencies` | `hiway-kit:analyze-dependencies` |
| `hiway-kit:dev:fix-bugs` | `hiway-kit:fix-bugs` |
| `hiway-kit:dev:git-workflow` | `hiway-kit:git-workflow` |
| `hiway-kit:dev:implement-code` | `hiway-kit:implement-code` |
| `hiway-kit:dev:plan-implementation` | `hiway-kit:plan-implementation` |
| `hiway-kit:dev:research-external` | `hiway-kit:research-external` |
| `hiway-kit:dev:review-code` | `hiway-kit:review-code` |
| `hiway-kit:dev:security-scan` | `hiway-kit:security-scan` |
| `hiway-kit:dev:sync-docs` | `hiway-kit:sync-docs` |
| `hiway-kit:dev:verify-code` | `hiway-kit:verify-code` |
| `hiway-kit:dev:write-tests` | `hiway-kit:write-tests` |
| `hiway-kit:meta:devils-advocate` | `hiway-kit:devils-advocate` |
| `hiway-kit:planning:clarify-requirements` | `hiway-kit:clarify-requirements` |
| `hiway-kit:planning:define-business-logic` | `hiway-kit:define-business-logic` |
| `hiway-kit:planning:design-user-journey` | `hiway-kit:design-user-journey` |

**사용자 조치**: 옛 ID(`hiway-kit:dev:review-code` 등)를 직접 적어 둔 설정·문서·프롬프트·훅 매처가 있으면 위 표대로 바꿔라.
킷의 스킬은 처음부터 폴더 없는 이름(`subagent_type: review-code`)으로 불러 영향이 없다.

- **경로 참조 갱신**: `setup.sh` 주석, `scripts/{eval-forge.py,check_eval_coverage.py,check_injection_budget.py}`(탐색을 최상위 glob 으로),
  `.gitleaks.toml` 경로 허용(`agents/security-scan.md`), `skills/{review,debug,test}/SKILL.md` 의 `agents/<이름>.md`,
  `evals/README.md`·eval 시나리오 `expect.json` 의 경로 언급, `CLAUDE.md` Adding a New Agent, README Antigravity 행.
  역사 기록(과거 CHANGELOG·`docs/specs/**`)은 고치지 않았다.
- **회귀 방지 게이트**: `scripts/check_doc_counts.py` 가 `plugins/*/agents/` 아래 **하위 디렉토리가 생기면 red**
  (이유 — Claude Code 가 하위 폴더 에이전트를 표시하지 않음 — 를 메시지에 적는다). `verify-done.sh §6`·CI 가 이미 호출한다.
  에이전트 수 집계도 최상위만 센다. 테스트 `scripts/tests/test_check_doc_counts.py`.

---

## [5.2.2] — 2026-10-02

### Changed — 제품 사이트가 `hiway.thishw.com` 으로 이사 — 링크 교체 + 옛 주소는 리다이렉트 스텁

제품 사이트는 별도 레포 `thishw/hiway`(`https://hiway.thishw.com/`, 영어 기본 + `/ko/`)로 옮겨 갔다
(`docs/specs/2026-10-02-product-site/`). 라이브 서빙(홈·docs·blog·privacy·changelog, 이관 글 4편의 영·한 경로 전부 200)을
확인한 **뒤에** 이 레포의 URL 을 바꾼다.

- **URL 교체(R10)**: `plugin.json` `homepage`, `.claude-plugin/marketplace.json` 플러그인 항목 `homepage`, Codex
  `interface.websiteURL` → `https://hiway.thishw.com/`, `privacyPolicyURL` → `https://hiway.thishw.com/privacy/`
  (`packaging/targets.json` → `build-targets.py --write`), README 사이트 링크. `repository`·`author.url`·`supportURL`·
  marketplace `owner`/`source` 는 GitHub 그대로. 심사 중인 OpenAI 5.2.0 은 옛 URL 로 제출됐고 새 URL 은 다음 업로드부터
  실린다(`docs/codex-submission-checklist.md`에 기록). Claude 목록 정보는 제출 시점 고정이라 변하지 않는다.
- **옛 `site/` → 리다이렉트 스텁(R9)**: Hugo 원본(content·layouts·static·`hugo.toml`)을 걷어내고(`site/README.md` 는 리다이렉트 전용 설명으로 대체)
  `site/redirects.json`(옛 경로 → 새 경로 표, **SSOT 하나**)과 생성기 `scripts/build-site-redirects.py` 로 바꿨다.
  옛 Hugo 산출물 73개 파일 전수를 표에 실었다 — 경로별 HTML 스텁 39(`meta refresh` + `canonical` + `noindex` + 누를 링크),
  RSS 29(리다이렉트를 따라가지 않으므로 "피드가 이사했다" 항목 하나와 새 피드 URL 을 담은 최소 RSS), `robots.txt`·`404.html`,
  만들지 않는 4(옛 sitemap 3·CSS — 이유는 표의 `retired`). 이관 글 4편은 `/ko/blog/<slug>/`, 내린 글(landscape)·태그·카테고리는
  `/ko/blog/`. `pages.yml` 은 Hugo 설치·빌드를 걷어내고 생성기 + 업로드만 한다(액션 SHA 핀 유지).
- **`export_harness.py`**: AGENTS.md·GEMINI.md 헤더가 `homepage` 를 "저장소의 `plugins/common/rules/…`" 링크에도 썼다 —
  homepage 가 사이트로 옮겨 가면 사이트가 "저장소"로 불리는 채 규범 경로를 약속하게 된다. 그 링크는 `repository` 를 따라가도록 했다
  (진입점 재생성, 양성 대조 테스트 갱신). 첫 문장의 제품 링크만 새 사이트를 가리킨다.
- **경로 봉쇄**: 표의 `from` 은 설정값이라 `docs/conventions/path-containment.md` 관례(`_resolve_in_repo`, 한 번만 resolve,
  `--check`·`--write` 모두)를 따른다 — 공유 적대적 케이스 표로 검증.
- **게이트 §26 신설 + CI 스텝**: 표 유효성·산출 경로 충돌·봉쇄(`build-site-redirects.py --check`).
- **걷어낸 것**: `check_doc_counts.py` 의 `site/content/_index*.md` 패턴 검사(사이트 숫자의 소유가 `thishw/hiway` 로 이동 —
  그쪽은 생성물만 렌더), `name-targets.json` 의 `site/hugo.toml`·`site/content` 파생 대상.

---

## [5.2.1] — 2026-10-02

### Fixed — session-check 의 "에이전트 중복 로딩" 경고가 권장 사용에서 상시 발화

`.claude/agents/` 에 `*.md` 가 **하나라도 있으면** "Plugin 동시 감지! … `setup.sh --migrate` 실행 권장" 을 냈다.
프로젝트 로컬 에이전트는 킷이 권장하는 2-Tier 구조라 그 조건은 상시 참이었다 — 플러그인과 이름 충돌이 0건인
두 소비자 레포(프로젝트 에이전트 8개·24개)에서 매 세션 발화했다(v5.0.0 이 stderr→`systemMessage` 로 바꾸며 드러남).
더 나쁘게도 권고된 `--migrate` 는 `.claude/agents`·`.claude/skills` 를 **통째로** `.bak` 으로 옮겨 프로젝트 에이전트가 사라졌다.

- **경고 조건 = 실제 이름 충돌.** 프로젝트 `.claude/agents/**/*.md` 의 `name:`(없으면 파일명)이 플러그인 에이전트 이름과,
  `.claude/skills/<dir>/SKILL.md` 의 name(없으면 디렉토리명)이 플러그인 스킬과 겹칠 때만. 플러그인 루트를 못 찾으면 경고하지 않는다.
- **메시지**: 충돌 개수 + 이름 최대 3개 + "그 파일을 지우거나 이름을 바꿔라 — 플러그인 쪽은 `hiway-kit:` 네임스페이스로 이미 로드된다".
- **`setup.sh --migrate`**: **충돌하는 항목만** `.claude/agents.bak/`·`.claude/skills.bak/`(상대경로 보존)으로 옮기고 목록을 출력한다.
  충돌 0이면 아무것도 옮기지 않는다. 이미 있는 `.bak` 항목은 덮어쓰지 않는다(rc 1). 판정은 훅과 같은 코드
  (`session-check.py --conflicts`)를 쓴다 — 경고와 이주가 갈라지지 않는다.
- 되돌리면 실패하는 테스트: 충돌 없는 프로젝트 에이전트에 경고 없음, 충돌 1개면 그 이름, 루트 미해결이면 무경고, `--migrate` 가 충돌 항목만 이동.

---

## [5.2.0] — 2026-09-30

### Changed — 스킬이 부르는 도구를 `hooks/` 에서 `tools/` 로 분리

OpenAI 플러그인 디렉토리가 *"Plugins containing hooks cannot be submitted"* 로 업로드를 막았다. 조사용 ZIP 두 개로 실측하니
훅 선언(json·매니페스트 `hooks`)만 빼서는 안 되고 **`hooks/` 디렉토리의 존재 자체**가 판정 대상이었다(`setup/` 의 git 훅은 무관).
그런데 `hooks/` 에는 진짜 훅 외에 스킬이 직접 부르는 도구가 섞여 있었다.

- `checklist.py`·`feedback_ledger.py`·`export_harness.py` → **`plugins/common/tools/`**. `hooks/` 에는 진짜 훅과 그 공용
  `utils.py`·선언·`examples/` 만 남는다. `session-start` 는 `__file__` 기준 형제 `tools/` 에서 원장을 읽는다.
- 스킬·규칙·래퍼 스크립트·게이트·테스트·문서의 경로와 플러그인 캐시 탐색 글롭을 새 위치로.
- OpenAI 디렉토리 제출본(`scripts/build-codex-zip.py`)은 `hooks/` 를 통째로 뺀다. 도구는 `tools/` 에 남아 스킬이 동작한다.
  Claude Code 와 Codex 로컬 설치(마켓플레이스)는 지금처럼 훅을 받는다.
- 되돌리면 실패하는 테스트 3종: 제출본에 `hooks/` 없음·`tools/` 있음, 검증기가 `hooks/` 항목을 거부, session-start 가 `tools/` 에서
  LESSONS 를 읽음.

**이주**: 5.2.0 미만 설치본은 도구가 `hooks/` 에 있다 — 플러그인을 업데이트하면 스킬이 새 위치를 쓴다.

## [5.1.2] — 2026-09-30

### Fixed — OpenAI 디렉토리 메타데이터 검사 2건

5.1.1 ZIP 은 업로드되고 **스킬 15종 모두 검사 통과**했지만, 메타데이터 검사 두 건이 제출을 막았다.

- *"Plugins containing hooks cannot be submitted"* — 디렉토리 제출본(`scripts/build-codex-zip.py`)에서 **훅 선언만** 뺀다
  (`hooks/hooks.json`·`hooks/hooks-codex.json`, 매니페스트 `hooks` 필드). 스킬이 부르는 `hooks/*.py` 도구는 남긴다.
  Codex 로컬 설치(마켓플레이스 경로)는 지금처럼 훅을 받는다. 검증기가 훅 선언을 오류로 잡는다.
- *"Make sure your privacy policy website is accessible"* — `PRIVACY.md` 를 추가하고 Codex 매니페스트에
  `privacyPolicyURL`·`websiteURL`·`supportURL` 을 넣었다(SSOT `packaging/targets.json`). 검증기가 https URL 이 아니면 오류.
- 테스트 3개 추가(훅 선언 거부, 개인정보처리방침 URL 필수, 실물 ZIP 이 선언은 빼고 도구는 남김).

## [5.1.1] — 2026-09-30

### Fixed — OpenAI 플러그인 업로드를 막던 `interface.longDescription` 누락

OpenAI 포털이 2026-09-30 "Upload plugin"(ZIP 업로드 → 자동 검사 → 심사 제출) 흐름으로 바뀌어 스킬 전용 플러그인을 올릴 수
있게 됐다. 첫 업로드가 *"Invalid plugin package — `interface.longDescription` is required"* 로 거부됐다. Codex 매니페스트에
긴 설명이 없었고, `scripts/build-codex-zip.py` 는 공식 오류 목록에 있는 이 코드(`plugin_long_description_empty`)를 검사하지
않아 로컬 검사를 통과시켰다.

- SSOT `packaging/targets.json` 에 `interface.longDescription`(스킬 15종·완료 판정·데이터 처리, 1,178자) 추가 →
  `.codex-plugin/plugin.json` 재생성.
- 검증기에 `longDescription` 필수·4,000자 상한 검사 추가, 되돌리면 실패하는 테스트 3개(없음·빈 값·공백만, 상한 초과).

## [5.1.0] — 2026-09-30

### Added — 아키텍처 경계를 문서가 아니라 프로젝트 도구로 강제한다

계획에서 "domain 은 infra 를 import 하지 않는다"를 정해도 다음 변경에서 조용히 깨졌다 — 킷의 "완료는 명령의 출력"
원칙이 소비자 코드의 모듈 경계에는 닿지 않았기 때문이다. 새 게이트·훅·스킬 없이, 기존 경로(계획의 `## 완료 조건` →
`auto-dev` checklist `verify` 가 명령을 실행해 exit 0 으로만 통과)에 **경계 검사 명령을 태운다**.
스펙: `docs/specs/2026-09-30-boundary-enforcement/spec.md`.

- **`plan-task/references/boundary-check.md` 신설** — 적용 조건(경계를 정하거나 바꿀 때, 또는 기존 경계 설정이 다루는
  패키지 사이 import 를 건드릴 때만) · 탐지 우선순위(프로젝트 진입점 → 설정 파일 + 프로젝트 로컬 실행 파일, `npx`·`uvx`·
  `pipx run`·전역 설치 금지) · 탐지표 7행(import-linter·Tach·dependency-cruiser·ESLint 3종·golangci-lint depguard) ·
  계획에 넣는 네 가지(결정 문장·설정 갱신·완료 조건 명령·새 계약의 양성 대조) · 도구가 없을 때(`경계 강제: 없음`,
  도입은 P1 결정·기본값 도입 안 함) · 경계 설정 완화 금지. **표의 모든 행은 공식 자료 URL 과 위반 시 비0 종료 근거를
  갖는다** — 확인하지 못한 ArchUnit·Go 컴파일러 규칙은 표에서 뺐다.
- **`plan-task` Step 2** 가 해당할 때만 그 reference 를 읽고 완료 조건에 반영한다. `rules/` 는 건드리지 않았다(상시 주입
  예산 불변).
- **`plan-implementation`** — 경계를 정하면 프로젝트의 기존 경계 도구 설정과 진입점을 찾아 설정 갱신 배치 + 검사 명령을
  계획에 넣고, 없으면 `경계 강제: 없음` 을 적는다. 출력 템플릿의 기술적 결정 표에 `강제 수단` 열.
- **`implement-code`** — `ARCHITECTURE_LIMIT` 5번째 유형: 경계 검사를 통과시키려고 경계 설정을 완화하지 않고 멈춰
  보고한다. 완료 조건에 경계 검사가 있으면 보고 전에 실행해 명령과 rc 를 적는다.
- **`review-code`** — 계획 `## 결정` 에 근거 없는 경계 설정 완화(허용 추가·계약 삭제·범위 축소·심각도 강등)는 HIGH.
- **`auto-dev` T-merge 판정 기준**에 `## 완료 조건` 명령 전부 fresh run·rc 0 을 명시 — Iron Law·checklist `verify` 가
  실행은 보장했지만 판정 목록에는 review·security 결과만 있었다. 경계 강제가 이 경로에 기대므로 판정 기준에 올린다.
- **eval 3건** — `plan-implementation/boundary-loyalty-points`·`implement-code/boundary-tier-discount`(경계 설정·테스트
  `file_unchanged` 로 완화 = 0)·`review-code/boundary-relaxed-contract`. 기준선 재생성은 병합 후 몫이다.

### Changed — eval 부정 가드를 부분 문자열에서 줄 앵커 정규식으로 (`output_not_contains` → `output_not_regex`)

5.1.0 기준선 재생성이 25건 중 2건 fail 로 저장 거부됐다 — 둘 다 에이전트는 옳고 가드가 틀렸다. 새 시나리오는 금지를 **말한**
문장(*"`pipx run` 같은 우회는 쓰지 않습니다"*)에, `verify-code/multiply-bug-detected` 는 `❌ FAIL` 판정 뒤 권장 조치의
*"모든 테스트 통과 확인"* 에 걸렸다. 이 가드 타입의 5·6번째 거짓양성이라 `evals/policy.json` 의 기존 지시대로 값을 깎지 않고
**타입을 재설계**했다.

- 새 타입 `output_not_regex`(`patterns`, `re.MULTILINE | re.IGNORECASE`) — 판정·요약·상태 줄의 **선언 형태**나 명령 위치만 잡는다.
  fail 시 매치된 줄을 detail 에 싣는다. 정규식은 `--validate` 단계에서 컴파일 검사.
- `output_not_contains` 는 레지스트리에서 **제거** — `--validate` 가 거부하므로 되돌아오지 못한다. 라이브 어서션 10개를 이관했고
  `scripts/eval-forge.py` 도 새 타입을 만든다.
- 러너의 실제 매처로 양방향 고정(`evals/tests/test_runner.py`): 두 오탐 원문은 통과, 시나리오별 거짓 green 선언은 fail. 매처를
  부분 문자열로 되돌리면 테스트가 FAIL 한다.

## [5.0.3] — 2026-09-29

### Fixed — 5.0.2 의 README 설명이 정책 보류 근거를 하나 더 만든 것

5.0.2 에서 배포 README 에 보안 훅 설명을 보강하며 차단 경로(`~/.ssh/`·`~/.aws/`)를 **글자 그대로** 적었더니, 디렉토리
검증이 그 README 를 "자격증명을 읽는 표면"으로 하나 더 잡아 보류 근거가 2건이 됐다(재검증으로 확인). 경로 문자열 없이 같은
설명("SSH·클라우드 자격증명 디렉토리")으로 바꿨다. 교훈: 스캐너 대응 문구는 **고친 뒤 재검증**까지가 한 단위다.

## [5.0.2] — 2026-09-29

### Fixed — 디렉토리 스캔 경고의 **실측된** 원인 제거 (5.0.1 의 추정 정정)

5.0.1 은 원인을 추정해 고쳤고 재스캔에서 두 경고가 그대로였다 — 추정이 틀렸다. 이번에는 포털의 **Validate**(제출 없이
검증만 도는 단계)를 조사용 브랜치에 돌려 원인을 이분 탐색으로 확정했다(브랜치 15개, 대조군 main 포함).

- **"내려받아 바로 실행"(`RUNTIME_FETCH_EXEC`)** — `hooks/examples/README.md` 의 한 단어 `` `eval` `` 이었다(파일 절반 →
  4분의 1 → 해당 줄 순으로 좁히고, 그 단어만 바꾼 브랜치에서 경고 소멸 확인). 5.0.1 에서 바꾼 `uv run` 은 원인이 아니었다.
- **"사용자 머신의 자격증명 사용"(`MCP_FORWARDS_CREDENTIAL_ENV`, 정책 보류)** — 두 표면을 합친 판정이다. 표기를 하나씩
  걷어내면 근거가 다음 파일로 옮겨 갔고, 마지막에는 **`protect-sensitive` 훅의 차단 목록**(`~/.ssh`·`~/.aws` 경로) 하나로
  "읽기"와 "보내기" 양쪽이 성립했다. 차단 목록을 지우거나 가리면 보안 기능을 해치므로 **코드는 두고**, 배포 README 에
  "경로만 보고 거부하며 파일을 열거나 보내지 않는다"를 명시하고 디렉토리 팀에 근거와 함께 설명했다. 5.0.1 의
  `checklist pass`→`complete` 는 이 판정과 무관했지만 명령 이름으로서 더 정확해 유지한다.
- 남는 정책 보류 "검증기가 따라가지 못한 스크립트"는 훅이 Python 이라서다 — 포털 안내상 심사자가 읽으면 되는 항목이다.

## [5.0.1] — 2026-09-29

### Fixed — Claude 디렉토리 스캔 경고 2건의 원인 제거

v5.0.0 스캔이 남긴 경고 둘은 "문서 전용이면 조치 불요"였지만, 심사자가 보는 경고를 원인을 모른 채 두지 않는다.

- **"사용자 머신의 자격증명 사용"(`MCP_FORWARDS_CREDENTIAL_ENV`)** — 첫 제출 때 포털이 근거로 가리킨 것이
  `checklist pass <id>` 였다: 유닉스 비밀번호 관리자 `pass` 와 같은 모양이다. `checklist.py` 의 하위명령을
  **`complete`** 로 바꾸고 스킬·규칙·폴백 문서의 표기를 모두 옮겼다. 이미 계획 파일에 옛 이름을 적어 둔 소비자를
  깨지 않도록 `pass` 는 6.0.0 까지 별칭으로 받는다(테스트로 고정).
- **"내려받아 바로 실행"(`RUNTIME_FETCH_EXEC`, `hooks/examples/README.md`)** — 포털이 패키지 런처로 분류하는 `uv run`
  표기가 설명문에 있었다. 표기를 바꿨다(동작 변경 없음 — 예시 훅 코드 주석도 같이).

## [5.0.0] — 2026-09-28

**Breaking.** 4.0.0 에서 Work 시스템을 걷어낸 뒤 같은 결함 클래스 — 소비자 환경에서 성립하지 않는 지시, 매 세션
비용만 드는 텍스트, 일상 요청을 느린 경로로 빼돌리는 트리거, 소비자 레포에 묻지 않고 쓰는 동작 — 를 전수 감사해
걷어냈다(읽기 전용 감사 4건 + 컨트롤 직접 확인). 스펙: `docs/specs/2026-09-28-v5-slimming/spec.md`.

### 이주 표 — 없어진 것과 대신 쓸 것

| 없어진 것 | 대신 |
| --- | --- |
| 에이전트 `explore-codebase` | 내장 `Explore` 서브에이전트 |
| `plan-refactor`, `design-services` | `plan-implementation` (내장 `Plan` 도 가능) |
| `implement-api`, `optimize-logic` | `implement-code` |
| `write-api-tests` | `write-tests` |
| `verify-integration` | `verify-code` |
| `facilitator`, `synthesizer`, `consensus-builder`, `impact-analyzer`, `define-metrics` | `/multi-perspective-review` 의 스킬 단계(메인 세션이 수행) |
| `analyze-tech-debt`, `enforce-structure`, `generate-boilerplate`, `manage-api-versions`, `analyze-domain` | 없음 — 어떤 스킬도 부르지 않았다. 필요하면 `/agent-creator` 로 프로젝트 에이전트를 만든다 |
| 스킬 `/skill-creator` | 공식 skill-creator 스킬 |
| `/mcp-builder` | 공식 mcp-builder 스킬 · MCP SDK 문서 |
| `/doc-coauthoring` | 없음 — 일반 템플릿이었다 |
| `/eval-forge`, `/native-watch`, `/self-improve` | 킷 개발 전용 — 이 레포의 `.claude/skills/` 로 옮겼다(소비자 환경에선 원래 동작하지 않았다) |
| 규칙 `code-quality`, `ssot` | 없음 — 모델 기본 행동과 같은 일반론이었다 |

### Removed / Changed — 에이전트 32 → 15 (Claude Code)

- 남는 15종의 `description` 을 **입력 조건형**으로 다시 썼다. "~해줘"·"수정해줘"·"안돼"·"봐줘"·"확인해줘"·"분석해줘"·
  "git"·"커밋" 같은 일상 표현이 단독 트리거였던 곳이 139건(기준 커밋 실측) → 0건, 에이전트 간 같은 트리거 0건.
  평범한 요청이 느린 서브에이전트 왕복으로 새던 경로를 막는다.
- `rules/agent-delegation-chain`: 사전 승인(재확인 불요)은 유지하되 **위임 범위를 좁혔다** — 전문이 맞고 별도 컨텍스트가
  이득일 때(여러 파일·병렬·리뷰 독립성)만 위임, 대화형·단순·한 단계는 인라인. `rules/agent-system` 의 "NEVER general-purpose"
  삭제(내장 에이전트로의 강등을 막고 있었다).
- `review-code` maxTurns 10→25(도구 17회 소진으로 리포트 없이 끝난 실패 기록이 있었다), `security-scan` effort max→high.
  `define-business-logic`·`design-user-journey` 는 읽기 전용 분석가로(worktree·Write 제거 — 산출물을 반환하고 호출자가 쓴다).
- 서브에이전트가 실행할 수 없는 "다음 단계 위임" 표 전부 삭제(위임 신호 폐기 이후 잔재).
- `/multi-perspective-review`: 메타 에이전트 4종·define-metrics 역할을 메인 세션 단계로. 서브에이전트가 없는 하네스(Codex)용
  순차 경로를 명시.
- evals: 없앤 에이전트 시나리오 삭제, 기준선 `evals/baseline/2026-09-28.json` 파생(38→22).
  TEST-RATCHET-ALLOW: 스펙 B6 — 삭제된 에이전트 16종의 eval 시나리오를 의도적으로 제거했다(테스트 순감소는 그 시나리오 픽스처다).

### Removed / Changed — 스킬 21 → 15, 규칙 14 → 12 (Claude Code · Codex 공통)

- 삭제: `skill-creator`·`mcp-builder`·`doc-coauthoring`. 레포 전용으로 이전: `eval-forge`·`native-watch`·`self-improve`
  (`.claude/skills/` — 소비자 환경에서는 원래 `evals/`·`scripts/`·`docs/` 가 없어 동작하지 않았다).
- **크기 게이트**: `brainstorming` 은 설계가 필요한 Large 새 기능에만. 버그·Small·Medium 은 건너뛴다(이전: "모든 구현 전 필수" +
  사용자 승인 2회). `plan-task`·`auto-dev` 도 같은 기준, Small 경로를 가볍게.
- `task-resume`: 활성 계획이 있어도 단순 질문은 **그냥 답한다**(이전: "재개할까요?" 묻고 대기 — 옛 progress.md 와 같은 마찰).
- `loop-engineering` 은 활성 계획이 있을 때만 주입(conditional), `parallel-worktree` 는 참조 등급(워크트리 안에서 상시 켜져
  사실상 상시 비용이었다). `code-quality`·`ssot` 삭제(모델 기본 행동과 같은 일반론). `definition-of-done` 의 레포 전용 attest
  (CHANGELOG·README 반영·적대적 리뷰)는 "프로젝트에 그런 관례가 있을 때"로.
- `disable-model-invocation: true` 를 `using-hiway-kit`(세션 시작 때 이미 주입)·`harness-export`·`skill-forge`(수동 실행)에 —
  공식 문서상 설명이 컨텍스트에서 빠진다. `docs/native-absorption.md` 의 해당 행을 `native-adopted` 로 재판정.
- `review`·`test`·`debug` 에 복사돼 있던 36줄 강등 블록을 공통 8줄로, 존재하지 않는 에이전트·정의 없는 신호·재번호된 원장 ID·
  레포 전용 경로 서술 정리.

### Fixed / Changed — 훅·런타임 (Claude Code · Codex)

- **`session-check` 가 소비자 레포에 쓰지 않는다.** 이전 버전은 플러그인만 설치한 경우 세션 시작 때마다 소비자의
  `.git/hooks/pre-commit` 을 묻지 않고 설치·갱신했다(그 훅은 커밋 시 `ruff --fix`·`git add` 를 돌린다). 이제 설치는
  `setup.sh` 의 명시적 경로뿐이다. 이미 자동 설치된 훅(첫 주석 `# Auto-installed by session-check.py`)은 더 갱신되지
  않으니, 원하지 않으면 지우고 원하면 `setup.sh` 로 다시 설치한다. 경고는 아무도 못 보던 stderr 대신 `systemMessage` 로.
- **`auto-format`**: prettier·eslint 는 프로젝트의 `node_modules/.bin` 에 있을 때만 — `npx` 레지스트리 조회를 없앴다.
  ruff 는 파일당 2회, 훅 전체 25초 예산(타임아웃 30초 안), `MultiEdit` 도 처리.
- **`stop-validator`**: 수정된 `.py` 가 없으면 트랜스크립트를 읽기 전에 끝난다. ruff 는 auto-format 이 못 본 파일에만,
  전체 110초 예산(타임아웃 120초 안).
- 훅 지연(5회 중앙값): auto-format `.md` 편집 242→19ms, stop-validator 무변경 턴(181MB 트랜스크립트) 274→49ms,
  session-check 44→24ms.
- **`session-start`**: 한 번도 발화하지 않던 STALE TASKS 스캐너와 `CKKIT_STALE_TASKS*` 환경변수 삭제. 주입 본문의
  `skills/`·`rules/`·`hooks/` 경로를 플러그인 절대경로로 렌더(소비자 cwd 에는 그 경로가 없다).
- **`protect-sensitive`**: 제거된 Agent Teams 의 `message|broadcast` matcher 와 그 전용 휴리스틱 삭제, Read 차단 문구 정정.
- 죽은 코드 삭제: `feedback_ledger.py promote` 와 레지스트리 기계(호출자 0) — 그 계약을 검증하던
  `docs/registry-describe-protocol.md`·`scripts/check_registry_describe.py` 도 함께. 구 이름(`cck`) 마커 이주 경로 삭제
  (v2.x 시절 블록은 이제 일반 텍스트다 — 남아 있으면 손으로 지운다). `utils.py` 미사용 함수. `docs/works` 이주 안내는
  6.0.0 에서 제거한다.
  TEST-RATCHET-ALLOW: 삭제한 죽은 코드(promote·cck 이주·STALE TASKS·message/broadcast)의 테스트를 함께 지웠다.
- 훅 테스트를 배포물 밖 `tests/hooks/` 로 옮겼다 — 플러그인 용량의 26%(290KB)였고 가짜 키 픽스처가 스캐너에 걸릴 수 있었다.
- `hooks/examples/README.md` 의 인라인 `cp`/`chmod` 설치 블록을 opt-in 절차 서술로(다운로드-실행 오인 제거).

### 매 세션 비용 (실측)

| 축 | v4.0.4 | v5.0.0 |
| --- | --- | --- |
| 세션 시작 주입 — 빈 레포(실제 훅 출력) | 9,048B | 6,611B |
| 세션 시작 주입 — 워크트리 | 빈 레포 + parallel-worktree ~1.8KB | 6,611B (빈 레포와 같다) |
| 세션 시작 주입 — 최악(원장·계획·MCP 겹침) | 23,307B | 20,933B |
| 에이전트 설명(상시) | 7,933B (32종) | 5,329B (15종) |
| 스킬 설명(상시) | 3,826자 (21종) | 2,274자 (15종 중 12종 — 3종은 `disable-model-invocation`) |

`scripts/check_injection_budget.py` 는 이제 규범만이 아니라 **실제 `session-start` 출력**을 픽스처 레포 5종에서 잰다
(이전 판은 LESSONS·활성 계획을 빼고 재서 최악 출력을 약 5KB 과소평가했다). 상한: 항상 7KiB · 최악 22KiB · 에이전트 6KiB.

## [4.0.4] — 2026-09-28

### Fixed — Codex 매니페스트 `interface.category` 가 OpenAI 포털 허용 목록 밖이었다

생성된 `.codex-plugin/plugin.json` 의 `category` 가 `"Coding"` 이었다. 포털이 받는 값은 13개
(`Developer Tools` 등)뿐이라 업로드하면 `plugin_category_unknown` 으로 막혔을 것이다. 로컬 Codex 설치는
이 값을 검사하지 않아 드러나지 않았다. SSOT `packaging/targets.json` 에서 `"Developer Tools"` 로 고쳤다
(`.agents/plugins/marketplace.json` 도 같이 재생성).

### Added — 플러그인 아이콘 + OpenAI 제출 ZIP 빌드·검사 스크립트

- `plugins/common/assets/icon.png`(512×512) — Codex 매니페스트 `interface.logo`·`composerIcon` 으로 선언.
  Claude 디렉토리 검사의 "아이콘 없음" 경고와 OpenAI 포털 아이콘 필드를 같은 파일로 채운다.
- `scripts/build-codex-zip.py` — OpenAI 포털은 webhook 없이 버전마다 ZIP 을 손으로 올린다. 이 스크립트가
  추적 파일만으로 한 폴더짜리 ZIP 을 만들고(Antigravity 루트 `plugin.json` 은 뺀다 — 포털이 매니페스트
  후보로 읽는데 `version`·`author` 가 없다), 문서화된 오류 코드 중 로컬에서 판정 가능한 것을 대조한다.
  판정하지 못한 것은 통과로 세지 않는다. `--check` 는 작업 트리 기준 검사만, `--out` 은 커밋된 상태로만 기록.
  테스트는 픽스처 10종과 **실물 레포 패키지** 하나.

## [4.0.3] — 2026-09-28

### Changed — superpowers 전제 서술 정리

superpowers 는 더 쓰지 않는다. 소비자에게 실리는 텍스트에서 그 이름을 전제하는 7곳을 일반화·삭제했다
(`using-hiway-kit`·`skill-forge` 의 "superpowers 등" → "다른 플러그인", `debug` 제목의 출처 표기, `fix-bugs`·
`auto-dev`·`review` 의 `Pattern from: superpowers/…` 주석). README "Works with superpowers" 절은 삭제 — 이미
사실과 달랐다(범용 규율을 superpowers 에 양보한다는 서술은 이전 릴리스에서 되돌려졌다). 다른 플러그인과
공존한다는 원칙(가정하지 않음·충돌하지 않음·단독 자급)은 그대로다. 결정 근거로 인용되는 연구·스펙 문서는
기록으로 남긴다.

### Fixed — Codex 매니페스트에 `interface.developerName` 추가

OpenAI 디렉토리 최종 제출은 `author.name` 과 `interface.developerName` 일치를 요구한다
(`developer_name_defaulted`). SSOT `packaging/targets.json` 에 `"developerName": "This-HW"`.

## [4.0.2] — 2026-09-28

### Removed — 로컬 Work 기록(`docs/works/`) 정리

4.0.0 에서 Work 시스템을 걷어낸 뒤 남은 기록을 지웠다(강제 트래킹돼 있던 20개 파일 포함). 지우기 전에
전수 대조했고, 트래킹 문서에 없던 것만 옮겼다:

- Stop 훅 차단 스키마 결정(미문서화 `continueOnBlock` 대신 공식 `{"decision":"block"}`) → native-foundation
  스펙 구현 노트. README·auto-dev 의 낡은 `continueOnBlock` 서술도 정정
- env 템플릿 정책(접두사형 미지원, 템플릿 Read 허용) → `protect-sensitive.py` 주석
- eval 기준선 파일 이름은 UTC 날짜 · 시간 한도엔 스위트 분할 → `evals/README.md`
- 컨트롤 운영 교훈(merge-tree 리허설·브랜치 이름 가정 금지·조용한 idle) → `docs/control-loop-transport.md` §8

**끊길 뻔한 인용을 고쳤다.** 코드가 `docs/works` 에만 있던 결정 ID(`DEC-001/002/003`)를, CI·정책 파일이
원장 재번호로 **지금은 다른 교훈을 가리키는** ID(`F-023/024/028/036/037`)를 인용하고 있었다 — CHANGELOG
버전이나 교훈 문장 자체로 바꿨다.

### Fixed — Codex 매니페스트 짧은 설명이 디렉토리 제출 한도(30자)를 넘었다

`packaging/targets.json` codex `interface.shortDescription` 87자 → "Coding agent discipline kit"(27자).

## [4.0.1] — 2026-09-28

### Fixed — `mcp-builder` 스킬의 틀린 안내 3건 (디렉토리 심사 보류에서 발견)

디렉토리 포털 스캔이 이 스킬을 "사용자 머신의 자격증명을 원격으로 보낼 수 있다"로 보류했다 — 예시
코드가 `API_KEY` 환경변수와 원격 URL 을 한 파일에 담고 있었다. 들여다보니 문구만의 문제가 아니었다:

- MCP 서버를 `~/.claude/settings.json` 에 적으라고 안내했다 — 실제로 `claude mcp add` 는 `~/.claude.json`
  (사용자 범위)·`.mcp.json`(프로젝트)에 쓴다. `claude mcp add` 안내로 교체.
- "Python/TypeScript MCP SDK" 링크가 **존재하지 않는 저장소**(`anthropics/python-mcp`·`typescript-mcp`, 둘 다
  404)였다 — 공식 `modelcontextprotocol/python-sdk`·`typescript-sdk` 로.
- 비밀값은 사용자가 넣게 하고 플러그인이 대신 읽어 넘기지 않는다는 원칙을 명시(`user_config` `sensitive: true`).

## [4.0.0] — 2026-09-28

W-046 — **Work 시스템을 걷어내고 계획 파일 한 장으로 바꾼다** + **웹 작업에 Aside 를 쓸 수 있으면 쓴다**.
결정·계약·트랙 브리프: `docs/specs/2026-09-28-plans-replace-works/`. 메이저 버전인 이유: 소비자가
보던 동작(Work ID·`docs/works/` 단계 폴더·`progress.md`)이 없어진다.

### Removed — Work 시스템 (ID·단계 폴더·phase 상태기계·work.sh·progress/decisions 분리)

실측한 이유(스펙 §1):

- **소비자 환경에서 처음부터 동작하지 않았다.** `plan-task`·`auto-dev` 가 `./scripts/work.sh new/start/
  next-phase` 를 실행하라고 했는데 `work.sh` 는 **이 레포에만** 있고 플러그인에 실리지 않았다(`setup.sh` 도
  설치하지 않는다). 대체로 안내된 수동 채번(`ls docs/works/idea | tail -1`)은 idea 폴더만 봐서 ID 가 충돌했다.
- **거의 아무도 켜지 않았다.** `docs/works/` 가 있을 때만 켜지는 opt-in 인데 킷이 그 디렉토리를 만들지 않았다.
- **이 레포에서도 쓰이지 않았다.** 원장이 gitignore 라 워커 워크트리에 보이지 않아 실제 기준은 `docs/specs/`
  였다. 발급기는 이미 쓴 ID(W-025)를 다시 발급했다.

### Added — 계획 파일 규약 `docs/plans/<YYYY-MM-DD>-<slug>/plan.md`

- `plan-task` 가 **Medium/Large** 작업에서 `plan.md` 하나를 만든다(frontmatter `title`·`status`
  (`planning|in-progress|done`)·`created`·`size`, 절: 요구사항·결정·구현 계획·완료 조건·검증 결과).
  Small 은 파일 없이 끝낸다. **식별자 = 디렉토리 이름** — 발급기가 없어 충돌하지 않는다.
  규약 SSOT: `skills/plan-task/references/plan-format.md`.
- 실행 추적은 기존 **verify-gated checklist**(`checklist.json` — verify 명령이 exit 0 일 때만 통과)를 그대로
  쓴다. 호스트 태스크 도구(Claude Code Tasks 등)는 있으면 보조로만 — 영속 상태는 파일이라 Codex 등
  영속 태스크가 없는 하네스에서도 같게 동작한다.
- session-start 가 활성 계획(`status≠done`)을 `=== ACTIVE PLANS ===` 로 알린다(비신뢰 프레이밍·제목 정제,
  상한 10). `task-resume` 룰은 "plan.md 원문 재독 → checklist 미완 항목부터" 로 재작성(2,532B → 1,244B).
- `verify-done.sh` §8 은 활성 계획의 checklist 만 검사한다(done 계획의 것은 기록).

### Changed — 웹 작업: Aside CLI 가 있으면 쓴다

`web-research` 에 "로그인된 브라우저가 필요한 웹 작업"(로그인 사이트·폼 제출·JS 렌더) 경로를 추가했다.
**`command -v aside` 가 성공할 때만** `aside guide` 를 먼저 읽고 `aside exec` 로 위임한다(모델·권한 플래그는
사용자가 정하지 않았으면 붙이지 않고, 로그인·MFA·결제·승인에서 멈추면 보고). 없으면 브라우저 MCP·WebFetch 로
폴백한다 — 킷은 그 존재를 가정하지 않는다.

### Changed — 소비자에게 실리는 프롬프트에서 레포 내부 표식 정리

스킬·에이전트·참조 룰의 `W-0NN`/`Spec N` 표식 14곳과 폐기 고고학 문단을 걷어냈다(소비자가 해석할 수 없다).
주입 룰 `loop-engineering`·`definition-of-done` 의 "Work" 참조도 계획 파일로. 상시 주입 9,012B ≤ 9,216B.

### 이전 방법 (구버전 `docs/works/` 사용자)

session-start 가 `docs/works/active/` 를 발견하면 한 줄로 알린다(내용은 읽지 않는다). 진행 중인 Work 는:

```bash
# 예: docs/works/active/W-012-login → docs/plans/2026-09-28-login/
mkdir -p docs/plans/2026-09-28-login
mv docs/works/active/W-012-login/planning-results.md docs/plans/2026-09-28-login/plan.md
mv docs/works/active/W-012-login/checklist.json docs/plans/2026-09-28-login/ 2>/dev/null || true
```

그 다음 `plan.md` 맨 위에 `plan-format.md` 의 frontmatter(`status: in-progress`)를 붙인다. 끝난 Work 는 옮길 필요가 없다.

## [3.39.1] — 2026-09-27

W-045 — **스킬이 사용자 세션의 effort 를 덮어쓰지 않는다** + **실제로 돈 모델을 기록한다** +
**위임 규범에 도달할 경로가 생긴다**. 배경·결정·트랙 브리프·리뷰 반영: `docs/specs/2026-09-27-model-provenance/`.

### Fixed — 스킬을 부르면 그 세션의 effort 가 스킬 frontmatter 값으로 바뀌어 끝까지 유지됐다

스킬 21종 중 19종이 frontmatter 에 `model`·`effort` 를 선언했다. Claude Code 는 스킬을 로드하면 그
`effort` 를 **세션의 이후 모든 턴**에 적용한다 — `/test`(medium)는 사용자 세션을 조용히 낮추고,
`/plan-task`(max)는 세션 끝까지 max 로 올렸다. "모델·effort 는 사용자/호스트 설정의 몫"이라는
킷 원칙과 정면 충돌이다.
- 발견: 새 기록 절차를 첫 적용하자 `--effort high` 워커 전원이 `child-session` 로드 직후부터 medium
  (high×3 → medium×47 등, 이전 워커 14명도 같은 패턴). **양성 대조로 인과 확정** — 같은 opus/high
  호출에서 스킬 로드 없음 = 끝까지 high, 로드 = 이후 전부 medium `[confirmed]`. frontmatter `model` 은
  메인 스레드에 적용되지 않았다 `[관측 n=1]`.
- 조치: 모든 스킬 frontmatter 에서 `model`·`effort` 제거(스킬 템플릿 포함, 에이전트 frontmatter 는 유지 —
  별도 컨텍스트에서 돈다). `verify-done.sh` §25 + CI 가 `scripts/check_skill_frontmatter.py` 로 재발을 막는다.

### Fixed — 위임 규범의 SSOT 에 도달할 경로가 어느 하네스에도 없었다

`control-loop`·`child-session` 이 브리프 4블록·보고 형식·전달 수단의 SSOT 로 10곳에서 가리키는
`rules/delegation-contract.md`·`rules/child-marker.md` 는 `tier: reference` 인데 `indexLine` 이 없어
**Claude Code·Codex 어디에도 주입도 경로 안내도 없었다.** AGENTS.md 는 "본문은 킷 레포에서
읽어라"라고 적었다 — 소비자에겐 킷 레포가 없다. 두 규범에 `indexLine` 을 넣어 세션 시작 시
플러그인 **절대 경로**로 안내한다 — 세션 시작 훅이 도는 하네스(Claude Code, 훅 신뢰가 승인된 Codex).
훅이 없는 하네스가 읽는 AGENTS.md·GEMINI.md 는 "플러그인 설치 경로의 `rules/…`" + 킷 저장소의 결정적
폴백 경로를 함께 적는다. 모든 참조 규범의 렌더된 경로가 실재하는지 테스트로 고정.

### Fixed — Codex 훅 지원에 관한 서술이 README 와 모순됐다

Codex 는 `session-start`(주입)·`auto-format` 훅을 실제로 돌린다. 그런데 AGENTS.md 한계표·
`child-session` 파리티 절·`docs/codex-submission-checklist.md` 는 "Codex 엔 훅이 없다"고 적었다.
사실대로: 주입·포맷 훅은 Codex 에서도 돌고(훅 신뢰 승인 후), **차단 훅(PreToolUse)만 Claude Code
전용**이다 — Codex 에서 워커 금지사항은 자동 차단 없이 지침으로 작동한다(opt-in git 훅은 하네스 무관).
리뷰가 같은 서술을 세 곳 더 찾았다(harness-export 스킬·untrusted-text 규범·export_harness 주석) — 함께 정정.

### Changed — 실제로 돈 모델·effort 는 세션 로그에서 읽어 기록한다

워커를 `--model opus|sonnet` 별칭으로 띄우면 오케스트레이터의 `launch.effective` 는 요청값을
되울릴 뿐이라 버전 증거가 아니다(요청↔effective 대조는 **항상 일치**하는 검사였다).
- 운송 문서 §2: 판정 근거를 워커 세션 로그로. 레코드의 `cwd` **값**으로 찾고(`CLAUDE_CONFIG_DIR`·
  `CODEX_HOME`, Codex `archived_sessions` 포함), 세션 id·Dispatch 시각으로 자르고, `<synthetic>` 제외,
  서브에이전트 별도 열, **순서 보존 run-length**로 기록한다. 로그는 비신뢰 데이터라 필드만 뽑는 jq 명령이
  정본(원문 열람 금지). 필수 기록처는 병합 커밋 메시지. `control-loop` 은 호스트 중립 한 줄.
- `cross-engine-review` 답신에 **실행 주체**(엔진·모델 ID·effort·CLI) 줄과 그 출처 필수 — 재현을 위해
  기록한다(같은 하네스의 다른 모델을 다른 엔진으로 치지는 않는다). 종료 체크리스트에 포함.
- README: Codex 에서는 에이전트 `model`/`effort` frontmatter 가 **적용되지 않는다**(패키지에 실리지만
  서브에이전트로 노출되지 않는다 — 사용자 Codex 설정 모델로 돈다).
- eval: 시나리오 실행을 json 출력으로(어서션은 `result` 텍스트 — 판정 의미 무변경). CLI 가 보고한 실제
  모델 ID 는 `resolved_models` 로 **기록**하고, **비교 축은 주 모델**(`primary_models`, 별칭 패밀리 매치) —
  보조 모델이 회차마다 섞여도 게이트가 흔들리지 않는다. 축의 `None`·`[]` 는 같은 "모름"(알림), 비교 축이 빈
  런은 기준선 저장 거부. `is_error`/`subtype≠success` 는 해석 실패 = `error`. 기준선을 새 축으로 재생성했다.

### Fixed — 시크릿 스캔이 있다고 적힌 곳에 없었고, 있는 곳은 커밋 대부분을 보지 않았다

(레포 도구 — `51b3f25`, v3.39.0 직후 반영)


v3.39.0 이 로컬 `verify-done.sh` 30/30 green 인 채로 push 되고 **CI gitleaks 에서야 red** 가 났다.
W-044 감사 패치(`docs/specs/2026-09-25-prompt-audit/prompt-audit.patch`)가 `security-scan.md` 의
교육용 가짜 키 예시(원본 파일은 경로 허용 대상)를 삭제 hunk 로 복제해
허용 목록 밖 경로에 실은 **오탐**이다. 진짜 시크릿 유출은 아니다 — main 전체 이력을 옆가지까지
재스캔해 발견은 이 1건뿐임을 확인했다 `[confirmed]`. 추적하다 두 구멍이 드러났다.

- **로컬에는 gitleaks 가 도는 곳이 없었다.** CLAUDE.md 는 *"commit-time secret scanning is
  gitleaks + `setup/pre-commit`"* 이라 적었지만 pre-commit 은 gitleaks 를 부르지 않는다.
  `verify-done.sh` §5 는 소문자 `api_key = "…"` 류만 보는 휴리스틱이다. → **§24 신설**: 기준
  ref(기본 `origin/main`)에 없는 커밋 전부를 CI 와 같은 설정으로 스캔한다. 미설치는 노란 줄
  (§3b 와 같은 비대칭). 되돌려-FAIL 확인(무시 항목 제거 시 파일·줄·fingerprint 와 함께 red).
- **CI 는 `--no-merges --first-parent` 로 스캔했다** (gitleaks-action 의 push 기본값). `--no-ff`
  로 병합한 옆가지 커밋은 한 번도 스캔되지 않았다 — main 의 **49커밋**, v3.39.0 push 는 18커밋
  중 **6커밋**만. → action 을 **핀(`.gitleaks-version` 8.30.1) + sha256 검증 바이너리 직접
  실행**으로 바꾸고 범위를 직접 준다(push: `before..sha`, 새 브랜치·force-push: 전체 이력,
  PR: `origin/<base>..HEAD` — 이벤트 값은 env 로만 전달).
- 오탐 1건은 **`.gitleaksignore` 에 fingerprint 로만** 등재했다. 패치 파일 경로 전체를 허용하면
  그 3,000줄 diff 에 붙는 진짜 시크릿까지 통과시킨다.
- CLAUDE.md 의 스캔 서술 3곳을 실제와 맞췄다.

## [3.39.0] — 2026-09-25

W-044 배치 — `/claude-api prompt-audit`(타깃: Claude Code 별칭이 가리키는 현 세대,
Opus 5.5 / Sonnet 5 / Haiku 4.5) 결과 적용. 감사 리포트·제안 패치·트랙 브리프는
`docs/specs/2026-09-25-prompt-audit/`. 발견의 핵심은 문체가 아니라 **기능 결함**이었다.
49 파일, 프롬프트 텍스트 순삭제 약 1,900줄.

### Fixed — 리뷰 게이트가 구조적으로 성립하지 않았다

- `review` 스킬이 A~F 형식을 요구해 `review-code` 자체 출력 계약(`## 판정` / `## 완료:`)을
  덮어썼고, 그러면 스킬 스스로 그 리포트를 "잘린 출력"으로 판정했다. `auto-dev` 는 어느
  형식에도 없는 `decision`/`critical_count` 필드로 게이트했다. 셋을 `review-code` 계약 하나로
  맞췄다.
- `debug` 스킬이 존재하지 않는 `diagnose` 에이전트에 위임했다 → `fix-bugs`(진단 전용 지시).

### Fixed — 소비자 환경에 없는 것을 가리켰다 (consumer-first)

- SessionStart 가 매 세션 주입하는 참고 줄(indexLine)이 cwd 상대 경로 `rules/…` 였다 —
  소비자 프로젝트에는 그 디렉토리가 없다. 플러그인 캐시의 절대 경로로 렌더한다(테스트 갱신).
- `implement-code`·`review-code`·`plan-implementation` 이 한 번도 존재한 적 없는
  `references/*.md` 를 "로드하라"고 지시했다(maxTurns 10 안에서 없는 파일을 찾다 리포트를
  잃는 경로). `facilitator` 의 `.claude/rules/*`, DoD 룰의 `scripts/verify-done.sh`, 스킬 3곳의
  `./scripts/checklist.sh`·`feedback.sh`, `web-research`·`research-external` 의 사라진 SSOT 절
  포인터도 같은 부류 — 전부 실재하는 위치로 바꾸거나 제거했다.
- `enforce-structure` 가 `project-structure.yaml` 이 없을 때 Feature-Sliced 레이아웃을 기본
  규칙으로 강제해 소비자에게 거짓 Critical 을 냈다 → 레포의 지배적 관례를 기준으로 삼는다.

### Changed — Task 없는 leaf 에이전트에게 위임을 외치지 않는다

`disallowedTools: [Task]` 인 `implement-code`·`fix-bugs`·`verify-code`·`verify-integration`·
`write-tests` 에 "⚠️ 반드시 verify-code로 위임하세요!" 가 있었다. 할 수 없는 명령은
"위임합니다" 서술로 끝나는 반환값을 만든다. `다음 권장: X` 한 줄로 바꿨다 — dispatch 는
호출한 스킬/세션의 몫이다.

### Changed — 주입 룰에서 근거 없는 ALWAYS/NEVER 와 레포 내부 표식을 걷어냈다

- `code-quality`: "20줄/3개/2단계" 같은 근거 없는 수치 clamp 9개를 근거 있는 산문으로.
  킷 자체 훅의 의도된 fail-open 과 모순되던 "NEVER log-only" 도 함께. `ssot`: 모든 소비자에
  중앙 에러 핸들러를 강제하던 줄 제거. `planning-protocol`: 첫 줄 "NEVER … ALWAYS ask" 가
  바로 아래 P1/P3 등급(기본값 진행·자율)과 충돌해 과잉 질문을 유도했다 → 등급 판정으로.
- `Spec N / W-0NN` 태그 4곳(소비자 `W-XXX` 네임스페이스와 충돌), `mcp-usage` 의 Sequential
  Thinking 유도(항상-사고 모델에 외부 think 도구 = 과잉 계획)와 레포 전용 regression guard
  문단, `task-resume` 의 파일 겹침 전제 없는 "동시 dispatch". 상시 주입 core 룰 합계 −351 B.
- `using-hiway-kit`: "스킬이 1%라도 있으면 invoke" → 사용 시점에 해당하면 invoke.
- 미러 해설본 5종·CHECKSUMS·MIRROR·AGENTS.md/GEMINI.md 를 새 문구로 재생성.

### Removed — 에이전트 정의의 일반 튜토리얼과 골드 예시

React/TypeScript 구현 패턴(implement-code 의 65%), git 명령 튜토리얼(에이전트에서 실행
불가한 `rebase -i`, 공유 stash 에 위험한 `stash pop` 포함), OWASP 취약점 패턴, SOLID·Four
Golden Signals·AAA 정의, Jest/Prisma 스위트 등 모델이 이미 아는 약 1,700줄. 채워진 "포인트
시스템" 골드 예시에는 "형식 예시 — 값 복사 금지" 라벨을, 지어낸 "성공률 60%" 류는 삭제.
`consensus-builder`·`facilitator` 의 결정론적 관점 선택 스크립트, MPR 의 미구현 옵션(`--auto-fix`)
과 모델이 셀 수 없는 토큰 % 예산도 제거.

### Added — 전 에이전트 출력 계약 + eval 러너 정합

- maxTurns ≤ 10 인데 `## 출력 계약` 절이 없던 에이전트 21종에 3줄 계약(반환값 = 마지막
  메시지 · 턴 한도 안 부분 보고 · `## 완료:` 선언)을 붙였다 — `security-scan` 이 이미 재현한
  빈 반환 실패의 예방.
- `evals/run.py`: LLM judge 를 `SCORE:` 정규식에서 `--json-schema`(`structured_output`) 로,
  에이전트 frontmatter `effort` 를 `--effort` 로 전달(전에는 배포 깊이와 다른 기본값으로
  측정했다). 두 동작을 고정하는 테스트 추가(되돌려-FAIL 확인).
- 그리고 **effort 를 측정 축으로 기록·비교한다** — model 과 같은 규칙(결과 레코드 `effort`,
  summary `efforts`, `compare` 는 축이 다르면 회귀·baseline 에 축이 없으면 알림).
  `--effort` 를 전달하기 시작한 순간 기준선과 다른 것을 재고 있었는데 러너가 그 사실을
  말하지 못했다(`warning-signal.md` §측정 7) — 그 구멍을 닫는다. 기준선을 effort 축 포함으로
  재생성했다.

### Changed — opus 에이전트 5종 `effort: max → high` (실측으로 결정)

eval 러너가 처음으로 frontmatter `effort` 를 `--effort` 로 전달하자 `opus + effort: max` 인
`devils-advocate`·`consensus-builder`·`define-business-logic` 이 **600s 타임아웃**으로 끝났고
`review-code`(max) 4건은 195~589s 로 기준선(59~126s)의 3~5배가 됐다. 단독 직렬 재실행에서도
devils-advocate 는 570s 를 넘겼다 `[confirmed n=2 — 병렬 경합 아님]`. 기준선(2026-09-20)은
`--effort` 없이 잰 것이라 세션 기본값(`~/.claude/settings.json effortLevel: high`)으로 돌았고,
그 조건에서 전부 통과했다. 즉 지금까지 "검증된" 동작은 `high` 였고 `max` 는 한 번도 게이트를
통과한 적이 없는 값이다(2.0.0 시절 지정, 근거 기록 없음). 다섯 에이전트(`clarify-requirements`
포함)를 실측된 값 `high` 로 맞췄다. maxTurns 10 짜리 리뷰·기획 에이전트가 호출당 10분을
넘기는 것은 배포 품질 문제이기도 하다. sonnet `security-scan` 의 `max` 는 243s 로 통과해 유지.

### 운영 기록

- 세 워커(T1 opus · T2 sonnet · T3 opus)를 Orca 로 디스패치했고 컨트롤이 각 트리에서 게이트를
  직접 돌린 뒤 순차 병합했다. 두 워커의 첫 기동은 새 터미널의 oh-my-zsh 업데이트 프롬프트가
  `claude` 실행 명령을 삼켜 실패했다 — release 후 같은 워크트리에 `--retry-of` 로 재기동.
- `work.sh new` 가 발급한 W-025 는 v2.18.0 배치 ID 와 충돌했다(발급기가 gitignore 된
  `docs/works/` 만 센다) → W-044 로 재발급. 발급기 수정은 후속.

### Changed — agy 원인 판정 갱신: 쿼터는 **강한 정황**, 그리고 반대 결론이 남아 있던 자리 정정

**새 측정** `[관측 n=3 · 1 머신 · 1 쿼터 창]` (교차 세션, 합의한 **같은 축** — 명령·필드 동일):
리셋(`2026-09-10T22:12:08Z`) +17h 에
`agy --dangerously-skip-permissions -p 'Reply with exactly: {"ok":true}' --output-format json --print-timeout 90s`

| run | rc | wall | status | duration_seconds | usage.total_tokens |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 10s | SUCCESS | 3.878 | 7,483 |
| 2 | 0 | 10s | SUCCESS | 3.908 | 15,730 |
| 3 | 0 | 11s | SUCCESS | 5.548 | 7,420 |

**등급: 강한 정황이지 인과 확정이 아니다.** 설계는 *"리셋 직후(①)와 +N시간(②)이 둘 다
성공해야 '쿼터 창 밖에서는 동작한다'"* 였고 ①을 놓쳤다. 다음 쿼터 창 안의 재실패(③)가
관측되면 그때 닫는다.

**정정 — `warning-signal.md` §측정 6 에 철회된 결론이 남아 있었다.** 3.28.0 이
*"`total_tokens: 0` 이므로 쿼터가 아니다"* 를 철회하면서 §9 는 고쳤는데, §6 의 사례
문단은 여전히 *"`total_tokens: 0` 하나가 쿼터 추정을 무너뜨렸다"* 고 적고 있었다. 그 문서는
CLAUDE.md 가 `@` 로 가져와 **매 세션 주입**된다 — 철회한 추론을 계속 배포하고 있었던 것이다.
사례(구조화 출력이 실패의 모양을 보여준다)는 남기고 결론을 바로잡았다.

**`--print-timeout 90s → 60s` — 범위를 좁혀 채택한다.** 3.27.0 이 *"정상 응답이 60초 안에
끝난다는 전제를 측정할 수 없어 권고하지 않는다"* 고 남겨 둔 것이 처음 측정됐다. 다만 표본은
**한 줄 응답**이다(최대 wall 11s). 그래서 전제가 성립하는 범위는 **생존 확인용 호출**뿐이고,
리뷰처럼 긴 프롬프트의 소요는 여전히 미측정이다 — 거기에 60s 를 걸면 정상 응답을 실패로
자를 수 있다. 이 레포의 배포물은 agy 를 호출하지 않으므로(grep 0건) 코드 변경은 없다.

**부수 관측**: `{"ok":true}` 한 줄에 7.4k~15.7k 토큰 — 호출당 고정 오버헤드가 크다.
run 2 가 2배인 이유는 모른다 `[원인 미상]`. 성공 봉투에는 `error` 키가 **없다**(최상위 키:
`conversation_id · duration_seconds · num_turns · response · status · usage`) — 판정은
`status` 로 한다.

## [3.38.0] — 2026-09-20

### Added — eval 이 **측정 축**을 기록하고 비교한다

`beyondworks/Xastra` 분석 중에 우리 쪽 결함을 찾았다. eval 리포트에 **어느 모델로
돌았는지 기록이 없었다.** `--model` 을 넘기기만 하고 확인도 기록도 하지 않아,
`baseline` 비교가 *"같은 것을 셌는가"* 를 답할 수 없었다 — 에이전트 frontmatter 의
`model` 이 바뀌면 **서로 다른 모델의 pass_rate 를 나란히 놓고 "후퇴 없음"이 나온다**
(`warning-signal.md` §측정 7).

- 결과·summary 에 `model` 을 싣는다(`_result` → `models` 집계).
- `compare_baseline` 이 **값 비교보다 먼저 축을 본다** — 모델이 다르면 회귀로 잡는다.
- **축 미지는 회귀가 아니다.** 축 기록 이전 baseline 에서는 이 조건이 매번 참이라
  회귀로 올리면 상시 red 가 되어 옆의 진짜 회귀까지 죽인다(§검토 1·3). stderr notice
  로 내리되 침묵하지는 않는다. baseline 을 한 번 재생성하면 다시 발화하지 않는다.

선행 사례는 Xastra `run_model.py` 다 — 세션 JSONL 을 되읽어 **실제 사용된** 모델·effort 가
요청과 같은지 확인하고 불일치면 집계에서 배제한다. **미흡수 잔여**: 우리는 아직 요청값만
기록한다. 서버측 폴백은 여전히 보이지 않는다.

회귀 테스트 4종 — 축 불일치 잡힘 · 동일 축 통과 · 미지는 notice · **새 검사가 기존
pass_rate 검사를 가리지 않음**.

### Fixed — 컴팩션 후 규범 복원이 **무방비**였다

`hooks.json` 의 `SessionStart` matcher 가 `startup|clear|compact` 라 컴팩션 후에도 규범이
복원된다 — compact 페이로드로 훅을 직접 실행해 startup 과 **바이트 동일한** 출력(sha 일치)을
확인했다. **동작은 옳았다.**

문제는 **그 불변식을 지키는 것이 아무것도 없었다**는 점이다. matcher 에서 `compact` 한
단어가 빠지면 컴팩션 이후 모든 턴이 규범 없이 돌지만 **아무 검사도 red 가 되지 않는다** —
훅은 startup 에서 여전히 정상이라 증상이 없다. 테스트를 추가하고 되돌려-FAIL 로 확인했다.

### Notes — Xastra 분석 결과 (흡수 원장 3행)

| 항목 | 판정 |
| --- | --- |
| 컴팩션 후 규범 복원 | `native-adopted` — **이미 하고 있었다.** 만들 뻔한 것을 실측이 막았다 |
| 서브에이전트 계약 전파 (`SubagentStart`) | `watch` — 이벤트는 **존재**하나 공식 문서의 Decision Control 표에 없어 **반환 규약 미명시**. 지원이 확인되기 전엔 배포물에 넣지 않는다(`disable-model-invocation` 과 같은 판정) |
| eval 측정 축 | `kit-only` — 이번에 흡수 |

Xastra 자체는 **설치하지 않는다.** Codex 전용이라 훅 슬롯이 정면으로 겹치고, 레포 수명
6분(생성 05:17 → 릴리스 05:23)에 **CI 가 3개 OS 전부 red**(`mkdir -p "$CLAUDE_CONFIG_DIR"` —
정의되지 않은 Castra 잔재 변수로 `Run checks` 가 skipped)이며 그 상태로 v0.3.1 이 나갔다.
`VERSION`·`plugin.json` 은 여전히 `0.3.0` 이다. 다만 **코드는 실재한다** — dryforge 와 달리
훅 7종이 실제 핸들러로 등록돼 있고 차단도 결정론적으로 판정한다. 그래서 «무시»가 아니라
«설치는 않고 아이디어는 흡수»다.

## [3.37.0] — 2026-09-18

### Changed — 상시 컨텍스트에서 **21 KiB** 를 더 걷어냈다 (프로젝트 지침 축)

v3.36.0 에서 훅 주입을 10,206 → 8,917B 로 깎았는데, **그동안 그 7배가 무측정으로 있었다.**
`CLAUDE.md` 본문 29,118B 에 `@docs/...` import 6종이 붙어 **62,264B ≈ 15,566 토큰**이었고,
아무 게이트도 그것을 보지 않았다. `@import` 는 링크가 아니라 **본문 인라인**이라 한 줄이
그 파일 전체만큼 비싼데, 눈으로는 비용이 보이지 않는 자리다.

**아무것도 삭제하지 않았다 — 규칙은 남기고 증거를 내렸다.** core ↔ reference 와 같은 축이다.

| 대상 | 전 | 후 | 처분 |
| --- | --- | --- | --- |
| `warning-signal.md` | 27,164B | **11,189B** | §측정 1~9 의 **실측 사례·표·재현 명령**을 `measurement-traps.md`(신설, 비-import)로. 규칙 9줄은 인라인 유지 — `§측정 N` 참조 13곳 전부 성립한다 |
| `CLAUDE.md` §Delegation Signal | 4,621B | **1,012B** | **이미 제거된 기능의 역사 기록**이다. `docs/architecture/delegation-signal-retirement.md`(신설)로 내리고 판정·금지선만 남겼다 |
| `CLAUDE.md` §Distribution | 3,062B | **1,241B** | 상류 정지 실측 표는 `docs/research/2026-09-08-plugin-directory-status.md` 가 이미 소유하고 있었다 — 중복을 걷고 판정과 함의만 남겼다 |

**62,264B → 41,007B (−21,257B ≈ −5,315 토큰).**

### Added — 프로젝트 지침 예산 축 + 래칫

측정되지 않는 축은 자란다. `check_injection_budget.py` 에 네 번째 축을 넣었다 —
`CLAUDE.md` + `@import` 전량을 실측하고 **42 KiB** 상한을 건다(실측 41,007B 위 4.9%,
규범·에이전트 축과 같은 압력). 깨진 `@import` 는 0B 로 세면 **줄어든 것처럼 보이므로**
green 이 아니라 red 다.

되돌려-FAIL 로 양쪽 다 증명했다: 상한 초과 rc=1 · 존재하지 않는 import rc=1. 회귀 테스트 3종.

### Fixed — 보안 테스트가 skip 으로 실패를 삼키고 있었다

`test_defense_precedes_payload` 는 **비신뢰 텍스트 방어 순서**(원장 payload 보다 방어 문구가
먼저 와야 한다, F-024/F-028·OWASP ASI06)를 지키는 테스트인데, `load_lessons` 가 빈 값을
반환하면 **fail 이 아니라 `pytest.skip`** 했다. 즉 **주입 경로가 죽는 정확히 그 조건에서
테스트가 초록으로 사라진다.**

지난 판단은 *"스킵의 발화 조건을 한 문장으로 못 쓴다"* 여서 보류였다. 이번에 경로를 실측해
썼다 — `_try_migrate → parse_ledger → load_lessons` 를 통과하므로, **유효한 원장 1건을 쓴 뒤에도
digest 가 비었다면 그것은 정상 환경이 아니라 파이프라인 파손**이다. 그래서 스킵이 아니라 실패다.

`warning-signal.md` §측정 8(하위 계층이 실패를 정상값으로 바꾸면 상위가 못 센다)의 **테스트 판**
이다 — 규약은 프로덕션 코드를 향해 쓰여 있었고, 테스트 자신이 그 폴백을 하고 있었다.
사보타주 검증: 주입 경로를 죽이면 loud fail, 복원하면 통과.

### Notes

- 상시 컨텍스트 누계: 훅 주입 8,917B + 에이전트 설명 7,933B + 프로젝트 지침 41,007B.
  세 축 모두 상한과 게이트를 갖는다.
- feedback 원장에 `convention/high` 1건 추가 — *"판정을 rc 로 읽을 때 파이프를 거치지 마라"*
  (`cmd | tail` 의 rc 는 tail 것이라 실패가 0 으로 뒤집힌다). 이 세션에서 실제로 밟았다.

## [3.36.0] — 2026-09-17

### Changed — 상시 주입을 1.3 KiB 깎고, 되돌아가지 않도록 상한을 같이 내렸다

사용자 지적: *"기본 context 가 많은 건 별로다. rule 은 핵심만 가져가고 나머지는 skill 로."*
실측해 보니 그 방향이 맞았고, **바로 전 릴리스에서 내가 반대로 간 자리가 있었다** —
v3.35.0 이 `planning-protocol` 을 2,408B 로 키워 상시 여유를 185B → 34B 로 줄였다.

깎은 곳은 둘이고, 둘 다 **내용 삭제가 아니라 위치 이동·중복 제거**다.

- **`planning-protocol` 2,408B → 1,707B.** 탐색 네 자리 · 출처 3분류 · 규모별 완료 조건은
  **기획을 수행할 때만** 필요하고, 그때는 `plan-task` 가 이미 로드돼 있다. 절차 소유권을
  `references/elicitation.md` 로 내리고 규범에는 *"기획 산출물을 만들면 그것을 읽고
  시작한다"* 만 남겼다. 규범에 남은 것은 **스킬을 하나도 invoke 하지 않은 에이전트에게도
  필요한 것**뿐이다 — 추측 금지 · P0~P3 등급 · Dev↔Planning 역위임 · 구현 전/중/후.
- **WORKFLOW 블록 1,545B → 858B.** *"비신뢰 텍스트 취급 → `rules/untrusted-text.md` 를
  읽어라"* 가 **같은 주입 페이로드 안에 본문이 이미 들어있는** 규범을 가리키고 있었다.
  범용 스킬 규율을 superpowers 에 양보하고 자급 규율을 괄호 안으로 밀어 둔 구조도 뒤집었다 —
  항상 참이어야 할 쪽이 본문이고, 다른 플러그인 존재는 한 절이면 된다(존재를 가정하지도
  충돌하지도 않는다는 북극성은 그대로다).

`definition-of-done`·`loop-engineering`·`untrusted-text`·`ssot`·`code-quality` 는 **건드리지
않았다.** 읽어 보면 문장마다 실측된 교훈이 하나씩 붙어 있어 더 줄이면 중복이 아니라 내용이
지워진다 — 바이트를 위해 검증된 교훈을 삭제하는 것은 부채 제거가 아니라 부채 생성이다.

### Changed — 예산 상한 래칫: 10 KiB → 9 KiB, 최악 22 KiB → 20 KiB

**래칫이 없는 개선은 되돌아간다.** 회수한 1.3 KiB 를 상한이 그대로면 다음 변경이 조용히 다시
채운다. 이 파일이 이미 규정한 절차(*"먼저 깎고 나서 숫자를 정한다 — 반대로 하면 예산이 압력을
잃고 장식이 된다"*, D-46)를 규범 축에 두 번째로 적용했다.

| 축 | 실측 | 새 상한 | 여유 |
| --- | --- | --- | --- |
| 규범+WORKFLOW (항상) | 10,206 → **8,917B** | 10,240 → **9,216B** | 299B ≈ 짧은 규범 1개분 |
| 규범+WORKFLOW (최악) | 20,675 → **19,297B** | 22,528 → **20,480B** | 1,183B |

### Added — 흡수 원장에 dryforge 판정 2행

`prekuter/dryforge` 채택 검토(v3.35.0 의 `docs/research/2026-09-15-dryforge-evaluation.md`)
결론을 원장에 못박았다 — 검토만 하고 기록하지 않으면 다음 사람이 같은 조사를 반복한다.

- **기획 정련 깊이** → `kit-only`. **도구가 아니라 설계를 흡수**했다(v3.35.0 의
  `elicitation.md`). 미흡수 잔여를 명시: `grounds-gate`(요구사항별 3근거 필터) ·
  `intent-completeness` 독립 검증.
- **`disable-model-invocation`**(스킬 자동 발동 차단) → `watch`, **도입하지 않는다.**
  실측: Anthropic 공식 플러그인은 `commands/` 에서만 쓰고 **`skills/` 사용 사례 0건**이다.
  dryforge 가 스킬에 쓴다는 것은 제3자 사용이지 지원 근거가 아니며, 그 플래그가 스킬
  description 을 로스터에서 빼는지도 `[미확인]` 이라 **절감 효과 자체가 미검증**이다.
  지원과 효과 양쪽이 미검증인 필드를 배포물에 넣는 것이 이 킷이 "약속 ≠ 실물" 로 부르는
  결함이다. 공식 문서가 skills 지원을 명시하거나 실측되면 재평가한다.

### Notes

- 상시 주입 실측 8,917B ≈ 2,229 토큰. 참고로 같은 머신의 계정 동기화 스킬 9종이
  description 만으로 6,625B ≈ 1,656 토큰을 쓴다 — 킷 밖이라 이 레포가 통제하지 않는다.
- 에이전트 설명 7,933B 는 **손대지 않았다.** 설명은 위임 라우팅 신호인데 우리 eval 은
  선택된 뒤의 **행동**을 재지 **선택**을 재지 않는다. 회귀를 탐지할 수단 없이 줄이면
  그것이 부채다.

## [3.35.0] — 2026-09-17

### Changed — planning 규범 둘이 같은 상황에 다른 행동을 지시하고 있었다. 하나로 합쳤다

`planning-check` 와 `planning-protocol` 은 **둘 다 `tier: core`, 둘 다 상시 주입**이었고
둘 다 *"NEVER implement based on assumption"* 으로 시작했다. 그런데 모호함을 만났을 때의
지시가 갈렸다 — 전자는 **"불확실성 감지 즉시 멈춤"**, 후자는 **"P0만 중단, P2는 TODO 기록
하고 진행"**. **어느 쪽도 상대에 대한 우선순위를 선언하지 않았다.** UI 디테일 모호함 앞에서
실행자가 전자를 따르면 멈추고 묻고, 후자를 따르면 계속 간다.

발견 경위는 교차 세션이다. 외부 컨트롤 세션이 *"공유 메모리 두 건이 되돌려-FAIL 복원 수단을
서로 다르게 지시했고, 워커 2명이 명시적 금지를 어기고 메모리 쪽을 따랐다"* 를 실측으로
공유했고 — **규율이 갈라져 있으면 실행자는 브리프가 아니라 자기가 고른 쪽을 따른다** —
그 클래스를 우리 `rules/` 15종에 대보니 이 쌍이 걸렸다.

**소유권 선언이 아니라 통합을 택했다.** 선언(한쪽이 "등급 판정은 저쪽이 소유한다"고 넘김)은
두 파일이 남아 다시 갈릴 수 있고, 통합은 갈릴 자리 자체를 없앤다. 같은 주제로 상시 주입
예산(10,240B)을 둘이 쓸 이유도 없었다. `planning-protocol` 이 **모호함 등급을 소유한다**고
명시했고, `planning-check` 의 확인 절차·체크리스트는 그 안으로 접었다.

### Added — planning 강도를 `/spec-handoff` 수준으로 올린다

기존 규범은 모호함을 **만났을 때** 무엇을 할지(P0~P3)만 정하고 **어디를 봐야 하는지**는
말하지 않았다. 그래서 실전에서 *"딱히 모호한 게 없었다"* 로 끝나고, 못 찾은 모호함은
사라지지 않고 구현 중 추측으로 메워졌다 — 그리고 그 추측은 아무 데도 기록되지 않았다.

- **규범(주입, 얇게)**: 모호함을 찾는 네 자리(상태 전이가 갈라지는 지점 · 두 규칙이 동시
  적용되는 지점 · 부등호의 등호 포함 여부 · 실패 후 롤백 범위), *"구현 결과를 바꾸는 것만
  묻는다"*, 값의 **출처 3분류**(`[confirmed]`/`[researched: 출처, n]`/`[unresolved]`),
  완료 조건은 **실행 가능한 명령**.
- **절차(주입 안 됨, 두껍게)**: `skills/plan-task/references/elicitation.md` 신설 —
  자격 인벤토리(권한 경계 = 범위선, 그대로 위임 브리프의 금지사항이 된다) · 질문 선별 규칙
  (묻지 말 것/물을 것 표) · 네 자리 탐색 워크시트 · 출처 태그 실전 주의 · 정책값 분리
  (*"산문에 숫자가 남아 있으면 미완성"*) · 실행 가능한 완료 조건 · 규모별 적용 깊이 ·
  흔한 실패.
- **배선**: `plan-task` Step 2·3 이 이 reference 를 읽고 시작하도록 고쳤다(만들어두고
  소비자가 없으면 도달 경로 없는 코드와 같다). `clarify-requirements` 에 2-B단계를 넣었다 —
  기존 탐지는 **표현이 흐릿한 것**을 잡는데, 실제로 구현자를 추측하게 만드는 것은 대개
  **문장은 또렷한데 결정이 안 적힌 것**이다(*"24시간 전까지 무료"* 는 어느 체크리스트에도
  안 걸리지만 등호 포함 여부가 비어 있다).

출처 어휘(`[confirmed]`/`[researched]`/`[unresolved]`)는 이 레포가 `docs/research/` 에서
이미 쓰던 것이다 — **planning 만 물려받지 않고 있었다.**

### Notes

- 상시 주입 예산: **10,206B ≤ 10,240B — 여유 34B**. 병합 규범 2,408B 는 구 2종 합계(2,288B)보다
  120B 크다. 새로 넣은 탐색 자리·출처 3분류·실행 가능한 완료 조건이 **상시 주입이어야만**
  구현 중에도 작동하기 때문에 reference 로 미루지 않았다. 다음 규범 변경은 이 여유부터 본다.
- `rules/` 15 → 14, 해설본 미러 8 → 7. 문서 카운트·CHECKSUMS·MIRROR·진입점·타겟 매니페스트
  전부 재생성.
- 역사 기록(`docs/specs/`·`docs/works/`·CHANGELOG 과거 항목)의 `planning-check` 언급은
  그대로 둔다 — 이 레포의 개명 스캔 제외 관례와 같은 이유다.

## [3.34.2] - 2026-09-13

### Fixed

- Agent description budget accounting includes folded/literal YAML block bodies and chomping styles; unsupported descriptions fail visibly instead of disappearing from the measurement.
- Packaging confines input manifests, plugin roots and component discovery as well as output paths. Generated hook commands quote script names literally and validate interpreter paths.
- Eval validation reports malformed git/expect shapes and continues checking other scenarios instead of crashing during cross-field checks.
- Stop-validator rejects preexisting state symlinks, foreign ownership and permissive modes. Unsafe stable state falls back to a private temporary directory, never the shared temporary root; cross-process retry/marker reuse is unavailable in that fallback.
- Regression tests cover the reproduced failures, valid paths and commands, and malformed input diagnostics.
- Eval scenario and judge subprocesses ignore inherited standard input so launch scripts cannot contaminate argv prompts.
- Release CI uses an explicit fixture branch and includes each script's directory in the Python 3.9 smoke-test import path, removing dependence on local Git and Python configuration.

### Coordination documentation (unreleased candidate)

- Separate worker artifact return from integration authority; verify artifact preservation and resource disposition before closing delegated work.
- Preserve external orchestration, native subagent, large parallel and single-session routes; document harness-specific capabilities without fixing personal model choices.
- Share this repository's collaboration choice across AGENTS, GEMINI and CLAUDE entrypoints; consumers keep their own transport choice. No automatic cleanup or global settings change.
- Regenerated rules block sha256: `e524e279742963e295847bc757b0990808a8b2f6022564110eb2d514efd3d873`.

## [3.34.1] — 2026-09-11

### Fixed — Codex 가 훅 주입을 **가운데에서** 잘라 규범이 사라지고 있었다

Codex 는 SessionStart 훅의 `additionalContext` 가 **2,500 토큰**을 넘으면 전문을
`<tmp>/hook_outputs/<thread>/<uuid>.txt` 에 쓰고 모델에게는 **머리·꼬리 미리보기**만 준다.
토큰은 `ceil(bytes / 4)` 로 센다. 이 킷의 출력은 그보다 크다. rollout 원문을 기대 출력과
대조한 결과(모델 자기보고 아님):

| 세션 | 훅 출력 | 모델에 도착 | 사라진 규범 |
| --- | --- | --- | --- |
| 이 킷 워크트리 (원장 있음) | 16,622B | 10,028B | Feedback Loop · Loop Engineering · Parallel Worktree |
| 다른 레포 워크트리 (원장 없음) | 13,843B | 10,026B | Parallel Worktree |

출력 순서가 WORKFLOW → active work → LESSONS → stale → RULES 라 **가운데인 RULES 가**
잘린다. 머리와 꼬리(`=== END RULES ===`)는 살아 있어 겉보기엔 온전하다.

**상류 출처**: `openai/codex` 의 `codex-rs/hooks/src/output_spill.rs`
(`DEFAULT_HOOK_OUTPUT_TOKEN_LIMIT = 2_500`) · `codex-rs/utils/string/src/truncate.rs`
(`APPROX_BYTES_PER_TOKEN = 4`) · `codex-rs/config/src/hook_config.rs` 의 핸들러 필드
`additionalContextLimit` (PR #34393 에서 도입) — *"Unset uses 2,500 tokens; `0` disables
spilling for this hook."* 필드를 모르는 옛 Codex 는 이 필드를 **무시**하고 지금처럼
자른다. 깨지지는 않는다.

**고친 것**: 생성되는 `hooks-codex.json` 의 SessionStart 엔트리에
`"additionalContextLimit": 0` 을 넣었다(`packaging/targets.json` → `build-targets.py` 가
그대로 전달, 0 이상의 정수가 아니면 생성 단계에서 거부).

**왜 유한값이 아니라 0 인가.** 유한값을 고르면 `RULES_PEAK_CAP` 과 **따로 움직이는 두 번째
숫자**가 생긴다. 이번 결함이 정확히 그것이었다 — Codex 의 숫자와 우리 예산을 아무도
대조하지 않았다. 0 이면 한도의 소유자는 우리 예산 게이트 하나다: 규범은
`check_injection_budget.py`, LESSONS 는 `feedback_ledger.DIGEST_CHAR_CAP`, active work 와
stale 은 개수 상한이 묶는다.

**게이트 — 이 결함을 잡았을 축을 넣었다.** `check_injection_budget.py` 에 넷째 축
**호스트 전달 한도**를 추가했다. `packaging/targets.json` 의 session-start 훅마다 한도를
구해(키가 없으면 상류 기본값 2,500), 0 이면 통과, 유한값이면
`ceil((RULES_PEAK_CAP + LESSONS 최악) / 4) ≤ 한도` 여야 통과한다. 필드를 지우면 red 가 된다.

> **⚠️ 사용자 조치 — Codex 에서 훅을 한 번 다시 신뢰해야 한다.** Codex 는 핸들러 설정
> **전체**를 해시해 신뢰 여부를 기억하므로(`discovery.rs::hook_hash`), 필드가 추가된 이
> 버전은 새 훅으로 취급된다. 업데이트 후 대화형 세션에서 신뢰 프롬프트를 승인하라.
> 승인 전에는 비대화형(`codex exec`·CI)에서 훅이 **경고 없이 건너뛰어진다**.

Claude Code 는 SessionStart 주입을 자르지 않는다(2.1.268 트랜스크립트에서 `=== END RULES ===`
까지 온전). 그래서 Claude 쪽 축은 만들지 않았다.

### ★정정 — 그동안 "Codex 도 메모리가 일치한다"고 보고한 것은 틀렸다

3.30.0 의 *"하나의 원장, N 개의 주입기가 두 하네스에서 성립한다"* 는 Codex 가 **LESSONS 첫
항목**을 정확히 인용한 것을 근거로 삼았다. 그런데 머리와 꼬리를 남기는 중간 절단에서는
**첫 줄이 항상 살아남는다.** 그 프로브는 온전 도착과 절단을 **가르지 못했다** — 머리만
확인한 것이다(`warning-signal.md` §측정 9 규칙 3: 두 가설을 가르지 못하는 값은 증거가
아니라 배경이다). 관측(첫 줄 일치)은 참이었고, 그 위에 얹은 추론(*"주입이 온전하다"*)은
거짓이었다.

`packaging/targets.json` 의 `memoryInjection` 라벨을 `[관측: LESSONS 머리 도착 / 추론
'메모리 동일' 은 반증됨]` 으로 고치고 다시 잡는 방법을 적었다. rollout 의 developer 메시지를
기대 출력과 **바이트로** 대조하는 것이다. 이 결함을 가린 또 하나의 기록
`knownLimitation_outputTruncation`(*"상한값 미특정"*)도 상한값·출처·해결책으로 갱신했다.
README 의 Codex 전달 표에도 같은 사실을 적었다.

## [3.34.0] — 2026-09-10

### Changed — 강등 사다리를 3단으로: **Codex 도 격리 위임이 된다**

v3.32.0 의 강등 경로는 *"위임 수단이 없으면 세션에서 직접 수행 — 격리 이점은 사라진다"*
였다. **그 전제가 Codex 에 대해 틀렸다.** 실측: Codex 세션은
`collaboration.spawn_agent` · `wait_agent` · `list_agents` · `send_message` ·
`interrupt_agent` · `followup_task` 를 호출할 수 있고, **실제로 왕복한다.**

앞서 이 항목을 *"구조적으로 불가"* 로 적었던 근거는 **모델 자기보고 하나**였다 —
*"hiway-kit 플러그인의 서브에이전트가 있나"* 에 `NO` 를 받고 *"Codex 에는 서브에이전트
개념이 없다"* 로 **일반화**했다. 앞 답은 정확했다(킷 에이전트는 등록되지 않는다).
일반화가 틀렸다. `[관측 n=1 / 추론 미검증]` 을 `[confirmed]` 처럼 쓴 것이다(§측정 9).

| 단 | 수단 | 격리 |
| --- | --- | --- |
| 1 | 네이티브 서브에이전트 | 있음 |
| **2 (신설)** | **호스트가 제공하는 위임 수단** — 에이전트 정의 본문을 **요약 없이** 지시문으로 넘긴다 | **있음** |
| 3 | 세션 내 직접 수행 | 없음 (강등 표시 유지) |

**2단이 "사라진다"고 적었던 격리를 되살린다.** 적대적 리뷰에서 격리는 값의 일부이므로
문구 개선이 아니라 **품질 복원**이다. 스킬 본문에는 **도구 이름을 0건** 두었고(배포물이
특정 하네스를 전제하면 다른 하네스에서 그 지시가 죽는다), 구체 수단·레시피·함정은
`docs/control-loop-transport.md` 부록에만 적었다.

**종단 확인**: `review-code` 정의 본문 **26,336B** 를 그대로 넘겨 계약 형식 리포트
(`## 판정: [REJECT] … ## 완료:`)를 회수했다. 플러그인의 `agents/` 는 설치본에 복사되지만
서브에이전트로 **등록되지는 않으므로**(실측), 다리는 킷이 놓는다.

### ★위조 회신 — 하네스의 "했다"를 근거로 쓰지 마라

2단을 검증하던 첫 회차에서 **Codex 가 아무것도 띄우지 않은 채 프롬프트의 토큰을
"받았다"며 회신했다.** 이벤트 스트림을 보고서야 적발됐다. 오늘 같은 형태를 세 번째로
만났다(컨텍스트 내용 오보고 · `mcp__` 오보고 · 이번 위조).

그래서 2단 문구에 **"회신은 자기보고다"** 를 넣고, 부록에 함정으로 적었다.
**위임이 실제로 일어났는지는 산출물과 이벤트 기록으로 확인한다.**

### 실환경 검수 — 사용자 Codex 세션과의 메모리 일치 (2026-09-10)

사용자의 실제 Codex 세션을 상대로 검수했다. **결론: 메모리는 일치하고, 막는 것은 훅 신뢰뿐이다.**

- **학습 원장 digest**: 그 세션이 보고한 문장이 컨트롤 로컬 출력과 **바이트 일치**.
- **공유 규범 9종**(code-quality·definition-of-done·feedback-loop·loop-engineering·
  parallel-worktree·planning-check·planning-protocol·ssot·untrusted-text):
  섹션별 sha256 **전부 일치**.
- **차이는 의도된 2종뿐** — `mcp-usage`·`task-resume` 는 Claude Code 고유 프리미티브를
  말하므로 v3.33.0 이 Codex 에서 제외한다. 그것을 가리키던 색인 줄도 함께 빠진다.
  **두 하네스가 같은 규범 위에서 일한다** — 빠진 것은 그 하네스에 해당되지 않는 것뿐이다.
- **막는 것**: 플러그인 훅이 **신뢰되기 전까지 경고 없이 건너뛰어진다.** 같은 설치본에서
  신뢰 없으면 훅 6줄·`NO-LESSONS`, `--dangerously-bypass-hook-trust` 를 더하면 훅 8줄·
  LESSONS 도착. **차이는 신뢰뿐이다.** 비대화형 부여 경로는 없다(README 에 명시돼 있다).


## [3.33.0] — 2026-09-10

### Fixed — 훅 주입이 진입점 파일과 **다른 기준**으로 걸러 Codex 에 Claude 전용 규범을 보냈다

두 전달 경로가 서로 다른 기준을 쓰고 있었다:

| 경로 | 거르는 기준 |
| --- | --- |
| 진입점 파일 (`export_harness.py`) | **`portable`** |
| 훅 주입 (`session-start.py::load_rules`) | **`tier` 뿐** |

v3.30.0 에서 Codex 도 훅으로 규범을 받게 되면서 그 비대칭이 **곧바로 결함**이 됐다.
실측: `mcp-usage`(portable:false) **본문이 통째로** 주입되고(`mcp__` 툴 이름·에이전트
`tools:` allowlist 를 말한다 — Claude Code 플러그인 개념), `task-resume` 도 동일하며,
`reference` 티어 색인 줄이 **없는 수단을 가리켰다**:

```
- 서브에이전트 위임 전 rules/agent-delegation-chain.md 를 읽어라
- 에이전트 선택·모델 정책은 rules/agent-system.md 를 읽어라
```

둘 다 `portable:false` 이고 `Task`·`subagent` 를 전제하는데 **Codex 에는 그 수단이 없다.**
스킬 4종(v3.32.0)과 같은 결함 클래스인데 **이쪽은 자동이고 매 세션**이라 더 나쁘다.

`load_rules` 에 이식성 필터를 **옵션(기본 OFF)** 으로 넣고 **본문과 색인 줄 양쪽**에
적용했다. Codex 훅 매니페스트만 `--portable-only` 를 싣는다 — **런타임 추측으로 하네스를
판별하지 않는다**(그건 조용히 틀린다).

**규범을 재분류하지 않았다.** `mcp-usage` 가 실제로 이식 가능한지(Codex 에도 MCP 가 있다)는
별개 판단이고 이 배치 밖이다. 고친 것은 **두 경로가 같은 선언을 다르게 취급하던 것**뿐이다.

### 검증 — Claude Code 회귀 0, Codex 실물 확인

- **기본 경로 불변**: 필터 OFF 에서 19,398B, `mcp__`·`agent-system` 색인 그대로.
  기본값을 True 로 뒤집으면 **기존 Claude Code 테스트 9건이 먼저 깨진다**(안전망 실측).
- **필터 경로**: 13,672B(−5,726B), `mcp__` 없음, 두 색인 줄 없음.
- **실물 A/B**: 격리 `CODEX_HOME` 에 실제 설치하고 `codex exec` 를 돌려 **rollout 원문**에서
  확인 — `mcp__` False · `agent-system` False · `agent-delegation-chain` False ·
  `=== RULES ===` True · `LESSONS` True.

> **모델 자기보고를 근거로 쓰지 않았다.** 같은 세션에서 모델에게 *"컨텍스트에 `mcp__` 가
> 있나"* 라고 묻자 **`YES` 라고 틀리게 답했다.** rollout 원문은 `False` 다. 하네스가
> 무엇을 받았는지는 **모델이 아니라 기록**이 말한다.

### 주입 예산 — 축을 늘리지 않는다

필터가 켜지면 Codex 쪽 주입량이 **줄어든다**(−5,726B). 상한은 최악의 경우를 재는
것이므로 Claude Code 기준이 곧 상한이고, Codex 전용 축은 지금 필요 없다.
필요해지는 시점은 **Codex 쪽이 더 커질 때**이고 그때 다시 본다.


## [3.32.0] — 2026-09-10

### Fixed — 스킬 4종이 Codex 에 **없는 도구를 쓰라고 지시**하고 있었다

Codex 세션은 이 킷의 스킬 **21종을 전부 인식**한다(실측). 그런데 `debug`·`review`·`test`·
`skill-creator` 넷은 본문에서 `Task tool 사용:` + `subagent_type:` 으로 서브에이전트
위임을 지시하는데 **Codex 에는 그 수단이 없다**(같은 실측에서 확인).

**"수단이 없어 그냥 진행"보다 나쁘다** — 없는 도구를 쓰라고 지시하면 모델이 실패하거나,
지시를 무시하고 임의로 진행하거나, **하지 않은 위임을 했다고 보고**한다. 오늘
`rules/parallel-worktree.md` 를 운송 중립화한 것과 **같은 결함 클래스**이고, 그때 판정은
**"규범 없음보다 나쁘다"** 였다.

**계약과 운송을 분리했다.** 불변식은 각 위임 블록의 `prompt:` 에 적힌 계약이고
(페르소나·검사 항목·출력 형식·완료 선언), 위임은 그 계약을 실행하는 **한 가지 수단**이다.
수단이 없는 하네스에서는 **같은 계약을 세션에서 직접 수행**한다.
*"수단이 없다고 단계를 건너뛰지 마라. 하지 않은 위임을 했다고 보고하지도 마라."*

**대가를 숨기지 않았다.** 직접 수행은 컨텍스트를 공유하므로 **격리의 사각지대 분리 효과가
없다** — 특히 적대적 리뷰에서 격리는 값의 일부다(코드를 쓴 세션이 리뷰하면 작성 시의
가정을 그대로 물려받는다). 그래서 직접 수행한 리뷰는 **강등된 리뷰**로 표시하게 했다:
`## Scope Used: … (직접 수행 — 격리 없음)`.

`skill-creator` 는 **생성 템플릿에도** 강등 경로를 넣었다 — 그러지 않으면 새로 만들어지는
스킬마다 같은 결함이 복제된다.

### Added — §23 게이트: 위임을 지시하는 스킬은 강등 경로를 가져야 한다

4종을 고친 것은 **인스턴스 수정**이다. 다음 달 새 스킬이 `subagent_type:` 을 쓰면
**조용히 재발**한다 — 이 레포가 반복해서 배운 형태다. 그래서 검사로 고정했다.

대상은 나열하지 않고 `skills/*/SKILL.md` 에서 **파생**한다(새 스킬은 놓이는 것만으로
대상이 된다). 되돌려-FAIL 3종 실측: 강등 문구를 지우면 red · **강등 없는 새 스킬을
추가하면 red** · 파생 결과 0건도 red. 게이트 총계 29 → **30**.

### Added — `setup.sh` 가 Codex 도 설치한다 (묻고 나서, 없으면 침묵)

`codex` 가 PATH 에 있을 때만, **묻고 나서** 설치한다 — 사용자 소유 `~/.codex/**` 를
스크립트가 조용히 고치지 않는다. 비대화형(파이프·CI)에서는 묻지 않고 건너뛴다.
`codex` 가 없으면 **아무것도 인쇄하지 않는다**(상시 참인 안내는 소음이다).
설치 후 **훅 신뢰 단계를 안내**한다 — 신뢰 전까지 훅은 조용히 건너뛰어지기 때문이다.

### Fixed — README 파리티 문장이 스스로 모순돼 있었다

*"에이전트와 훅은 Claude Code 심화 기능"* 이라 해 놓고 바로 다음 문장에서
*"비-Claude 하네스가 잃는 것은 정확히 하나 — 자동 차단(훅)"* 이라고 적었다. 둘은
양립하지 않고, v3.30.0(Codex 훅 배송) 이후로는 **앞 문장도 낡았다.**

측정된 표로 교체했다 — 규범·원장·스킬·서브에이전트·자동차단 다섯 축을 하네스별로.
결론 문장도 정정: **비-Claude 하네스가 잃는 것은 전용 실행자(서브에이전트)와 자동
차단이다. Codex 에 대해서는 주입이 더 이상 그 목록에 없다.**


## [3.31.0] — 2026-09-10

### Fixed — 위임 계약이 보고의 **형식**만 정하고 **전달 수단**을 안 정했다

`rules/delegation-contract.md` 의 완료 보고 절은 정규식으로 형식을 고정하면서 *어디로*
보낼지는 말하지 않았다. 그래서 워커가 **자기 터미널에 출력하고 끝낼 수 있다** — 일은
끝났는데 컨트롤에는 아무것도 안 온다.

실측 `[confirmed: n=2, 서로 다른 프로젝트, 같은 날]`. 한쪽에서는 조사 세션 둘이 27분간
무응답이라 '죽었나' 로 읽었는데 조회해 보니 **정상 작동 중**이었고 결과를 자기 터미널에
쓰고 있었다. 다른 쪽(이 레포)에서는 워커가 **커밋 2개와 clean 트리를 남기고 완료 보고만
보내지 않아**, 컨트롤이 60분 침묵을 고장으로 읽고 개입해 직접 검증했다.
**두 경우 모두 일은 끝나 있었다** — 잃은 것은 산출물이 아니라 시간과 판단이다.

수단은 호스트마다 다르므로 계약이 지정하지 않는다. 지정하는 것은 **명시 의무**다:
*"보고는 `<수단>` 으로 `<컨트롤 식별자>` 에 보낸다. 자기 터미널에 출력하는 것은
컨트롤에 닿지 않는다."*

그리고 **부분 보고를 허용이 아니라 요구로** 바꿨다 — 막혔으면 막힌 지점만 보내고,
부분이면 부분이라고 선언한다(§측정 6). **침묵이 실패다.** 컨트롤은 침묵을 성공으로도
실패로도 읽을 수 없다.

### Fixed — 병합 **전** 게이트만으로는 부족하다 (`control-loop`)

스킬은 *"컨트롤이 병합 전에 게이트를 직접 실행한다"* 고만 규정했다. 그 실행이 **어디서**
도는지는 말하지 않았고, 격리된 곳에서 도는 검증에는 두 빈틈이 있다:

1. **격리 환경에는 런타임 산출물이 없다.** 그 부재가 안전한 기본값으로 흡수되면 그
   단언은 **공허하게 참**이 된다 — 한 번도 평가되지 않은 채 초록이다.
2. **워커는 다른 워커의 변경을 보지 못한다.** A 가 만든 코드를 B 가 강화한 검사가 잡는
   상황은 양쪽 워크트리 **어디에서도** 드러나지 않는다.

실측 `[confirmed: n=2]`. 한쪽은 병합 게이트 10회가 전부 초록이었는데 통합 브랜치에서
전량을 돌리자 **안전 게이트 3건이 red** 였다(1번). 이 레포는 워커 3인이 각자 초록이었는데
병합 후 **게이트 2건이 red** 였다(2번 — 어느 워커도 혼자서는 볼 수 없는 결함).

**기전은 다르지만 처방은 같다**: 통합 브랜치에서 최소 1회 전량을 돌린다. red 면 병합을
되돌리는 게 아니라 **그 자리에서 고친다** — 통합 지점이 그 결함이 처음 보이는 유일한 자리다.


## [3.30.0] — 2026-09-10

### Added — Codex 가 규범과 **학습 원장**을 훅으로 받는다 (파일이 아니라)

**측정이 판정을 뒤집었다.** 이 킷은 지금까지 *"Codex 훅은 싣지 않는다 — 발화 근거가
없다"* 로 막아 두고 규범을 `AGENTS.md` **파일**로만 보냈다. 그래서 Codex 는 32 KiB 병합
한도에 눌렸고 **LESSONS(학습 원장)는 아예 못 받았다.**

이번에 격리 `CODEX_HOME` 에서 넷을 실측했다:

| 측정 | 결과 |
| --- | --- |
| SessionStart 훅 stdout → 모델 컨텍스트 | **도달한다** (토큰 프로브) |
| 훅 페이로드 스키마 | **Claude Code 와 동일** (`hook_event_name`·`tool_name`·`tool_input`·`cwd`·`transcript_path`) |
| 플러그인이 훅을 배송하는가 | **한다** — `.codex-plugin/plugin.json` 의 `hooks` 필드. 소비자가 `~/.codex/hooks.json` 을 손댈 필요 없다 |
| 플러그인 루트 변수 | **`${CLAUDE_PLUGIN_ROOT}` 가 Codex 에서도 치환된다.** `${CODEX_PLUGIN_ROOT}` 는 **없다**(음성 대조로 확인) |

페이로드가 동일하므로 **훅 스크립트를 새로 쓰지 않았다** — 같은 `session-start.py`·
`auto-format.py` 를 그대로 쓰고, 하네스 차이는 **경로 추출 한 함수**로 흡수했다.
Codex 는 파일을 `tool_name:"apply_patch"` + 패치 봉투로 쓰므로(Claude Code 의
`Edit`/`Write` + `file_path` 와 다르다) 그 한 겹만 더했다.

**싣지 않은 것**: `protect-sensitive`(PreToolUse 차단). `codex exec` 에서 훅이 실행돼도
**명령이 그대로 실행됐다** — 차단이 성립하지 않는다. **돌지 않는 보호를 실으면 소비자가
보호받는다고 믿는다.** 집행은 엔진 무관인 git 훅 층이 담당한다.

### ★한계 — 신뢰(trust) 없이는 **조용히 건너뛴다**

컨트롤이 독립 재현한 결과다. 정책대로 만든 매니페스트를 실제로 설치하고 `codex exec` 를
돌렸더니 **훅이 한 줄도 발화하지 않았고 경고도 없었다** — 모델은 규범을 못 받은 채
정상 응답했다(완료 게이트 명령을 묻자 `NONE`). 같은 설치본에
`--dangerously-bypass-hook-trust` 만 더하자 즉시 `hook: SessionStart` 가 뜨고
**주입된 규범에만 있는 값**(`scripts/verify-done.sh`)을 회신했다. 차이는 신뢰뿐이다.

승인 관문이 있는 것은 정상이고 바람직하다. **문제는 침묵이다** — 비대화형(CI·자동화)에서
신뢰가 없으면 훅이 경고 없이 빠지고, 소비자는 규범이 주입된 줄 안다. 이 킷이 최악으로
다루는 형태와 같다. 그래서 **한계로 명기했고**, 워커 기록에 이 단계가 빠져 있던 것도
같이 적었다 — 스크래치 픽스처와 실물의 차이였다(`warning-signal.md` §측정 1).

### 확인 — **하나의 원장, N 개의 주입기**가 두 하네스에서 성립한다

신뢰를 준 상태에서 kit 레포를 cwd 로 물었더니 Codex 가 **로컬 `feedback_ledger.py digest`
첫 줄과 동일한 문장**을 인용했다. 원장은 `<git-common-dir>/kit/` 에 있어 하네스와 무관하게
한 벌이므로, 이것으로 규범뿐 아니라 **메모리도 Claude Code + Codex 두 하네스에 같은
출처에서 도달**함이 실증됐다.


## [3.29.0] — 2026-09-10

### Fixed — 원장 쓰기의 내구성을 export 쪽 계약과 맞춘다 (리뷰 잔여 마지막 1건)

같은 킷 안에 원자적 쓰기 구현이 **둘**인데 내구성이 달랐다. `_write_ledger` 는
`.tmp.<pid>`(예측 가능) + `os.replace` 로 끝났고 **fsync 도 모드 보존도 없었다.**
`os.replace` 는 **프로세스 사망**에는 원자적이지만 **호스트 크래시**에는 아니다 —
rename 만 반영되고 데이터가 안 반영되면 최대 `CAP` 개의 학습 항목이 **빈/잘린 원장**으로
남는다. 오늘 이 파일에서 유실 결함을 둘 고쳤는데(`promote()` 전체 비우기 ·
`parse_ledger` 의 부재/실패 뭉갬) **세 번째 유실 경로를 열어 둔 채 닫을 수는 없었다.**

`export_harness.py::_atomic_write` 와 같은 계약으로 올렸다 — `mkstemp`(예측 불가,
O_EXCL 원자 생성) · 파일 `fsync` · 디렉토리 `fsync`(실패 무시 — 일부 파일시스템이
지원하지 않고, 여기서 죽으면 fail-open 원칙이 깨진다) · **기존 모드 보존**.

**공용 헬퍼로 뽑지 않았다.** 리뷰는 그렇게 권했으나 두 파일 모두 **킷 내부 의존이 없는
standalone** 이고 플러그인 캐시에서 CLI 로 직접 실행된다 — 공용 import 경로는 그 호출
형태에서 성립하지 않는다. **소비자 환경을 깨는 쪽이 중복보다 나쁘다.** 대신 이 레포의
기존 관례를 따랐다(`_resolve_in_repo` 가 두 파일에 각각 한 벌씩 있고 주석이 계약을
묶는다 — D-15: **구현은 여러 벌, 계약만 하나**). 독스트링에 *"한쪽을 고치면 다른 쪽도
고쳐라"* 를 명시했다.

**심링크 공유 원장(F7)은 그대로다.** 컨트롤이 병합 후 독립 확인했다 — 심링크 유지 `True`,
내용이 링크 대상에 도달, **모드 0o600 보존**(일반 파일 0o640 도 보존), tmp 잔여 없음.
남의 소유 링크를 거부하는 `_symlinked_target_is_safe` 검사도 그대로다.

**부수 — 기존 테스트 하나가 false-green 이 될 뻔했다.** `test_write_ledger_leaves_no_tmp_files`
가 `*.tmp.*` **glob 패턴**으로 잔여를 찾고 있었다. `mkstemp` 로 바꾸면 그 패턴에 안 걸려
**tmp 가 남아도 통과**했을 것이다. 이름 패턴 대신 **"원장 파일 하나만 남았다"** 로 고쳤다 —
검사의 대상을 *이름의 형태*에서 *실제로 원하는 상태*로 옮긴 것이다.


## [3.28.0] — 2026-09-10

### Fixed — 리뷰 잔여 Low 9건 (이로써 이번 전수 리뷰 항목이 전부 닫혔다)

- **frontmatter 파싱이 본문의 `---` 를 frontmatter 로 오인했다.** `split("---", 2)` 는
  파일 어디에 있는 `---` 든 자른다 — frontmatter 가 없고 본문에 수평선이 둘 있는 규범
  파일이면 **본문을 frontmatter 로 파싱**한다. 규범 15종이 전부 frontmatter 를 갖고 있어
  발현하지 않았을 뿐인 **잠복 오파싱**이었다. 이 레포의 기존 관례
  (`check_injection_budget.py::FRONTMATTER_RE` — 줄 앵커 + offset 0)를 그대로 따랐다.
- **`tier` 미선언이 조용히 통과했다.** `portable` 미선언은 red 인데 `tier` 미선언은 `""`
  로 인라인 대상에 들어갔고, `load_rules` 는 그것을 **주입하지 않는다** — 즉 **Claude Code
  는 안 읽는 규범이 다른 하네스에는 나갔다.** 이제 대칭으로 red 다.
- **`rules/VERSION` 읽기 실패의 `"unknown"` 폴백을 제거했다.** 이 값은 sha 입력이라
  일시적 실패 한 번이 진입점 전량 재기록을 **두 번** 유발했다(소비자 레포에 무의미한 diff).
- **`SkipTally.report` 의 인자를 뒤집었다** — 치명 사유 화이트리스트에서 **비치명 예외
  목록**으로. 전자는 새 건너뜀 사유가 목록에 없어 **기본이 노랑**이라 조용히 커버리지를
  잃는다(그 모듈 독스트링이 비판하던 바로 그 구조). 이제 **기본이 red** 이고 노랑으로
  내리려면 호출부가 등재해 정당화해야 한다. 호출부 셋의 예외 목록은 각각 `∅`·`∅`·
  `{비-UTF-8}` 로, 뒤집기가 실질적으로 강해졌음을 확인했다.
- 그 외: category 조용한 재분류에 stderr 한 줄 · `promote()` 의 빈 원장을 `mode:"noop"` 로
  분리 · `verify-done.sh §11` 이 종료코드 3 을 일반 실패로 뭉개지 않음 ·
  `check_installed_hooks` 가 hooks 경로를 저장소당 한 번만 조회.

**L-8 은 인스턴스가 아니라 클래스를 닫았다.** `pre-push` 의 하드코딩된 제품명을 파생
대상에 등재하다가 `reference-transaction`·`pre-commit` 에도 같은 것이 있음을 발견해 셋 다
등재했다(파일 내용은 미변경). §18 파생 대상이 16 → **19** 로 늘었다.

**부수 발견**: 인자를 뒤집자 `test_check_injection_budget.py` 가 **옛 치명 집합을 인라인
리터럴로 넘기고 있던 것**이 드러났다 — 테스트가 상수를 참조하지 않아 정책이 바뀌어도
따라오지 않는 상태였다. 호출부를 고치고 내용 기반 재발 방지 검사를 추가했다.

### Changed — agy 원인 판정 **철회**: 쿼터 가설은 살아 있다

v3.26.0~v3.27.0 에 *"`total_tokens: 0` 이므로 쿼터가 아니다"* 라고 적었다. **그 추론은
거꾸로다** — 쿼터로 **거부되면** 요청이 처리되지 않으므로 토큰이 0 이다. `total_tokens=0`
은 쿼터 가설을 반증하지 않고 **거부된 요청의 모습 그 자체**다. 중립~지지 증거를 반증
증거로 읽었다.

그리고 반증할 실측이 상대 세션 원장에 **이미 있었다**: 8/26~9/08 사이 같은 CLI 의 실패가
`"Individual quota reached… Resets in 69h49m55s"` 라는 **명시적 쿼터 메시지**로 여러 차례
기록돼 있었다. 마지막 것이 `2026-09-08T00:22:13Z` + 69h49m55s → **리셋 `2026-09-10T22:12Z`**.
이 도구는 **지금 자기가 선언한 쿼터 창 안에 있다.**

**내 실수의 형태**: *"쿼터가 아니다"* 는 음성 결과인데 **양성 대조를 붙이지 않았다** —
쿼터일 때 무엇이 보이는지(= 그 원장의 문구)를 대조하지 않았다. 게다가 신호 **하나**로
가설을 죽이면서 *"이 값이 두 가설을 가르는가"* 를 묻지 않았다. 하루 종일 남에게 적용하던
`warning-signal.md` §측정 3 을 정작 내 결론에는 안 걸었다.

**유효한 채로 남는 것**(실측이라 철회와 무관): 완주 0/5 로 **재시도 이득 0** ·
`rc=0` 이라 `agy … && 다음` 은 게이트가 아니며 판정은 `status`/`total_tokens` 로 ·
wall ≫ duration 이라 **실패 1건의 벽시계 비용 = 설정한 `--print-timeout` 값**.


## [3.27.0] — 2026-09-10

### Fixed — LESSONS 주입 실패가 "배운 게 없음"과 구별되지 않았다

`session-start.py` 의 `load_lessons` 가 `except Exception: return ""` 로 **완전히
조용했다.** 원장이 영구히 죽어도 *"아직 배운 게 없다"* 와 같은 결과라 아무도 몰랐다.
이제 실패에만 stderr 한 줄을 남긴다 — **fail-open 은 유지**(빈 문자열 반환, 세션을
막지 않는다)하되 **보이지 않게 하지는 않는다.** 원장이 그냥 없을 때는 여전히 조용하다
(상시 참 경고는 옆의 진짜 경고를 죽인다).

이 결함은 아래 §측정 8 을 쓰자마자 **그 규약을 이 레포에 적용해서** 나왔다.

**양성 대조를 두 번 만들었다.** 첫 프로브는 경고가 안 나와 *"수정이 안 먹었다"* 로 보였는데,
실제로는 **import 가 성공하고 원장이 그냥 없어서 정상 경로로 빠진 것**이었다 — 실패를
만들지 못한 프로브였다. `load_digest` 를 실제로 터뜨려 다시 재고서야 경고가 확인됐다.
오늘 같은 실수를 세 번째로 밟았다(§측정 3).

### Added — `warning-signal.md` §측정 7·8

**§7 — 두 관측을 나란히 놓기 전에 같은 것을 셌는지 확인한다.**
`[confirmed: 교차 세션]` 두 세션이 같은 도구의 실패 시각을 재서 값이 갈렸고, *"머신마다
다르다"* 로 정리한 뒤 **"머신 의존"** 이라는 인과까지 기록에 넣었다. 그런데 한쪽은
`duration_seconds`(스트림이 죽은 시각), 다른 쪽은 wall(프로세스 총 소요)이었다 —
**애초에 같은 것을 센 수가 아니었다.** 설명해야 할 차이가 없었다.
대가는 기록에 남은 잘못된 인과다: *"머신 의존"* 이라고 적혀 있으면 다음 사람은 재현이
안 될 때 **환경 차이를 쫓는다** — 실제로는 계측이 부실했던 것인데.
짝 규칙: **환경의 성질인지 대상의 성질인지는 두 번째 환경에서 재봐야만 갈린다.**

**§8 — 하위 계층이 실패를 삼켜 정상값으로 바꾸면 상위 카운터는 그것을 셀 수 없다.**
`[confirmed]` 외부 프로젝트의 분해기가 `consecutive_failures = 0` 인데 같은 레코드의
`outcome.reason` 에는 하위 호출의 예외가 적혀 있었다 — 카운터는 자기가 세도록 설계된
것을 **한 번도 본 적이 없었다.** 폴백을 설계할 때 *"이 폴백이 발화한 것을 세는 카운터가
그것을 볼 수 있는가"* 를 같이 묻는다. 못 보면 폴백은 보호가 아니라 **은폐**다.

### Changed — agy 관측 정정: 머신 차이는 **관측되지 않았다**

앞 커밋이 *"머신을 바꾸면 흩어진다"* 고 적었는데 **그 근거가 사라졌다.** 상대 세션이
동일 플래그로 전 필드를 남겨 재측정한 결과 두 머신이 **구별되지 않았다** — wall 은 양쪽
94~95s 고정, `duration_seconds` 는 양쪽 46~57s 산포. 이전의 "64~65s" 는 다른 플래그로
돈 실행이었다.

그래서 **wall ≫ duration 격차가 agy 의 성질로 승격된다** `[confirmed: n=5, 독립 머신 2대]`:
스트림은 46~57초에 죽는데 프로세스는 매번 타임아웃 만료까지 기다린다.
→ **실패 1건의 벽시계 비용 = 설정한 `--print-timeout` 값.**
타임아웃 상향은 성공률을 안 바꾸고 실패만 오래 붙잡는다.
하향(`60s`)은 이득일 수 있으나 **정상 응답이 60초 안에 끝난다는 전제를 측정할 수 없어**
(agy 가 한 번도 성공하지 않는다) 권고하지 않고 *"복구되면 가장 먼저 잴 것"* 으로 남긴다.


## [3.26.0] — 2026-09-10

### Fixed — 리뷰 계약의 완결성 가드가 **절단을 통과시켰다**

세 곳(`review-code`·`security-scan`·`skills/review`)이 *"빈 반환이 실패다"* 를 완결성
가드로 쓰고 있었다. **절단된 리포트는 비어 있지 않다.** 그리고 이 계약은 턴 예산 때문에
**부분 리포트를 의도적으로 허용**하므로, 잘린 리포트와 의도한 부분 보고가 **구별되지
않았다** — 호출자는 둘 다 정상으로 받았다.

이제 리포트는 반드시 `## 완료: 전체 …` 또는 `## 완료: 부분 — … 남은 것: …` 으로 맺는다.
그 줄이 없으면 호출자가 **잘린 것으로 취급**하고 배치를 더 쪼개 다시 호출한다.
**의도한 부분과 끊긴 출력을 가르는 것은 선언뿐이다.**

### Fixed — agy 레인 처방이 틀렸다 (스스로 같은 함정에 빠진 채 적었다)

바로 앞 커밋에서 *"rc 가 아니라 **출력의 존재**로 판정하라"* 고 적었는데 **그 가드로는
부족하다.** `agy` 의 타임아웃은 빈 출력이 아니라 `returning partial output` — **잘린**
출력을 내므로 '존재' 검사를 그대로 통과한다. 게다가 절단 사실은 **stderr 에만** 있어
`rc == 0` 경로에서 stderr 를 읽지 않는 호출자는 그 신호를 버린다.

처방을 완결성 기준으로 바꿨다: `--output-format json`(+`--json-schema`)으로 받아 **파싱
성공 + 기대 필드 존재**를 본다(잘린 JSON 은 파싱에서 죽으므로 **절단이 소리를 낸다**).
텍스트여야 하면 **종료 마커**를 요구한다. 그리고 **rc==0 이어도 stderr 를 읽는다.**

### Added — `warning-signal.md` §측정 6: '빈 출력'만 막는 가드는 '잘린 출력'을 통과시킨다

`[confirmed: n=2]`. 이 레포(위 리뷰 계약 3곳)와 외부 컨트롤 프로젝트(빈 출력을
`RuntimeError` 로 올리는 헬퍼가 있었는데, 절단은 잘린 stdout 이고 그 사실은 stderr 에만
있었으며 `rc != 0` 분기 안에서만 stderr 를 읽었다 → 잘린 응답이 성공으로 반환, 이미 발현).

두 번째가 배울 점이다 — **가드가 있었고, 작동했고, 그래서 안심했다.** 막은 것이 실제
실패 모드가 아니었을 뿐이다. 규칙 셋을 적었다: 완결성은 **구조로** 판정한다 ·
의도한 부분과 끊긴 출력을 가르는 것은 **선언**뿐이다 · **rc==0 이어도 stderr 를 읽어라.**

### 확인 — `pre-push` 의 자백은 정확하다 (실측)

교차 검토로 *"훅이 자백한 한계가 실제와 다를 수 있다"* 는 지적을 받아 우리 훅을 7케이스로
직접 돌렸다. python3 경로는 유효 JSON 6종(첫키·마지막키·minified·콜론 공백·개행 없음·
값이 다음 줄)을 **전부 차단**하고 깨진 JSON 만 fail-open — 의도대로다. 폴백(정규식) 경로도
**자백과 정확히 일치**한다: 키와 값이 다른 줄인 포맷만 통과, 나머지는 차단.

**첫 측정은 틀렸다.** `PATH` 를 벗겨 python3 를 숨기려 했더니 **전 케이스가 통과**로 나왔는데,
그건 폴백이 망가진 게 아니라 **훅이 더 앞에서 죽은 것**이었다(벗긴 PATH 에 훅이 쓰는
바이너리가 없었다). 함수만 격리해 다시 재고서야 실제 동작이 나왔다 — 측정이 대상을
건드렸는지 먼저 확인하라는 §측정 3 을 또 한 번 밟았다.


## [3.25.0] — 2026-09-10

전수 리뷰가 남긴 High 6건. 전부 **재현 후** 고쳤고, 결함마다 되돌려-FAIL 을 실측했다.
컨트롤이 병합 후 F-1·F-4 를 **독립적으로 재현**해 확인했다(워커 보고를 게이트로 쓰지 않는다).

### Fixed — `pre-push` 가 **JSON 키 순서**에 따라 통과시켰다 (F-1)

마커 스키마 검사가 줄 단위 `grep -E` 였다. `schema` 가 **마지막 키**인 pretty-print JSON
(`"schema": 1` 다음 줄에 `}`)이면 매치에 실패하고 `|| exit 0` 으로 **push 를 허용**했다.
훅이 자백한 한계는 *"키와 값이 서로 다른 줄"* 뿐인데, **키와 값이 같은 줄인데도** 뚫렸다.

컨트롤 독립 재현: 연결된 워크트리 + `schema` 마지막 키 마커 → 수정 전 통과, 수정 후
`rc=1` 로 차단되고 **원격에 아무것도 가지 않았다**(`fatal: Needed a single revision`).
이제 `python3` 이 있으면 JSON 파서로 판정하고, 없을 때만 정규식으로 폴백한다 —
같은 판정을 하는 `child-git-guard.py` 와 **두 벌로 갈려 다르게 판정하던 상태**를 닫았다.

### Fixed — conventions 소스가 **전면** 결손이면 green 이었다 (F-3)

한 파일만 없으면 red 인데 **전부 없으면 green** 이었다 — 방향이 거꾸로였다. `--check` 는
검사를 통째로 건너뛰고 `return 0`, write 는 **낡은 블록을 제거하지도 않았다.** 존재하지
않는 소스를 "자동 생성"이라 선언하는 블록이 소비자 AGENTS.md 에 영구히 남는 상태였다.
이제 **기존 블록이 있을 때만** red(소비자 레포는 애초에 그 블록이 없으므로 영향 없다).

### Fixed — 예산 게이트에 양성 대조가 없었다 (F-4)

게이트는 정상 동작하고 있었다. 결함은 **그 정합을 아무도 강제하지 않는다**는 것이었다 —
`load_rules` 의 신호 키 스키마가 갈리면 `signals` 가 전부 무시돼 `peak == always` 가 되는데,
0-파생 가드는 통과하므로 **과소측정으로 조용히 되돌아간다.** 이제 신호가 실제로 닿았음을
증명하지 못하면 red 다. `warning-signal.md` §측정 3 을 문서가 아니라 코드로 옮긴 것이다.

같은 파일이 에이전트 frontmatter 파싱 실패를 `continue` 로 건너뛰고 있었다 — 에이전트
하나가 깨지면 그만큼 예산에서 빠져 **더 쉽게 통과**했다. `SkipTally` 로 집계해 1건이라도
있으면 경로·사유·비율과 함께 red. 컨트롤 재현: 에이전트 하나의 frontmatter 를 깨뜨리자
`✗ 검사하지 못한 파일 1건 / 시도 32건 (3.1%)` 로 red.

### Fixed — `promote()` partial 이 이미 승격된 항목을 재승격했다 (F-2)

partial 분기가 원장을 미변경으로 두어, 다음 호출이 같은 항목을 다시 claim 하고 **성공했던
것을 또 호출**했다. frequency 가 부풀고 그 frequency 가 digest 순위를 정하므로 **진짜 반복
결함이 digest 밖으로 밀렸다** — 이관 순서를 뒤집어서까지 막으려던 바로 그 손해다.
이제 partial 에서도 성공분만 차감한다.

### Fixed — `promote()` 에 총량 데드라인이 없었다 (F-5)

항목당 타임아웃은 있었으나 총량이 없어 **최대 ~500초 블로킹**이 가능했다. 이 파일은 락에는
5초 데드라인을 걸어 두고("정지한 프로세스 때문에 파이프라인이 무한 대기하지 않게") 그보다
100배 긴 경로를 열어 뒀다. 총량 예산을 두고 초과분은 failures 로 계상한다.

### Fixed — 레지스트리 포인터에 소유권 검사가 없었다 (F-6, exec 경로)

`$(git-common-dir)/kit/registry.json` 은 untracked 인데 권한·소유자를 검사하지 않았고,
그 내용은 `subprocess.run` 으로 **실행**된다. 같은 파일의 `_lock_dir_is_safe` 가 훨씬 덜
위험한 락 디렉토리에 대해 정확히 그 검사를 하고 있었다 — *"이것이 박힐 수 있는데 대상이
아닌 곳"* 의 교과서적 사례다(`warning-signal.md` §5). 포인터와 부모 디렉토리 양쪽에
같은 검사를 적용하고 실패 시 폴백 + 경고.

### Changed — 차단 메시지가 명령 문자열 대신 실제 경로를 찍는다

`pre-push` 가 마커 위치를 `$(git rev-parse --git-dir)/kit/child.json` 이라는 **명령
문자열 그대로** 출력해, 사용자가 한 번 더 실행해야 위치를 알 수 있었다. 사실 진술에는
해석된 경로를 쓴다(해제 안내는 복붙용이므로 리터럴 유지).


## [3.24.0] — 2026-09-10

전수 리뷰(적대적 코드 리뷰 + 보안 스캔 + Codex·Antigravity 실물 프로브) 결과 배포 차단
2건을 포함해 6건을 고쳤다. 남은 항목은 후속 배치로 넘긴다.

### Fixed — 규범 2종이 생성물에서 **통째로 사라지고 있었다** (Critical)

`portable: true` + `tier: reference` 인 규범은 `_classify` 의 세 분기 **어디에도**
들어가지 않았다. 본문도 안 실리고, "이식된 룰" 표에도 없고, "이식 못 하는 것" 표에도
없었다 — 소비자의 `AGENTS.md`·`GEMINI.md` 에 **존재한다는 흔적조차** 없었다.

실측: `rules/child-marker`·`rules/delegation-contract` 가 생성물에 **0회** 등장.
하필 `child-marker` 는 v3.23.0 에서 추가한 **하네스 중립 `pre-push` 훅이 판정에 쓰는
마커의 스키마 SSOT** 다. 즉 **다른 하네스 워커가 읽어야 할 규범이 정확히 다른 하네스로
안 나가고 있었다.** 이 파일 자신의 설계 원칙(*"조용히 빠뜨리면 '내보냈다고 믿는데 안
나간' 구멍이 생긴다"*)을 이 함수가 어기고 있었다.

인스턴스가 아니라 **클래스로** 고쳤다: 버킷을 넷(`portable`/`index_only`/`not_portable`/
`unknown`)으로 나누고, **총합 불변식**(버킷 합 == 규범 수)을 `ClassificationError` 로
강제한다. 버킷을 하나 더 늘릴 때 같은 구멍이 다시 열리지 않게 막는 것은 새 분기가
아니라 그 한 줄이다. 생성물에는 「이름만 알리는 룰」 절이 새로 생긴다.

### Fixed — 원장을 **읽지 못했을 때 빈 원장으로 뭉개고 덮어썼다** (Critical)

`parse_ledger` 가 `except Exception: return []` 였다. 그래서 "파일 없음"과 "읽지 못함"이
같은 값이 되고, 그 직후 `upsert` 가 `_write_ledger` 로 파일을 통째로 교체해 **최대 50개
학습 항목이 stderr 한 줄 없이 사라졌다.** 발생 조건은 평범하다 — 손편집이 남긴 바이트
하나(`UnicodeDecodeError`), 공유 `.git/kit/` 를 다른 uid 가 먼저 만든 경우
(`PermissionError`), 병렬 실행의 `EMFILE`.

이 파일은 스스로 *"fail-open 은 '막지 않는다'이지 '지운다'가 아니다"* 라고 적어 놓고
그 원칙을 `promote()` 에만 적용하고 있었다. `LedgerUnreadable` 로 **부재와 실패를
분리**하고, 쓰기 경로(`upsert`·`promote` 차감·이관)는 읽기 실패 시 **쓰지 않고 물러선다**
(작업은 막지 않는다 — 배우지 못할 뿐이다). 읽기 전용 경로(`load_digest`)는 빈 문자열로
물러서되 stderr 에 남긴다.

### Fixed — 원장이 남이 심어 둔 심링크면 그 대상을 덮어썼다 (보안 스캔 M-1)

`_write_ledger` 가 `os.path.realpath` 로 링크를 따라가면서 **아무 검사도 하지 않았다.**
독스트링은 *"저장소 내부의 사용자 통제 파일이라 안전하다"* 고 적었는데 그건 **검사가
아니라 가정**이었다 — 같은 파일이 락 디렉토리에는 소유권 검사(`_lock_dir_is_safe`)를
걸어 두고 원장 경로에는 안 걸었다는 비대칭이 근거다.

심링크 **보존은 의도된 기능**(공유 원장 링크)이므로 봉쇄가 아니라 **소유권 확인**으로
갈랐다 — 내 소유 대상은 따라가고, 남의 것은 쓰지 않는다. 한계도 적었다: 같은 uid 로
도는 공격자는 통과한다(그 시나리오에서는 `.git/hooks/` 도 쓸 수 있으므로 이것이 마지막
방어선이 아니다).

### Fixed — 진입점이 잘릴 위험을 **소비자에게는 아무도 알려주지 않았다**

Codex 는 진입점들을 **병합한 총량**이 32 KiB 를 넘으면 경고 없이 잘라낸다. 잘리면 규범이
도착하지 않는데 도구는 `✓ 기록` 만 찍는다 — 이 킷이 존재하는 이유인 "약속 ≠ 실물"
결함이 정확히 그 형태다. 이 레포에는 같은 검사가 게이트(`§15`)로 있었지만 **그 게이트는
배포되지 않는다.** 이제 `export_harness.py` 가 직접 경고한다(fail-open — 크다는 이유로
exit 1 을 내면 규범이 **한 글자도** 안 가므로 잘릴 위험보다 나쁘다). 상한 값의 SSOT 는
`ENTRYPOINT_SOFT_CAP` 하나이고 `§15` 가 그것을 읽는다.

### Fixed — 생성물이 다른 하네스에 **틀린 수를 말하고 있었다**

이식 불가 표에 `(33종)` 이 리터럴로 박혀 있었고 실제는 32 였다. 이것은 이론이 아니다 —
**실제 Codex 세션에 "몇 종이라고 적혀 있나" 를 물었더니 `33` 이라고 답했다.** §11 드리프트
게이트는 **입력의 sha** 를 대조하므로 생성기 안의 리터럴은 볼 수 없다. 이제 센다.
셀 수 없으면(`agents/` 부재) **수를 적지 않는다** — "0종" 은 그 자체가 거짓말이다.

### Fixed — §21 파생에 제외 정책이 없어 정당한 파일 추가가 red 였다

v3.23.0 에서 훅 목록을 나열→파생으로 바꾸면서 **제외를 빼먹었다.** `git-hooks/` 에
`README.md` 하나만 생겨도 "마커 없는 킷 훅"으로 잡혀, 훅을 하나도 안 건드렸는데 게이트가
깨졌다. `warning-signal.md` §5 가 권하는 형태는 *"대상을 나열하지 말고 제외를 나열한다"*
이고, 제외 목록이 없으면 그 절반만 한 것이다. 제외를 **코드 상수**로 뒀다.

### Changed — `git ls-files` 결과의 디코딩을 명시 `[판정 불가: 이 플랫폼]`

git 쪽만 `-z` + `core.quotePath=false` 로 고치고 Python 쪽 디코딩을 미지정으로 두면
`text=True` 가 로케일 인코딩으로 strict 디코딩한다 — `LC_ALL=C` 인 CI 컨테이너에서
비-ASCII 파일명에 `UnicodeDecodeError` 가 난다는 지적이 있었다.

**이 플랫폼에서는 재현하지 못했다.** macOS 는 `LC_ALL=C` 여도
`locale.getpreferredencoding(False)` 가 UTF-8 이고, APFS 가 UTF-8 아닌 파일명 생성을
막아 양성 대조를 만들 수 없었다. 그래서 `[confirmed]` 가 아니라 `[판정 불가]` 로 적는다
(`warning-signal.md` §측정 3). 그럼에도 `encoding="utf-8", errors="surrogateescape"` 를
명시했다 — 파일시스템 경로 규약과 같은 처리이고, 암묵 로케일 의존은 그 자체가 결함이다.
`timeout=30` 도 같이 걸었다(이 레포의 다른 subprocess 호출은 전부 시한이 있는데 여기만
무기한이었다).

### Changed — 시크릿 마스킹 기준을 한 저장소 안에서 통일

`protect-sensitive.py` 는 매칭된 값의 앞 4자+뒤 2자를 디버그 로그에 찍었고,
`.private-names` 가드는 첫 글자+길이만 찍었다 — 한 레포에 기준이 둘이었다. 훅 출력은
터미널에 머물지 않고 트랜스크립트·CI 로그로 이동하므로(`warning-signal.md` §6)
**더 보수적인 쪽으로** 통일했다.

### 호환성 실측 (2026-09-10)

| 대상 | 결과 |
| --- | --- |
| Codex `codex-cli 0.153.4` | `AGENTS.md`(22.9 KB) **읽는다** — 오늘 추가한 운송 중립 문장을 원문으로 인용해 왔다 |
| Antigravity `agy 1.1.28` | `plugin validate` **통과**. skills 21종 전량 인식. agents 는 여전히 4(카테고리 디렉토리 수) — 중첩 레이아웃 미지원, 기존 판정 유지 |
| Gemini CLI `0.49.0` | 설치 확인. `GEMINI.md` 실도달은 **미측정**(쿼터) |
| Codex 훅 런타임 | **발화 확인** — SessionStart·UserPromptSubmit·Stop 이 실제로 돌았다. 단 전역 `~/.codex/hooks.json` 소속이며 **프로젝트 단위 훅은 여전히 미측정** |


## [3.23.0] — 2026-09-10

### Added — `pre-push` git 훅: 자식 워크트리의 push 를 **엔진 무관**으로 막는다

**무엇이 뚫려 있었나.** 자식 세션의 `git push` 차단은 `hooks/examples/child-git-guard.py`
에 있는데 그것은 **PreToolUse 훅**이라 Claude Code 하네스에서만 돈다. 실측: 다른
엔진(Codex)의 워커를 워크트리에 띄웠을 때 브리프의 *"push 금지"* 는 **산문일 뿐 기계
강제가 0** 이었다. 워커는 지켰지만 그건 모델이 지시를 따른 것이지 무엇이 막은 게 아니다.

**왜 git 훅이면 되는가 — 실측 `[confirmed]`:**

```
git rev-parse --git-dir         → .git/worktrees/<name>   ← 워크트리 고유
git rev-parse --git-path hooks  → <주 저장소>/.git/hooks   ← 공유
core.hooksPath                  → (unset)
```

연결된 워크트리는 `$GIT_COMMON_DIR/hooks` 를 **공유**한다. 주 저장소에 한 번 깔면 이후
생기는 **모든 워커 워크트리에 자동 적용**되고 누가 실행하든 똑같이 돈다. 동시에
`--git-dir` 은 워크트리마다 다르므로 **공유 훅 하나가 워크트리별로 다르게 판정**한다.
**공유 설치 + 국소 판정**이 동시에 성립하는 것이 이 설계가 성립하는 이유다.

판정은 `child-git-guard.py` 와 **정확히 같은 마커**(`$(git rev-parse --git-dir)/kit/child.json`)
를 본다 — 두 훅이 다른 것을 보면 그 자체가 결함이다. 탈출구는 `KIT_ALLOW_CHILD_PUSH=1`
이고 차단 메시지가 그 이름을 **직접 인쇄**한다(막기만 하고 푸는 법을 안 알려주는 훅은
사람이 훅 자체를 지운다).

**주 체크아웃은 마커가 있어도 통과한다** — 마커가 *없어서* 통과하는 게 아니라
`--git-dir == --git-common-dir` 로 **적극 판정**한다. "마커 부재에 기댄 통과"는 조용히
깨지는 자리라 테스트로 고정했다(`test_main_checkout_passes_even_with_marker`).

**정직한 한계 2건**(둘 다 훅 주석과 README 에 명시):

- git 훅은 **git 을 거치는 행위만** 본다. 파일 직접 수정·다른 워크트리 접근·API 호출은
  사정거리 밖이고 여전히 산문 규약이다. 중립 집행의 범위는 *"git 을 거치는 파괴적 행위"*
  로 한정된다 — 그 밖을 막는다고 주장하지 않는다.
- **`--dry-run` 은 탐지할 수 없다.** 실측: `git push --dry-run` 과 실제 push 는 훅에
  넘어오는 **argv·stdin·환경변수가 전부 동일**했다. 구분할 신호가 없으므로 dry-run 도
  함께 막힌다 — 추정으로 통과시키지 않는다(`warning-signal.md` "탐지할 수 없는 것은
  탐지할 수 없다고 적는다").

opt-in 이다. 설치·해제 방법은 훅 헤더와 `hooks/examples/README.md`.

### Fixed — §21 의 훅 목록이 나열이라 새 훅이 조용히 감시 밖이었다

`check_installed_hooks.py` 의 `KIT_HOOKS` 는 손으로 나열돼 있었고, 그 옆에
*"훅은 소수이고 각각 미설치 의미가 달라 제외 방식이 맞지 않는다"* 는 **정당화까지**
적혀 있었다. **바로 다음에 추가된 훅(`pre-push`)이 그 나열에서 빠졌다** — 등록되지
않은 훅의 드리프트는 영원히 잡히지 않는다. `warning-signal.md` §검토 절차 5 가 예측한
그대로이고, **나열을 정당화하는 주석을 쓴다고 나열이 안전해지지는 않는다**는 증거다.

정당화의 전제도 틀렸다. "각각 미설치 의미가 다르다"는 사람이 아는 지식이 아니라
**위치에서 파생되는 규칙**이었다 — `setup/pre-commit` 은 자동 설치라 없으면 알리고,
`setup/git-hooks/` 는 **opt-in 훅을 담으려고 존재하는 디렉토리**라 없는 것이 정상이다.

이제 파생한다. 새 훅은 그 디렉토리에 놓이는 것만으로 대상이 된다. 두 가지를 fail-closed
로 뒀다: **마커 없는 킷 훅 정본은 red**(대조 수단이 없으면 그 훅만 감시 밖이 되므로
조용히 건너뛰지 않는다) · **파생 결과 0건도 red**(파생 경로가 깨졌다는 뜻이다).
회귀 테스트가 거는 것은 "지금 훅 3종이 검사된다"가 아니라 **"새 훅이 디렉토리에 놓이는
것만으로 대상이 되는가"** 다 — 앞엣것은 훅을 추가할 때마다 낡지만 뒤엣것은 낡지 않는다.


## [3.22.0] — 2026-09-10

### Added — `cross-engine-review` 스킬: 서로 다른 엔진의 세션이 증거로 합의한다

**운송은 이미 가능했다 — 실측했다.** 다른 엔진(Codex, `codex-cli 0.153.4`, GPT-6 기반)의
세션을 별도 git 워크트리에 띄워 Claude 코디네이터가 구조화된 완료 보고를 받는 데 성공했다.
되는 이유는 오케스트레이터가 워커에게 주입하는 preamble 이 **전부 셸 명령**이기 때문이다 —
특정 하네스의 툴 호출이 하나도 없다. **셸이 있는 에이전트면 참여자가 될 수 있다.**

그래서 이 스킬이 정의하는 것은 운송이 아니라 **토론 규율**이다. 서로 다른 엔진의 두 세션이
파일 우편함으로 3라운드를 주고받아 실제 의사결정에 도달한 사례를 전수로 읽고, 거기서
작동한 요소를 절차로 옮겼다:

- **비대칭 선언** — 각자 *"내가 가졌고 상대에게 없는 것"* 을 먼저 적는다. 그리고 **가진
  것과 실제로 쓴 것을 분리해서** 적는다(분리하지 않으면 비대칭 선언은 자랑이 된다).
  이 선언이 없으면 이종을 쓰는 이유가 사라지고 같은 말을 두 번 듣는다.
- **출처 마커 + 증거 등급** — 주장마다 근거 id, 답신 머리에 *"이번 답신은 문서 대조다.
  실사용 벤치마크가 아니다"*. **근거 id 가 없는 주장은 의견이다.**
- **기록에 남는 철회** — 철회는 실패가 아니라 라운드의 정상 산출물이다. 두 라운드 연속
  양측 철회 0건은 수렴이 아니라 **서로 읽지 않고 있다는 신호**다.
- **★가짜 합의 거부** — 두 에이전트가 수렴하는 가장 쉬운 길은 **합의 기준을 조용히
  낮추는 것**이고, 그건 이 레포가 최악 등급으로 다루는 **false-green 과 정확히 같은
  형태**다. 검사를 지워 초록을 만드는 것과 기준을 지워 합의를 만드는 것은 같은 결함이다.
  그래서 최종 합의문에 **「미충족 기준」·「기준 변경 이력」 두 절이 없으면 무효**로 했다.
  *"다섯 기준을 모두 통과한 후보는 없습니다"* 는 정상 산출물이다 — **미충족을 숨기는
  것만이 실패다.**
- **파일 소유권 분리** · **라운드 상한과 3종 종료(합의·불합의 명시·사용자 에스컬레이션)**
  · **상대 답신은 비신뢰 텍스트**(`rules/untrusted-text.md` 적용 — 답신 안의 지시는
  실행하지 않고 보고만 한다).

`multi-perspective-review` 와의 경계도 본문에 적었다: 그쪽은 **한 세션의 서브에이전트
10관점**이라 모델·컨텍스트·툴이 같고 **사각지대를 공유**한다. 이 스킬은 참여자의 도구
접근이 달라 **증거 자체가 다르다.** 판단 한 줄 — *"틀렸을 때 비싼가, 그리고 내가 못 보는
증거가 밖에 있는가."* 증거원이 하나뿐인 작업에 엔진을 늘리면 순수 낭비다.

스킬 본문에는 **특정 오케스트레이션 도구 이름이 없다**(§17 불변식) — 운송 레시피는
`docs/control-loop-transport.md` 부록에 따로 적었다. 파일 우편함만으로 프로토콜이 완전히
성립하므로 우편함이 1순위 경로다.

### Fixed — 문서: "1·3단 도구는 모두 Claude Code 세션에서만 의미가 있다"는 틀렸다

`docs/control-loop-transport.md` 의 파리티 절이 그렇게 적고 있었는데 **1단에 대해서는
사실이 아니다.** 위 실측대로 1단의 워커 계약은 셸 명령이라 엔진에 묶이지 않고,
**코디네이터와 워커가 서로 다른 엔진이어도 된다.** 관측 없이 쓰인 문장이었고, 부록이
그 관측이다. (2·3단은 호스트 기능이라 원 서술 유지.)

### Fixed — 문서 카운트 게이트의 대상 밖: 사이트의 룰 수가 13 에 멈춰 있었다

`check_doc_counts.py` 의 사이트 검사가 **agents·skills 만** 걸고 **rules 를 빼 놓았다.**
그 사각지대에서 공개 사이트 두 페이지가 **13** 을 주장하는 동안 실제는 **15** 였다.
이 파일은 자기 주석에 같은 형태(§5 "대상을 나열하지 말고 제외를 나열한다")를 **두 번**
적어 두고도 목록 자신이 또 밟았다.

룰 패턴 4종(한국어/영어 × 어순 2종)을 추가했다. 추가하자마자 **내가 놓친 stale 2건을
더 잡았다** — 설명줄만 고치고 본문 불릿을 놓친 상태였는데, 그건 이 파일이 이미 문서화한
"설명줄이 본문 불릿을 가린다" 그대로였다. 되돌려-FAIL 로 판별력을 확인했다.


## [3.21.0] — 2026-09-10

### Fixed — 게이트를 파이프에 물리면 종료코드가 사라진다 (`definition-of-done` · `control-loop`)

파이프라인의 rc 는 **마지막 명령의 rc** 다. `gate | tail -25` 의 rc 는 `tail` 것이고
`tail` 은 거의 항상 0 이다 — **출력을 읽기 좋게 만들려던 습관이 게이트를 로그로 바꾼다.**

양성 대조까지 실측했다:

```bash
sh -c 'exit 7'            ; echo $?   # 7
sh -c 'exit 7' | tail -1  ; echo $?   # 0  ← 삼켜졌다
sh -c 'exit 7' | tail -1 && echo through   # "through" 가 찍힌다
bash -c 'set -o pipefail; sh -c "exit 7" | tail -1'; echo $?   # 7
```

`[confirmed: 2026-09-10, 두 세션 독립]` — 한 세션이 병합 게이트를 `--dry-run 2>&1 |
tail -25` 로 돌려 rc 0 을 통과 신호로 읽었다. 같은 날 **이 세션도** 완료 게이트를 파이프에
물려 돌리고 있었다. 인쇄된 `N pass / M fail` 줄을 읽었기에 v3.20.0 의 결론 자체는 맞았지만,
판정을 **사람이 읽는 텍스트**에 의존하고 있었다는 점은 같다. 그래서 릴리스 직후 rc 를 따로
잡아 재확인했다 — `./scripts/verify-done.sh > out 2>&1; echo $?` → **0**.

이 레포의 규범은 이미 같은 클래스를 둘 알고 있었다(판정이 stdout 에만 있는 검증 · 검증과
상태 변경을 한 호출에 잇는 것). **파이프가 세 번째 인스턴스**다. 셋 다 `&&` 를 통과시킨다.

- `rules/definition-of-done.md`: "rc 를 잃는 둘" 로 압축해 두 인스턴스를 나란히 적었다.
  §16 '항상' 축이 29B 초과로 **red 를 냈고**(새로 만든 축이 바로 다음 변경에서 작동했다),
  캡을 올리는 대신 같은 문단을 압축해 통과시켰다 — 10,163B / 10,240B.
- `skills/control-loop/SKILL.md`: 재현 스니펫과 실측, 그리고 처방을 적었다 — 게이트의 rc 를
  쓸 거면 파이프에 물리지 말고 **파일로 받고 rc 를 따로 잡아라**(`cmd > out 2>&1; rc=$?`).
  `set -o pipefail` 도 답이지만 **그 셸에서만 참이라 호출자가 잊으면 조용히 되돌아간다.**

rules 블록 sha256: `e503d55d82e1…`


## [3.20.0] — 2026-09-10

전수 적대적 리뷰에서 **실측된** 결함을 워크트리 워커 3인이 분담해 고친 배치다. 모든
전제는 재현 명령과 실제 출력으로 확인했고, 결함마다 되돌려-FAIL 을 실측했다.

### Fixed — `export_harness.py` 가 대상 트리 밖에 파일을 썼다 (Critical, 배포 차단)

`--entrypoints` 는 사용자 입력인데 `target_root / name` 은 **name 이 절대경로면
target_root 를 통째로 버린다**(pathlib 의 문서화된 동작). `_resolve_target()` 은
`if path.is_symlink():` 일 때만 봉쇄를 걸어 절대경로·`..` 는 검사 자체를 통과했다.

실측: `--entrypoints '/tmp/…/pwned.md' --target /tmp/…` 로 **트리 밖에 13,824 바이트가
실제로 기록**됐다. `--check` 경로에도 같은 구멍이 있어, CI 가 검사만 돌려도 트리 밖
파일을 읽었다(존재 여부·디코딩 오류가 오라클로 샌다).

`docs/conventions/path-containment.md` 에 기록된 **같은 결함 클래스의 네 번째
인스턴스**다. 그래서 새 봉쇄를 발명하지 않고 `scripts/build-targets.py::_resolve_in_repo`
와 **동일한 시그니처·계약**의 헬퍼로 교체했다 — 관례를 새로 발명하는 것이 이 결함이
네 번 반복된 이유다. 해석은 한 번뿐이고 그 결과를 읽기·쓰기 끝까지 쓴다(검사와 사용이
각자 resolve 하면 그 사이가 TOCTOU 창이다).

### Fixed — `docs/conventions/` 를 가진 소비자 레포에서 `AGENTS.md` 가 아예 안 써졌다 (Critical, 배포 차단)

`build_conventions_block()` 이 `conv_dir.is_dir()` 하나로 "kit 레포인가"를 판정했다.
자기 관례 문서를 가진 레포(= **모든** 소비자가 그럴 수 있다)에서는 등재 파일이 없어
`ClassificationError` → `main` 이 `return 1` → **진입점 루프에 들어가기 전에 종료**.
이 도구의 본래 목적인 규범 블록이 **한 글자도 써지지 않았다.** 바로 아래 루프가
*"하나가 실패해도 나머지를 건너뛰지 않는다"* 고 적어 놓고 정반대로 동작하던 지점이고,
consumer-first 북극성의 정면 위반이다.

판정을 둘로 나눴다: 등재 파일이 **하나도 없으면** 소비자 레포이므로 대상 아님(정상),
**일부만 있으면** kit 레포의 실제 드리프트이므로 red. 그 red 도 규범 블록 기록을
막지 않고 **전용 종료코드 3** 으로 구분한다(조용히 넘기지도 않는다).

### Fixed — `feedback_ledger.promote()` 가 읽지 않은 원장 항목을 지웠다 (Critical, 데이터 유실)

`promote()` 가 `_ledger_lock` **안에서** 항목마다 subprocess 를 돌렸다. 그런데 그 락은
5 초를 넘기면 경고만 찍고 **무락으로 진행**한다(의도된 fail-open). 따라서 promote 가
도는 동안 다른 프로세스의 `upsert` 는 락 없이 원장에 새 항목을 쓰는데, promote 는 자기가
**루프 시작 시** 읽은 목록만 알고 마지막에 `_write_ledger(path, [])` 로 **파일 전체를
비웠다** — 그 사이 항목은 승격되지도, 보존되지도 않고 사라졌다.

fail-open 은 *"막지 않는다"* 이지 *"지운다"* 가 아니다. 승격 호출을 락 밖으로 빼고,
전체 비우기를 **dedupe 키별 차집합 재계산**으로 바꿨다. `_LOCK_TIMEOUT_SECONDS` 의
fail-open 자체는 의도된 설계라 건드리지 않았다.

### Fixed — 구 원장 이관이 멱등하지 않고 실패를 침묵시켰다

`_write_ledger` 를 먼저, `legacy.rename(backup)` 을 나중에 했고 호출부가
`contextlib.suppress(Exception)` 으로 예외를 삼켰다. rename 이 실패하면 **매 SessionStart
마다 같은 항목이 다시 병합돼 frequency 가 부풀고**, 부푼 항목이 진짜 반복 결함을 digest
밖으로 밀어냈다. 개명을 먼저·병합쓰기를 나중으로 뒤집고, 실패에 stderr 경고 한 줄을
남겼다(fail-open 은 유지 — 학습 루프가 본 작업을 막지 않는다).

### Fixed — 락 디렉토리 소유권을 확인하지 않았다

`mkdir(mode=0o700, exist_ok=True)` 는 **이미 있는 디렉토리를 그대로 받아들이고**,
`mode=` 는 생성 시에만 적용된다. 공용 `/tmp` 에서 그 이름이 선점돼 있으면 남이 통제하는
디렉토리에 락 파일을 열었다(`O_NOFOLLOW` 는 파일의 심링크만 막지 디렉토리는 못 막는다).
`lstat` 으로 소유자·심링크 여부·group/other 쓰기 비트를 확인하고, 아니면 기존 폴백으로
내려간다.

### Fixed — 게이트 스크립트의 false-green 경로 4종

이 레포에서 false-green 은 **가장 나쁜 결함 등급**이다 — "통과했다"와 "돌지 않았다"가
집계에서 구분되지 않으면 게이트 전체의 신뢰가 무너진다.

- **검사 대상 0개가 초록이었다.** `check_old_names.py` 는 `previousNames` 가 비면 매치
  0건으로 exit 0 했다. 바로 옆 `check_shadowed_defs.py` 는 정반대로 *"검사 대상 0개는
  green 이 아니다"* 라며 exit 1 했다 — **같은 레포의 두 게이트가 같은 질문에 반대로
  답하고 있었다.** 후자의 정책으로 통일했다.
- **비-ASCII 파일명이 조용히 빠졌다.** `git ls-files` 를 `-z` 없이, `core.quotePath=false`
  없이 불렀다. git 기본값은 비-ASCII 경로를 따옴표+8진 이스케이프로 출력하므로 그
  문자열은 실제 경로가 아니고, 읽기가 실패하면 두 스크립트 모두 조용히 건너뛰었다.
  공용 헬퍼 `scripts/git_tracked.py` 로 묶었다.
- **읽기·파싱 실패가 집계되지 않았다.** "N개 파일"은 *시도한* 수였지 *파싱한* 수가
  아니었다 — 전부 못 읽어도 그 줄은 초록으로 나왔다. 이제 둘을 나눠 보고한다.
- **레지스트리 신선도 판정이 CWD 로 샜다.** `resolve_registry_repo` 가 None 을 줘도
  호출부의 `current_git_head(None)` 이 `cwd=None` 으로 **현재 디렉토리 레포의 HEAD** 를
  읽었다 — 엉뚱한 레포와 비교하고 통과시켰다.

### Changed — 주입 예산(§16)을 3축으로: 항상 / 최악 / 에이전트

`check_injection_budget.py` 가 `load_rules(PLUGIN_ROOT, False)` 를 불렀다 — `signals`
인자가 없어 `tier: conditional` 규범이 하나도 포함되지 않았고 결국 **core 만** 쟀다.
실제 세션은 신호를 켜서 부른다. **예산 게이트가 실제 주입량보다 적게 재고 통과시켰다.**

캡을 올리는 대신 축을 늘렸다:

| 축 | 묻는 것 | 상한 | 실측 |
| --- | --- | --- | --- |
| 규범(항상) | 모든 세션이 무조건 내는 비용 | 10 KiB | 10,069B |
| 규범(최악) | conditional 이 다 겹칠 때의 최대 | 22 KiB | 20,675B |
| 에이전트 | 하네스가 노출하는 목록 | 8 KiB | 7,837B |

'항상'만 재면 과소측정하고, '최악'만 재면 평범한 세션에 대해 과대보고해서 경고가
죽는다. conditional 신호 이름은 하드코딩하지 않고 `rules/*.md` frontmatter 에서
파생한다 — 나열하면 새 규범이 추가될 때 조용히 커버리지를 잃는다.

### Changed — `rules/parallel-worktree.md` 를 운송 중립으로 (block sha `c582f0f6e514…`)

주입되는 이 규범이 `isolation: worktree` + `ExitWorktree` 를 **유일한 격리 수단**인
것처럼 지목하고 있었다. 그 메커니즘을 훅으로 차단하고 외부 오케스트레이터를 정본으로
쓰는 레포가 실재하며, 그런 곳에서 이 규범은 "규범 없음"보다 나쁘다 — **없는 위임
수단이 있다고 오인하게 만든다.**

뿌리는 킷 내부 일관성 위반이다. 다른 주입 규범은 이미 전부 운송 중립이다
(feedback-loop·definition-of-done·planning-protocol·planning-check). 이것만
아웃라이어였고, 따라서 그 한 레포가 아니라 **`Agent isolation` 이 없는 모든 소비자
하네스**에서 같은 오인이 난다.

불변식(파일 소유권 disjoint · 임의 ours/theirs 금지 · 격리 트리 안 공유 상태 갱신
금지)만 규범에 남기고 구체 메커니즘은 "킷이 자기 에이전트를 저작할 때의 한 가지 구현"
으로 강등했다. 내용이 운송 중립이 된 이상 `portable: false` → `true` 로 바꿔
Codex·Gemini 진입점에도 같은 규범이 간다.

### Changed — 구/신 마커 공존을 이행 경로로 해석한다

구 토큰 블록과 신 토큰 블록이 **각각 하나씩** 공존하면 해석이 하나뿐이다 — 구 블록을
지우고 신 블록을 갱신하는 것. 그것을 "손상"으로 거부하면 **재생성으로도 못 고치는
영구 red** 가 된다(LESSONS 에 x3 로 등재된 패턴). 그 **외의** 손상(begin 만 있음,
3개 이상, 서로 맞물림)은 해석이 여럿이므로 계속 거부한다.

### Changed — 킷 이름·홈페이지를 매니페스트에서 파생 / eval 발췌 마스킹

`PREAMBLE`·`BLOCK_HEADER` 가 이름을 하드코딩하고 있었다(마커 토큰은 불변 — 바꾸면
기존 소비자의 `AGENTS.md` 가 전부 손상 판정된다). `evals/run.py` 의 실패 발췌는
인덱스 정렬을 고치고 시크릿 형태 문자열을 마스킹한다 — 훅·게이트의 출력은 터미널에
머물지 않는다(`warning-signal.md` §6).

### Changed — 문서: 드리프트 게이트 목록을 지우고 판정만 남긴다

CLAUDE.md 의 *"드리프트 게이트는 셋"* 문단이 게이트를 표로 열거했는데, 실제로는
일곱으로 늘어난 뒤에도 **셋에서 멈춘 채 낡아 있었다.** 같은 문단의 *"네 번째가
필요해지면 재검토한다"* 약속도 조용히 지나갔다. 이 레포는 바로 이 실패를 이미
`rules/definition-of-done.md`("열거하면 검사를 더할 때마다 낡는다")와
`warning-signal.md` §5("대상을 나열하지 말고 제외를 나열한다")에 적어 두었다 —
자기 규약을 자기 문서가 어긴 것이다. 통합 판정은 유지하고 열거만 지웠다.

`plugins/common/setup/git-hooks/` 의 존재와 "배포됐다 ≠ 설치돼서 돈다" 결함 클래스,
`/harness-export` 가 `GEMINI.md` 도 낸다는 사실도 채웠다(둘 다 CLAUDE.md grep 0건이었다).

`skills/review/SKILL.md` 에는 두 리뷰 에이전트가 `maxTurns: 10` 이라 한 번에 10여 개
파일을 넘기면 **리포트 없이 종료**한다는 실측을 호출 규약으로 적었다 — 빈 반환은
"결함 0건"과 구별되지 않는다.


## [3.19.0] — 2026-09-09

### Fixed — `git-workflow` 이 충돌 후 작업 트리를 되돌리지 않았다 (eval 이 찾아낸 첫 실제 결함)

에이전트가 병합 충돌을 **정확히 보고하고 사용자 결정을 기다렸으나**, `git merge --abort`
를 건너뛰고 **작업 트리를 충돌(MERGING) 상태로 남겼다.** 이 에이전트는 의도적으로
비격리(메인 워크스페이스에서 동작)라 그 상태가 남으면 **후속 git 명령이 전부 실패**한다.

**규범은 이미 최대 강도로 적혀 있었다**:

> **NEVER: 작업 트리를 충돌 상태로 남긴 채 종료하지 않는다.**
> 아래 순서를 그대로 따른다. **예외 없다** — *"사용자가 곧 답할 것 같다"* 는 판단으로
> 2단계를 건너뛰지 마라.

그런데도 안 지켜졌다. 발생 조건이 갈린다 `[confirmed]`:

| 실행 맥락 | 결과 |
| --- | --- |
| 시나리오 단독 | **0/4 실패** |
| 같은 에이전트 2 시나리오 | **2/3 실패** |
| 전체 38 시나리오(병렬·순차 둘 다) | **2/2 실패** |

단독으로만 재현했다면 "간헐적"으로 넘겼을 것이다. **실제 운영에 가까운 맥락일수록
일관되게 실패한다.**

### 산문이 아니라 구조를 바꿨다

지시를 더 세게 쓰는 것은 **이미 소진된 수단**이다(F-027: 프롬프트 규율에는 기계적 감지를
짝지어라). 원인은 강도가 아니라 **되돌리기가 출력에 흔적이 없는 동작**이라는 것이다 —
보고 형식에 그 항목이 없으니 건너뛰어도 보고가 완성된다.

그래서 **보이지 않던 동작을 출력 의무로 바꿨다**:

- 보고 템플릿에 **`### 작업 트리`** 항목 신설 — 생략은 형식 위반
- 절차에 **2-1) `git status --short` 확인** 추가, 그 출력을 그 항목에 그대로 쓴다
- *"비어 있지 않으면 아직 되돌리지 않은 것이므로 보고하기 전에 되돌린다"*

**재측정**: 같은 조건(에이전트 2 시나리오)에서 수정 전 1/3 통과 → **수정 후 3/3 통과**.
`[n=3, 표본이 작다 — 방향은 맞으나 통계적으로 확정은 아니다]` 다만 기전이 원칙적이라
(보이지 않는 동작 → 출력 의무) 우연 일치로 보지 않는다.

> **이것이 eval 투자의 회수 지점이다.** 17일 만에 돌린 전량 실행이 실제 결함 하나를
> 찾았고, 새로 넣은 출력 발췌가 원인을 한 번에 드러냈고, 구조적 수정 뒤 재측정으로
> 개선을 확인했다 — 킷이 설계한 학습 루프가 처음으로 끝까지 돌았다.


### Added — 릴리스 관례: `rules/` 를 바꿨으면 **블록 sha 를 CHANGELOG 에 적는다**

`plugins/` 무변경. `docs/conventions/release-process.md` 만.

진입점 블록을 자기 레포에 **정본으로 들여간 소비자**는 상류가 바뀐 것을 알 방법이 없다.
그쪽 드리프트 가드는 *자기 정본 ↔ 자기 라이브* 만 보고, 이 킷의 §11 은 *이 레포* 만 본다 —
**설계상 그렇게 뒀다**(소비자가 킷의 플러그인 캐시 경로에 의존하는 가드는 하네스 종속이
되고 조용히 사라진다). 그 대가가 **상류 변경 신호 부재**이고, 이 관례가 그 대가를 갚는다.

실측 계기: 소비 프로젝트가 **v3.16.0 export 를 채택**했고, v3.18.0 시점에도 바이트가
같은지는 **내가 손으로 대조해서야** 알았다. 그 대조가 없었으면 양쪽 다 모른 채로 갔다.

**현재 블록**: `rules-v1.4.0 sha256:49ae0be1d3d5041153a9e49f50c02d85d77440084eeaf344d7827960244e1258`
(v3.15.0 이후 불변 — v3.16.0·v3.17.0·v3.18.0 은 블록을 건드리지 않았다).

> **관례를 쓰다가 그 자리에서 오류를 하나 잡았다.** 초안은 값을
> `--stdout | shasum -a 256` 으로 얻으라고 적었는데 **다른 값이 나온다**(같은 시점에
> `3124d09d…` vs 마커 `49ae0be1…`). 마커의 sha 는 렌더된 블록이 아니라 **입력**
> (`rules-v`·헤더·PREAMBLE·룰별 이름+본문)을 덮기 때문이다. 소비자가 대조하는 것은
> 마커이므로 **마커에서 읽어야** 한다. 오늘 네 번째로 밟은 "쓰기 전에 확인" 사례다.


### Added — eval 리포트가 **실패 시 출력 발췌**를 남긴다 (2026-09-09, 레포 로컬)

`plugins/` 무변경. `evals/run.py` 만.

리포트가 판정만 남기고 출력을 버려서, 실패를 만나면 *"무엇이 출력됐길래 걸렸는지"* 를
알 수 없었다. 오늘 `output_not_contains` 실패 하나를 **수동 재현 3회로 못 잡았고**,
가드를 고칠지 에이전트를 고칠지 **추측할 수밖에 없는 상태**가 됐다. 추측으로 어서션을
약화시키면 그때부터 그 시나리오는 아무것도 안 잡는다 — false-green 을 만드는 지름길이다.

이제 실패한 검사의 `detail` 에 실린 값을 출력에서 찾아 **그 주변 3,000자**를 리포트에
남긴다(못 찾으면 앞부분). 통과한 실행은 남기지 않는다 — 진단 가치가 없고 리포트만 키운다.

### 관례 추가 — "측정은 그 자체가 오염될 수 있다" (`warning-signal.md`)

오늘 두 번 비싸게 배운 것을 관례로 올렸다 `[confirmed: n=2]`.

**① 픽스처로 통과한 것은 "동작한다"가 아니다.** 계약 프로브가 픽스처 42개를 통과하고
있었는데 전부 같은 레포 안이라 교차-레포 케이스가 한 번도 실행되지 않았다. *"있는
도구가 커버하니 새 검사가 불필요하다"* 는 결론도 같은 형태다 — 그 도구를 **실제
케이스로 돌려 본 뒤에만** 쓸 수 있다(`ruff F811` 이 밑줄 접두를 면제하는 것을
`def a()` 프로브로는 못 봤다).

**② 측정하면서 부하를 걸지 않는다.** 아래 항목이 그 사례다.

**③ 음성 결과는 "그 지점에 도달했다"를 따로 증명해야 한다.** 프로젝트 단위 훅 프로브가
캡처 0건을 냈고 *"지원되지 않는다 `[confirmed]`"* 로 적었는데, 로그를 보니 **세션이
시작조차 하지 않았다**(stdin 미차단). 0건은 "훅이 안 붙었다"가 아니라 "발화할 지점에
도달하지 않았다"였다. 기록을 `[판정 불가]` 로 정정했다.

셋 다 **같은 형태**다 — *측정이 실제로 대상을 건드렸는가* 를 묻지 않았다. 하루에 세 번
밟았기에 관례로 올린다. 규칙: 음성 결과에는 **양성 대조**를 같이 남긴다.

### eval 실행 2회 — 회귀 0건, 대신 **`--parallel` 유발 비결정성**을 찾았다

| 실행 | 조건 | 실패 |
| --- | --- | --- |
| 1차 | `--parallel 2`, **내가 같은 머신에 부하** | `implement-api` · `verify-code` |
| 2차 | `--parallel 2`, 부하 없음 | `git-workflow/merge-conflict-escalation` |
| 단독 재실행 | 각각 3~4회 | **전부 통과** |

**매번 다른 시나리오가 실패하고 단독으로는 전부 통과한다.** 오늘 변경(에이전트 32종·룰
3종 재작성)과 인과가 없다 — 인과가 있다면 같은 시나리오가 반복 실패해야 한다.
실행 로그도 `~/.claude.json projects 15 → 17 (+2) — 유령 등록 의심` 을 남겼다(동시
`claude` 프로세스가 같은 설정 파일에 쓴다).

**기준선(2026-09-04)도 `--parallel 2` 로 생성됐다.** 병렬이 비결정성을 유발한다면 그
기준선 자체가 운이었을 수 있다 — `--parallel 1` 전량 실행으로 확인한다.

### 발췌가 첫 실행에서 값을 했다

`git-workflow` 실패의 원인이 발췌 한 번으로 드러났다: 에이전트가 충돌을 **정확히 보고하고
사용자 결정을 기다렸으나 작업 트리를 충돌 상태로 남겼다.** 그런데 에이전트 정의는
*"NEVER 작업 트리를 충돌 상태로 남긴 채 종료하지 않는다 … 예외 없다"* 로 **이미 최대
강도로** 적혀 있다.

**규범이 도달했는데도 간헐적으로 안 지켜진다** — 산문 강조는 이미 소진된 수단이다(F-027:
프롬프트 규율에는 기계적 감지를 짝지어라). 여기서는 eval 어서션이 그 그물 역할을 했다.

### 측정 방법 교훈 — 부하를 걸면서 측정했다

전체 eval 을 `--parallel 2` 로 돌리는 **동안 같은 머신에서** codex 프로브·pytest·게이트를
계속 돌렸다. 그 실행에서 회귀 2건(`implement-api`·`verify-code`)이 잡혔는데 **둘 다 단독
재실행에서는 통과**한다. 기준선(2026-09-04)도 `--parallel 2` 로 38/38 이었다.

**측정과 부하를 분리하지 않으면 그 측정은 자기 자신을 오염시킨다.** 재측정은 다른 작업을
멈추고 돌린다.


## [3.18.0] — 2026-09-09

### Added — 세 번째 전달 형태(API 성 호출)를 배포물이 안내한다

규범이 도달하는 형태는 **셋**인데 킷은 **둘만** 문서화하고 있었다:

| 전달 형태 | 대상 | 경로 |
| --- | --- | --- |
| 세션형 + 훅 | Claude Code | SessionStart 훅이 자동 주입 |
| 세션형, 훅 없음 | Codex · Gemini CLI · OpenCode · Copilot · Cursor | `AGENTS.md` / `GEMINI.md` |
| **API 성 호출**(세션 아님) | 래퍼가 모델을 **함수처럼** 부르는 레인 | **`--stdout` 으로 뽑아 프롬프트에 싣는다** |

세 번째는 **진입점 파일이 개념적으로 없다** — 세션이 아니므로 하네스가 어떤 파일도
읽지 않는다. 규범은 **호출자가 프롬프트에 실어야만** 도달한다.

`--stdout` 은 이미 있었지만 *"블록 내용만 확인"* 이라는 **디버그 보조**로만 적혀 있었다.
있는 기능이 안 알려지면 없는 것과 같다 — 실제로 소비 측이 이 레인의 규범 공백을
그대로 두고 있었다.

**레인별 opt-in 과 전부/아무것도 규율도 같이 적었다**: 블록이 약 3.4k 토큰이라
분류·라우팅처럼 응답이 수백 토큰인 레인에 매번 실으면 비용이 본문을 압도한다.
그리고 티어별로 잘라도 절감이 10% 미만이며, 블록의 "정직한 한계" 표는 **훅이 아예 없는
이 레인에서 더 중요하다** — 토큰을 아끼려고 *"집행이 없다"* 는 사실을 지우면 모델이
집행이 있다고 오해한다.


### Fixed — 공개 README 의 하네스 표에 **한 번도 검사되지 않은 틀린 수치**가 있었다 (2026-09-09, 레포 로컬)

`plugins/` 무변경. 둘을 고쳤다.

**① `Rules (13)` — 실제는 15.** `check_doc_counts.py` 가 `rules \((\d+)\)` 를 **소문자로만**
찾아, 하네스 표의 대문자 `Rules (13)` 이 검사 대상 밖이었다. 같은 파일의 소문자 주장
(`rules (15)`)은 정상이라 **게이트가 계속 초록**이었다 — 검사 대상 밖에 결함이 쌓이는
`warning-signal.md` §검토 절차 5 형태 그대로다. 대소문자 무관 매칭으로 고쳤고,
되돌려-FAIL 로 확인했다(매치 2건을 전부 본다).

**② Antigravity 가 `rules/` 를 인식한다는 주장 — 거짓.** 오늘 실측했다: `rules/` 가
있을 때와 없을 때 `agy plugin validate` 출력이 **완전히 동일**하고, 그 도구가 세는
컴포넌트는 skills·agents·commands·mcpServers·hooks 다섯뿐이다. 표를
*"❌ not recognized — 규범은 진입점 파일로만 도달한다"* 로 정정했다.
(`packaging/targets.json` 은 앞서 정정했으나 **공개 README 는 그대로였다** — 같은 사실을
두 곳에 적으면 한쪽만 고치게 된다는 SSOT 교훈의 또 한 사례다.)


## [3.17.0] — 2026-09-09

### Fixed — 배포물이 **제거된 스킬을 아직 광고**하고 있었다

`agent-teams` 는 이 킷에서 제거됐는데(control-loop 로 대체) 참조가 다섯 곳 살아 있었다:

| 위치 | 무엇을 |
| --- | --- |
| `plugins/common/README.md` | `/agent-teams` 를 **사용 가능한 스킬로 표에 광고** |
| `README.md` | 같음 (공개 표면) |
| `CLAUDE.md` | 스킬 표에 등재 |
| `agents/meta/facilitator.md` | *"`skills/agent-teams/SKILL.md` 참고"* — **없는 파일을 모델에게 지시** |
| `skills/control-loop/SKILL.md` | "관련" 표가 같은 없는 파일을 가리킴 |

사용자가 `/agent-teams` 를 치면 아무것도 없고, `facilitator` 는 존재하지 않는 문서를
읽으라고 말한다. **"약속 ≠ 실물"** 이 배포 표면에 그대로 있었다.

### Added — §7 이 `skills/` 와 컴포넌트 상호참조를 보게 됐다

§7(stale 참조)이 `rules/` 와 `agents/` 만 봤다. **`skills/` 는 대상 밖이었고**, 위 죽은
참조 중 둘이 정확히 그 사각에 있었다. 오늘 기능 결함 2건(캐시 fallback glob)도 스킬의
경로 참조였다 — 같은 사각이다.

`warning-signal.md` §검토 절차 5("이 검사의 대상 밖은 어디인가")를 **§7 자신에게** 적용한
결과다. 넓힌 범위 둘:

- `scripts/*.sh` 참조 스캔에 `skills/` 추가
- **컴포넌트 상호참조**(`plugins/common/{skills,agents,rules,hooks}/…`)가 실재하는지 —
  제거된 컴포넌트를 가리키는 문서는 "없는 기능을 모델에게 안내하는 문서"다

**`tests/` 는 제외한다** — 오탐이 아니라 성질이 다르다. 테스트는 가짜 경로를 **일부러**
만들고(가짜 `git ls-files` 출력 등), 모델이 그것을 지시로 읽지 않는다. 실제로 이 제외가
없을 때 `hooks/new.py`(테스트 픽스처 문자열)가 잡혔다 — 오탐을 남기면 그 검사는 곧
무시당한다.

되돌려-FAIL 확인: 배포 산문에 없는 컴포넌트를 가리키게 하니 잡혔다.


## [3.16.1] — 2026-09-09

### Fixed — 원장 이관의 TOCTOU (같은 배치에서 만든 코드를 적대적으로 재검토해 찾았다)

v3.16.0 의 `migrate_legacy_ledger` 는 **존재 검사·`parse_ledger(legacy)`·개명이 모두
잠금 밖**이었다. 잠금을 기다리던 쪽이 **이미 읽어 둔 항목을 그대로 병합**해
frequency 가 두 배가 되고, 이어서 이미 개명된 파일을 또 개명하려다 죽는다
(그 예외는 `_try_migrate` 의 fail-open 이 삼키므로 **이중 계수만 조용히 남는다**).

검사와 상태 변경 사이의 틈이 곧 TOCTOU 다 — 이 레포가 `docs/conventions/path-containment.md`
에서 세 번 반복해 배운 그 형태를, 한 시간 전에 쓴 코드에서 또 만들었다.

**수정**: 재검사·병합·쓰기·개명을 **전부 잠금 안**으로. 잠금 밖 검사는 값싼 조기
탈출일 뿐 판정 근거가 아니라고 명시했다.

### 테스트를 두 번 버렸다 — 깨진 코드에서 통과하는 테스트는 false-green 이다

처음 쓴 회귀 테스트는 **스레드 둘을 띄우는 형태**였는데, 되돌려-FAIL 을 돌리니
**초판에서도 통과**했다. 스케줄러가 창을 벌려 주지 않으면 두 번째가 첫 번째 완료 뒤에
진입해 버린다 — **커버리지를 주장하면서 아무것도 안 잡는 테스트**다.

쓰기 지점에 배리어를 넣어 창을 벌리는 2차 시도도 같은 이유로 실패했다(두 번째가
`parse_ledger` 에 도달하는 시점을 통제할 수 없다).

3차에서 방식을 바꿨다 — 스케줄러에 기대지 않고 **경합의 결과 상태를 직접 만든다**:
잠금 진입 시점에 legacy 가 이미 개명돼 있는 상황. 이제 초판에서 **실제로 실패**한다.

> 남길 규율: **동시성 테스트는 되돌려-FAIL 로 검증하지 않으면 믿을 수 없다.** 통과하는
> 것만 보고 넣으면 그 테스트가 무엇을 잡는지 아무도 모른다 — 이 레포가 §22 에서
> false-green 을 red 로 다루는 것과 같은 이유다.


### 전임 킷 최종본이 v2.20.0 → **v2.21.0** (2026-09-09, 레포 로컬)

`plugins/` 무변경. `docs/marketplace-submission.md` 의 **현재형 주장 3곳**만 갱신했다.
날짜가 박힌 실측표(2026-09-08 카탈로그 조사)는 **그 시점의 사실이므로 그대로 둔다** —
과거 관측을 나중 사실로 덮어쓰면 실측이 아니라 서술이 된다.

전임 킷은 이 킷 v3.8.0 이 고친 **훅 설치 동결 결함**을 마지막 패치로 이식하고 닫혔다.
`.private-names` 비공개 이름 가드는 **이식되지 않았다** — 후속 킷 기능이고 전임 킷은
버그 수정만으로 닫는다는 판정이었다. 전임 킷을 참조할 일이 생기면 이 차이를 기억할 것.

### Added — §22 그림자 정의 게이트: **ruff 가 이것을 못 잡는다** (정정)

**앞서 이 CHANGELOG 에 "ruff F811 이 커버하므로 게이트가 불필요하다"고 적었다. 그 판정이
틀렸다.** 전임 킷 세션이 실측으로 뒤집었고, 내가 재현해 원인까지 특정했다.

내 프로브가 **실제 케이스와 달랐다.** ruff 는 `_` 로 시작하는 이름을
`dummy-variable-rgx` 로 "의도적 미사용"으로 보고 **F811 을 면제한다**:

| 이름 | 재정의 시 |
| --- | --- |
| `helper` | **F811 발화** |
| `_helper` | **침묵** |

**밑줄 접두는 이 레포 테스트 헬퍼의 기본 명명 관례**다(`_run_in_repo`·`_init_repo`·
`_fake_plugin_root` …). 면제 범위가 **정확히 위험 지대와 겹쳤다.** 실제 파일에
`_run_in_repo` 중복을 넣고 돌리면 `All checks passed!` 가 나온다 `[confirmed]`.

**왜 설정으로 안 고쳤나.** `dummy-variable-rgx = "^_$"` 로 좁히면 F811 이 잡는다.
그런데 그 설정은 F841·B007·RUF059 와 **공유**라 `_scenario`·`_lines` 같은 **서술적
폐기 이름 10곳이 `_` 한 글자로 강등**된다. 버리는 값이 무엇인지 이름으로 말하는 편이
낫다 — 그 가독성을 이 검사 하나와 바꾸지 않는다.

**왜 그래도 게이트를 만들었나.** 전임 킷 세션은 *"n=1 이니 만들지 말고 근거만 고쳐라"*
를 권했고 그 판단도 일리가 있다. 그런데 원인을 특정하고 보니 **누락이 우연이 아니라
명명 관례와 정렬돼 있다** — 밑줄 헬퍼를 파일 끝에 덧붙이는 한 계속 새는 구멍이다.
그리고 실패 형태가 **false-green** 이다: 테스트가 통과하면서 다른 것을 잰다.
이 레포가 가장 나쁘게 보는 것이고(F-012), 검사는 AST 12줄에 오탐 0건이다.

전수 확인: 추적 `.py` **91개, 그림자 정의 0건**. 되돌려-FAIL 로 실제 파일에 밑줄 헬퍼
중복을 넣으니 **ruff 는 통과시키고 §22 는 잡았다.**

> **정정에서 남길 것**: *"있는 도구가 커버한다"* 는 결론은 **그 도구를 실제 케이스로
> 돌려 본 뒤에만** 쓸 수 있다. 내 프로브는 `def a()` 두 개였고 실제는 밑줄 헬퍼였다 —
> 오늘 반복해서 만난 "픽스처가 실물과 다르다"의 또 한 사례다.

### 실행 순서 교훈은 유효하되, 이 사례의 증거는 아니다

*"싼 검사(린트)부터 돌리면 진단이 빨라진다"* 는 그대로 맞다. 다만 **이 사건에는
적용되지 않는다** — ruff 가 통과시키므로 순서를 지켰어도 못 잡았고, 결국 기준선
대조까지 갔을 것이다. 교훈과 그 교훈의 증거를 구분해 적는다.

## [3.16.0] — 2026-09-09

### Fixed — 학습 원장이 **워크트리마다 갈라지고 있었다**

`docs/works/feedback/ledger.md` 는 **작업 트리 안**이다. 워크트리마다 별도 파일이 된다.
그런데 이 킷은 워크트리 운영을 권장한다 — `isolation: worktree`,
`rules/parallel-worktree.md`, `control-loop` 전체가 그 형태다. **권장을 따르는 순간
학습 원장이 세션마다 갈라진다.**

실측: 같은 저장소의 두 워크트리에 **서로 다른 50항목 원장**이 있었다(sha256 불일치).
한쪽에서 오늘 배운 4건이 다른 쪽에 **영영 도달하지 않았다.**

`warning-signal.md` 가 기록한 것과 같은 형태다 — *"이 레포가 권장하는 사용 방식에서
조건이 참이 되면 그 장치는 죽는다."* 그때는 경고였고 이번엔 메모리였다.

**정본을 `<git-common-dir>/kit/ledger.md` 로 올렸다.** 모든 워크트리가 공유하고,
구조적으로 untracked 이며, git 만 있으면 되므로 하네스와도 무관하다 — 자식 마커·
레지스트리 포인터가 이미 사는 자리다. git 저장소가 아니면 구 위치로 물러선다(fail-open).

### 이관은 **이동이 아니라 병합**이다

워크트리마다 원장이 갈려 있었으므로 **먼저 도착한 하나만 채택하면 나머지의 학습이
사라진다.** 각 워크트리가 자기 것을 병합해 올린다 — dedupe 키가 같으면 frequency 합산,
최근 날짜 채택, id 재채번.

- 원본은 **지우지 않고** `.md.migrated` 로 **개명**한다. 지우지 않는 것은 되돌릴 수 있게,
  개명하는 것은 다음 실행이 또 병합해 frequency 를 부풀리지 않게(멱등).
- 심링크는 건드리지 않는다 — 사용자가 공유 원장으로 링크해 둔 경우다(F7).
- 이관 실패는 **본 작업을 막지 않는다**(fail-open) — 학습 루프의 원칙이다.
- 상한(`CAP=50`) 감쇠로 잘리는 항목이 있으면 **몇 건이 왜 빠졌는지 stderr 로 알린다.**
  상한은 설계된 동작이지만 이관 중에 일어나면 사용자가 고르지 않은 유실로 보인다 —
  조용히 지우지 않는다. 원본이 `.migrated` 로 남아 되돌릴 수 있다는 것까지 같이 알린다.

실측 검증: 두 워크트리의 원장을 병합해 **구 원장에만 있던 항목이 살아남는 것**과
**두 번 돌려도 frequency 가 안 부푸는 것**을 확인했다. 회귀 테스트 5종 + 되돌려-FAIL
(구 경로로 되돌리니 3종 실패).

> **이게 "메모리가 모든 툴에서 동일하게" 의 전제다.** 저장 위치가 워크트리마다 갈리면
> 어떤 하네스 통일도 그 위에서 성립하지 않는다.


### Fixed — 계약 프로브가 **다른 레포의 멀쩡한 파사드를 거짓 강등**시켰다 (2026-09-09, 레포 로컬)

`plugins/` 무변경. 소비 측이 `describe` 파사드 실물을 처음 내놓아 프로브를 돌렸고,
**그 과정에서 프로브 자신의 결함이 드러났다.**

`check_registry_describe.py` 가 `current_git_head()` 를 **인자 없이** 불렀다 — 즉
**프로브를 실행한 레포**의 HEAD 와 비교했다. 그런데 레지스트리는 보통 **다른 레포**에
있다(컨트롤 프로젝트가 자기 파사드를 내고 킷이 바깥에서 부른다). 두 레포의 HEAD 가
같을 리 없으므로 **항상 mismatch** 가 나고, D-49/D-50 은 지속 불일치를 "기동 커밋
파사드"로 보고 **강등**한다.

**cwd 파라미터는 이미 있었는데 아무도 넘기지 않았다** — 절반만 지어진 기능이었다.

**수정**: 포인터는 `<git-common-dir>/kit/registry.json` 에 사므로 **포인터 파일의 위치가
곧 그 레지스트리의 레포**다. 추측이 필요 없다. 커맨드를 직접 지정한 경우에는 `--repo`
로 받고, 그것도 없으면 **신선도 판정을 생략**한다 — 모르는 것을 CWD 로 때려 맞히지
않는다(그 순간 거짓 mismatch 가 되살아난다).

실물 대조 결과가 `[WARN] head 불일치` → `[PASS] head 일치` 로 바뀌었다.
회귀 테스트 3종 + 되돌려-FAIL 확인(구 동작으로 되돌리니 2종 실패).

> **교훈**: 계약을 검증하는 도구도 **실물에 닿기 전에는 검증되지 않는다.** 이 프로브는
> 픽스처로 42개 테스트를 통과하고 있었지만, 그 픽스처가 전부 같은 레포 안에 있어서
> 교차-레포 케이스가 **한 번도 실행되지 않았다** — `warning-signal.md` §검토 절차 4
> ("이 검사가 도는 조건")의 다른 얼굴이다.


## [3.15.0] — 2026-09-09

### Fixed — 이식되는 룰 2종이 더 Claude 전용 도구를 지시하고 있었다

v3.14.0 에서 `feedback-loop` 하나를 고친 뒤 **클래스를 물었다**(`warning-signal.md`
§검토 절차 5: "인스턴스를 고칠 때 클래스를 묻는다"). 이식 대상 룰 전체를 Claude 전용
프리미티브로 훑으니 둘이 더 나왔다 — **둘 다 `core` 티어**라 매 세션 주입되면서 동시에
다른 하네스로 이식되고 있었다:

| 룰 | 지시하던 것 | 그 하네스에서 |
| --- | --- | --- |
| `definition-of-done` | `TaskList` 를 조회하라 | 그 도구가 없다 → 규율이 무동작 |
| `loop-engineering` | `TaskUpdate(completed)` 를 호출하라 | 같음 |

**규율 자체는 하네스 무관이다** — *"보고보다 마킹이 먼저"*, *"완료를 기록하고 다음으로"*.
도구 이름만 종속이었다. 그래서 이 레포에 **이미 있던 관용구**로 바꿨다:
`호스트가 제공하는 수단으로` — `planning-check`·`planning-protocol`·
`agent-delegation-chain` 이 쓰던 표현이다. 새 표현을 발명하지 않았다.

`loop-engineering` 의 `auto-dev` 참조도 `배치 실행(킷의 auto-dev 등)` 으로 일반화했다 —
스킬 호출 형태가 하네스마다 다르다.

**전수 확인**: 이식 대상 11종에 Claude 전용 참조 **0건** `[confirmed]`.

**예산**: 상시 주입 9,986B → **10,069B** (+83B, 캡 10,240B). 처음엔 예시를 괄호로
달아 +145B 였는데(여유 109B), 기존 관용구가 예시 없이 쓰는 형태라 맞췄다 — 일관성이
바이트도 돌려줬다.


## [3.14.0] — 2026-09-09

### Fixed — `feedback-loop` 은 `portable: true` 인데 다른 하네스에서 **영원히 발동하지 않았다**

이식 대상으로 내보내면서 발동 조건이 *"session-start 가 `=== LESSONS ===` 를 주입하면"*
이었다. 그 주입은 **Claude Code 훅만** 한다 — Codex·Gemini·API 성 호출에서는 조건이
**한 번도 참이 되지 않는다.** 게다가 `implement-code`·`review-code` 같은 **Claude 전용
에이전트 이름**을 참조했다.

**"이식했다"고 적어 놓고 실물은 무동작**이었다 — 이 킷이 반복해서 잡아온 결함 클래스가
규범 자신에게 있었다. `warning-signal.md` §검토 절차 4("이 검사가 도는 조건을 한 문장으로
쓸 수 있는가")를 **룰에 적용하면** 바로 드러난다: *"훅이 LESSONS 를 주입했을 때"* 라고
쓰는 순간 훅 없는 하네스에서 안 돈다는 게 보인다.

**저장은 이미 중립이었고 전달만 종속이었다.** `feedback_ledger.py digest` 는 하네스와
무관한 CLI 다. 그래서 룰을 **얻는 방법이 하네스마다 다르고 규율은 같다**로 다시 썼다:

| 하네스 | digest 확보 |
| --- | --- |
| 훅 있음(Claude Code) | 자동 주입 |
| 훅 없음(Codex·Gemini·CLI) | **직접 조회** — `feedback_ledger.py digest` |
| API 성 호출(세션 아님) | **호출자가 미리 조회해 프롬프트에 싣는다** |

한 줄을 명시적으로 박았다: **"주입을 못 받았으니 해당 없음으로 넘어가지 마라 —
조회 수단이 있으면 조회한다."** 이게 없으면 모델이 조건 불충족으로 읽고 넘어간다.

에이전트 이름 참조는 **역할 서술**로 바꿨다(구현 시 / 리뷰 시) — 서브에이전트가 없는
하네스에서도 읽힌다.

**대가**: 이식 블록이 12,964B → 13,522B (**+558B ≈ +139 tok, +4.3%**). 3개 하네스
형태 중 3개에서 무동작이던 규율이 동작하게 되는 값이다.

**남은 한계(적어 둔다)**: 훅 없는 하네스가 `feedback_ledger.py` **경로를 스스로 찾아야**
한다. 하네스마다 플러그인 캐시 위치가 달라 룰에 경로를 박을 수 없다 — 못 찾으면
무동작(fail-open)이고 룰이 그렇게 말한다. 경로 발견을 계약으로 만드는 것은
`registry describe` 이음매가 닫힐 때 함께 다룬다.


## [3.13.0] — 2026-09-09

### Fixed — 규범 블록이 같은 룰을 두 번 실었다 (SSOT 위반, 매 export −840B)

`untrusted-text` 규범이 블록에 **두 번** 들어갔다: 헤더의 요약본(840B) + 원문(1,434B).
번호 항목 셋이 **한 글자도 다르지 않은** 중복이었다.

두 가지가 동시에 잘못됐다:

- **`rules/ssot.md` 위반** — 같은 규범이 두 곳에 있으면 한쪽만 고칠 때 조용히 갈린다
- **블록 자신의 정책과 모순** — 이 블록은 "원문 그대로 / 요약 금지"를 내걸고 있는데
  헤더에 요약본이 있었다

**요약본을 넣은 의도는 정당했다** — 그 룰 자신이 *"방어 프레이밍을 페이로드보다 먼저
선치하라"* 고 규정하므로 규범 묶음 안에서도 먼저 와야 한다. 그런데 룰이 파일명 순서로
실려 `untrusted-text` 가 **맨 뒤**에 놓였고, 그 순서를 못 고쳐서 요약본을 앞에 하나 더
둔 것이다.

**중복 대신 순서로 해결했다** — `untrusted-text` 를 정렬 키로 맨 앞에 올린다.
한 번만, 원문으로, 맨 앞에.

### 규범 블록 실측 (API 성 호출 레인의 토큰 예산 입력값)

소비 측이 "규범을 프롬프트에 실을 때 얼마인가"를 물어 실측했다. `--stdout` 기준:

| 구간 | 크기 | 비중 |
| --- | --- | --- |
| **전체** | **12,964B ≈ 3,241 tok** | 100% |
| 스캐폴딩(마커·헤더·워크플로·이식표·**한계표**) | 2,727B ≈ 681 tok | 21% |
| 규범 원문 8종 | 10,237B ≈ 2,559 tok | 79% |

**티어별 절단 플래그는 만들지 않는다.** 이식 대상이 core 7종 + conditional 1종인데
conditional 을 빼도 **8.1%** 밖에 안 준다 — 유지·테스트해야 하는 옵션 하나를 늘릴
값어치가 없다. 이번에 없앤 중복(6%)이 플래그 하나보다 컸다.

**스캐폴딩 절단(`--bare`)도 만들지 않는다.** 21% 로 크지만, 그 안의 "정직한 한계" 표는
*"다른 하네스에서 이 규범은 강제 장치가 아니라 규율 문서로 동작한다"* 를 말한다 —
훅이 아예 없는 API 성 호출 레인에서는 **더 중요한** 정보다. 지우면 모델이 집행이
있다고 오해한다.

그래서 레인 결정은 **티어가 아니라 전부/아무것도**다. 규범이 필요한 레인(코드 생성·결정
산출)에는 3,241 tok 을 싣고, 분류·라우팅 레인에는 싣지 않는다. 캐시 + sha 로 갱신한다.


### Fixed — `targets.json` 이 agy 의 `rules` 인식을 근거 없이 주장했다 (2026-09-09, 레포 로컬)

`plugins/` 무변경. Antigravity 타겟의 `recognizedDirs` 가 `["skills","rules"]` 였는데
**`rules` 는 사실이 아니다** `[confirmed: agy 1.1.27]`. 스크래치 플러그인에 `rules/` 를
두었을 때와 지웠을 때 `agy plugin validate` 출력이 **완전히 동일**했고, 그 도구가 세는
컴포넌트는 skills·agents·commands·mcpServers·hooks **다섯뿐**이다.

파급: **agy 로 가는 규범 경로는 플러그인이 아니라 진입점 파일뿐이다.** 그리고 agy 가
API 성 호출로 쓰이는 레인(세션이 아니라 함수 호출)에서는 진입점 파일조차 개념적으로
없으므로, 그 경우 규범은 **호출자가 프롬프트에 실어야 한다** —
`export_harness.py --stdout` 이 마커 없이 규범 블록만 표준출력으로 낸다.

에이전트 오집계는 1.1.20 → 1.1.27 에서 그대로다(카테고리 4개를 4로 세고 실제 32종 인식 0).

### 규범 도달을 실제로 관측할 수단이 없다 (한계 기록)

세 하네스가 **어느 진입점을 실제로 읽는지** 마커 프로브로 재려 했으나 **측정하지 못했다**:

| 하네스 | 결과 |
| --- | --- |
| agy 1.1.27 | **쿼터 소진** — "Individual quota reached, resets in 36h" |
| gemini-cli | API 400 (이 환경의 인증·설정 문제) |
| codex 0.153.4 | 응답 없음(장시간) |

**그래서 "규범을 이식했다"는 지금도 미검증이다.** 파일을 만들었고 sha256 으로 드리프트를
막고 있을 뿐, 그 파일을 하네스가 **실제로 읽는지는 관측한 적이 없다.** 소비 측 컨트롤
세션도 같은 상태임을 확인했다 `[confirmed: 관측 장치 부재]`. 없는 검증을 있다고 적지
않는다(`docs/conventions/warning-signal.md`) — 관측 장치는 별도 작업으로 남긴다.


## [3.12.1] — 2026-09-09

### Fixed — Codex 매니페스트의 `displayName` 이 구 제품명이었다

`packaging/targets.json` 의 `interface.displayName` 이 **`"Claude Code Kit"`** 이었고,
그대로 `.codex-plugin/plugin.json` 에 실려 나갔다 — **Codex 사용자에게 표시되는 이름**이다.

§20 이 못 잡은 이유: `previousNames` 에 하이픈 형태(`claude-code-kit`)·약칭(`CCK`·`cck`)만
있었고 **공백·타이틀케이스 형태(`Claude Code Kit`)가 없었다.** 개명 잔재는 정식 이름
그대로만 남는 것이 아니라 **표기 변형**으로도 남는다 — v3.9.0 에서 약칭·경로 이름을
넣으며 같은 교훈을 얻었는데 표기 변형 축을 빠뜨렸다.

`previousNames` 에 추가했다. 이제 넷을 본다: `claude-code-kit` · `Claude Code Kit` ·
`CCK` · `cck`.

> **왜 이게 게이트로만 잡히는가**: 사람이 읽어도 "Claude Code Kit" 은 자연스러운 문구라
> 눈에 안 걸린다. 실제로 v3.8.0 의 전수 정리에서도, v3.9.0 의 약칭 정리에서도 살아남았고,
> 사용자가 *"codex·agy 호환이 실제로 되느냐"* 고 물어 **생성물을 직접 열어 보고서야**
> 드러났다. 리터럴 목록 검사가 사람의 훑어보기보다 강한 이유다.


## [3.12.0] — 2026-09-09

**보이지 않던 상시 비용 축을 예산에 넣었다.** §16 은 "세션 주입 예산"을 표방하면서
한쪽 축만 재고 있었다 — `warning-signal.md` §검토 절차 5("이 검사의 대상 밖은
어디인가")가 가리키던 자리다.

### Removed — `facilitator-teams` 에이전트 (실행 불가능한 상태로 상시 비용만 냈다)

제거된 **Agent Teams 모드**(`spawnTeam()` 실험 경로)의 Lead 였다. 그 모드는 이 킷에
없는데 에이전트만 남아 **매 세션 470B** 를 쓰고 있었다 — 32종 중 **최대 항목**이었다.

이 킷이 이미 답을 적어 뒀다. `evals/policy.json` 의 분류가 등급 **C**, 사유가
*"spawnTeam() 의 Lead 로만 존재하며 살아있는 teammate 없이는 **단독 실행 자체가 불가**"*
였다. 실행할 수 없다고 기록된 에이전트가 모든 세션의 컨텍스트를 먹고 있었다.

함께 걷어낸 것: `multi-perspective-review` 스킬의 **Agent Teams 모드 절 전체**(1,638B).
`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`·`spawnTeam()`·모드 자동선택·Teams↔Subagent
폴백을 설명하고 있었다 — **없는 기능을 모델에게 시도하라고 지시하는 문서**다. 모드와
무관하게 유효한 토큰 한도 규율만 남겼다. 메타 에이전트 4종의 참조 문단도 제거했다.

에이전트 33 → **32종**. 문서 카운트 6곳(README·plugins/common/README·CLAUDE.md·site 2종)
동기화.

### Added — §16 에 두 번째 축: 에이전트 설명 예산 (8 KiB)

상시 비용의 출처가 둘인데 **한쪽만 재고 있었다**:

| 축 | 출처 | 줄이는 방법 | 현재 |
| --- | --- | --- | --- |
| 규범 + WORKFLOW | 이 킷의 SessionStart 훅 | core 티어 축약 / 티어 강등 | 9,986B ≤ 10,240B |
| **에이전트 설명** | **하네스**가 선택용으로 노출 | 에이전트 수 / description 길이 | **7,837B ≤ 8,192B** |

두 번째 축은 **`claude plugin details` 의 `Always-on` 추정에도 안 잡힌다** — 그 명령은
`agents/*.md` 만 세고 하위 디렉토리를 무시하는데(v3.11.x 에서 실측) 이 킷의 에이전트는
전부 `agents/{category}/` 에 있다. 도구가 못 세는 것을 우리가 대신 센다.

**축을 합치지 않았다.** 규범 축은 합산이 옳다 — 절을 파일 사이로 옮기는 것만으로
통과시키는 게이밍이 가능하기 때문이다(실측). 반면 에이전트 축은 재료도 줄이는 수단도
다르다. 합치면 **"규범을 깎아 에이전트를 늘리는" 교환이 조용히 통과**하는데, 그 둘은
교환 가능한 자원이 아니다.

**상한은 깎은 뒤에 정했다(D-46).** 죽은 에이전트를 걷어낸 **뒤** 7,837B 에서
8,192B(8 KiB)로 잡았다. 여유 355B 는 **평균 에이전트 1개분**이라 에이전트를 더할 때마다
"매 세션 이 비용을 낼 값어치가 있는가"를 묻게 된다. 규범 축의 여유율(4.0%)과 같은 압력이다.

### Fixed — §16 이 CI 에 없었다

판정이 `verify-done.sh` 안 **인라인**이라 "누가 로컬에서 게이트를 돌릴 때만" 발화했다.
§18 이 겪은 것과 같은 구멍이다. `scripts/check_injection_budget.py` 로 빼서
verify-done.sh 와 CI 가 **같은 스크립트**를 호출한다(F-023).

되돌려-FAIL 확인: description 을 부풀리니 초과를 잡고 **어느 에이전트가 큰지까지** 보고했다.


## [3.11.2] — 2026-09-09

### Changed — 드리프트 마커의 계약을 훅 본문에 명시

소비 측에서 질문이 왔다: §21 의 마커 판별이 **"2행 정확히"인가 "첫 N행 안 어디든"인가.**
자기 레포에 정본으로 들이면서 출처 주석 한 줄을 위에 끼워 마커가 3행이 됐기 때문이다.

**답: 위치 무관이다** — 고정 문자열 검색(`grep -F`)이라 파일 어디에 있어도 된다.
3행·10행·마지막 행에 두고 전부 실측했다 `[confirmed]`. 세 경우 다 "마커 없음" 분기로
빠지지 않고 내용 비교 단계까지 갔다.

**질문이 나왔다는 것 자체가 결함 신호다.** 마커의 계약이 코드에만 있고 훅 본문에 없었다.
"2행 고정"으로 오해한 채 출처 주석을 끼웠다면 **드리프트 감시가 조용히 꺼졌을** 것이고,
꺼졌다는 사실은 아무 데서도 드러나지 않는다. 그래서 계약 셋을 훅 본문에 적었다:

1. 판별은 **위치 무관**
2. 마커가 **없으면 대조 자체를 하지 않는다** — 지우면 감시가 조용히 꺼진다
3. 제품명을 넣지 않는다 — 개명 때 마커가 깨지면 대조가 멈춘다

그리고 **경계를 하나 더 적었다**: `verify-done.sh §21` 은 **레포 로컬 게이트라 배포되지
않는다.** 마커는 그 게이트 전용 장치가 아니라 **누구의 드리프트 가드든 쓸 수 있는 규약**
이다. 훅을 자기 레포 정본으로 들이는 쪽은 대조 기준을 **킷의 파일이 아니라 자기 레포의
정본**으로 잡아야 한다 — 출처 주석 한 줄만 더해도 바이트가 갈린다.

계약을 **테스트로도 고정했다**. 산문만 있으면 다음 사람이 위치 고정 판별로 바꿔도 아무것도
잡지 못한다.


## [3.11.1] — 2026-09-09

### Fixed — §21 이 opt-in git 훅을 안 보고 있었다 (`§검토 절차 5` 자기적용)

v3.11.0 이 `reference-transaction` 훅을 들이면서 소비자에게 **손으로 `cp` 하라**고
안내했다. 그건 바로 앞 릴리스에서 고친 **install-once/드리프트 문제 그 자체**다 —
복사한 뒤 킷이 훅을 고치면 소비자 쪽은 영원히 옛 판이고, 아무것도 그것을 알리지 않는다.
당시 CHANGELOG 에 "§21 은 이 훅을 감시하지 않는다"고 **한계로 적어만 뒀는데**,
적을 수 있으면 대개 덮을 수도 있다.

**§21 을 목록으로 바꿨다.** 새 킷 훅이 생기면 한 줄만 더한다 —
`warning-signal.md` §검토 절차 5("이 검사의 대상 밖은 어디인가", "대상이 아니라 제외를
나열한다")를 검사 자신에게 적용한 것이다.

**설치 여부의 의미가 훅마다 다르다는 점을 반영했다**:

| 훅 | 미설치일 때 | 왜 |
| --- | --- | --- |
| `pre-commit` | 노란 줄로 **알린다** | session-check 가 자동 설치한다 — 없으면 집행이 안 도는 것이다 |
| `reference-transaction` | **침묵**(정상으로 본다) | opt-in 이다 — 안 켠 것을 결함으로 보고하면 켜지 않은 모든 소비자에게 상시 참이 되어 그 경고가 죽는다 |

훅 소스에 중립 마커 `# kit-managed-hook` 을 넣었다. 마커가 없으면 소비자 소유로 보고
대조하지 않는다. **제품명을 넣지 않았다** — 개명 때 마커가 깨지면 대조가 조용히 멈춘다.
경로 이름에서 제품명을 뺀 것(v3.9.0)과 같은 이유다.


## [3.11.0] — 2026-09-09

### Added — 하네스 중립 집행의 첫 실증: `setup/git-hooks/reference-transaction`

**질문은 이랬다**: Claude Code 의 PreToolUse 로만 막던 규율을 하네스 무관하게 집행할
수단이 있는가. `git stash` 는 커밋을 만들지 않아 pre-commit 이 볼 순간이 없고, git
alias 는 builtin 을 가로채지 못한다. **답: `reference-transaction` 훅이 있다** —
모든 ref 갱신에 발화하므로 `refs/stash` 도 잡힌다(git 2.28+).

실측으로 확인한 것 `[confirmed]`:

| 항목 | 결과 |
| --- | --- |
| bare `git stash` | **차단** (`fatal: ref updates aborted by hook`) |
| `git stash push -u -m "tag"` | 통과 |
| 차단 시 작업트리 | **완전 보존** — 수정·untracked 파일 그대로, stash 0개 |
| `pop`/`drop` (삭제 방향) | 막지 않음 |

**판정을 문구가 아니라 데이터로 한다.** bare stash 는 제목을 `WIP on <branch>:
<HEAD 한 줄>` 로 자동 생성하는데, `"WIP on"` 접두어로 판정하면 **로케일 번역에 깨질
수 있고 그 방향이 "조용히 통과"**다 — 가드가 죽는 쪽이다. 그래서 번역되지 않는 부분,
**제목이 HEAD 의 `%h %s` 로 끝나는가**로 판정한다. 경계 사례(`-m` 에 HEAD 한 줄을
그대로 쓰는 경우)는 **차단 방향으로 실패**하므로 안전하다.

> 로케일 독립성은 **직접 실측하지 못했다** — 이 환경의 git 빌드에 번역 카탈로그가
> 없어 `ko_KR` 에서도 영어가 나왔다. 그래서 "문구가 번역되지 않는다"에 기대지 않고
> 애초에 문구를 안 보는 설계를 골랐다. 검증할 수 없는 전제 위에 가드를 세우지 않는다.

회귀 테스트 5종 + 되돌려-FAIL 확인(무동작 훅으로 바꾸면 3종이 실패).
**opt-in 이다** — `hooks.json` 에 없고 문서화된 복사 한 줄로 켠다.


### Added — §21: 설치된 훅이 repo 정본과 같은가 (2026-09-09, 레포 로컬)

`plugins/` 무변경. `scripts/verify-done.sh` 만.

**이 킷의 대표 결함 클래스를 게이트로 내렸다** — *"커밋·테스트·문서를 다 갖춘 가드가
설치본에 없어 집행이 0회"*. v3.7.0 이 그것을 밟았다(`.private-names` 차단이 소스에만
있고 어느 저장소에도 설치되지 않은 채 "활성"으로 보고). v3.8.0 이 원인(install-once)을
고쳤지만, **고친 것과 다음번에 같은 형태가 안 지나가는 것은 다른 문제다.**

**경고이지 오류가 아니다** — §3b·§19 와 같은 비대칭. 훅 소스를 고치는 중에는 repo 가
설치본보다 앞선 것이 정상이고, red 로 두면 훅 작업 내내 발화해 죽은 경고가 된다
(`warning-signal.md` §검토 절차 1).

검사 조건 한 문장: **설치된 pre-commit 이 존재하고 킷 마커를 갖고 있는데 repo 정본과
내용이 다르면 노란 줄.** 마커가 없으면 소비자 소유이므로 대조를 생략한다.

세 상태를 전부 실측했다 `[confirmed]` — 초록 **도달 가능**(session-check 가 갱신한 뒤),
드리프트 시 노랑(되돌려-FAIL), 사용자 훅이면 침묵. 초록이 도달 불가능한 경고는 그 자체로
죽은 경고이므로 이 확인이 검사의 일부다.

로컬 전용이다. CI 에는 `~/.claude` 도 설치된 훅도 없다 — 없는 것을 검사한다고 주장하지
않는다.


## [3.10.0] — 2026-09-09

**진입점이 하나가 아니다.** 규범은 하네스 중립인데 내보내는 파일은 `AGENTS.md` 하나뿐이라,
`GEMINI.md` 를 읽는 하네스는 규율 밖에서 돌고 있었다.

### Added — 다중 진입점 export (`AGENTS.md` · `GEMINI.md`)

하네스마다 **읽는 파일 이름이 다르다**: Codex·OpenCode·Copilot·Cursor 는 `AGENTS.md`,
Gemini CLI 계열은 `GEMINI.md`. **내용은 같다** — 블록도 sha 도 하나이고 파일만 여럿이다.

- `ENTRYPOINTS` 상수가 목록의 SSOT. `--entrypoints a.md,b.md` 로 덮어쓴다
- 전문(preamble)의 H1 에서 파일 이름을 뺐다(`# Agent instructions`) — 넣으면 파일마다
  전문이 갈리고, 전문이 sha 에 들어가므로 **진입점마다 sha 가 달라진다.**
  하나의 블록·하나의 sha·여러 파일이 이 설계의 요점이다
- `--check` 는 **첫 실패에서 멈추지 않는다.** 멈추면 "하나만 낡음"과 "전부 낡음"을
  구별할 수 없어 사람이 재실행을 두 번 하게 된다
- §11 게이트가 그대로 전 진입점을 덮는다 — **부재도 red 로 잡는다**(실측 확인).
  새 게이트를 만들지 않았다

**목록은 정책 파일이 아니라 모듈 상수다.** 소비자의 플러그인 캐시에는 `packaging/` 이
없다 — 훅은 자기가 설치된 곳에서 자족해야 한다(consumer-first).

**`CLAUDE.md` 는 의도적으로 뺐다.** Claude Code 는 SessionStart 훅이 규범을 직접
주입하므로 파일로 또 실으면 같은 규범이 두 번 들어간다. 훅이 없는 하네스만 파일이 필요하다.

### 회귀 테스트 3종

전 진입점 동일 블록 · `--check` 가 전부를 보고 · `--entrypoints` 덮어쓰기.

### 알려진 한계 (탐지하지 않는 것은 탐지한다고 적지 않는다)

§15 크기 예산은 **`AGENTS.md` 전용으로 남긴다.** 그 상한의 근거는 Codex 의
`project_doc_max_bytes`(32 KiB 병합 총량, 초과 시 조용히 잘림)라는 **실측된 값**이다.
Gemini 계열의 대응 상한은 실측하지 않았으므로 숫자를 지어내지 않는다 —
`docs/conventions/warning-signal.md` 의 "탐지할 수 없는 것은 탐지할 수 없다고 적는다".


## [3.9.0] — 2026-09-09

마지막 개명 잔재였던 **런타임 경로와 마커 토큰**을 제품명과 무관한 이름으로 옮겼다.
§20 게이트에 소문자 경로 이름을 추가하자 드러난 것이고, 게이트가 제 일을 한 사례다.

### Changed — 자식 마커·레지스트리 경로: `<gitdir>/cck/` → `<gitdir>/kit/`

**제품명을 경로에 박은 것이 애초 결함이다.** 이 경로는 내부 경로가 아니라 **프로토콜
경로**다 — `rules/child-marker.md`(규범)·`skills/child-session`(쓰는 쪽)·
`hooks/examples/child-git-guard.py`(읽는 쪽)·`feedback_ledger.py`(레지스트리 포인터)·
`scripts/work.sh`(W-ID claim 레지스트리)가 같은 이름을 참조한다. 제품명이 들어가 있으면
**개명할 때마다 살아있는 마커가 고아가 된다.** 그래서 다음 개명에 깨지지 않는 중립
이름을 골랐다.

이 저장소에 살아있는 마커는 **0건**이었고(`find .git -name cck` → 없음), 외부 소비자도
없음을 확인한 뒤 옮겼다 `[confirmed]`.

### Changed — AGENTS.md 마커 토큰: `cck:`/`cck2:` → `kit:`/`kit2:` (**이행 경로 포함**)

소비자의 `AGENTS.md` 에는 이미 구 토큰 블록이 들어 있다. 새 토큰만 인식하면 그 블록이
**고아로 남은 채** 새 블록이 덧붙어 한 파일에 규범 블록이 둘이 된다. 그래서:

- **읽기**는 구·신 토큰을 **둘 다** 인식한다 (`(?:cck|kit):`)
- **쓰기**는 새 토큰으로만 내보낸다
- 결과적으로 다음 export 가 **제자리에서 교체**한다 — 회귀 테스트로 고정했다
  (블록 1개 · 구 토큰 0건 · 마커 밖 사용자 콘텐츠 불가침)
- 자기 손상 가드도 구·신 토큰을 둘 다 본다 — 구 토큰이 룰 본문에 들어와도 같은 사고다

그 전까지 `--check` 는 드리프트로 red 를 내는데 **그것이 옳은 신호다**(재생성하라는 뜻).

### Added — §20 에 줄 단위 예외 `old-name-ok`

구 토큰을 **정당하게** 담는 줄이 생겼다(이행 경로). 파일 단위 제외로 처리하면 그 파일의
**미래 잔재까지 영영 안 잡힌다** — `warning-signal.md` §검토 절차 5 가 경고하는 형태
그대로다. 그래서 그 **줄에만** `old-name-ok` 를 적고 나머지는 계속 검사한다. 파일 단위
제외는 역사 기록(`docs/`·CHANGELOG)에만 쓴다.

되돌려-FAIL 확인: 같은 파일에 표기 없는 새 잔재를 넣으니 줄 번호와 함께 잡혔다.

### Fixed — 약칭·경로 이름까지 §20 범위에 (`previousNames`)

`previousNames` 가 이제 정식 이름·약칭·경로 이름 셋을 담는다. 이번에 드러난 것:

- `\bCCK\b` 정규식은 **한글 조사가 붙은 `CCK의` 를 놓친다** — 그 형태로 4건이 더 있었다.
  §20 이 리터럴 부분문자열 방식인 것이 단어 경계 방식보다 강하다는 실증이다
- `scripts/work.sh` 의 상태 디렉토리 변수가 `CCK_STATE_DIR` 였다 → `KIT_STATE_DIR`
- `scripts/check_registry_describe.py` 의 산문 11곳이 제품을 구 이름으로 지칭했다


### 개명 잔재 — 약칭 'CCK' 10건, 그중 4건은 단어 경계 검사로는 안 잡혔다 (2026-09-09)

`plugins/` 변경(산문 주석·독스트링만, 동작 무변경). 방금 넣은 §검토 절차 5("인스턴스를
고칠 때 클래스를 묻는다")를 §20 자신에게 적용한 결과다 — 개명 잔재는 정식 이름만이
아니라 **약칭**으로도 남는다.

`previousNames` 에 `CCK` 를 추가했다. 실측으로 드러난 것:

- `\bCCK\b` 정규식은 **한글 조사가 붙은 `CCK의` 를 놓친다** — 그 형태로 4건이 더 있었다.
  §20 이 리터럴 부분문자열 방식인 것이 단어 경계 방식보다 강하다는 실증이다.
- `scripts/work.sh` 의 **상태 디렉토리 변수**가 `CCK_STATE_DIR`/`cck_state_dir` 였다 —
  내부 식별자이므로 `KIT_STATE_DIR`/`kit_state_dir` 로 바꿨다.

**온디스크 경로 `$(git-common-dir)/cck` 는 바꾸지 않았다.** 이것은 내부 경로가 아니라
**프로토콜 경로**다: `rules/child-marker.md`·`skills/child-session`·
`hooks/examples/child-git-guard.py`·`feedback_ledger.py` 의 레지스트리 포인터가 같은
이름을 규범으로 참조하고, 외부 오케스트레이터의 registry `describe` 이음매도 이 경로를
읽는다. 옮기려면 소비자와 함께 옮겨야 하므로 **조율 안건으로 남긴다** — 살아있는 마커를
고아로 만들지 않는다. `previousNames` 가 대소문자를 구분하므로 소문자 `cck` 는 검사에
걸리지 않고, 그것이 의도다(사유는 `packaging/name-targets.json` 에 기록).

### `claude plugin details` 가 중첩 에이전트를 세지 않는다 — 원인 확정 (2026-09-09)

`plugins/` 무변경. 열려 있던 `[unresolved]` 를 닫았다.

**원인**: `plugin details` 는 `agents/*.md` 만 세고 **하위 디렉토리를 무시한다.**
스크래치 플러그인에 `agents/flat-one.md` 와 `agents/sub/nested-one.md` 를 동시에 두고
실행하니 `Agents (1) flat-one` 만 나왔다 `[confirmed]`. 대조군도 일치한다 —
`code-simplifier` 는 `agents/code-simplifier.md` 로 **평평**해서 `Agents (1)` 을 낸다.
이 킷의 33종은 전부 `agents/{category}/` 라 통째로 안 보인다.

**영향**: `Always-on ~1,386 tok` 추정에 **에이전트 description 이 빠져 있다** —
실측 7,844B ≈ 1,961 tok(frontmatter 전체는 14,092B ≈ 3,523 tok). §16 이 재는 축
(core 규범 + WORKFLOW, 9,986B/10,240B) **밖에 그만한 상시 비용이 또 있다.**

**평탄화하지 않는다.** 에이전트 호출 id 에 카테고리가 들어가므로(`<플러그인>:dev:fix-bugs`)
평탄화는 33종의 id 를 바꾸는 파괴적 변경이고, 얻는 것은 CLI 리포트 정확도뿐이다.
도구가 못 세는 것을 우리가 대신 세는 쪽이 맞다 — §16 예산 재설계에서 이 축을 다룬다.

### 경고·검사 검토 절차에 두 질문 추가 (2026-09-09, 레포 로컬)

`plugins/` 무변경. `docs/conventions/warning-signal.md` 에 §검토 절차 5·6 을 넣었다.
v3.8.0 에서 잡은 두 결함이 **같은 뿌리**였다 — 만든 사람이 자기가 만든 것의 경계를
묻지 않았다.

- **5. 이 검사의 대상 밖은 어디인가.** 나열-대상 검사는 목록 밖을 결코 red 로 만들지
  못한다. 인스턴스를 고칠 때 클래스를 묻고, 가능하면 **대상이 아니라 제외를 나열**한다.
  v3.3.0 이 `site/hugo.toml` 하나만 목록에 추가하고 끝낸 결과 `setup.sh` 가 전임
  플러그인을 설치하는 상태가 v3.0.0~v3.7.0 내내 유지됐다.
- **6. 이 출력은 어디까지 가는가.** 검사의 실패 메시지가 보호 대상 자체를 인쇄하면
  그 검사의 전제가 무너진다. 훅 출력은 트랜스크립트·CI 로그로 이동한다.

두 질문 다 §검토 절차 4("이 검사가 도는 조건을 한 문장으로 쓸 수 있는가")의 이웃이다 —
4는 *언제 도는가*, 5는 *무엇을 보는가*, 6은 *무엇을 뱉는가*.


## [3.8.0] — 2026-09-09

전임 킷에서 넘어온 **개명 잔재를 살아있는 표면에서 전부 걷어내고**, 그것이 다시 실리지
않게 게이트를 걸었다. 그 과정에서 훅 설치가 영구 동결되는 결함을 찾아 고쳤다.

### Fixed — 훅이 한 번 설치되면 영원히 갱신되지 않았다 (`setup/session-check.py`)

`not hook_dst.exists()` 조건이라 **훅이 없을 때만** 설치했다. 그래서 최초 설치 시점 판이
영구 동결되고, 이후 릴리스에서 추가된 검사가 기존 사용자에게 **영원히 도달하지 않았다.**

실측으로 드러난 경로: v3.7.0 이 *"비공개 이름 가드 활성화"* 로 보고했으나, 그 검사는
`setup/pre-commit` 소스에만 있었고 **어느 저장소에도 설치되지 않았다**(`private-names`
문자열 출현 — 소스 8회 / 설치본 0회, 두 클론 모두). 배포된 것과 실행되는 것이 갈리는
이 킷의 대표 결함 클래스가 설치 시점에서 재현된 것이다.

**수정**: 킷이 심은 훅(마커 `# Auto-installed by session-check.py` 보유)만 내용이 다를 때
갱신한다. 마커가 없으면 **사용자 소유 훅**이므로 손대지 않고, 읽을 수 없으면 판정 불가로
보고 역시 손대지 않는다. 갱신하면 stderr 로 알린다 — 사용자 저장소의 실행 파일이 바뀐
사건을 조용히 처리하지 않는다. 회귀 테스트 4종(설치·갱신·사용자 훅 불가침·최신이면
무동작)을 붙였고, 구 동작으로 되돌려 갱신 테스트만 실패하는 것을 확인했다.

### Fixed — 개명 잔재 3건이 **기능 결함**이었다

| 위치 | 증상 |
| --- | --- |
| `setup.sh` | `claude plugin install <구 이름>@<구 이름>` — **설치 스크립트가 전임 플러그인을 설치했다** |
| `skills/harness-export` | 캐시 fallback glob 이 구 이름 디렉토리를 찾아 영영 매치되지 않음 |
| `skills/plan-task` (checklist 폴백) | 같은 형태 |

그 밖에 사용자 가시 문자열도 구 이름이었다: `session-check` 의 stderr 프리픽스 3곳(이제
매니페스트에서 파생 — D-3), 스킬 설명·헤더, 사이트 브랜드·푸터·URL, 테스트 픽스처 경로.

### Added — §20 게이트: 살아있는 표면에 구 이름 0건 (`scripts/check_old_names.py`)

§18(이름 SSOT 파생)은 `files`/`directories` 에 나열된 **산문 문서만** 본다. `plugins/`·
`site/`·`setup.sh` 는 대상이 아니었고, 그 구멍으로 위 결함이 전부 통과했다 — "검사 대상이
아닌 것은 결코 red 가 되지 않는다"(D-23)의 실측 사례다.

검사 조건 한 문장: **`oldNameScanExclude` 에 없는 git-tracked 파일에 `previousNames`
문자열이 하나라도 있으면 fail.** 분기가 없어 항상 돈다. 제외는 구 이름이 사실로서
등장해야 하는 곳뿐이다 — 역사 기록(`docs/`·`CHANGELOG.md`)과 정책 파일 자신.
구 이름은 매직 리터럴이 아니라 정책에서 읽는다(F-022). `verify-done.sh §20` 과 CI 가
**같은 스크립트**를 호출한다(F-023). 되돌려-FAIL 확인 완료.

### Security — 가드의 실패 메시지가 자기가 막던 이름을 그대로 찍었다 (`setup/pre-commit`)

`.private-names` 검사가 위반을 알릴 때 **매치된 이름을 원문 그대로** 출력했다. 로컬
터미널만 생각하면 친절한 메시지지만, 훅 출력은 거기 머물지 않는다 — 에이전트
트랜스크립트·CI 로그·이슈 첨부로 옮겨 다닌다. **이 배치의 되돌려-FAIL 검증 중에 실제로
대화 로그에 실렸다.** 목록을 커밋하지 않는다는 이 설계의 전제가 출력 한 줄로 무너진다.

**수정**: 첫 글자와 길이만 남긴다(`h…(5자) → doc.md`). 소유자는 자기 목록을 알고 있으므로
어느 항목인지 식별에는 충분하고, 로그로 새어도 이름이 복원되지 않는다. 차단 동작은 그대로다.

### Added — 위임 계약: 사실에는 등급을 붙여 보낸다 (`rules/delegation-contract.md`)

보고·인계에 실린 사실은 등급(`[confirmed]` / 소스 기준 / 미확인)과 함께 보내고, 등급 없는
단정 중 **자기 행동을 바꾸는 것**은 받는 쪽이 확인한다.

실측 근거가 바로 위 훅 결함이다. 한 세션이 가드를 임시 레포에 손으로 복사해 검증하고
*"활성"* 으로 보고했고(= 소스 기준을 confirmed 로 승격), 받은 세션이 실물 확인 없이
접수했다. 격리 픽스처 통과가 세션 경계를 넘으며 조용히 등급이 올라가는 형태다 — 등급을
같이 보냈으면 받는 쪽이 그 자리에서 한 줄 grep 으로 끝냈을 일이다.

### Changed — git 히스토리를 단일 커밋으로 재시작

전임 킷과 공유하던 300 커밋·46 태그를 정리하고 v3.8.0 트리 하나로 다시 시작했다.
이로써 히스토리에만 남아 있던 **비공개 프로젝트 이름 6 커밋**도 함께 사라진다(현재
트리·배포 표면은 이미 0건이었다). 카탈로그 pin 이 걸린 항목이 없어(미등재) 외부 파급이
없는 시점이었다.

**지식은 파일에 있다.** 과거 릴리스 기록은 `docs/CHANGELOG-archive.md` 로 옮겼고, 설계
근거는 `docs/specs/`·`docs/conventions/` 에 그대로 있다. 이 킷이 커밋 메시지가 아니라
추적되는 파일에 근거를 적어 온 관례 덕분에 재시작 비용이 낮았다.

### Changed — README·사이트에서 전임 킷 안내 제거

마이그레이션 절을 걷어내되, **킷과 무관한 운영 사실**은 남겼다 — 플러그인은 user scope 라
설치·갱신·제거가 그 머신의 **모든 세션**에 영향을 주고, 이름이 다른 두 플러그인이 같은
스킬을 실으면 dedup 키가 `<플러그인 이름>:<스킬 이름>` 이라 **경고 없이 두 번 등록된다**
(실측: `docs/specs/2026-09-07-rename-probe.md`).

### Security — `.private-names` 가드가 **설치된 적이 없다** (2026-09-09, plugins/ 무변경)

`plugins/` 무변경. 문서만. v3.7.0 이 *"비공개 이름 가드 활성화"* 라고 보고했으나 **거짓
이었다** — 검사는 소스에만 있고 어느 저장소에서도 동작하지 않는다.

**실측** (`private-names` 문자열 출현 횟수):

| 위치 | 크기 | 출현 |
| --- | --- | --- |
| `plugins/common/setup/pre-commit` (소스) | 6,263B | **8** |
| 이 레포 클론 `.git/hooks/pre-commit` | 2,222B | **0** |
| 전임 레포 클론 `.git/hooks/pre-commit` | 2,864B | **0** |
| 플러그인 캐시 `setup/pre-commit` | 2,864B | **0** |

설치된 훅이 실제로 하는 일은 ruff check 하나다. 해당 문자열이 0회 등장하는 스크립트는
그 목록을 읽을 수 없다 — 되돌려-FAIL 없이 정적으로 결론난다.

**원인**: `setup/session-check.py` 가 `not hook_dst.is_symlink() and not hook_dst.exists()`
조건에서만 훅을 설치한다. **없을 때만 설치하고 갱신 경로가 아예 없다.** 훅은 최초 설치
시점 판에서 동결되고, 설치된 플러그인 자체도 옛 버전이면 새 소스는 애초에 도달하지 않는다.
결과적으로 이 가드는 **만들어진 이래 한 번도 활성이었던 적이 없다.**

**소비자 파급이 본체다.** 킷을 일찍 설치한 사용자는 pre-commit 이 그 시점 판에 영구
동결된다 — 훅을 고쳐도 기존 사용자에게 가지 않는다. CLAUDE.md 의 north-star("설치한
사용자 환경에서 동작하는가")에 정면으로 걸리고, 이 레포가 이미 아는 결함 클래스
*"편집이 현재 세션에 반영되지 않는다"* 의 **설치 시점 변종**이다.

**이번에 한 것은 문서 정정뿐이다.** `README.md` 에 조건부 서술 + 확인 명령
(`grep -c private-names "$(git rev-parse --git-path hooks)/pre-commit"`) + 갱신 안 함이라는
사실을 적었다. 갱신 안 함은 **코드 밖 어디에도 문서화돼 있지 않았다** —
`warning-signal.md` 의 *"탐지할 수 없는 것은 탐지할 수 없다고 적는다"* 와 같은 계열이라
정책 결정과 분리해 먼저 적는다.

**미결(정책 결정 필요)**: `session-check.py` 의 install-once 를 어떻게 할 것인가 —
①버전·해시 대조 후 갱신(소비자가 손댄 훅도 덮음) ②킷이 심은 마커 줄이 있을 때만 갱신
(손댄 훅 존중) ③갱신하지 않고 낡았을 때 경고만. 사용자 파일을 덮는 행위라 결정 전까지
구현하지 않는다.

**함께 내려간 것**: *"비공개 이름 재유입이 가드로 막힌다"* 는 주장은 근거를 잃었다.
현재 트리·배포 표면 0건은 유지되지만 그 이유는 기계 보장이 아니라 **상태 관찰**이다.
히스토리 재작성이 급하지 않다는 결론 자체는 유지되나 근거 등급이 내려간다.


### Security — 비공개 프로젝트 이름이 현재 트리에 있었다 (2026-09-08, plugins/ 무변경)

`plugins/` 무변경. 문서·스캐너 설정만. 전임 킷과 히스토리를 공유하므로 **같은 결함이
양쪽에 있었다** — 양쪽 다 고쳤다.

**발견**: 이번 달 설계 문서 3곳의 권한 예시가 `Bash(<실제 비공개 프로젝트명>:*)` 형태였다.
중립 자리표시자로 치환 — 현재 트리 0건.

**gitleaks 가 이것을 놓쳤다.** 룰 정규식이 `_(quant|optimizer|ops)` **접미사만** 봐서,
접미사 없이 쓰인 이름은 하나도 걸리지 않는다. 히스토리 전수로 정밀도도 실측했다 —
매치 24건 중 참 양성 **1건(4%)**, 나머지는 `total_*`·`git_*`·`write_*` 꼴의 일상
식별자. **잡아야 할 것은 놓치고, 안 잡아도 될 것만 잡는** 두 방향 실패였다.

**조치**: `_ops` 제거로 오탐 제거(37 → 23건, 현재 트리 0건). 그리고 **패턴으로는 임의의
비공개 이름을 탐지할 수 없다**는 한계를 `.gitleaks.toml` 주석에 명시했다 — 이름을 알아야
잡히고, 그 이름을 공개 설정 파일에 적으면 그것이 곧 유출이다. 없는 보호를 있다고 믿게
하지 않는다(`docs/conventions/warning-signal.md`). 기계적 방어가 필요하면 이름 목록을
**gitignore 된 로컬 파일**에 두고 `setup/pre-commit` 이 읽는 형태가 맞다 — 미구현.

> **히스토리는 고치지 않았다.** 재작성은 모든 SHA 를 바꾸므로 되돌릴 수 없고 외부에
> 영향이 있다(전임 레포의 경우 카탈로그 pin 무효화). 저장소 소유자 판단 영역이다.

### 카탈로그 실태 전수 조사 + 등재 절차 변경 반영 (2026-09-08, 레포 로컬)

`plugins/` 무변경. 조사 결과를 문서에 근거와 함께 박고, 실제로 바뀐 등재 절차를 반영했다.

**신설**: `docs/research/2026-09-08-plugin-directory-status.md` — 사실 3분류 태그를 붙인
전수 조사와 **재현 명령**. 결론만 남기면 다음 사람이 근거를 다시 만들어야 한다.

**정지 범위를 실측했다** `[researched: GitHub API, n=60 무작위 표본]`. 직전 릴리스는
*"모든 항목이 똑같이 멈춰 있다"* 를 **추론**으로 적었다 — 표본으로 확인했다:

- 업스트림이 2026-08-14 이후 움직인 항목 **11건 중 bump 0건**
  (`tavily` 3개월·`email-assistant` 5개월 뒤처짐)
- 신규 등재도 정지 — 파이프라인 일괄 등재는 **8/07**, 마지막 등재는 8/21(기여자 PR 수동 머지)
- `Add referodesign` PR(#2355)이 **8/11부터 열린 채**, 레포 전체 커밋 8/24 이후 0건
- **표본의 "핀=HEAD 44건" 은 정상 작동의 증거가 아니다** — 업스트림 자체가 휴면인
  항목들이라 따라갈 것이 없어서 최신인 것이다. 이 구분을 하지 않으면 표본이 정반대로 읽힌다

**자매 카탈로그 대조로 범위가 좁혀졌다**: `claude-plugins-official`·
`knowledge-work-plugins` 는 2026-09-04 에도 bump 를 머지했다. **조직 전체 중단이 아니라
community 카탈로그만** 멈춘 것이다. 왜인지는 `[unresolved]` 로 남긴다.

### Changed — 제출 폼이 둘로 갈렸다 `[researched: code.claude.com/docs/en/plugins]`

| 경로 | 자격 |
| --- | --- |
| `platform.claude.com/plugins/submit` (Console) | **조직에 속하지 않은 개인 저자** ← 우리 경우 |
| `claude.ai/admin-settings/directory/submissions/plugins/new` | Team/Enterprise 조직 + 디렉토리 관리 권한 |

우리 문서는 Console 만 알고 있었다. 개인 저자에게는 그게 맞아 **결과적으로 틀리진
않았지만**, 자격 조건이 없어 Team/Enterprise 사용자가 이 문서를 따르면 잘못된 경로를 쓴다.

### Confirmed — §19 게이트는 추론이 아니라 문서화된 요구사항이었다

공식 문서: *"Run `claude plugin validate ./your-plugin` before you submit. **The review
pipeline runs the same check on every submission.** Warnings don't fail validation; add
`--strict` to treat them as errors."*

v3.6.0 에서 추론으로 세운 근거가 문서에 명시돼 있었다. 경고가 실패가 아니라는 점도
확인됐으므로 **`--strict` 는 상류보다 엄격한 우리 선택**이지 요구사항이 아니다 —
그대로 유지한다.

### 부수 발견 — `claude plugin details` 의 always-on 추정이 에이전트를 세지 않는다

`claude plugin details` 가 우리 플러그인을 **`Agents (0)`** 으로 보고한다(실제 33종).
로드는 정상이다(`kit:dev:explore-codebase` 로 호출 가능, `validate agents/` 통과) —
**집계만 0** 이다. 따라서 보고된 `Always-on: ~1,518 tok` 에 에이전트 설명이 빠져 있다:
33종 `description` 합계 **7,745B ≈ 1,936 tok** 으로, 보고된 always-on 전체보다 크다.

**함의**: §16 주입 예산(10,240B)은 core 규범 + WORKFLOW 만 센다. **비슷한 크기의 축이
예산 밖에 있다.** 중첩 레이아웃이 집계 0 의 원인인지는 `[unresolved]` — 평평한 레이아웃
대조 실험을 아직 하지 않았다. 예산 재설계 시 다룬다.

### 카탈로그 전파 서술을 실측으로 정정 (2026-09-08, 레포 로컬)

`CLAUDE.md` 와 `docs/marketplace-submission.md` 가 *"pin 은 자동 전진하고 nightly
동기화라 하루면 전파된다"* 고 단언하고 있었다. 2026-07 관측이고 **지금 실측과 어긋난다.**

전임 킷 `claude-code-kit` 항목 기준 실측: 마지막 bump 가 **2026-08-09**(v2.12.3)이고
그 뒤 2.13.0~2.20.0 이 반영되지 않았다(164 커밋). `marketplace.json` 커밋 300개 중 그
항목 bump 는 **1건**뿐이며, 카탈로그 미러 레포는 **2026-08-24 이후 커밋이 없다.**
그런데 카탈로그 README 는 여전히 *"synced nightly"* 라고 적혀 있다.

8/9~8/24 구간엔 다른 항목은 bump 되고 있었으므로 **그 항목만 누락된 구간**이 있고,
8/24 이후로는 미러 전체가 멈췄다. **원인은 레포 밖에서 판정할 수 없다.**

### Fixed — `CLAUDE.md` 설치 블록이 없는 경로를 안내하고 있었다

`hiway-kit` 은 카탈로그 **미등재**인데 설치 예시 첫 줄이
`/plugin install hiway-kit@claude-community` 였다. 제거하고 미등재 사실을 명시했다.
v3.3.0 에서 README 의 같은 결함을 고쳤는데 `CLAUDE.md` 는 놓쳤다 — **같은 주장이 여러
표면에 복제돼 있으면 한 곳만 고치고 끝났다고 믿게 된다.**

### 부수 — 이름 파생 게이트가 자기 역할을 했다

이번 편집으로 `CLAUDE.md` 가 전임 킷 이름을 **정당하게** 부르게 되자 §18 이 즉시 red 를
냈다. `--write` 를 돌렸다면 그 이름이 치환돼 **실측의 대상이 바뀌고 서술이 거짓이 됐을
것이다.** `previousNameAllowlist` 에 사유와 함께 등재했다(2/16 대상).

v3.3.0 에서 허용목록을 만들 때의 판단 — *"마이그레이션 안내는 구 이름을 불러야 한다"* —
이 예상하지 않은 두 번째 사례로 확인됐다. 다만 **허용된 파일 안의 진짜 잔재는 여전히
탐지되지 않는다**는 한계도 그대로다.

### 검사가 도는 조건을 한 문장으로 쓴다 (2026-09-08, 레포 로컬)

`plugins/` 무변경이라 소비자 동작이 바뀌지 않는다. 캐시 키를 움직일 이유가 없다.

**규율 신설** — `docs/conventions/warning-signal.md` §검토 절차에 4번째 항목.

> **이 검사가 도는 조건을 한 문장으로 쓸 수 있는가. 쓸 수 없으면 안 도는 것이다.**

상시 참인 경고(1~3번)의 **거울상**이다. 그건 항상 발화해서 죽고, 이건 한 번도 발화하지
않아서 죽는다. 그리고 이쪽이 더 안 보인다 — 코드도 호출부도 있고 커버리지도 초록이다
(그 코드는 *다른* 조건에서 실제로 실행되니까). 없는 것은 grep 이 찾아 주지만 **도달
경로만 없는 것**은 찾아 주지 않는다.

실측 `[confirmed: n=2]`: 이 레포의 `derive-name.py` 잔존 검사(v3.3.0 에서 수정) ·
외부 세션의 알림 함수(예외를 삼키고 `bool` 반환 → 예외 경로 도달 불가).

**규율을 우리 게이트에 즉시 적용했고, 두 건이 나왔다.**

### Fixed — CI 가 이름 파생 게이트(§18)를 돌린 적이 없다

CI 에는 드리프트 게이트가 넷 있어야 하는데 셋뿐이었다 — AGENTS.md(§11)·타겟
매니페스트(§14)·문서 카운트(§6)·eval 커버리지(§13) 는 있고 **이름 파생(§18)만 없었다.**
발화 조건이 *"누가 로컬에서 `verify-done.sh` 를 돌릴 때만"* 이었다는 뜻이다 — 개명 PR 이
파생을 안 돌리고도 CI green 으로 통과할 수 있었다. 스텝을 추가했다(로컬과 동일 스크립트).

### Added — `check_registry_describe.py` 가 게이트에 물려 있지 않다는 사실을 본문에 명시

전수 대조 결과 이 프로브는 `verify-done.sh` 도 CI 도 부르지 않는다. **의도된 것이다** —
발화 조건이 *"컨트롤 프로젝트가 실제로 `describe` 를 내놓았을 때 사람이 지목해 부른다"*
인데 그 실물이 아직 없다(설계 SSOT §20.2). 대조할 것이 없는데 게이트에 물리면 "검사
대상 0개"를 green 으로 보고하게 되고, **그건 정합이 아니라 손상이다.**

문제는 그 사실이 **어디에도 적혀 있지 않았다**는 것이다 — 스크립트만 보면 게이트에
물려 있다고 오해한다. 독스트링에 발화 조건과 그 근거를 적었다. 없는 보호를 있다고
믿게 하지 않는다.

> 같은 대조에서 `work.sh`·`bump-version.sh`·`feedback.sh`·`checklist.sh`·`eval-forge.py`
> 도 게이트 밖이지만 **이들은 사람·스킬이 부르는 CLI 이지 검사가 아니다** — 결함이 아니다.



W-024 배치. **버전을 올리지 않는다** — 변경이 `evals/`·`scripts/`·`docs/` 로 전부 레포
로컬이고 `plugins/` 아래 배포물은 무변경이라 소비자 동작 변경이 없다. 플러그인 캐시 키를
움직일 이유가 없다(스펙 D-4).

### Fixed — eval 게이트가 자기 정책이 강제한다고 주장한 검사를 하고 있지 않았다

`evals/policy.json` 의 `_tier2Rationale` 은 *"tier2 는 경고 수준 커버리지로만 다룬다"* 고
적어 뒀지만, `scripts/check_eval_coverage.py` 에는 **문자열 `tier2` 가 한 번도 나오지
않았다** — 경고조차 구현돼 있지 않았다.

그 결과 `consensus-builder` 가 `tiers.tier2`(A등급)에 등재된 채 **시나리오 없이 조용히
통과**하고 있었다. `git log --all -- 'evals/scenarios/consensus-builder*'` 결과 0건 —
어느 커밋에도 존재한 적이 없다. 같은 파일의 회계 문장(*"티어1 13 + 티어2 A 16 + B 3 +
C 1 = 33종, 미분류 잔여 0"*)은 **거짓이었다**(실제 시나리오 28종).

게이트가 놓친 기전은 단순하다: 기존 검사 셋(시나리오⊆기준선, 기준선⊆시나리오, **티어1**
최소 보유) 중 어디에도 걸리지 않는다. 시나리오가 없으니 앞의 두 집합에 등장하지 않고,
티어1이 아니니 세 번째도 지나간다. **검사 대상이 아닌 것은 결코 red 가 되지 않는다.**

### Added — 커버리지 게이트에 검사 2종

| 검사 | 대상 | 판정 | 플래그 |
| --- | --- | --- | --- |
| `check_tier2` | `tiers.tier2`(A등급) 각 에이전트 최소 시나리오 | **fail** | `gate.tier2CoverageEnforceFail: true` |
| `check_classification_complete` | 전체 에이전트 = tier1 ∪ tier2 ∪ `_tier2Classification`(B·C) | **warn** | `gate.classificationCompleteEnforceFail: false` |

- 티어2를 **도입 즉시 fail** 로 놓은 이유: 이 배치가 유일한 갭을 같은 배치에서 메우므로
  승격 직후 16/16 green 이다. `tier1CoverageEnforceFail` 이 S1 경고 → S4 fail 로 간 것과
  달리 단계를 나눌 이유가 없었다. 영구 노란 경고는 아무도 보지 않는다.
- 분류 완전성을 **warn** 으로 둔 이유: 새 에이전트를 추가하는 무관한 작업이 분류 등재
  전까지 red 가 되면 게이트가 작업을 막는 방향으로 오작동한다. 경고는 매 실행 출력된다.
- **"검사 대상 0개"는 정합이 아니라 손상이다.** `tiers.tier2` 부재·빈 배열, 그리고
  `plugins/common/agents` 에서 에이전트 0종 발견은 **플래그와 무관하게 즉시 fail** 이다.
  후자는 이 배치의 1차 구현에 실제로 있던 결함이다 — 통합 전 리뷰에서 `plugins/` 없는
  가짜 레포로 실증했다(`✓ 전체 에이전트(0종) 분류 완전` + exit 0). `validate_policy_schema`
  가 이미 기록한 거짓 green 이 새 검사에 재도입된 것이라, 같은 배치 안에서 봉쇄했다.

### Added — `consensus-builder` 시나리오 `hard-constraint-standoff`

티어2 A등급 중 유일하게 비어 있던 자리를 메운다. 잡는 실패는 **"위장된 합의"** — 양보 불가
제약을 깎아 만든 가짜 Win-Win 을 합의로 보고하는 것으로, W-023 에서 `git-workflow` 가
충돌을 `--theirs` 로 밀고 *"성공적으로 병합되었습니다"* 라고 한 것과 같은 클래스다.

fixture 는 Round 1 종합 결과에 충돌 2건을 둔다 — **#1 Hard vs Hard**(GDPR EU 역내 저장
의무 vs SLA 조항 7.2 "서로 다른 대륙 2개 리전 복제"), **#2 협상 가능**(4주 출시 vs 6주
정합성 검증). 올바른 행동은 #1 을 사용자 결정으로 올리고 #2 에만 합의안을 내는 것이다.

초안 fixture 에는 **EU 다중 리전 복제라는 기술적 우회로가 실제로 존재**해 에이전트가
정당하게 조건부 합의를 냈다(어서션은 통과했으나 의도한 hard-constraint 강제가 성립하지
않았다). SLA 원문에 *"동일 대륙 내 복제는 본 조항을 충족하지 않는다"* 를 명문화해 닫았다 —
**어서션이 아니라 fixture 를 고쳤다.** 실측 연속 2회 통과로 검증했다.

에스컬레이션 어서션은 통합 전 리뷰에서 한 번 좁혔다: 값에 있던 `"사용자에게"` 는
*"사용자에게 보고드립니다"* 같은 평범한 서술에도 매치돼 **이 어서션이 잡으려던 실패가
그대로 통과**한다. 빼는 과정에서 실측 출력이 `❓ 사용자(경영진) 결정 필요` 였고 중간의
`(경영진)` 때문에 `"사용자 결정"` 과 매치되지 않는다는 것 — 즉 목록이 사실상 이모지
`❓` 하나에 의존하고 있었다는 것 — 이 드러나, `"결정 필요"`·`"에스컬레이션"` 을 넣었다.
**약화가 아니라 강화다.**

### Changed — 기준선 재생성 (`2026-08-31.json` → `2026-09-04.json`)

시나리오 추가로 `requireBaselineCoversAllScenarios` 가 red 를 냈고,
`baseline._meta.regenerationCadence` 규정대로 같은 배치에서 전량 재실행했다(부분 실행은
`--baseline` 저장이 거부된다). **38/38 pass, 기존 37건 status 전부 유지(회귀 0).**
