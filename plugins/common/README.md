# hiway-kit

> Turn any task into production-ready code. Specialized agents handle planning, implementation, code review, and security scanning for any stack.

## What it ships

Skills, agents and the rule files they refer to. No hooks, no scripts and no MCP server, and nothing loads
the rule files automatically.

The four agents that edit code and docs (`implement-code`, `fix-bugs`, `write-tests`, `sync-docs`) work
in your working tree, return their changes without committing and run one at a time.

`/plan-task` shows you the plan before anything is implemented, `/auto-dev` asks before it commits or starts
another plan, and `/multi-perspective-review` asks before it starts its reviewers.

## Try it

- `/plan-task Add login lockout after five failed attempts` — asks about what is unclear, then writes a plan
  file.
- `/hiway-kit:review` — reviews your uncommitted changes and reports defects by severity.
- `/hiway-kit:debug the checkout test fails only in CI` — reproduces the failure, finds the cause and fixes
  it.

## Key Skills

The table lists the main ones.

For Claude Code name collisions, use `/hiway-kit:<name>`.

| Claude Code command         | Description                                              |
| --------------------------- | -------------------------------------------------------- |
| `/plan-task`                | Structured task planning into a plan file                |
| `/auto-dev`                 | Run a completed plan through development and validation  |
| `/hiway-kit:review`         | Adversarial review; Python lint and a security scan when they apply |
| `/hiway-kit:debug`          | Diagnose an error, fix it, confirm the fix               |
| `/test`                     | Run tests and fix failures                               |
| `/multi-perspective-review` | Multi-perspective deliberation, consensus-driven         |

## Agents

13 agents in one flat `agents/` folder, grouped here by role:

| Role       | Examples                                                               |
| ---------- | ---------------------------------------------------------------------- |
| Planning   | `clarify-requirements`, `define-business-logic`, `design-user-journey` |
| Development and review | `implement-code`, `fix-bugs`, `review-code`, `security-scan` |
| Meta       | `devils-advocate`                                                      |

## What it runs

The skills and agents use the tools Claude Code already has, for example to run your project's own tests
and linters, under your permission settings. The publisher receives no data.

These parts reach outside your machine, beyond Claude Code itself:

- The pull request option of `/auto-dev` contacts your git remote when you ask for it.
- Your project's own commands, such as tests or a dependency audit, can use the network.

## License

MIT — [github.com/This-HW/hiway-kit](https://github.com/This-HW/hiway-kit)
