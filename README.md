# gaisser-agents

Agent teams for Claude Code, Codex, and more. Call a team by domain: each team has its subagents and one entry skill that runs them. All teams ship in one plugin, `gaisser-agents`, written once and generated for each tool. Installing it installs every team.

![ci](https://github.com/alejogaisser/gaisser-agents/actions/workflows/ci.yml/badge.svg)

## Teams

| Team | Call it | Agents | Tools |
|---|---|---|---|
| `software-team` | `/gaisser-agents:software-team` (Claude Code), `$gaisser-agents:software-team` (Codex plugin) or `$software-team` (Codex manual install) | `software-architect`, `software-engineer`, `software-test-engineer`, `software-code-reviewer`; when needed: `software-debugger`, `software-security-reviewer`; role skills: `software-devops`, `software-db-engineer`, `software-diagrammer`, `software-docs-writer` | Claude Code, Codex |
| `content-team` | `/gaisser-agents:content-team` (Claude Code), `$gaisser-agents:content-team` (Codex plugin) or `$content-team` (Codex manual install) | `content-scout`, `content-designer`, `content-qa`; role skills: `content-brand`, `content-writer` | Claude Code, Codex |
| `product-team` | `/gaisser-agents:product-team` (Claude Code), `$gaisser-agents:product-team` (Codex plugin) or `$product-team` (Codex manual install) | `product-discovery`, `product-ux`, `product-reviewer`; role skill: `product-spec` | Claude Code, Codex |
| `game-team` | `/gaisser-agents:game-team` (Claude Code), `$gaisser-agents:game-team` (Codex plugin) or `$game-team` (Codex manual install) | `game-qa`; design, programming, technical art, and networking are role files in the skill | Claude Code, Codex |

The main conversation runs the team's skill and is the only one that talks to you. The subagents never talk to you and never delegate to each other.

### Bridge skills

A bridge skill connects two teams: it reads one team's files and runs the other team's agents. Each lives in the team whose agents it runs.

| Skill | Team | Call it | What it does |
|---|---|---|---|
| `product-to-build` | `software-team` | `/gaisser-agents:product-to-build docs/product/<slug>/` (Claude Code), `$gaisser-agents:product-to-build` (Codex plugin) or `$product-to-build` (Codex manual install) | Takes a closed product-team run folder, architects the MVP once, splits it into ordered slices with one brief each, waits for your approval, then builds slice by slice with the engineer, the test engineer, and the code reviewer, running independent slices in parallel, with at most 2 fix cycles per slice and a coverage report per acceptance criterion |
| `ship-to-content` | `content-team` | `/gaisser-agents:ship-to-content <PR, tag, range, or changelog>` (Claude Code), `$gaisser-agents:ship-to-content` (Codex plugin) or `$ship-to-content` (Codex manual install) | Turns a merged PR, tag, commit range, or changelog into reviewed build-in-public drafts: read-only extraction, a redaction step you approve at a ship gate, a light scout, copy, design, QA, and a leak scan. Drafts only, it never posts |

Next: `finance-team`.

Authors edit tool-neutral sources (`catalog.json` and `teams/<team>/`); `scripts/build.py` validates them and generates the per-tool files under `dist/`, plus the marketplace manifests for both tools.

## Install for Claude Code

```
/plugin marketplace add alejogaisser/gaisser-agents
/plugin install gaisser-agents@gaisser-agents
```

The same works from a shell with `claude plugin marketplace add ...` and `claude plugin install ...`.

To install from a local checkout instead of GitHub, add the marketplace by relative path from the
repository root, then install as above:

```
claude plugin marketplace add ./
claude plugin install gaisser-agents@gaisser-agents
```

The path must point at the folder holding `.claude-plugin/marketplace.json`, not at `dist/`. An absolute
Windows path with backslashes is rejected; use `./` from the repository root, or forward slashes. A local
install does not auto-update: rebuild, then re-add or update the marketplace to pick up changes.

- Run `/reload-plugins` or start a new session, then check with `claude plugin details gaisser-agents`.
- Updates: auto-update is off by default for community marketplaces. Enable it under `/plugin` > Marketplaces, or run `/plugin marketplace update gaisser-agents`.
- Removal: `claude plugin uninstall gaisser-agents@gaisser-agents`.
- Team setup, in `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "gaisser-agents": { "source": { "source": "github", "repo": "alejogaisser/gaisser-agents" } }
  },
  "enabledPlugins": { "gaisser-agents@gaisser-agents": true }
}
```

## Install for Codex

Codex plugins can carry skills but not custom agents, so Codex needs two steps: the plugin for the skills, and the install script for the subagents of every team.

1. Add the marketplace and install the plugin (the `software-team`, `content-team`, `product-team`, and `game-team` skills, the `product-to-build` and `ship-to-content` bridge skills, and the skill of every team added later):

   ```
   codex plugin marketplace add alejogaisser/gaisser-agents
   ```

   Then install `gaisser-agents` from the `gaisser-agents` marketplace in Codex's plugin browser.
2. Install the subagents. Clone the repository and run the installer with `--agents-only`:

   ```
   git clone https://github.com/alejogaisser/gaisser-agents.git
   cd gaisser-agents
   bash install.sh --target codex --plugin gaisser-agents --agents-only
   ```

   On Windows: `powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target codex -Plugin gaisser-agents -AgentsOnly`.

- Where the agents go: `~/.codex/agents/*.toml` (or `$CODEX_HOME/agents`). For a single project, add `--base <project folder>`, which installs into `.codex/agents/`.
- Use the plugin OR the installer's skill, not both: both provide the team skills under the same names. Without the plugin, drop `--agents-only` and the installer also copies each team's skill to `~/.agents/skills/<team>/`.
- The single-session fallback works with the plugin alone, without the subagents.
- Restart Codex, then use `$gaisser-agents:<team> <task>` with the plugin, or `$<team> <task>` with the manual install (for example `software-team` or `content-team`), or ask Codex to spawn an agent such as `software_architect` or `content_scout`.
- Updating: `git pull`, then re-run the installer with `--force`; update the plugin from Codex.

## Call a team

```
/gaisser-agents:software-team add rate limiting to the API with checkpoints
/software-team add rate limiting to the API with checkpoints
$gaisser-agents:software-team add rate limiting to the API with checkpoints
$software-team add rate limiting to the API with checkpoints
```

The same forms work for every team: replace `software-team` with `content-team` and the task with a content brief, with `product-team` and the task with an idea to plan, or with `game-team` and the task with a game to make, for example `/game-team make a 2D platformer prototype in Godot`. For a bridge skill, use its own name: `/product-to-build docs/product/<slug>/` builds a closed product plan, and `/ship-to-content` with a PR turns it into a post. The first form is the full plugin-scoped name. The short `/software-team` works while no other skill claims that name. Codex prefixes a skill that comes from a plugin, so the plugin install is `$gaisser-agents:software-team` and the manual install, which copies a loose skill file, is `$software-team`.

Router tip for your CLAUDE.md or AGENTS.md:

```
For non-trivial code changes, use the software-team skill (/software-team in Claude Code, $gaisser-agents:software-team in Codex).
For content pieces (carousels, posts, scripts), use the content-team skill (/content-team in Claude Code, $gaisser-agents:content-team in Codex).
To turn an idea into a closed product plan before building, use the product-team skill (/product-team in Claude Code, $gaisser-agents:product-team in Codex).
For games in any engine (Unity, Unreal, Godot, Roblox, web), use the game-team skill (/game-team in Claude Code, $gaisser-agents:game-team in Codex).
To build a closed product plan slice by slice, use the product-to-build skill (/product-to-build in Claude Code, $gaisser-agents:product-to-build in Codex).
To turn a merged PR or a release into build-in-public content, use the ship-to-content skill (/ship-to-content in Claude Code, $gaisser-agents:ship-to-content in Codex).
For work on a single role, name the scoped agent, for example gaisser-agents:software-architect.
Small changes (typos, one-line fixes) are made directly, without delegating.
```

## Migrating from 4.x

5.0.0 goes from 25 agents to 13. Twelve agents are gone:

| Retired agent | Use instead |
|---|---|
| `software-devops` | the `software-devops` skill |
| `software-db-engineer` | the `software-db-engineer` skill |
| `software-diagrammer` | the `software-diagrammer` skill |
| `software-docs-writer` | the `software-docs-writer` skill |
| `software-performance-reviewer` | `software-code-reviewer`, which now covers performance |
| `product-spec` | the `product-spec` skill |
| `content-brand` | the `content-brand` skill |
| `content-writer` | the `content-writer` skill |
| `game-designer`, `game-programmer`, `game-network-engineer`, `game-technical-artist` | the `game-team` skill, which reads each role from its own `references/` folder when a run needs it |

- Asking in plain words ("use the db engineer for this migration") now loads the skill, and `/gaisser-agents:software-devops` calls it. Calling a retired agent by its exact name fails with "agent type not found".
- Remove permission rules such as `Agent(gaisser-agents:software-devops)`; they no longer match anything.
- Installer users: run `git pull`, re-run the installer with `-Force` (`--force`), then delete the stale agent files by hand, because the installers never delete: `software-{devops,db-engineer,diagrammer,docs-writer,performance-reviewer}.md`, `product-spec.md`, `content-{brand,writer}.md`, and `game-{designer,programmer,network-engineer,technical-artist}.md` in `~/.claude/agents/` and the `.toml` files of the same names in `~/.codex/agents/`. Until you do, the old agents stay callable with their old prompts.
- The default flow changed: the architect now runs only for large or ambiguous changes. Say "full flow" for architect first. Update your CLAUDE.md or AGENTS.md if it describes the old flow.
- The plan handoff has a new `Why` field. Older plans without it still work.

### Enforce the prohibitions

An agent's tool list blocked what it could not do. A skill only says it, so its `## Never` section guides the model but does not stop it. To enforce the important ones in Claude Code, add permission rules to your `settings.json`, for example:

```json
{
  "permissions": {
    "deny": ["Bash(docker push *)", "Bash(npm publish *)", "Bash(terraform apply *)", "Bash(kubectl apply *)"],
    "ask": ["Bash(git push *)", "Bash(gh release create *)"]
  }
}
```

Repeat them as `PowerShell(...)` on Windows. Rules on command text can be worked around, so for databases the real protection is to keep production credentials out of the environment.

## Migrating from gaisser-agents 3.x

In 4.0.0 the dev team became the software team, and its agents were renamed.

| Before | After |
|---|---|
| `/gaisser-agents:dev-team`, `/dev-team` | `/gaisser-agents:software-team`, `/software-team` |
| `$gaisser-agents:dev-team`, `$dev-team` | `$gaisser-agents:software-team`, `$software-team` |
| `dev-architect` (Codex `dev_architect`) | `software-architect` (Codex `software_architect`) |
| `dev-coder` (Codex `dev_coder`) | `software-engineer` (Codex `software_engineer`) |
| `dev-tester` (Codex `dev_tester`) | `software-test-engineer` (Codex `software_test_engineer`) |

- Plugin users (Claude Code and Codex): update the plugin. The plugin name is unchanged, so no renames entry is needed, but skills and agents have no renames map: update anything that calls the old names, such as a router tip in your CLAUDE.md or AGENTS.md.
- Installer users: run `git pull`, re-run the installer with `-Force` (`--force`), then delete the stale files by hand: `~/.claude/agents/dev-{architect,coder,tester}.md`, `~/.codex/agents/dev-{architect,coder,tester}.toml`, and the `dev-team` skill folder in `~/.claude/skills/` or `~/.agents/skills/`. The installers never delete files.
- Plans written with the old `<!-- dev-team plan -->` marker are still recognized and overwritten.

## Migrating from dev-team 2.0.0

`dev-team` 2.0.0 was a plugin of its own. Since 3.0.0 every team ships in the single plugin `gaisser-agents`, and the agents carry a team prefix (`dev-` in 3.x, `software-` since 4.0.0).

- Claude Code marketplace users:
  - The marketplace carries `"renames": {"dev-pipeline": "dev-team", "dev-team": "gaisser-agents"}`.
  - On Claude Code v2.1.193 or later, run `/plugin marketplace update gaisser-agents` first, then `/plugin install gaisser-agents@gaisser-agents` once. Renames rewrites your `enabledPlugins` key to the new name.
  - On older versions, uninstall `dev-team@gaisser-agents` first, then install `gaisser-agents@gaisser-agents`.
- Codex plugin users: run `codex plugin marketplace upgrade gaisser-agents`, uninstall the `dev-team` plugin, and install `gaisser-agents`.
- Installer users:
  1. Run `git pull`.
  2. Run `install.ps1 -Target all -Plugin gaisser-agents -Force` (or the `install.sh` equivalent).
  3. Delete the stale unprefixed agent files by hand: `~/.claude/agents/{architect,coder,tester}.md` and `~/.codex/agents/{architect,coder,tester}.toml`. The installers never delete files, and the old agents stay callable until you do.

| Before | After |
|---|---|
| `/dev-team` (plugin `dev-team`) | `/gaisser-agents:software-team` |
| `$dev-team` (plugin `dev-team`) | `$gaisser-agents:software-team` |
| `dev-team:architect` | `gaisser-agents:software-architect` |
| Codex agent `architect` | Codex agent `software_architect` |

## Migrating from dev-pipeline

`dev-pipeline` became `dev-team` 2.0.0.

- Claude Code marketplace users: the rename chain `dev-pipeline` -> `dev-team` -> `gaisser-agents` is followed from the oldest name, so follow the 2.0.0 steps above.
- Codex plugin users: run `codex plugin marketplace upgrade gaisser-agents`, uninstall `dev-pipeline`, and install `gaisser-agents`.
- Installer users:
  1. Run `git pull`.
  2. Run `install.ps1 -Target codex -Plugin gaisser-agents -Force` (or the `install.sh` equivalent).
  3. Delete `~/.agents/skills/pipeline/` or `~/.claude/skills/pipeline/` by hand. The installers never delete files.

| Before | After |
|---|---|
| `/dev-pipeline:pipeline` | `/gaisser-agents:software-team` |
| `$pipeline` | `$gaisser-agents:software-team` |
| `dev-pipeline:<agent>` | `gaisser-agents:software-<role>` (see the 3.x table) |

Existing plans that carry the old marker are still overwritten.

## Catalog

### software-team

| Agent | What it does | Claude Code | Codex |
|---|---|---|---|
| `software-architect` | Large or ambiguous changes: questions the request, checks assumptions by running code, and writes the plan with its handoff and acceptance criteria; keeps decision records and lessons; never edits project code | session model, effort high; every tool of the session except launching agents | effort high, session sandbox |
| `software-engineer` | Implements a brief, a plan, or one slice; decides the internal design; delivers with build and tests green and evidence per criterion | sonnet (opus for hard parts), effort high; Read, Grep, Glob, Edit, Write, NotebookEdit, Shell, LSP | effort high, workspace-write |
| `software-test-engineer` | Breaks the change: bad input, permissions, odd states, boundaries, and things that must fail; settles each acceptance criterion with evidence, at a short or full level; does not fix production code | sonnet, effort medium; Read, Grep, Glob, Edit, Write, Shell | effort medium, workspace-write |
| `software-code-reviewer` | Finds what no test tried: wrong logic, permission and data-ownership checks, broken callers and contracts, tests that cannot fail, scope, and performance backed by a measurement or a cost argument; never edits files | opus, effort high; Read, Grep, Glob, Shell | effort high, read-only |
| `software-debugger` | Unknown bugs: reproduces the bug, isolates its root cause with evidence, leaves a failing reproduction test, and proposes a fix classified as implementation or design; never fixes production code | opus, effort high; Read, Grep, Glob, Edit, Write, Shell | effort high, workspace-write |
| `software-security-reviewer` | Risky changes and on call: injection, auth, secrets, input handling, configuration, and dependencies, with installed scanners; never edits files | opus, effort high; Read, Grep, Glob, Shell | effort high, read-only |

`Shell` is Bash plus PowerShell.

Role skills hold a specialist's know-how without a separate agent. The team passes the skill's path to the engineer, or follows it itself:

| Skill | Used for |
|---|---|
| `software-devops` | CI, builds, containers, releases, and environment configuration |
| `software-db-engineer` | Schemas, migrations, indexes, and queries |
| `software-diagrammer` | Architecture and behavior diagrams |
| `software-docs-writer` | README, guides, reference, and changelog |

A table of the same kind in your CLAUDE.md or AGENTS.md wins over this one, and the final report says which skill was used and why.

Skill: `/gaisser-agents:software-team` (short form `/software-team`) in Claude Code, and `$gaisser-agents:software-team` in Codex with the plugin or `$software-team` with the manual install. One plugin carries every team, so installing it installs all of them. The same team also holds the `product-to-build` bridge skill, which builds a closed product plan slice by slice.

How the software team works:

| Your change | Route |
|---|---|
| Small and not risky: a typo, a one-line fix, or something you are still defining | Made directly, with no agents |
| Clear and within the current architecture, even across several files | A brief from the main conversation, then `software-engineer`, then `software-test-engineer` and `software-code-reviewer` in parallel |
| Large or ambiguous: competing designs, a changed contract or data owner, hard to reverse, or several engineers with unclear interfaces | `software-architect`, your approval, the engineer or engineers, then the tester and the reviewer |
| A bug with an unknown cause | `software-debugger`, then the route its result calls for |

- Approval: the team stops before any code when a change touches more than 3 files, changes the architecture, or uses several engineers, and on every large route.
- Risky changes (permissions, secrets or personal data, money, stored data, concurrency, external input) get the tester at `full` level and `software-security-reviewer`, and the team tells you.
- Calls: "full flow" forces the large route, "without review" leaves out the code reviewer, "review" runs the security and code reviewers, "debug" runs the debugger, and one role by name runs that agent alone, for example "just the tester" or "only the reviewer". Add "with checkpoints" or "step by step" to stop after every stage.
- Parallel engineers: up to 3, only for independent parts that share no file, each in its own worktree with written contracts. Approving such a plan allows local commits and integrating the engineers' branches into the work branch; the team never pushes, opens a pull request, or merges into another branch without asking. On Codex they run one at a time.
- While agents work in the background, the main conversation says who is doing what and stays available.
- Reviewers get the goal, the criteria, and the files touched, but not the engineer's explanation of its choices. A `critical` or `high` finding is confirmed against the code before it is fixed, and unconfirmed ones are reported as discarded with the reason.
- Fixes go back to the engineer that wrote the code, and after any fix the suite runs again and the tester re-checks what it could affect. There are at most 2 fix cycles in total, then the team asks you.
- Handoff: every brief or plan starts with a handoff with the fields Goal, Why, Context, Constraints, Files to touch, Out of scope, and Acceptance criteria.
- Acceptance criteria are pass or fail checks written before any code exists. The test engineer reports each one (`pass`, `fail`, or `not tested`).
- Project memory: `docs/decisions/` (one short record per decision) and `docs/lessons-learned.md`. The architect writes them when it ran, otherwise the main conversation does. Rename them or turn them off in your CLAUDE.md or AGENTS.md; an existing `docs/adr/` folder is reused.
- Plan markers: the plan file starts with `<!-- software-team plan -->`; the older `<!-- dev-team plan -->` and `<!-- dev-pipeline plan -->` markers are still recognized. A file that lacks all three is never overwritten; the plan goes to `docs/plan-<task-slug>.md` instead.
- It always ends with a five-section report: request and status, changes, flow, tests, review.
- Single-session fallback: if subagents are disabled or not installed, the skill runs the same routes in the main conversation. You lose separate contexts, per-role model and effort, and per-role tool restrictions.
- On Codex, tool lists become a per-agent sandbox, the model is inherited from the session, and the agents are installed by script.

### content-team

| Agent | What it does | Claude Code | Codex |
|---|---|---|---|
| `content-scout` | Researches in depth (at least 12 dated sources, visual sites such as Pinterest, your image connectors), saves visual and motion references to `scout-refs/`, reads your real material (`material.md`) and platform signals first, then researches the angle you chose, writes hook patterns, states a timing hypothesis; keeps broad evidence apart from your own results | sonnet, effort high; inherits your session's tools, including connectors, read and search only | effort high, workspace-write |
| `content-designer` | Art-directs each piece, writes a composition and motion spec, and renders the local path from code: stills, fully animated video built with GSAP and captured frame by frame, and reels cut on the beat of licensed music, with optional design-skill scenes | sonnet, effort high; Read, Grep, Glob, Edit, Write, Shell | effort high, workspace-write |
| `content-qa` | Records one verdict per check, including motion quality, using machine checks and contact sheets instead of frame-by-frame review; does not fix content | sonnet, effort medium; Read, Grep, Glob, Write, Shell | effort medium, workspace-write |

Brand and copy are role skills that the main conversation applies itself, on your session's model:

| Role skill | What it does |
|---|---|
| `content-brand` | Builds or refreshes the profile and visual system from sources you supply and marks unsourced values for confirmation |
| `content-writer` | Generates and filters angles (`angles.md`) from your real material, then writes every string of the piece in your voice (hook bank, three drafts, punch-up in `drafts.md`), plus alt text |

Both used to be subagents. Ask for them by the same name and the skill loads. A skill cannot restrict tools, so its prohibitions guide the model and do not block it. In `ship-to-content`, the copy is written by a general-purpose subagent with a clean context that follows `content-writer` and never receives the diff. Manual installs keep the old agent files until you delete `content-brand` and `content-writer` from `~/.claude/agents/` or `~/.codex/agents/`.

Video renders need Node.js 18 or later and ffmpeg on your path; the designer installs GSAP and Playwright into each run's `code/` folder. The creative flow is: brief, material and signals, ideation, an Angle gate where you pick one of three finalists before any research or copy is spent, research, copy, then design and QA; the method lives in `creative-process.md`. The designer builds every piece on your installed design skills through a cached craft digest in `team-context/content-team/`, and follows the layout guide `layout-craft.md` with one critique pass against the scout's references. Music is optional: the scout sources it only from Openverse with CC0, public domain, or CC BY licences, and the designer detects beats offline with librosa on Python 3.14 or a Python 3.12 venv; without them the reel is silent and the gap is reported. The designer's guides (`motion-design.md`, `kinetic-typography.md`, `video-pipeline.md`, `visual-fx.md`, `design-skills.md`, `layout-craft.md`, `audio-beats.md`) and the scout's `scout-research.md` ship in the skill's `references/` folder, and `visual-system.md` has an optional `## 10. Motion` slot for your own motion rules.

Skill: `/gaisser-agents:content-team` (short form `/content-team`) in Claude Code, and `$gaisser-agents:content-team` in Codex with the plugin or `$content-team` with the manual install. The team ships no personal data: your brand facts live in `team-context/content-team/` in your own project (templates ship under the skill's `assets/`), the render path is chosen per format, and the team produces drafts only until you approve an outward action. The team also holds the `ship-to-content` bridge skill, which turns shipped work into drafts with a redaction step before anything reaches the agents.

### product-team

| Agent | What it does | Claude Code | Codex |
|---|---|---|---|
| `product-discovery` | Researches the problem behind an idea: users, today's workarounds, competitors, and evidence labelled `evidence`, `signal`, or `assumption`, plus the riskiest assumptions and how to test them; writes `brief.md` | sonnet, effort high; Read, Grep, Glob, Write, Web | effort high, workspace-write |
| `product-ux` | Designs flows, screens, states, microcopy, and accessibility notes, builds a self-contained clickable `ux/prototype.html`, and critiques its own rendered screens | sonnet, effort high; Read, Grep, Glob, Edit, Write, Shell | effort high, workspace-write |
| `product-reviewer` | Reviews the whole plan as a skeptic, traces every story to criteria and screens, and returns a `closed` or `open` verdict with findings routed to discovery, spec, UX, or you; never edits the plan | opus, effort medium; Read, Grep, Glob, Write | effort medium, workspace-write |

The spec is a role skill: the main conversation writes it with `product-spec`, which cuts the MVP and produces `spec.md` with user stories, Later, Out of scope, at most 3 success metrics with targets, and testable acceptance criteria in the software team's format. `product-reviewer` still reviews it with a clean context. `product-spec` used to be a subagent: ask for it by the same name and the skill loads. A skill cannot restrict tools, so its prohibitions guide the model and do not block it. Manual installs keep the old agent file until you delete `product-spec` from `~/.claude/agents/` or `~/.codex/agents/`.

The UX designer follows `references/ui-craft.md` (design tokens in one `:root` block, states, an accessibility floor, `#screen=` links) and screenshots its own prototype with your installed Chrome or Edge, and the reviewer checks that visual contract.

Skill: `/gaisser-agents:product-team` (short form `/product-team`) in Claude Code, and `$gaisser-agents:product-team` in Codex with the plugin or `$product-team` with the manual install. A run asks up to 5 intake questions, writes everything to `docs/product/<slug>/`, stops for your approval after the problem, the MVP scope, and the design, and allows at most 2 fix cycles after the review. The team plans and never builds: the final report hands the run folder to the `product-to-build` bridge skill, which slices the MVP and builds it with the software team. An optional `team-context/product-team/product.md` (template under the skill's `assets/`) gives every run your product's context.

Model choice follows Anthropic's model guide: reviewing, where judgment matters most, runs on Opus, and discovery, which is mostly research synthesis, and the prototype, which is mostly code and copy generation, run on Sonnet. The spec is written in the main conversation, on your session's model. The reviewer runs at effort medium, the current Opus default, because it reads a short, finished plan instead of researching.

### game-team

| Agent | What it does | Claude Code | Codex |
|---|---|---|---|
| `game-qa` | Verifies every acceptance criterion with the engine's test tools and headless runs, measures frame time and memory, writes a manual playtest checklist, and classifies failures as implementation or design; does not fix production code | sonnet, effort high; Read, Grep, Glob, Edit, Write, Shell | effort high, workspace-write |

The other kinds of work are role files under the skill's `references/`, read only when a run needs them. A role file cannot restrict tools, so each one states its prohibitions.

| Role file | What it covers | Who runs it |
|---|---|---|
| `role-designer.md` | Writes the GDD with pitch, pillars, core loop, mechanics with tunable numbers, controls, and a scope cut to a first playable, plus playtest questions; never writes code | the main conversation, with you |
| `role-programmer.md` | Gameplay code, engine-free logic with unit tests, and editor scripts that generate scenes, prefabs, and levels | `software-engineer` (borrowed) |
| `role-network.md` | On call: authority model, replication, RPCs or remote events with server-side validation, and lag handling | `software-engineer` (borrowed), on opus |
| `role-technical-artist.md` | Shaders, VFX, lighting, UI layout, and import settings through code, within budgets; provided or free licensed assets only, each recorded in `credits.md`; never generates art | the main conversation sources and licenses assets; `software-engineer` implements |

Skill: `/gaisser-agents:game-team` (short form `/game-team`) in Claude Code, and `$gaisser-agents:game-team` in Codex with the plugin or `$game-team` with the manual install. Asking for one role, for example just the designer, runs that role alone.

- Engine detection: the skill detects Unity, Unreal, Godot, Roblox (with Rojo), web engines, or another engine from the project's files, and passes only that engine's reference (`engine-*.md` under the skill's `references/`) to the agents. The references hold the verified build, test, and editor commands, and anything unverified is labelled.
- Core flow: `design (main, with you) -> design gate -> software-architect -> review gate -> software-engineer with the role files -> game-qa and software-code-reviewer -> (at most 2 fix cycles) -> record -> final report`. The two verification reports are merged into one list, and critical and high findings are confirmed against the code before a fix cycle.
- Borrowed agents: the software team's `software-architect` plans, `software-engineer` builds, and `software-code-reviewer` reviews code quality and performance beside QA. On call the skill also borrows `software-debugger` and `software-security-reviewer`, and it follows the `software-devops`, `software-diagrammer`, and `software-docs-writer` skills. The agents are named in plain text, and a test keeps the shared handoff template identical in both skills.
- Modes: composed run, checkpoints, jam (for a game jam or hackathon: a one-page GDD, a first playable in about a quarter of the time, increments, and a freeze point), single role, and direct.
- Limits: agents are strong at code, editor scripts, tests, command-line builds, and text formats, and weak at visual editing and art. The team generates scenes and levels from scripts, and puts what only a human can see on a playtest checklist. An engine MCP server is an optional editor bridge, never required.
- Originality: the team builds original games and never recreates a specific game's name, characters, art, music, levels, or look.
- Files: the game documents live in `docs/game/` in your project, and an optional `team-context/game-team/game.md` (template under the skill's `assets/`) holds the engine path, budgets, license policy, and jam rules.

Model choice: the network role runs on Opus because authority and server-side validation mistakes become exploits, the borrowed builders otherwise keep the engineer's default, QA runs on Sonnet at effort high because test runs with long logs are easy to get subtly wrong, and the design is written by the main conversation on your session's model.

## Manual install details

`install.sh` (macOS, Linux, Git Bash) and `install.ps1` (Windows PowerShell 5.1 and PowerShell 7) copy files without a plugin manager.

| install.sh | install.ps1 | Meaning |
|---|---|---|
| `-l`, `--list` | `-List` | List plugins for the target and exit |
| `-t`, `--target` | `-Target` | `claude` (default), `codex`, or `all` |
| `-p`, `--plugin` | `-Plugin` | Plugin name, `gaisser-agents` (repeatable or comma-separated) |
| `-a`, `--all` | `-All` | Every plugin (the whole catalog) |
| `-b`, `--base` | `-Base` | Home-like root (default: your home folder) |
| `-A`, `--agents-only` | `-AgentsOnly` | Codex: agents only, no skill (for plugin users) |
| `-f`, `--force` | `-Force` | Overwrite differing files after moving them to a backup |
| `-n`, `--dry-run` | `-DryRun` | Show what would happen |

- Existing files are skipped unless you pass force. With force, the old copy moves to `agent-catalog-backups/<timestamp>/` under `.claude/` or the Codex home.
- Claude manual installs are not namespaced: use `software-architect`, not `gaisser-agents:software-architect`; the skills are `/software-team`, `/content-team`, `/product-team`, `/game-team`, `/product-to-build`, and `/ship-to-content`. The bridge skill folders are `product-to-build` and `ship-to-content`.
- To remove: delete the installed files listed by `--list`.

## Customize, and name collisions

- Plugin agents are scoped, for example `gaisser-agents:software-architect`. The skill always uses the scoped names.
- Your own `~/.claude/agents/software-architect.md` (and so on) wins for the bare name, because user-level agents beat plugin agents. The skill uses the scoped names, so both can coexist. Name the scoped agent when you call one role directly.
- Agent and skill names are unique across teams, and every team has a required unique agent prefix (`software-`, `content-`, `product-`, and `game-` today).
- Copy an agent to `~/.claude/agents/` or `~/.codex/agents/` and edit it. The installers keep your files unless you pass force.

## Security and permissions

- Claude Code: every agent has an explicit tool allowlist, except `software-architect` and `content-scout`, which use the session's tools. Plugin agents cannot set permission modes, hooks, or MCP servers.
- Agents marked as using the session's tools get every tool of the session, including MCP tools, except launching other agents.
- Codex: each agent has a `sandbox_mode` (`read-only` or `workspace-write`) and your approval settings apply. Subagents inherit the session's sandbox.

## Troubleshooting

- Agents missing: reload plugins or restart the tool. Check `claude plugin list`, and for Codex the `~/.codex/agents` and plugin folders.
- Codex needs `[agents] enabled = true` (the default). Every team's agents follow the same rule. To change a role's reasoning effort, for example the architect's, edit `effort` in `teams/software-team/agents/software-architect/agent.json`, rebuild, or set `agents.default_subagent_reasoning_effort`.
- Windows: Claude's Bash tool needs Git for Windows; otherwise the agents use PowerShell.

## Roadmap

- More `content-team` formats, added only when a brief needs them.
- `finance-team` later.
- A knowledge team that connects to the project memory, later.
- More tools as adapters: Antigravity, GitHub Copilot, Cursor, Gemini CLI, OpenCode.

Suggestions welcome as issues.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Building needs Python 3.11 or later.

## License and name

Apache-2.0 (see `LICENSE` and `NOTICE`). If you redistribute this project or a modified version, keep the `NOTICE` attribution.

The license grants no rights to the project name or the author's name (Apache-2.0 section 6): published forks should use a different name.
