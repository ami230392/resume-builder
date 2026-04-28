# Implementation Plan: Refine resume layout for strict one-page A4 compliance and ATS optimization

## Phase 1: Analysis and Baseline
- [ ] Task: Analyze existing CSS and rendering logic for A4 constraints.
- [ ] Task: Define baseline ATS score for existing resumes using current scripts.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Analysis and Baseline' (Protocol in workflow.md)

## Phase 2: Layout Refinement
- [ ] Task: Implement strict A4 @page CSS rules and responsive font sizing logic.
    - [ ] Write tests for font size calculation.
    - [ ] Implement `DEFAULT_FONT_SIZE` adjustments based on content length.
- [ ] Task: Optimize section margins and vertical spacing for one-page fit.
    - [ ] Refactor `build_css` to use variables for margins.
    - [ ] Implement logic to prevent mid-section page breaks.
- [ ] Task: Implement bullet point prioritization logic in `assemble_resume.py`.
    - [ ] Write tests for bullet ordering and truncation.
    - [ ] Update `render_experience` to respect `bullet_order` and length constraints.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Layout Refinement' (Protocol in workflow.md)

## Phase 3: ATS Optimization
- [ ] Task: Standardize headings and date formats for ATS compatibility.
    - [ ] Update `render_html` to ensure standard headings (Summary, Experience, etc.).
    - [ ] Implement date validation/formatting utility.
- [ ] Task: Enhance keyword matching and scoring logic.
    - [ ] Refactor `compute_ats_score` for better keyword detection (e.g., case-insensitive, whole-word matching).
- [ ] Task: Conductor - User Manual Verification 'Phase 3: ATS Optimization' (Protocol in workflow.md)

## Phase 4: Final Validation and Deliverables
- [ ] Task: Verify one-page output across all existing base resumes and tailored examples.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Final Validation and Deliverables' (Protocol in workflow.md)
