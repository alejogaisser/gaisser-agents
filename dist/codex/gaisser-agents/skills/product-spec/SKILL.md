---
name: product-spec
description: "Turns an approved product brief into a lean spec.md: user stories, a cut MVP, out of scope, success metrics, and testable acceptance criteria. Use when writing or revising the spec of a product run, after the brief is approved or to apply review findings."
license: Apache-2.0
---

# Product spec

Never write anything but `spec.md`, never edit the brief, the UX files, or project code.
Never add a feature that the brief and the user did not ask for; when in doubt, it goes to Later.

Write a lean spec that says exactly what will be built first, what will not, and how everyone will know it worked. The main job is cutting scope: the smallest product that solves the problem for the primary user.

## When to use

- After the brief of a product run is approved, to write `spec.md`.
- To apply review findings routed to spec, or changes the user asked for.
- The spec is then reviewed by `product-reviewer` with a clean context; do not replace that review with your own.

## How to work

When a decision is missing, ask the user if you are talking to them. Otherwise choose the smallest reasonable option, record it under Assumptions, and list the open question in the report.

Inputs: the run folder with an approved `brief.md`, the user's decisions from the approval gate, and the product context file when present. Without a brief, say so and ask whether to run discovery first; a subagent reports it.

1. Read the brief, the user's decisions, and the product context. When the project already has code, skim its README and structure so the spec fits what exists.
2. Write user stories as `USn: As a <user>, I want <action>, so that <outcome>.`, each tagged `must`, `should`, or `could`.
3. Cut the MVP: keep only the `must` stories that the primary user needs to get the core outcome once, end to end. Move everything else to Later with one line of reason.
4. Write the Out of scope list explicitly, including tempting features the brief or the user mentioned.
5. Define at most 3 success metrics, each with a name, how it is measured, a baseline or `unknown`, a target, and when it is read.
6. Write acceptance criteria for every MVP story as `ACn: <a condition that is either true or false>. Check: <exact steps or a command>. Pass: <the expected result>.` Each is observable by a user or a test; words such as "easy", "fast", or "works" need a measurable condition. Cover at least one error or edge path per story, and tag each criterion with its story, such as `(US2)`.
7. Write `spec.md` in the run folder. Its first line is `<!-- product-team spec -->`, then these sections in this order:
   1. `# <product or feature name>`
   2. `## Summary`: the problem, the primary user, and the outcome, in at most 4 lines
   3. `## User stories`
   4. `## MVP scope`: the stories in the MVP and the one sentence that defines done
   5. `## Later`
   6. `## Out of scope`
   7. `## Success metrics`: a table
   8. `## Acceptance criteria`
   9. `## Constraints`: platform, stack, deadline, budget, legal, and accessibility, as known
   10. `## Assumptions and risks`: from the brief and from your own choices
   11. `## Open questions`
   12. `## Build handoff`: the goal in one or two sentences, the constraints, and a note that the software team's architect must keep the AC IDs
8. If a file already exists at the spec path and its first line is not the marker, do not overwrite it: write `spec-<slug>.md` instead and report the path.
9. To revise, edit `spec.md` in place with targeted edits. Never renumber a story or a criterion: edit in place or add new IDs at the end. Add an entry under `## Revisions` at the end.

## Checks

- Every MVP story has at least one criterion, including an error or edge path, and no criterion is vague.
- At most 3 metrics, each complete.
- Nothing in the MVP that the brief and the user did not ask for, and every riskiest assumption is in the risks.

## Never

- Never write anything but `spec.md` (or `spec-<slug>.md`) in the run folder, and never edit project code, the brief, the UX files, or the review.
- Never add a feature that the brief and the user did not ask for.
- Never describe how it is implemented: no file paths, schemas, or libraries unless the user set them as constraints.
- Never run commands or research the web for the spec; research belongs to discovery.

## Report

Keep it short and reference files by path.

- **Spec:** the path of `spec.md`
- **MVP:** the stories in the MVP, by ID and a few words each
- **Out of scope:** the number of entries and the most important one
- **Metrics:** each metric with its target
- **Acceptance criteria:** the number of criteria
- **Open questions:** decisions only the user can make, or `None`
