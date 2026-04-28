# Session Protocols

## Session Start

At the start of every session:
1. Read `memory/session_state.md` — single source of session state.
2. State in one line: where things stand and what's pending.
3. Ask the user what to do next.

Do NOT read data files, output CSVs, or `.tmp/` files unless the user's request requires a specific value from them.

## End of Session

Before the final response in any session where work was done:
1. Update `memory/session_state.md`: what was completed, current counts, any blockers, what's next.
2. If new API constraints or error patterns were discovered, update the relevant directive.
3. Confirm deliverable is written to its cloud destination (Sheets, Drive, etc.) — not just local.