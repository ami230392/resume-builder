# Self-Annealing (When Scripts Break)

Errors are learning opportunities, not blockers.

## Loop

1. Read error + stack trace
2. Fix the script
3. Re-run and verify output
4. Update the directive with what you learned
5. Only escalate to the user if the fix involves paid API credits or schema changes

## Common Cases

**Rate limit hit?** Find the batch endpoint in the API docs. Rewrite the script to use it. Don't retry in a loop.

**Auth error?** Check `.env` first. Never ask the user for credentials that should already be in `.env`.

**Output schema changed?** Stop. Show the user the diff before rewriting downstream scripts.

**Script produces 0 rows?** Don't silently succeed. State: "Script ran but produced 0 rows — possible cause: [X]."