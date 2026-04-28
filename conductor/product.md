# Product Definition

## Vision
To provide a highly professional, ATS-optimized resume tailoring experience that maintains the integrity of the candidate's professional background while dynamically tuning content to match specific job descriptions.

## Target Audience
- Abhishek Mishra (Primary User)
- Professionals in Product Marketing and Growth roles seeking high-fidelity resume customization.

## Key Features
- **JD Extraction:** Automatically scrape job descriptions from LinkedIn URLs or accept pasted text.
- **Base Resume Management:** Maintain a canonical Markdown source of truth for all resume content, ensuring the "gist" of the professional history is preserved.
- **Professional Tailoring:** Use LLM-assisted analysis to tune summaries, skill ordering, and bullet point prioritization to align with JDs while maintaining a professional tone.
- **ATS-Optimized Output:** Generate high-quality, one-page PDFs using headless Chrome, adhering to strict ATS formatting rules.
- **Integrity Preservation:** Ensure that while words and content are tuned, the core achievements and professional background of the candidate remain accurate and professional.

## Design Goals
- **Context Preservation:** Prioritize the candidate's professional background as the primary constraint for all tuning operations.
- **Professionalism:** Maintain a high standard of professional language and formatting in all generated outputs.
- **Efficiency:** A streamlined CLI-first workflow to produce tailored results in minutes.
