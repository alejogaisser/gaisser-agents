# 0014. Four software roles become skills and performance review joins the code reviewer

- Date: 2026-12-22
- Status: accepted
- Decision: `software-devops`, `software-db-engineer`, `software-diagrammer`, and `software-docs-writer` stop being agents and become role skills with the same names, passed to the engineer by path or followed by the main conversation. `software-performance-reviewer` merges into `software-code-reviewer`. A project's own skill table wins. Released as gaisser-agents 5.0.0.
- Reason: A separate agent pays off for independent verification, real parallel work, or output that would flood the main context. These roles are mostly know-how, which a skill carries without listing another agent.
