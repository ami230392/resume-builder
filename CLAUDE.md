# Resume Builder — Abhishek Mishra

ATS-first resume tailoring workspace. User provides a LinkedIn JD URL or pastes JD text → token-efficient pipeline produces a one-page PDF.

## Project Structure

- `base/` — source of truth
  - `abhishek_mishra_base_resume.md` — canonical Markdown (edit only here for content changes)
  - `resume_cache.json` — compressed structured cache used during tailoring (regenerate via `execution/build_resume_cache.py` if base changes)
- `directives/` — SOPs (loaded only when relevant)
  - `tailor_resume.md` — full ATS-first tailoring SOP
- `execution/` — deterministic Python scripts
  - `scrape_jd.py <url>` — extract JD text from LinkedIn URL
  - `build_resume_cache.py` — base Markdown → JSON cache
  - `assemble_resume.py <company> <diff.json>` — cache + diff → PDF (ATS rules baked in)
- `resumes/` — final tailored PDFs (the deliverable)
- `.tmp/` — intermediate JD text and diff JSON (regeneratable, never commit)
- `rules/` — universal project rules (architecture, context hygiene, output style)

## Session Start — MANDATORY

At the start of every session, read ALL files in `rules/` before doing anything else:
- `rules/context_hygiene.md`
- `rules/session_protocols.md`
- `rules/architecture.md`
- `rules/output_style.md`
- `rules/file_organisation.md`
- `rules/self_annealing.md`

These are not optional. They govern how every task in this project must be executed.

## Workflow

When the user provides a JD or LinkedIn URL: **read `directives/tailor_resume.md`** and follow it. Final deliverable is **always a PDF** at `resumes/abhishek_mishra_<company>.pdf`.

## Candidate Profile

- **Name:** Abhishek Mishra
- **Background:** Product Marketing Manager and Performance Marketing, 7+ years, B2B & B2C
- **Strengths:** Campaign strategy, growth marketing, A/B testing, CRO, GTM, user research
- **Contact:** amihps@gmail.com | +91 9910841641 | [LinkedIn](http://www.linkedin.com/in/ami23) | [Portfolio](https://abhishekportfolio.notion.site/Hi-I-m-Abhishek-Mishra-aa6eaed9cde645da9b4b758ca88f83f2)
