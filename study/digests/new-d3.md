# Domain 3 (Claude Code) — new digest lines for skills 3.1 and 3.2

Exam skills fed: 3.1 Claude Code Operation, 3.2 Claude Code Customization and Extension.
Source: `modules/03-claude-code-mcp-integration/content.md` (S02, S05, S08, S20), M2 S13, and the Claude Code docs where the course is silent (marked "docs"). Screen IDs in parentheses.

## Must-know rules

- [3.1] ★ Terminal, VS Code, JetBrains and the desktop app read the same CLAUDE.md files and settings files. A web session reads the repo files in its clone but only some settings. (docs: overview, settings)
- [3.1] ★ `claude -p` runs non-interactively. `--output-format json` returns one result with the session ID. `stream-json` (with `--verbose`) returns newline-delimited events as they happen. (docs: headless)
- [3.1] ★ Settings live at four levels: user `~/.claude/settings.json`, project `.claude/settings.json` (committed), local `.claude/settings.local.json` (personal, git-ignored), and enterprise `managed-settings.json` (cannot be overridden). (S02)
- [3.1] ★ `plan` mode holds Claude in the explore phase and blocks edits to your source until you release it. The course says it also blocks shell commands; current docs let it run read-only commands to explore. (S02, docs: permission-modes)
- [3.1] ★ `/clear` starts empty. Use it when the next task is unrelated. `/compact` keeps a summary. Use it for the same feature near the context ceiling. Put facts that must persist in CLAUDE.md. (M2 S13)
- [3.1] ★ Claude Code concatenates every CLAUDE.md it finds; none overrides another. User `~/.claude/CLAUDE.md` is personal for all projects. `./CLAUDE.local.md` is personal for one project. Subdirectory files load on demand. (docs: memory)
- [3.2] ★ A hook fires every time, whatever the model decides. A CLAUDE.md instruction is followed most of the time. Use `PostToolUse` for formatters, tests, and audit logs. (S05)
- [3.2] ★ The skill description is the matching criterion. A vague description fails to load the skill. `disable-model-invocation: true` makes a skill run only on an explicit `/skill-name`. (S08)
- [3.2] ★ Subagents start clean: they do not see skills you invoked in the main session. To preload a skill, list it in `skills` in a custom subagent's frontmatter. Built-in agents preload none. (S05, docs: sub-agents)
- [3.2] ★ Match each concern to its own mechanism: skill (on demand), subagent (isolated investigation), rules file with `paths` (one part of the codebase), hook (every time). Putting all of them in CLAUDE.md makes one file that is hard to maintain. (S05, S20)
- [3.2] ★ A plugin bundles skills, hooks, subagents, and MCP servers into one versioned install from a marketplace. Choose it when a working setup lives on one machine and must reach the team. (S08)
- [3.2] ★ A managed marketplace allowlist restricts sources but registers nothing. Pair it with `extraKnownMarketplaces` in managed settings to push a marketplace to all users. (S08)

## Decision rules (scenario → choice)

| Scenario signal | Choose | Do NOT choose | Why |
| --- | --- | --- | --- |
| [3.1] One person wants fewer prompts for one command in one repo | allow rule in `.claude/settings.local.json` | committed `.claude/settings.json`; `bypassPermissions` | Personal and git-ignored; opens only that command (S02) |
| [3.1] A script needs live progress events and a final session ID | `claude -p --output-format stream-json --verbose` | `json` output; terminal scraping | Events arrive as they happen (docs: headless) |
| [3.1] Next task is unrelated and old context is noise | `/clear`, with conventions in CLAUDE.md | `/compact`; an "ignore it" instruction | Clearing drops the old context (M2 S13) |
| [3.2] An action must run on every edit or every turn | hook (`PostToolUse`, `Stop`, `SessionStart`) | CLAUDE.md line; skill | The hook fires regardless of the model (S05) |
| [3.2] A workflow must run only when a person types its name | skill with `disable-model-invocation: true` | CLAUDE.md "never auto-run"; shorter description | Configuration removes automatic loading (S08) |
| [3.2] A setup on one laptop must reach many repos, versioned | plugin through a marketplace | hand copies; README; CLAUDE.md merge | One versioned install (S08) |

## Traps and distractor patterns

- [3.1] ★ `--output-format json` for streaming. It prints one result at the end; only `stream-json` emits events as they happen. (docs: headless)
- [3.1] ★ Per-surface configuration copies or a sync script. Terminal, VS Code, JetBrains and desktop read the same project files. (docs: overview, settings)
- [3.2] ★ A stronger CLAUDE.md line, capitals, or a skill for an every-time action. Only a hook runs every time. (S05)
- [3.2] ★ A managed allowlist alone to push a marketplace. It restricts sources but registers nothing. (S08)
- [3.2] ★ Expecting a subagent to inherit the parent's skills, or a prompt line or bigger model to supply one. List the skill in the custom subagent. (S05)

## Names, numbers, exact strings to memorize

- [3.1] `claude -p`, `--output-format text|json|stream-json`, `--verbose`, `--continue`, `--resume <session-id>`. (docs: headless)
- [3.1] CLAUDE.md files: `~/.claude/CLAUDE.md` (user), `./CLAUDE.md` (project), `./CLAUDE.local.md` (local, add to `.gitignore`), and the managed-policy file. Settings: `.claude/settings.local.json`. (docs: memory; S02)
- [3.2] `disable-model-invocation: true`; `/skill-name`; `/payments:run-tests`; `.claude/commands/` is legacy and skills are the recommended format. (S08)
- [3.2] `extraKnownMarketplaces`; `/plugin marketplace add <owner/repo>`; folders `.claude/skills`, `.claude/agents`, `.claude/rules/`. (S08, S05)
