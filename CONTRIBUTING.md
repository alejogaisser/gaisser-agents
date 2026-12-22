# Contributing

## 1. Ground rules

- Everything in the repository is in English.
- One purpose per agent. Least privilege: grant only the capabilities an agent needs.
- Prompts are tool-neutral: write "web search", "the shell", and "CLAUDE.md or AGENTS.md", never a tool's own names.
- No emojis.
- Names are unique, kebab-case, and never contain `claude` or `anthropic`.
- Never commit personal or brand data, fonts, or binaries.

## 2. How the repository works

- `catalog.json` holds the marketplace metadata, the `plugin` block (`name`, `displayName`, `version`, `description`, `category`, `keywords`), the ordered `teams` list, and `renames` (append-only history of renamed or retired plugins).
- `teams/<team>/` holds the sources of one team: `team.json`, `agents/<name>/{agent.json,prompt.md}`, and `skills/<name>/{skill.json,instructions.md}`.

Sources go through `scripts/build.py` into generated files that are committed and never edited by hand:

- `.claude-plugin/marketplace.json` and `dist/claude-code/<plugin>/` (Claude Code plugin)
- `dist/codex/<plugin>/` (Codex custom agents as TOML, plus the skills)
- `dist/codex-plugin/<plugin>/` and `.agents/plugins/marketplace.json` (Codex plugin: skills only, because Codex plugins cannot carry custom agents)
- `dist/roles-manifest.json` (team and agent roster, read by agent-office's role sync test; changes only when an agent is added, renamed or removed, or the plugin is renamed; when it changes, refresh the fixed copy in agent-office, `crates/office-core/tests/fixtures/roles-manifest.json`)

`dist/<tool>/<plugin>/` is one plugin per tool for every team, not one per team.

Commit sources and regenerated outputs together. CI fails when they are out of sync.

## 3. Teams

- One plugin (`gaisser-agents`) carries every team: each team contributes its agents plus one entry skill named like the team, invoked `/<plugin>:<team>` in Claude Code and `$<team>` in Codex.
- The main conversation orchestrates: the entry skill runs in the main session, and the subagents never talk to the user or to each other.
- Team names end in `-team` (for example `software-team`).
- A team may also hold a bridge skill named `<from>-to-<to>` (for example `product-to-build`). It sits in the team whose agents it runs, so its tokens stay validated, and it reads the other team's output as files. It is not an entry skill: the one-entry-skill-per-team rule is unchanged.
- A team may borrow another team's agents by plain name in any of its skills, because tokens only name the skill's own team; copy any shared contract and add a test that keeps the copies identical.

## 4. Improve an agent or skill

1. Edit the sources under `teams/<team>/`.
2. Run `py -3 scripts/build.py` (or `python3 scripts/build.py`). Python 3.11 or later is required.
3. Bump `plugin.version` in `catalog.json` (not in `team.json`): MAJOR for removing or renaming an agent or skill or an incompatible role change, MINOR for adding an agent, skill, or capability, PATCH for wording.
4. Commit everything.

## 5. Add an agent

A role deserves to be an agent only when it needs a context of its own, for at least one of these: independent verification (a reviewer or tester that did not write the work), real parallelism, or heavy intermediate output that would flood the main conversation. A role that only adds procedure and knowledge is a role skill (section 9): a separate agent would add a handoff that loses context.

1. Create `teams/<team>/agents/<name>/agent.json` with `name`, `description` (40 to 400 chars, containing "Use "), `capabilities`, `model`, and optionally `effort` (forbidden when the model tier is `fast`).
2. Create `teams/<team>/agents/<name>/prompt.md` with the template: starts with "You are", then the headings `## When invoked`, `## Process`, `## Output format`, `## Boundaries` in that order, 25 to 80 lines, ending with the two standard Boundaries bullets.
3. The agent name must start with the team's `agentPrefix` from `team.json`. Agent names are flat inside the plugin and unique across the whole catalog.
4. List the agent in the entry skill's `skill.json` `agents` (and reference it with a `{{agent:NAME}}` token).
5. Add a row to the README catalog.
6. Build.

## 6. Add a team

Open an issue first. Then:

1. Create `teams/<team>/team.json`, with a required `agentPrefix` that no other team uses (for example `content-`). There is no `version` in `team.json`.
2. Set `targets` (`claude-code`, `codex`, or both).
3. Add the agents.
4. Add the entry skill `teams/<team>/skills/<team>/`, with a mode or flow section, a final report, and a single-session fallback.
5. Add the team to `teams` in `catalog.json`.
6. Update the README (teams table and catalog section).
7. Build, check, validate with `claude plugin validate`, and run the tests.

## 7. Rename or retire a team

Add an entry to `renames` in `catalog.json`: the old plugin name maps to the current plugin name, or to `null` to retire it. Renames target the plugin name, not a team name. Never edit or reuse old entries. Add a migration note to the README.

## 8. Neutral metadata reference

| Capability | Claude Code `tools` | Codex |
|---|---|---|
| `read` (required) | Read, Grep, Glob | always allowed |
| `edit` | Edit | `workspace-write` sandbox |
| `write` | Write | `workspace-write` sandbox |
| `notebook` | NotebookEdit | `workspace-write` sandbox |
| `shell` | Bash, PowerShell | commands run within the sandbox |
| `lsp` | LSP | not mapped |
| `web` | WebFetch, WebSearch | not mapped |

- Model tiers: `deep` (opus), `standard` (sonnet), `fast` (haiku, no effort), `session` (`model: inherit`, the model of the main conversation). Codex does not set a model.
- Effort: `low`, `medium`, `high`, `xhigh`, `max`; it maps to Claude `effort` and Codex `model_reasoning_effort`.
- `capabilities: "inherit"` gives the agent every tool of the session (including MCP tools) except launching other agents; use it only for MCP-dependent agents and for the architect (decision 0016). Claude output gets `disallowedTools: Agent` and no `tools` line, and Codex output gets no `sandbox_mode`.
- `effort` is optional for `deep` and `standard` (omitted means the session's value) and forbidden for `fast`.
- Codex agent names: hyphens become underscores in the TOML `name` and in Codex skill tokens (`x-helper` becomes `x_helper`); the file name keeps its hyphens. Reserved Codex names are checked before and after the mapping.
- The color is set per team in `team.json` and applies to Claude Code only.
- `targets` in `team.json` filters which trees a team's components are emitted into inside the shared plugin: `claude-code`, `codex`, or both. A team that targets only `claude-code` adds nothing under `dist/codex*/`. A tool's plugin manifest is written once, when at least one team targets it.

## 9. Skills

| Kind | How it is recognized | Example |
|---|---|---|
| Entry | named like the team, one per team | `software-team` |
| Bridge | named `<from>-to-<to>`, never a role skill, even with its team's prefix | `product-to-build` |
| Role | starts with the team's `agentPrefix` and is not the entry skill | `product-spec` |

A role skill holds the procedure and knowledge of a role; the main conversation applies it, or an agent that is given the path of its `SKILL.md`. The build checks its contract:

- `description` of 40 to 300 chars containing "Use ", and no `agents` key, so no agent tokens.
- `instructions.md` starts with `# <Role>`, has `## When to use`, `## How to work`, `## Checks`, `## Never`, and `## Report` in that order, lists at least one bullet under `## Never`, and is at most 120 lines.
- One of the first 10 lines starts with "Never " and states the key prohibitions, so they survive compaction.
- A name is an agent or a skill, never both, and the README mentions every skill.

A skill cannot restrict tools: write every prohibition in `## Never`. Write it for the main conversation and for a subagent: ask the user when talking to them, otherwise report the open question.

- `teams/<team>/skills/<name>/skill.json`: `name`, `description` (40 to 1024 chars), optional `argumentHint`, `modelInvocable`, and `agents` (which must belong to the same team).
- `teams/<team>/skills/<name>/instructions.md`: the body. Refer to agents with `{{agent:NAME}}` tokens; they render as `<plugin>:NAME` for Claude Code and `NAME` (hyphens to underscores) for Codex. Every token must name an agent listed in `skill.json`.
- Entry and bridge skills keep a single-session fallback section so they work without subagents.
- Limits: 500 lines, 1024-character description.
- Skill files: `assets/` and `references/` are flat folders of text files only (`md`, `txt`, `json`, `csv`, `yaml`, `yml`, lowercase kebab-case names), at most 64 KiB each, and are copied verbatim into every generated plugin.
- Project context files convention: teams never ship personal or brand data (voice, people, palettes, fonts, photos). The entry skill declares them in a `## Project context` section (file, default path, template, required). The default path is `team-context/<team>/<file>.md`, overridable in the project's CLAUDE.md or AGENTS.md. If a required file is missing, the skill copies its template from `assets/`, asks the user to fill it in, and stops; the resolved paths are passed to every subagent. Binary inputs such as fonts stay in the user's project and `.gitignore` excludes font files.
- A skill may read a sibling skill of the plugin through `../<skill>/` (for example `ship-to-content` reads `../content-team/`), because every install ships all skills as siblings. Add a test that every such path exists.
- The software-team skill holds the canonical handoff template; the architect prompt repeats its six field names in order, and a test keeps them in sync.

## 10. Built and planned teams

- `software-team`: built. Architect, engineer, test engineer, and code reviewer for code changes, a debugger and a security reviewer when needed, and role skills for devops, databases, diagrams, and docs, on both targets.
- `content-team`: built. Three agents (scout, designer, QA) and two role skills (brand, writer) for social content, on both targets. Local coded rendering is the default path; remote design tools are optional.
- `product-team`: built. Three agents (discovery, UX, reviewer) and one role skill (spec) take an idea to a closed product plan with three approval gates, on both targets. It plans only and hands the spec to `software-team`.
- `game-team`: built. One agent (QA) and four role files (designer, programmer, technical artist, network) for original games in any engine, with per-engine references and the software team's agents borrowed for planning, building, and review, on both targets.
- Bridge skills: `product-to-build` (in `software-team`) builds a closed product plan slice by slice, and `ship-to-content` (in `content-team`) turns shipped work into reviewed content drafts.
- `finance-team`: to be designed with the owner first.

## 11. Test locally

- `py -3 scripts/build.py --check`
- `py -3 -m unittest discover -s scripts/tests -v`
- `claude plugin validate . --strict` and `claude plugin validate dist/claude-code/gaisser-agents --strict`
- `claude --plugin-dir ./dist/claude-code/gaisser-agents`
- The install scripts with `--base` (or `-Base`) pointing at a temporary folder. Never use your real home folder while testing.

## 12. New tools, and the pull request checklist

Adapters live in `scripts/build.py`. See the Roadmap in the README and open an issue before starting.

- [ ] Sources edited, never `dist/` by hand
- [ ] `py -3 scripts/build.py` run and outputs committed
- [ ] `plugin.version` bumped in `catalog.json` when anything under `dist/` changed
- [ ] README catalog updated
- [ ] `py -3 scripts/build.py --check` reports 0 errors
