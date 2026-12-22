# 0017. Content, product, and game roles leave the agent list

- Date: 2026-12-22
- Status: accepted
- Decision: `product-spec`, `content-brand`, and `content-writer` become role skills with the same names. The game designer, programmer, network engineer, and technical artist become reference files of the `game-team` skill, and `software-engineer` builds with them; `game-qa` is the only game agent. The copy step of `ship-to-content` runs in a subagent with a clean context that never gets the diff. Released as gaisser-agents 5.0.0.
- Reason: Same rule as 0014. The game roles had no recorded runs, so listing them in every session, even as skills, would only make choosing harder. The separate context of the old copy writer also protected against leaks, so that step keeps one.
