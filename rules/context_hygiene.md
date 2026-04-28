# Context Hygiene (Token Discipline)

These rules prevent context bloat across long sessions.

## Never load large files into context
- Bad: `Read leads.csv` (100 rows)
- Good: `wc -l leads.csv` + read last 5 rows if needed

## Summarise, don't echo
Scripts print a 1-line summary on completion. Claude reads the summary line, not the output file.

## State lives in memory, not in re-reading files
At session start: read `memory/session_state.md` only. Do not re-read data files to orient.

## Batch writes, not row-by-row pushes
Accumulate all changes locally first. Push to external services (Sheets, APIs, DBs) in one call at the end of the session.

## Use subagents for isolated tasks
If a task is independent (verify emails, push to sheet, scrape a source), delegate it to a subagent. This protects the main context window.

## Compact at 60%
Run `/compact` when context usage hits ~60%. Don't wait until the limit.