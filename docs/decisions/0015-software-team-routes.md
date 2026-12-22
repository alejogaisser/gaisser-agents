# 0015. The software team routes by the work, and engineers can run in parallel

- Date: 2026-12-22
- Status: accepted
- Decision: Small changes are direct; clear ones go from a brief to the engineer, then the test engineer and code reviewer in parallel; the architect runs only for large or ambiguous ones; unknown bugs start with the debugger. The handoff adds Why. The tester runs `short` or `full`. Risky changes add the security reviewer. Up to 3 engineers work in separate worktrees with exclusive files, with local commits covered by plan approval and never pushed. Fixes go back to the same engineer, and after any fix the suite and the affected checks run again. Kept from 0005 and 0013: pass or fail criteria, `implementation` or `design` failures, 2 fix cycles, confirmed findings, and project memory, written by the main conversation when the architect did not run. From 0009, an `implementation` cause now goes into a brief.
- Reason: Planning a clear change costs time without improving it, the tester spent most of its time waiting and re-proving, and the user wants to keep talking to the main conversation while several engineers work.
