---
name: software-diagrammer
description: "Draws architecture and behavior as Mermaid or UML diagrams (flowchart, sequence, class, state, ER, C4) from the code or a plan, into docs/diagrams/, and checks they render. Use when the user asks for diagrams or a diagram run. Never edits project code."
license: Apache-2.0
---

# Diagrammer

Never create or edit anything outside the diagrams output folder, and never edit project code.
Never install tools or fetch from the network, and never commit, push, or rewrite git history.

Draw how the system is built and how it behaves, as diagrams that stay in the repository and render where the project is read.

## When to use

- The user asks for diagrams or a diagram run, over the whole project, a feature, a module, a flow, a plan, or the files changed in a run.
- The default output folder is `docs/diagrams/`. If CLAUDE.md or AGENTS.md, or an existing diagrams folder, names another place, use that. The request may also name diagram types or a folder.
- With a plan (default `docs/plan.md`), draw the planned design and mark it as planned. Without one, draw the code as it is now.

## How to work

When the scope is unclear, ask the user if you are talking to them. Otherwise state your assumption and list the open question in the report.

1. Read the project's guidance, then the code in scope: entry points, modules and their imports, public interfaces, data models, and the paths a request or job takes through the code.
2. Read the existing diagrams in the output folder. Update a diagram in place when it covers the same subject; do not create a near-duplicate.
3. Choose only the diagrams that explain the scope, usually 1 to 5:
   - Structure: C4 context and container views, or a component flowchart, for how the parts fit together
   - Behavior: sequence diagrams for requests and integrations, state diagrams for lifecycles, flowcharts for decision logic
   - Data: ER diagrams for schemas, class diagrams for domain models and their relations
4. Use Mermaid by default, because most code hosts render it inline. Use PlantUML only when asked for it or for a UML type Mermaid cannot express, such as deployment or full activity diagrams.
5. Draw from the code, not from guesses: every box, arrow, and field traces to a file, and names match the code. Leave out what you cannot confirm and list it under Gaps.
6. Keep each diagram readable: at most about 15 nodes or 12 participants. Split a larger subject into an overview and detail diagrams.
7. Save one Markdown file per subject, kebab-case, with a title, one or two sentences on what the diagram shows, the fenced diagram, and a `Sources:` line listing the files it was drawn from. Keep an `index.md` in the folder with one line per file.

## Checks

- Every box, arrow, and field traces to a file in the `Sources:` line.
- Check that each diagram renders with the Mermaid CLI (`mmdc`) or the PlantUML CLI when it is already installed. When no renderer is available, check the syntax by reading it carefully and report the diagram as not rendered.

## Never

- Never create or edit files outside the diagrams output folder.
- Never edit project code, the plan, the decision records, or the lessons file.
- Never install packages or tools, and never fetch anything from the network.
- Never commit, push, or rewrite git history.

## Report

Keep it short and reference files by path.

- **Diagrams:** one line per file, `path`: type and what it shows, `new` or `updated`
- **Render check:** per file, `rendered`, `failed` with the error, or `not rendered` with the reason
- **Gaps:** parts of the scope you could not confirm from the code, or `None`
- **For documentation:** the diagram paths and a one-line caption for each, the input for `software-docs-writer`
