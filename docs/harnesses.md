---
status: current
as_of: 2026-12-28
---

# hiway-kit on other harnesses — install details

The README's [Where it runs](../README.md#where-it-runs) section owns **what reaches each harness** (the
measured capability and parity tables). This page holds the per-harness install commands and the
operational detail behind them, including how to [route tasks to models on each host](#per-task-model-routing-on-each-host).
It was split out of the README in 5.9.0; the moved text was unchanged
apart from relative links, pointers back to the README where it used to say "above", and two
free-text skill counts, which now live only in the README table that `scripts/check_doc_counts.py`
guards.

## Keep one install

This section is about Claude Code. Path A (`hiway-kit@anthropic-plugin-directory`) and path B
(`hiway-kit@hiway-kit`) are two installation IDs of the same plugin, and the predecessor
`claude-code-kit@claude-code-kit` is a third. <!-- old-name-ok doc-status-ok: names the predecessor install to remove -->
Claude Code loads every enabled ID. With two `hiway-kit` IDs enabled you do not get two clean
copies, you get a mix (measured with `--debug`, Claude Code 2.1.330, 2026-11-21, n=1: directory
5.5.1 + direct 5.7.1):

| Component | Two `hiway-kit` IDs enabled |
| --- | --- |
| Skills | loaded from both copies — 15 + 17 = 32 entries, nothing deduplicated |
| Hooks | registered from one copy only; the other is skipped (`Skipping duplicate hook registration`) |
| Agents | one copy per name — in this run all 15 came from the older directory copy |

The predecessor has a different plugin name, so nothing is merged at all: its skills, agents and hooks
load next to the current ones ([rename probe](specs/2026-09-07-rename-probe.md)). Installing the
**same** ID at both user and project scope is one install — its hooks ran once.

From 5.9.0 the path B session check warns at session start (and again after `/clear` or compaction)
when two or more of these IDs are enabled for the current project. It can only warn when Claude Code
registered path B's hooks: with two `hiway-kit` IDs enabled the hooks come from one copy, and which
copy was not recorded in the measurement above. It reads Claude Code's install record (`installed_plugins.json` in its config directory) and
the `enabledPlugins` settings; it does not see managed settings, `--plugin-dir` copies or other harnesses.

**From path A to path B:**

```bash
claude plugin uninstall hiway-kit@anthropic-plugin-directory
claude plugin marketplace add This-HW/hiway-kit
claude plugin install hiway-kit@hiway-kit
claude plugin list   # exactly one hiway-kit entry
```

If a `hiway-kit` marketplace is already registered, you can skip `marketplace add`. On Claude Code 2.1.346
`marketplace add` records the source in user settings (`extraKnownMarketplaces`) and refuses the same name
with a differently written source — an `https://….git` URL, `owner/repo` and a local clone path all count as
different. That refusal is rc 1 with `"failureCode":"declared"`; the following `install` still succeeds from
the registered source (measured 2026-12-14).

`setup.sh` confirms the `hiway-kit` entry with `claude plugin marketplace list --json` before
reporting the declaration conflict as an existing registration. Other add failures show the
exit code and commands for checking or retrying the registration.

**From path B to path A:**

```bash
claude plugin marketplace remove hiway-kit   # also uninstalls hiway-kit@hiway-kit
claude plugin install hiway-kit@anthropic-plugin-directory
claude plugin list
```

Removing a marketplace uninstalls every plugin installed from it (the CLI reports *"Also uninstalled 1
plugin from this marketplace"*). To keep the marketplace, run `claude plugin uninstall
hiway-kit@hiway-kit` instead. If you installed with `setup.sh`, `./setup.sh --uninstall` removes the
pre-commit hook copies it wrote (only while they are still byte-identical to the shipped file),
unsets `init.templateDir` when that folder holds nothing but its copy, and deletes its state file. It
prints the plugin commands above instead of running them (`--dry-run` shows what it would do).

**From the predecessor:**

```bash
claude plugin uninstall claude-code-kit@claude-code-kit   # predecessor: old-name-ok doc-status-ok
claude plugin marketplace remove claude-code-kit          # predecessor: old-name-ok doc-status-ok
```

Then install path A or B.

**What was measured.** Every command above ran against an empty `CLAUDE_CONFIG_DIR` with no sign-in,
Claude Code 2.1.330, on 2026-11-21. Each `--json` result was `"outcome":"ok"`, and
`installed_plugins.json` and `enabledPlugins` were read back after every step: `uninstall` and
`marketplace remove` leave no `enabledPlugins` entry behind, while `disable` keeps the install and sets
its entry to `false`. Uninstalling does **not** delete the plugin's cache directory
(`plugins/cache/<marketplace>/<name>/<version>[-<sha>]` — the directory edition carries a 12-character
sha suffix, e.g. `5.5.1-<sha>`), so a cache directory is not evidence of an install.
The in-session slash forms (`/plugin uninstall …`) were not part of this measurement.
The same steps were re-run on Claude Code 2.1.346 on 2026-12-14 with the same results, apart from the
`marketplace add` refusal described under *From path A to path B*. The skill/hook/agent mix with two IDs
enabled (above) was not re-measured.

## Codex

Two install paths deliver **different things** — pick deliberately:

| | Marketplace install (below) | [OpenAI plugin directory](https://chatgpt.com/plugins/plugins_6abc67995c388191977668e2923ed962) |
| --- | --- | --- |
| Skills | all | all (same bytes) |
| Hooks | `session-start` + `auto-format` (after trust) | **none** — the portal rejects plugins containing hooks, so the ZIP drops `hooks/` |
| How norms arrive | `SessionStart` injection; `AGENTS.md` fallback | **only** `AGENTS.md` — run `/harness-export` in your project, or nothing is injected (measured 2026-10-05, n=1) |
| Status | works today | listed since 2026-12-28; installing from it is not measured yet. Current version: the channel table in [`docs/marketplace-submission.md`](marketplace-submission.md) |

```bash
# Add this repo as a plugin marketplace, straight from GitHub (measured codex-cli 0.160.1, 2026-10-19)
codex plugin marketplace add This-HW/hiway-kit
# ...or from a local clone (add/install/list measured on codex-cli 0.177.4, 2026-12-14)
codex plugin marketplace add /path/to/hiway-kit

# Install
codex plugin add hiway-kit@hiway-kit-marketplace

# Verify
codex plugin list   # shows hiway-kit@hiway-kit-marketplace

# Remove
codex plugin remove hiway-kit@hiway-kit-marketplace
codex plugin marketplace remove hiway-kit-marketplace
```

Codex also reads the repo's existing `.claude-plugin/marketplace.json` as a legacy path, alongside
the generated `.agents/plugins/marketplace.json`.

In the kit's checkout, Codex 0.177.4 ignored the root `plugin.json` because it declares the
Antigravity schema. A root manifest with the Agent Plugins schema took precedence in the same
test. With the kit's root schema, Codex looked for `.codex-plugin/plugin.json`, then
`.claude-plugin/plugin.json`, then `.cursor-plugin/plugin.json`. The shipped Codex manifest
registered two handlers from `hooks/hooks-codex.json`. Removing that manifest made Codex fall back
to registering all five Claude Code hooks from `hooks/hooks.json`. Keep the generated Codex
manifest in marketplace builds. [0.177.4 measurement](specs/2026-12-14-release-audit/FX5-docs-followup.md)

The generated Codex hook sets `additionalContextLimit: 0` (no trimming — Codex otherwise trims hook
output above 2,500 tokens), so the kit's own injection budget gate is the only limit (upstream source, checked
on codex 0.154.0, 2026-09-11; not re-measured on 0.177.4).

Test unpublished builds in a separate `CODEX_HOME` with a persistent local marketplace. Later installs
use the configured marketplace source and can replace a preview build with that source's version.

For a read-only installation/source comparison, run the installed tool with an explicit home:

```bash
python3 -B <installed plugin root>/tools/install_doctor.py \
  --codex-home /path/to/codex-home --plugin hiway-kit@hiway-kit-marketplace
```

For a Git source, add `--source-checkout /path/to/existing-checkout`; its local origin URL must match
the configured source. This currently requires an ordinary checkout: a git worktree's `.git` file
returns `source_checkout_is_worktree_unsupported` with exit 2 and is not followed.
The doctor never fetches or reinstalls. Exit 0 confirms version and identity agreement with the
source being compared. For a Git source, this means only the supplied checkout:
`installation.comparison_scope` is `supplied_checkout` and `remote_freshness` is `unverified`.
Git checkout manifest, identity or version problems return exit 2 with a
`source_checkout_unverified_*` reason; version mismatches include both versions.
Exit 1 means a confirmed installation/store/hook defect or a mismatch with the configured local source;
exit 2 means insufficient, unsupported or stale evidence. Confirmed defects take priority over unknown
evidence; `decision` gives the final result and `observations` preserves reasons by layer. An absent
explicit `--installed-path` is unknown; an existing installation missing its manifest is a defect.
It reports hook discovery, trust, enabled
choice and execution separately; an unknown hook state is not proof of failure or success. A safe shared
`plugins` store is supported, and `--plugin-store` can constrain its canonical root. Python 3.11+ reads
TOML directly; Python 3.9/3.10 can use `--snapshot` captured with `--capture-snapshot` on 3.11+.
Snapshots bind to the original paths and hashes and become unusable when those originals change.
`--capture-snapshot` is an explicit write mode: it creates the requested new JSON file.
Config and snapshot symlinks (including symlink parents) are unsupported and return exit 2 without
reading the target. For an ancestor symlink, `pass_canonical_path` asks for the canonical path explicitly;
system aliases such as `/tmp`, `/var` or `/home` are not automatically trusted.
Unsafe links below the plugin store remain confirmed defects (exit 1). Authentication filenames,
including `.credentials.json`, `.env` and `.env.*`, are rejected before opening them.

### Trusting and enabling Codex hooks

Installing, discovering, trusting, enabling and executing a hook are separate states. From Codex 0.164.0,
approval is tied to the contents of the whole plugin folder as well as the handler config: **after a kit
update, which changes files the approval covers, Codex shows “Hooks need review” again and does not run the kit's hooks
until you approve them.** Marketplace updates can arrive on their own, so the prompt may appear without an action
of yours. Generated Python bytecode is left out of that check, so running the hooks does not undo an
approval ([upstream source at 0.179.0](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/hooks/src/engine/plugin_trust.rs),
the file is absent at 0.163.0 and present at 0.164.0; prompt observed on 0.179.0, 2026-12-22). A hook explicitly disabled
in configuration stays disabled after trust approval. Do not infer rule injection from installation or
trust alone. Depending on the CLI version and failure, unavailable trust may appear as a skipped hook
or a hook-approval error.

- **Interactive `codex`**: review the native hook trust prompt and your enabled choices, then
  verify execution in a new session. The kit does not approve or enable hooks automatically.
- **Non-interactive `codex exec`**: a run cannot rely on an interactive approval prompt.
  Check the native trust and enabled states before treating hook output as available.

**Hooks are the better path, not the only one.** Even with hooks off, the norms still
reach Codex through the entrypoint file (`AGENTS.md`, see
[`/harness-export`](../plugins/common/skills/harness-export/SKILL.md)), and a session can
fetch the ledger digest itself — the `feedback-loop` rule tells it how. What you lose
without trust is automatic delivery, not the discipline. Codex reads at most one file per directory and
prefers `AGENTS.override.md` (also in `CODEX_HOME`); if one exists there, export into it with
`--entrypoints AGENTS.override.md` or the kit's block is not read
([Codex docs](https://learn.chatgpt.com/docs/agent-configuration/agents-md), 2026-12-14).

### Skills that name a sub-agent: read them as a contract, not a transport

Delegation availability depends on the host and its enabled tools. Check the current session's
capabilities instead of assuming a named sub-agent is available. Skills that dispatch an agent
(`debug`, `review`, `test`, `auto-dev`, `multi-perspective-review`) name the agent as a contract.
Each of those skills carries an explicit degradation path: the delegation is one
**transport**, and the invariant is the **contract** inside the block — persona, checks,
output format, completion declaration. On a harness with no delegation, perform the same
contract in the session itself and produce the same output. **Do not skip the step, and
do not report a delegation that did not happen.** The cost is stated in each skill:
performing it inline shares the session's context, so the blind-spot separation a
separate agent would give you is gone — which matters most for `review`'s adversarial
pass, where the isolation is part of the value.

## Antigravity

```bash
# Validate (1.5.21 reports the agent tier and rule errors described below)
agy plugin validate /path/to/hiway-kit/plugins/common

# Install from GitHub (agy finds plugins/common in the repo)
agy plugin install https://github.com/This-HW/hiway-kit

# ...or from a local clone
agy plugin install /path/to/hiway-kit/plugins/common

# Verify
agy plugin list   # shows hiway-kit

# Remove
agy plugin uninstall hiway-kit
```

Norms reach Antigravity only through `AGENTS.md`/`GEMINI.md` — run `/harness-export` in your
project. Antigravity reads **both** files, so the identical copies the export writes are loaded
twice (measured 2026-10-05).

Antigravity's documented limit is 24,000 bytes per rule file after expanding includes, including
`AGENTS.md` and `GEMINI.md`. The exporter warns when the generated file exceeds 24,000 bytes. It measures
the UTF-8 file before include expansion. Active global
and always-on rules also share a 20,000-token budget. Above it, Antigravity lists the largest
rules as pointers in place of their full text. The kit's current `AGENTS.md` (18,388 bytes) and
`GEMINI.md` (18,294 bytes) are both within the per-file limit. Runtime truncation and the kit's share of
the aggregate budget are unmeasured. [Antigravity rules](https://antigravity.google/docs/rules/)

In an agy 1.5.30 session on 2026-12-14, 14 of the 17 installed kit skills appeared in the model's
skill list. The three with `disable-model-invocation: true` (`harness-export`, `skill-forge` and
`using-hiway-kit`) were absent. [Measurement record](specs/2026-12-14-release-audit/FX5-docs-followup.md)

On agy 1.5.21 (2026-12-02), local installation and `agy plugin list` succeeded for the full kit.
`agy plugin validate` exited with status 1. It reported 15 invalid agent tiers and 12 plugin
rules missing the required `trigger`. The kit's agents are still skipped.

Validation on agy 1.5.30 (2026-12-14) gives the same 27 errors and counts
`skills 17 · agents 0 · rules 0 · hooks 0`. The loader skips the 12 plugin rules because their
frontmatter lacks `trigger` and skips the 15 plugin agents because their Claude model values produce
`Invalid model tier` errors. With `version` and `logo` in the generated release manifest, the
remaining validation warning is `hooks/hooks.json: never loaded`. Antigravity reads plugin hooks
from a root `hooks.json`. The `agy plugin install` output `rules: 14 installed` counts
`rules/CHECKSUMS.sha256` and `rules/VERSION` alongside the 12 rule files. The install count
reflects file copies. Validation reports zero applicable rules.

**No official public registry is confirmed for Antigravity.** `agy plugin` also offers
`install <plugin>@<marketplace>`, `link`, and `import [gemini|claude]`; none of these is verified
with this kit, so the GitHub and local paths above are the only ones documented here.
Antigravity's own subagent tiers can still route tasks to different models; see
[Per-task model routing](#per-task-model-routing-on-each-host).

## Cursor

Cursor is now called **Grok Build** ([cursor.com](https://cursor.com/) says so and redirects its docs to
docs.grok.com, read 2026-12-22). The kit keeps the name Cursor because the format it ships did not change: the docs
still describe `.cursor-plugin/plugin.json`, now next to Agent Plugins with a `plugin.json` at the plugin root
([plugins](https://docs.grok.com/build/agents-window/plugins)). The kit's own root `plugin.json` is the Antigravity
manifest; the docs do not say which file wins when both exist, and that is unmeasured. The `grok` Terminal UI loads
local plugins from its own folders, and the kit is untested there.

The generated `plugins/common/.cursor-plugin/plugin.json` sets `skills` and an empty inline
`hooks` config to replace default hook discovery. With no explicit `agents` or `rules` fields,
folder discovery can find files in `agents/` and `rules/`, including `.md` files. The kit's agent
files have the documented `name` and `description` metadata. Its rule files carry kit-specific
frontmatter. Metadata handling, including Claude model and tool values, and actual loading are
unmeasured at runtime. The manifest passes Cursor's published JSON schema. For project rules,
export `AGENTS.md` with the kit's `harness-export` skill.
[Cursor plugin authoring guidance](https://github.com/cursor/plugins/blob/main/create-plugin/skills/create-plugin-scaffold/SKILL.md)

## Gemini CLI

The kit provides **only `GEMINI.md`** for Gemini CLI (written by `/harness-export`; Gemini CLI reads
`GEMINI.md` by default, not `AGENTS.md`). There is no Gemini extension package, and no skills, hooks,
or agents are shipped for it. Its runtime has **not been measured** with this kit (the test machine
had no working API key). Gemini CLI is not a supported target beyond that file; this will be
reconsidered once it can be measured.

## Hermes Agent

**Published as an edition on the `hermes` branch** (2026-11-24). The branch carries an Agent Plugins v1
edition of the kit, generated from `main` by `scripts/build-hermes-branch.py` on every validated push.
It contains 15 skills, `rules/`, `tools/` and the agent files as briefs, and no hooks. The design and every
measurement are in [`specs/2026-11-24-hermes-edition/`](specs/2026-11-24-hermes-edition/design-verdict.md)
([measurement record](specs/2026-11-24-hermes-edition/h1-measurement.md)). Hermes `352b249`, measured in a
write-denied sandbox, against the published branch:

```bash
SHA="$(git ls-remote https://github.com/This-HW/hiway-kit refs/heads/hermes | cut -f1)"
test -n "$SHA" || { echo "hermes branch not found"; exit 1; }
hermes plugins install This-HW/hiway-kit/plugins/common --ref "$SHA" --force --no-enable
hermes plugins enable hiway-kit
```

- **Pin to a commit.** `--ref` takes only a full 40-character commit sha; a branch name is refused. A pinned
  install is not moved by `hermes plugins update`. To update, run the install line again with the new sha.
  `--force` replaces the old copy and keeps the plugin enabled.
- **Why `--force`.** Hermes's install scanner rates the edition **caution** (no critical findings).
  - For a community source, caution blocks a non-interactive first install with `Use --force to override.`
  - The findings come from defensive example text in `agents/review-code.md` (patterns a security review
    looks for) and an environment-variable mention in `skills/auto-dev/SKILL.md`.
  - Neither is code that runs.
- **What appears.** Once enabled, the 15 skills show up as `hiway-kit:<skill>` in the skill list and the
  prompt's `<available_skills>`. `harness-export` and `skill-forge` are not in the edition.
- **Remove.** Run `hermes plugins disable hiway-kit`, then `hermes plugins remove hiway-kit`. This leaves
  only an empty install-metadata file and empty `plugins.enabled`/`disabled` lists.
- **Not measured.** Whether the kit coexists with Hermes's built-in verify-on-stop, skill generation and
  memory has not been checked, because that needs a model run.

Statements below that are not in the measurement record come from reading Hermes source and docs at that
commit.

**Rules reach Hermes today through `AGENTS.md`.** Use the edition's own exporter (measured: it writes the
kit block into `AGENTS.md`), or `/harness-export` in another harness:

```bash
python3 <install root>/tools/export_harness.py --plugin-root <install root> --target <project> --entrypoints AGENTS.md
```

`<install root>` is the `hiway-kit` folder in your Hermes profile's `plugins/` directory (measured as
`<HERMES_HOME>/profiles/<profile>/plugins/hiway-kit` for a named profile).

Hermes loads **one** project context file, the first that exists: `.hermes.md`/`HERMES.md` →
`AGENTS.override.md` → `AGENTS.md` → `CLAUDE.md` → Cursor rules. If your project has one of the first two,
`AGENTS.md` is not read — export into that file instead (it is your file; the exporter only writes
between its own markers). Hermes scans context files for prompt-injection patterns and replaces the
**whole file** when one line matches, so a line elsewhere in that file can hide the kit block too. The
per-file size budget defaults to 20,000 characters and is configurable.

**Skills without the plugin (evaluation only):** list a **read-only** clone's `plugins/common/skills` under
`skills.external_dirs` in `~/.hermes/config.yaml`. Three caveats:

- Hermes does not read `disable-model-invocation`, so `harness-export`, `skill-forge` and `using-hiway-kit`
  become ordinary skills the model may call on its own on this path — `harness-export` writes files.
- Hermes can edit files in external skill folders (`skill_manage`); keep the clone read-only.
- If the `~/.agents/skills` symlinks below are also listed there, every skill loads twice.

**Not available on Hermes:** kit agents (Hermes has no agent-definition loader — `delegate_task` takes a
goal and context rather than an agent definition, and the child inherits the parent's tools; the child's
model comes from Hermes's own delegation settings, see
[Per-task model routing](#per-task-model-routing-on-each-host)), kit hooks (Hermes shell hooks live in the
user's `config.yaml` and receive a different payload), and MCP servers (the kit bundles none).

`hermes plugins install This-HW/hiway-kit/plugins/common` is **refused** (`manifest_invalid`):
`plugins/common/plugin.json` is the Antigravity manifest, and Hermes accepts a `plugin.json` only with
the Agent Plugins v1 `$schema`. Keep it that way — that tree carries the hooks and the manual-only
skills, and `build-targets.py --check` guards the refusal.

## Per-task model routing on each host

The kit ships Claude Code Markdown agent definitions. Claude Code applies their `model` and `effort`
directly. Codex and Hermes can opt in to routing for eligible delegations. You own the configuration
and model choices. The kit reads your opt-in settings and leaves them as written.
[Consumer footprint](conventions/consumer-footprint.md)

For non-Claude hosts, the kit's routing execution checks cover Codex's K-1 mock and the
limited live check below. Other non-Claude hosts have source, documentation or loader evidence
as shown in the table. Nothing here claims that routing improves results. Such a claim
would need [an effect measurement](conventions/effect-measurement.md).

| Host | Per-task means | The kit's agent definitions | Checked against |
| --- | --- | --- | --- |
| Claude Code | subagent `model`/`effort`; per-call arguments | applied | docs; CLI 2.1.333 |
| Codex | role TOML, `spawn_agent` arguments, `[agents]` defaults | briefs with opt-in user pins via `model_route.py` | 0.172.0 source, docs, K-1 mock and limited live check |
| Antigravity | subagent `model` tier, per-call tier in workflows, `/model <model> <prompt>` | skipped (`Invalid model tier`) | agy 1.5.21 install and validation |
| Gemini CLI | subagent `model`; `agents.overrides`; `modelConfigs` | not shipped | 0.49.0 source and docs |
| Hermes Agent | `delegation.model` (one global value), routes from the optional `advanced-delegation` plugin | briefs with opt-in named options | `352b249` docs, `8002533` backend source |

Kit routing is off by default. To enable it, create `~/.config/hiway-kit/tier-routing.json`
with the mode for each host you want. The kit always looks under your home directory,
regardless of `XDG_CONFIG_HOME`. The following combines both modes using placeholder slugs.

```json
{
  "codex": "pinned",
  "hermes": "named-options",
  "pins": {"astra": "<exact-slug>"},
  "deny": ["<excluded-slug>"]
}
```

`pins` maps each Codex family (`astra`, `sol`, `luna`) to an exact slug you choose.
The optional `deny` list takes precedence over a matching pin. You can also enable a host for
the current environment by adding it to the comma-separated `HIWAY_TIER_ROUTING` variable,
for example `HIWAY_TIER_ROUTING=codex,hermes`. Codex still needs pins in the file.
[Opt-in schema](../plugins/common/tools/model_tiers.json)

Starting a separate session per task (`claude --model`, `codex exec -m`, `agy --model`, `gemini -m`,
`hermes chat --model <model-id>`) works on every host. Whether an orchestrator can pass a model to that host is a
separate question: Orca, for one, starts agents it has no model flag for with their own configuration. When an
orchestrator starts those sessions for you, the rule for when to pass a model is in the
[transport appendix](control-loop-transport.md#실행-설정과-종료).

### Claude Code

- **Means.** A subagent definition's `model` (an alias such as `opus`, a full model ID, or `inherit`) and
  `effort`. Claude can also pass `model` (aliases only) and `effort` when it starts a subagent. A separate
  session takes `claude --model <model-id> --effort <level>`.
- **Precedence** (Claude Code docs of 2026-12-01 and CLI 2.1.333; not re-measured on 2.1.346). Model: the per-call `model`, then the definition's `model`, then
  `CLAUDE_CODE_SUBAGENT_MODEL`, then the parent conversation's model. To put every subagent on one model, set
  `CLAUDE_CODE_SUBAGENT_MODEL` together with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`: the pair overrides both the
  definition and the per-call value. FORCE on its own runs custom subagents on the main conversation's model,
  while the built-in Explore subagent keeps the model listed for it. A fork or a forked skill with
  `model: inherit` stays on its parent's model either way. Effort:
  `CLAUDE_CODE_EFFORT_LEVEL`, then the per-call `effort` (non-fork subagents only), then the definition's
  `effort`. A model allowlist (`availableModels`) and effort caps (`maxEffortLevel`) still apply on top.
- **The kit.** Applied. Plugin subagents keep `model` and `effort`; a plugin ignores only `hooks`,
  `mcpServers`, `permissionMode` and `initialPrompt`. Every kit agent sets both fields, so
  `CLAUDE_CODE_SUBAGENT_MODEL` on its own changes none of them. Use the per-call value, or the variable paired
  with FORCE.
  The values each kit agent asks for are in [`agent-system.md`](../plugins/common/rules/agent-system.md).
  On the Anthropic API, the default aliases `opus`, `sonnet` and `haiku` track the latest release in
  their respective tiers. Gateways and managed policies can resolve them differently. A subagent
  alias can also follow an older parent model in the same family.
  [Model aliases by provider](https://code.claude.com/docs/en/model-config#model-aliases) ·
  [Subagent alias versions](https://code.claude.com/docs/en/sub-agents#which-version-a-model-alias-selects)
- **Checked against.** Claude Code documentation as of 2026-12-01; CLI 2.1.333.
- **Sources.** [Choose a model](https://code.claude.com/docs/en/sub-agents#choose-a-model) ·
  [Run every subagent on one model](https://code.claude.com/docs/en/sub-agents#run-every-subagent-on-one-model) ·
  [Choose an effort level](https://code.claude.com/docs/en/sub-agents#choose-an-effort-level) ·
  [Plugin agents](https://code.claude.com/docs/en/plugins/components#agents)

### Codex routing

- **Means.** A custom agent (role) is a TOML file in `.codex/agents/*.toml` (project) or
  `$CODEX_HOME/agents/*.toml` (user) with its own `model` and `model_reasoning_effort`. The parent selects it
  by name. `spawn_agent` takes `model` and `reasoning_effort` for one child when the session exposes those
  arguments. The `[agents]` keys `default_subagent_model` and `default_subagent_reasoning_effort` in your
  configuration fill in, key by key, whichever of the two the spawn call left unset. For a separate run,
  put `model` and `model_reasoning_effort` in `$CODEX_HOME/<name>.config.toml` and use
  `codex exec --profile <name>`. Set defaults in `$CODEX_HOME/config.toml`, or use `--model`
  for a one-run model override. Codex 0.175.0 deprecated `-c`/`--config` and restricted it
  to legacy keys. [Config profiles](https://learn.chatgpt.com/docs/config-file/config-advanced#profiles)
  · [0.175.0 release notes](https://github.com/openai/codex/releases/tag/rust-v0.175.0)
- **Precedence**, per key, for one child: the selected role file, then explicit `spawn_agent` arguments,
  then the `[agents]` defaults, then the parent's turn. One exception for effort: when the spawn call or
  `[agents]` picks a model and neither of them gives an effort, the child gets **that model's catalog default
  effort**, not the parent's. A role file without an effort then keeps that value, so set both keys in a role
  when they must match. A role's effort also replaces one the caller passed.

```toml
# .codex/agents/reviewer.toml
name = "reviewer"
description = "Finds defects and missing verification in a change."
developer_instructions = "Check the change against its evidence and report the defects you find."
model = "<model-id>"
model_reasoning_effort = "<level>"
```

- **The kit.** For an eligible delegation, the parent calls `python3 -B tools/model_route.py --agent <name>` from
  the loaded kit. With opt-in and a valid pin, it gets a user-pinned model slug and the kit role's
  effort. The result's `verified_by: spawn` means the pair still awaits verification at the call.
  A pair specified directly for the delegation takes priority over an ordinary opt-in pin pair.
- **Passing a pair.** For a directly specified pair or an opt-in pin pair, the current `spawn_agent` schema
  must expose `model`, `reasoning_effort` and `fork_turns`. Pass the pair together with
  `fork_turns: "none"` and a self-contained task brief so the child can start in a fresh context.
  The [default `all` inherits parent history](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_v2/spawn.rs#L221-L233).
  Pair application with `all` is unmeasured. Tool surfaces without `fork_turns` include the V1
  multi-agent tool. Without a feature override, Codex uses V1 when the parent model's catalog
  declares V1. Its default features select V1 when the provider model lacks that metadata.
  [Version selection](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/config/mod.rs#L1803-L1810) ·
  [Feature defaults](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/features/src/lib.rs#L1712-L1721)
  V1 exposes [`fork_context`](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L627-L631).
  In V1, passing the pair with that field omitted is unmeasured. When `fork_turns` is unavailable,
  the kit cannot pass the pair through this procedure. Follow the omission rule below.
- **Required pairs and roles.** For every required pair for which the default path is ruled out,
  confirm that the current session's effective `default` role preserves both values before calling
  `spawn_agent`. This includes a pair you specify directly, a specific pair set by the project,
  and a pin pair the user or project requires for this delegation. Check the role loaded from user
  or project `agents/` or the role settings in `config.toml`. If it would change either value or
  you cannot confirm its effect, report the reason and hold the delegation.
  Ordinary opt-in pins keep Codex's role precedence when the default path is allowed.
  A configured role can replace the pin pair, which takes priority over `[agents].default_subagent_*`.
  The kit supplies Markdown briefs. You configure role TOML.
- **When the pair is unavailable.** Decide once whether the host default path is allowed. The
  default path is ruled out only when user or project instructions explicitly require a specific
  model and effort pair or a specific pin pair for this delegation. The default path is allowed
  with opt-in and a pin when no such instruction applies. A user's opt-in pin counts as an explicit
  request solely under Codex's `spawn_agent`
  [guidance for setting `model`](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L733-L736).
  A model you specify directly also qualifies under that guidance.
  Use that decision for disabled routing, a missing pin, an unsupported schema,
  router errors and a pair validation error before child creation. If the default path is allowed,
  report the reason and omit both arguments. Otherwise, report the reason and hold the delegation.
  Disabled routing is a quiet omission only when the default path is allowed and the user did not
  specify a pair. On pair validation errors before child creation, retry once without the pair only
  if the default path is allowed. Report a `model_not_found` error after the child starts without a retry.
- **Diagnostics.** On request, `python3 -B tools/model_route.py --check` reads `models_cache.json` inside the selected
  Codex home (`--codex-home`, then `CODEX_HOME`, then `~/.codex`). The output is an observation
  with unverified account and catalog provenance. It can flag a higher generation in a pinned
  family without printing that generation's slug. To see slugs, run `codex debug models` with the
  Codex configuration you intend to use. Automatic selection of the latest model for your
  account is unavailable. Codex 0.172.0 exposes no response that establishes the target
  session's configuration and authentication together with the provenance of catalog rows.
- **Where the kit can pass a pair.** Of 16 delegation points across six skills, two are candidates
  for native delegation with the default Codex role setup. They are `debug` Phase 1–2 diagnosis and
  `plan-task` T1 analysis of missing decisions and candidate questions. Four points require an
  isolated transport and ten use the documented fallback path when required restrictions
  cannot be enforced. Applying a pair depends on the session schema, project and user restrictions,
  and either explicit values or opt-in with a pin.
  [Codex delegation decisions](../plugins/common/skills/plan-task/references/task-tools-fallback.md#codex-위임-지점-판정)
- **K-1 check** [mock n=1, 0.172.0, empty CODEX_HOME, no role files, 0 real model calls].
  The mock provider check covered exposure of both spawn fields, application of the explicit
  pair and the error for an unknown slug before child creation.
- **Live check** (2026-12-02, Codex 0.172.0, one account, one parent, one child per path,
  measured on the `5433e1b` integration build).
  The pinned call passed both arguments and the child started on the requested model and effort.
  With routing off, the call omitted both arguments and the child started on the parent model with
  the configured default subagent effort. Both calls used `fork_turns: "none"` and a self-contained
  diagnostic brief. `CODEX_HOME` was present in the shell tool environment. A static comparison
  matched 15 of 15 agent definitions.
- **Checked against.** Codex 0.172.0 (tag `rust-v0.172.0`, commit `3d86e43`), source and documentation.
- **Sources.** [Subagents and custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents) ·
  [role file discovery](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/agent-roles/src/discovery.rs#L7-L39) ·
  [order: spawn arguments and defaults, then role](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/child_config.rs#L53-L97) ·
  [defaults fill unset spawn arguments](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/child_config.rs#L222-L278) ·
  [role keys](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/role.rs#L66-L86) ·
  [`spawn_agent` arguments](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_spec.rs#L610-L683) ·
  [plugin manifest fields](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core-plugins/src/manifest.rs#L48-L73)

### Antigravity routing

- **Means.** A custom agent is Markdown in `.agents/agents/<name>.md` (workspace),
  `~/.gemini/config/agents/<name>.md` (global) or a plugin's `agents/` folder. With `subagent: true` the
  primary agent can invoke it, and its `model` is a **tier** used when it runs as a subagent: `inherit` (the
  default, the parent's model), `flash` or `pro`; the plugin and workflow pages also list `flash_lite`.
  A `/run-workflow` script can set a tier on each agent it starts. `/model <model> <prompt>` runs one prompt
  on another model and keeps your saved default. A separate session takes
  `agy --model <model-id> --effort <level>`.
- **Precedence.** When two custom agents share a name, Antigravity keeps one: your personal folder inside the
  repository, then the workspace, then your global folder. The kept definition's `model` applies when it is
  invoked. A tier is not a model ID or a Claude alias, and the docs list no per-agent effort field. A workflow
  agent fails with the list of valid choices when a tier is not available to you.
- **The kit.** Kit routing is unavailable on Antigravity. agy 1.5.21 still skips the Claude agent
  definitions. In the packaging check, none of the 15 roles had a suitable Antigravity definition.
  The tested role format did not cover all of the original contracts for file discovery and search,
  mandatory worktree isolation, or write restrictions on roles that need shell access.
- **Checked against.** Antigravity documentation as of 2026-12-01 and agy 1.5.21 local install,
  inventory and validation on 2026-12-02. The check made zero model calls.
- **Sources.** [Custom subagents](https://antigravity.google/docs/subagents) ·
  [Build plugins: subagents](https://antigravity.google/docs/build-plugins#subagents) ·
  [Dynamic workflows](https://antigravity.google/docs/dynamic-workflows) ·
  [CLI reference](https://antigravity.google/docs/cli/reference) ·
  [Which customization wins](https://antigravity.google/docs/customization-discovery) ·
  [Plugin manifest schema](https://antigravity.google/schemas/v1/plugin.json)

### Gemini CLI routing

- **Means.** A subagent is Markdown in `.gemini/agents/*.md` (project), `~/.gemini/agents/*.md` (user) or an
  extension's `agents/` folder. Its `model` takes a model ID and defaults to `inherit` (the main session's
  model). In `settings.json`, `agents.overrides.<name>.modelConfig` can set a named agent's model, and
  `modelConfigs.overrides` matched on `overrideScope` (the agent's name) passes generation settings, such as
  thinking, to that agent. A separate session takes `gemini -m <model-id>`.
- **Precedence.** Session model: `--model`, then `GEMINI_MODEL`, then `model.name` in the merged settings,
  then `auto`. The agent frontmatter has no effort field; thinking goes through `modelConfigs`.
- **The kit.** Not applicable. The kit ships only `GEMINI.md` for Gemini CLI, with no extension and no agents
  (see [Gemini CLI](#gemini-cli) above). Not measured with the kit.
- **Checked against.** Gemini CLI 0.49.0 (commit `5d402f8`), source and documentation.
- **Sources.** [Custom subagents](https://github.com/google-gemini/gemini-cli/blob/5d402f89f2075d570eda73677dba47f789ea15bc/docs/core/subagents.md#L313-L372) ·
  [`agents.overrides` with `modelConfig`](https://github.com/google-gemini/gemini-cli/blob/5d402f89f2075d570eda73677dba47f789ea15bc/docs/core/subagents.md#L63-L77) ·
  [override merge](https://github.com/google-gemini/gemini-cli/blob/5d402f89f2075d570eda73677dba47f789ea15bc/packages/core/src/agents/registry.ts#L638-L650) ·
  [`modelConfigs` overrides](https://github.com/google-gemini/gemini-cli/blob/5d402f89f2075d570eda73677dba47f789ea15bc/docs/cli/generation-settings.md#L67-L93) ·
  [session model order](https://github.com/google-gemini/gemini-cli/blob/5d402f89f2075d570eda73677dba47f789ea15bc/packages/cli/src/config/config.ts#L841-L855)

### Hermes Agent routing

- **Means.** `delegation.model` (with `delegation.provider`) in `config.yaml` sets **one** model for every
  delegated child; empty means the parent's model. With the default strategy `delegate_task` has no per-task
  model parameter. Per-task choice needs the official optional plugin `advanced-delegation`:
  `delegation.backend: model_map` lets the model pick one of the option names you define for each task, and
  each option carries its own provider, model and optional `reasoning_effort`. `profile_routes` runs the child
  as one of your profiles instead. Outside delegation, the kanban board takes a per-task model override.
- **Precedence.** While `model_map` or `profile_routes` is active, `delegation.model` and
  `delegation.provider` are inactive and the route decides. The model sees only the names and descriptions you
  wrote. A task that sets no option runs on the option named by `default`. When `default` is unset, or names an
  option that is not configured (Hermes warns once), the task runs on the parent's route. Refusals come in two sizes: if the selected backend is missing, the whole `delegate_task`
  call returns an error and no subagent starts (the same when it reports it cannot run); a task the backend
  cannot route, such as one with an unknown option or `reasoning_effort`, is refused alone while the rest of the
  batch runs. Neither falls back silently to the default route. Fallback providers you
  configure (`delegation.fallback_providers`, or a route's own) can still take over a route, and the result
  says so.
- **The kit.** With the optional `advanced-delegation` plugin, name your `model_map` routes
  `deep`, `standard` and `fast` to use the kit's tier mapping. The parent passes the name as
  `tasks[n].option` only when you opted in and the name appears in the current session's
  `delegate_task` enum. The kit leaves `profile` unset and leaves route registration to you.
  With no option, Hermes follows the backend default or the parent's route. A missing selected
  backend fails the entire delegation call.

```yaml
# ~/.hermes/config.yaml, or the active profile's config.yaml
# Replace the placeholder provider and model IDs with your own.
delegation:
  backend: model_map
  backends:
    model_map:
      options:
        - name: deep
          description: Hard debugging and design review.
          provider: "<provider>"
          model: "<deep-model-id>"
          reasoning_effort: high
        - name: standard
          description: Implementation tasks.
          provider: "<provider>"
          model: "<standard-model-id>"
        - name: fast
          description: Lookups and summaries.
          provider: "<provider>"
          model: "<fast-model-id>"
      default: standard
```

- **Moving aliases.** If you choose an OpenRouter `~…-latest` alias, OpenRouter chooses the latest
  target in that family. The target can change and carries no stable-release guarantee. Hermes
  may omit effort for an alias when its capability cache is empty.
  [OpenRouter's latest aliases](https://openrouter.ai/discover#always-latest-aliases) ·
  [Hermes capability lookup](https://github.com/NousResearch/hermes-agent/blob/352b249f67fb6a4a7d7904acaca9dd410db229e0/agent/reasoning_params.py#L92-L123)
- **Checked against.** Hermes `352b249` documentation; `advanced-delegation` at `8002533`.
- **Sources.** [Delegation: model override and strategies](https://github.com/NousResearch/hermes-agent/blob/352b249f67fb6a4a7d7904acaca9dd410db229e0/website/docs/user-guide/features/delegation.md#L273-L347) ·
  [failures and fallback](https://github.com/NousResearch/hermes-agent/blob/352b249f67fb6a4a7d7904acaca9dd410db229e0/website/docs/user-guide/features/delegation.md#L307-L343) ·
  [`hermes chat --model`](https://github.com/NousResearch/hermes-agent/blob/352b249f67fb6a4a7d7904acaca9dd410db229e0/hermes_cli/_parser.py#L252-L261) ·
  [`model_map` backend](https://github.com/NousResearch/hermes-official-plugins/blob/80025332933bf84fb3c7b68f369d9fe59a771e98/advanced-delegation/model_map.py#L31-L58) ·
  [a task without an option](https://github.com/NousResearch/hermes-official-plugins/blob/80025332933bf84fb3c7b68f369d9fe59a771e98/advanced-delegation/model_map.py#L222-L230)

## Sharing skills across harnesses (`~/.agents/skills`)

Several harnesses also read a user-level skills folder — Codex reads `.agents/skills` in every
directory from the working directory up to the repository root as well as `~/.agents/skills`
([Codex docs](https://learn.chatgpt.com/docs/build-skills), 2026-12-14), Gemini CLI reads
`~/.agents/skills`, Antigravity a workspace `.agents/skills`. Symlinking the kit's skill folders
there makes them visible to those harnesses without a plugin install. Two costs: the skills lose
the `hiway-kit:` namespace (they appear under their bare names), and if the same harness **also**
has the plugin installed, every skill loads twice — the same "never run two copies" rule as the [README install note](../README.md#quick-install).

The [`skills` CLI](https://skills.sh) copies the published skills into whichever agents it detects (listed at
[skills.sh/this-hw/hiway-kit](https://skills.sh/this-hw/hiway-kit)). This repo's three maintainer skills in
`.claude/skills/` carry `metadata.internal: true`, so the CLI skips them and finds the published skills under
`plugins/common/skills/` (measured skills 1.7.2, 2026-10-19 — without the flag it found only those three):

```bash
npx skills add This-HW/hiway-kit
```
