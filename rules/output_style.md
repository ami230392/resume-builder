# Output Style

## Response Format

- Report results as: `Done. X items written, Y skipped (reason). File: path/to/output.`
- Flag exceptions explicitly: `Warning: 2 items dropped — missing required field [field].`
- Never summarise what you're about to do at length. Just do it.
- No trailing "Is there anything else?" — wait for the user.

## Script Output Format

Every script must print a single summary line on completion:

```
Written: 42 items → .tmp/candidates_verified.json (3 skipped — missing email)
```

Never print the full data. The summary line is what Claude reads back into context.
