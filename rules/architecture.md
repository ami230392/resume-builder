# Architecture & Task Routing

This project uses a 3-layer system:

| Layer | Where | Purpose |
|-------|-------|---------|
| Directive | `directives/` | SOPs — what to do and why |
| Orchestration | Claude | Routing, decisions, error handling |
| Execution | `execution/` | Deterministic Python scripts |

**Rule:** Claude does not do data work inline. It reads a directive, then runs a script. Scripts do the fetching, filtering, and writing. Claude reads summaries, not raw output.

## Before Starting Any Task

1. Check `execution/` — does a script already exist for this? Use it.
2. Check `directives/` — is there a SOP? Follow it.
3. Only create new scripts if nothing covers the task.

**Script output rule:** After any script runs, state: what it produced (row count, file written, items skipped). Never echo large output into context.

## Decision Rule: Script vs Inline

Ask before any fetch/filter/process step:
- Will this repeat across sessions? → Script
- Is the raw output large (>20 rows, full webpage, API dump)? → Script
- Does it need no judgment — just fetch, filter, transform? → Script

Otherwise: do it inline without asking.

**Minimum threshold:** Script only if the task repeats 3+ times OR involves 20+ items.