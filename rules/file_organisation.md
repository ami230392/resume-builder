# File Organisation

## Directory Structure

```
.tmp/          # Intermediate files — never commit, always regeneratable
execution/     # Python scripts (deterministic tools)
directives/    # SOPs in Markdown
memory/        # Session state and cross-session context
.env           # API keys and environment variables
```

## Key Principle

**Deliverables** live in cloud (Google Sheets, Drive, Notion, etc.) — not local files.
**Everything in `.tmp/`** can be deleted and regenerated from scripts at any time.
**Local files** are for processing only — never the final source of truth.