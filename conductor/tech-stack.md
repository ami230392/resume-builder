# Tech Stack

## Language & Runtime
- **Python 3:** Primary language for all execution scripts, data processing, and automation logic.

## Automation & Rendering
- **Google Chrome (Headless):** Used as the rendering engine to convert HTML/CSS templates into high-fidelity PDF documents.
- **Subprocess:** Utilized for invoking Chrome from Python scripts.

## Data & Configuration
- **JSON:** Used for structured data storage (resume cache, diff overrides, metadata).
- **Markdown:** Source of truth for base resume content.
- **HTML/CSS:** Used for defining resume templates and styling.

## Architecture
- **CLI Automation Pipeline:** A sequence of deterministic scripts (`scrape_jd.py`, `build_resume_cache.py`, `assemble_resume.py`) that handle the resume tailoring lifecycle.
