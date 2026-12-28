# hiway-kit

> Turn any task into production-ready code. Specialized agents handle planning, implementation, code review, and security scanning for any stack.

## This edition

This is the edition for Anthropic's directory. It ships skills, agents and rule files. It has no hooks,
no Python tools and no `code-intel`, `session-history` or `harness-export` skill, which need those tools.
Nothing loads the rule files automatically.

The four agents that edit code and docs (`implement-code`, `fix-bugs`, `write-tests`, `sync-docs`) work
in your working tree, return their changes without committing and run one at a time. `git-workflow` runs
the git operations you ask for, including commits. Most pages that rely on a missing part say so at the top.

## Key Skills

A selection below, auto-discovered from `skills/` (not hand-listed here).

For Claude Code name collisions, use `/hiway-kit:<name>`.

| Claude Code command         | Description                                              |
| --------------------------- | -------------------------------------------------------- |
| `/plan-task`                | Structured task planning into a plan file                |
| `/auto-dev`                 | Run a completed plan through development and validation  |
| `/hiway-kit:review`         | Lint + adversarial review + security scan                |
| `/hiway-kit:debug`          | Diagnose an error, fix it, confirm the fix               |
| `/test`                     | Run tests and fix failures                               |
| `/multi-perspective-review` | Multi-perspective deliberation, consensus-driven         |
| `/web-research`             | Research with the search/docs/browser tools you have     |
| `/agent-creator`            | Create a project agent (`.claude/agents/`) with valid frontmatter |

## Agents

15 agents in one flat `agents/` folder, grouped here by role:

| Role       | Examples                                                               |
| ---------- | ---------------------------------------------------------------------- |
| Planning   | `clarify-requirements`, `define-business-logic`, `design-user-journey` |
| Development and review | `implement-code`, `fix-bugs`, `review-code`, `security-scan` |
| Meta       | `devils-advocate`                                                      |

## What it runs

This edition registers no hooks and ships no scripts and no MCP server. Its skills and agents use the
tools Claude Code already has, for example to run your project's own tests and linters, under your
permission settings. The publisher receives no data from it.

## License

MIT — [github.com/This-HW/hiway-kit](https://github.com/This-HW/hiway-kit)
