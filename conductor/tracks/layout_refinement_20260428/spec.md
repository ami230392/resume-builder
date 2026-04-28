# Specification: Refine resume layout for strict one-page A4 compliance and ATS optimization

## Goal
Ensure the generated resume PDF strictly adheres to a single A4 page while maximizing professional impact and ATS compatibility.

## Scope
- Refinement of `execution/assemble_resume.py` rendering logic.
- Optimization of CSS styles in `assemble_resume.py`.
- Standardization of content formatting (dates, headings) for ATS.
- Implementation of intelligent overflow handling (e.g., dynamic font sizing or bullet truncation).

## Acceptance Criteria
- All generated PDFs must be exactly one A4 page (no overflow, no blank second page).
- Output must be professional and visually balanced (no excessive whitespace).
- Dates must follow a consistent "Month Year" format.
- ATS score calculation must be accurate based on JD keywords.
- Contact links (LinkedIn, Portfolio) must be clickable in the final PDF.
