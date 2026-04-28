# Directive: Tailor Resume to a JD (ATS-First)

**Purpose:** Produce a one-page, ATS-optimised PDF resume tailored to a specific JD with minimum token usage.

**Trigger:** User provides a LinkedIn JD URL or pastes JD text.

---

## Step 1 — Get the JD text

- If user provides a **LinkedIn URL**:
  ```
  python3 execution/scrape_jd.py <url>
  ```
  Reads JD via LinkedIn's public guest endpoint, writes cleaned text to `.tmp/jd_<jobid>.txt`, prints one summary line.

- If scraping fails (non-zero exit) or user **pastes JD text**:
  Save the pasted JD to `.tmp/jd_pasted.txt` (use Write tool) and proceed.

**Do not** read raw HTML or echo the JD text into your reply. Just read the cleaned `.tmp/jd_*.txt` file.

---

## Step 2 — Load the compressed resume cache

```
Read base/resume_cache.json
```

If missing, run `python3 execution/build_resume_cache.py` first, then read.

**Never** read `base/abhishek_mishra_base_resume.md` during tailoring — the cache contains everything needed.

---

## Step 3 — ATS analysis (inline, Claude judgment)

This is the **only** judgment step. Do it tightly and produce a small structured output. Follow ATS first principles:

### 3a. Keyword extraction
From the JD, list:
- **Top 10 hard keywords** (tools, methods, domains the ATS will scan for — e.g. "GTM", "A/B testing", "LinkedIn Ads", "B2B SaaS")
- **Acronym + full-form pairs** to preserve (e.g. "Search Engine Optimization (SEO)", "Conversion Rate Optimization (CRO)") — ensures ATS catches both forms
- **Seniority signal** (IC / Lead / Manager / Director)
- **Domain signal** (B2B / B2C / both)
- **2–3 priority themes** (e.g. growth, GTM, analytics)

### 3b. Job title alignment
If the JD's role title differs from the candidate's recent title, propose an aligned title that doesn't fabricate experience (e.g. "Senior Analyst" → "Senior Marketing Analyst" if the JD calls for marketing focus). Keep dates and company unchanged. Output as `title_overrides` keyed by `job_id`.

### 3c. Bullet reordering (per job)
For each job in the cache, output a list of bullet **indices** (not text) ordered by relevance to the JD. Most-relevant bullets first. Indices must be unique and within range. Bullets you omit from the list will be appended in original order — so include all indices to control full order.

### 3d. Skills reordering (per category)
For each skill category, output the reordered skill list with **most JD-relevant first**, hard skills before soft skills. Items already in the cache that you omit will be appended in original order. Do not invent new skills — only reorder existing ones.

### 3e. Summary rewrite
Rewrite the 2–3 sentence summary to mirror the JD's exact language for the top keywords. Embed at least 5 of the top-10 keywords naturally. No fabricated metrics — every number must come from the cache.

---

## Step 4 — Write the diff

Save the structured output to `.tmp/diff_<company>.json`:

```json
{
  "summary": "<rewritten 2-3 sentence summary>",
  "skills_order": {
    "Product & Marketing": ["...", "..."],
    "Tools & Platforms": ["...", "..."],
    "Documentation": ["...", "..."]
  },
  "bullet_order": {
    "dentsu_global_services_paragon": [1, 2, 0, 3],
    "omnicom_media_group_annalect": [0, 1],
    "streamlyn_semisoft_private_limited": [0, 2, 1, 3],
    "freelancing": [0, 1]
  },
  "title_overrides": {
    "dentsu_global_services_paragon": "Senior Marketing Analyst"
  },
  "bullet_rewrites": {
    "dentsu_global_services_paragon": [
      "Full rewrite of bullet 0 — stronger action verb, JD-aligned language, same metric from cache",
      "Full rewrite of bullet 1",
      "Full rewrite of bullet 2",
      "Full rewrite of bullet 3"
    ]
  },
  "jd_keywords": ["Performance Marketing", "Google Ads", "CAC", "LTV", "attribution", "ROI", "user acquisition"]
}
```

All keys are optional — omit any you don't need. `bullet_rewrites` replaces the full bullet list for a job (list must match length of original). `jd_keywords` is used by the script to calculate ATS score, which is printed to stdout — read it and show in conversation.

**Hard rules for `bullet_rewrites`:**
- Never fabricate metrics — all numbers must come from `resume_cache.json`
- Rewrites apply AFTER `bullet_order` reordering is ignored — provide the full intended list in final order
- List length must equal the number of bullets in that job in the cache

---

## Step 5 — Assemble PDF

```
python3 execution/assemble_resume.py <company> .tmp/diff_<company>.json
```

`<company>` is lowercase, underscores, no spaces (e.g. `google_gtech`, `appsforbharat`). The script:
- Loads cache + diff
- Renders HTML with **all ATS rules baked into the template** (standard headings, no tables/columns/graphics, Month Year date format preserved, hard skills before soft skills, acronym preservation, clickable LinkedIn + Portfolio links, one A4 page, no Chrome header/footer)
- Converts to PDF via headless Chrome
- Deletes the HTML
- Prints summary line: `Done. PDF generated (XX KB). File: resumes/abhishek_mishra_<company>.pdf`
- If `jd_keywords` present in diff, also prints: `ATS Score: XX/100 | Matched N/N: ... | Missed: ...`

Read that output. **Do not open or echo the HTML or PDF.**

---

## Step 6 — Report to user

```
Done. resumes/abhishek_mishra_<company>.pdf

ATS Score: XX/100
✓ Matched (N/10): keyword1, keyword2, ...
✗ Missed: keyword (if any — explain why, e.g. "not in candidate profile")
```

Add: title override (if any). Keep it concise.

---

## Failure handling

- **Cache missing** → run `build_resume_cache.py`, retry.
- **LinkedIn scrape fails** → ask user to paste JD; save to `.tmp/jd_pasted.txt`; proceed.
- **Chrome not found** → check `/Applications/Google\ Chrome.app/...` path; if missing, surface to user.
- **PDF overflows to 2 pages** → reduce `DEFAULT_FONT_SIZE` in `execution/assemble_resume.py` (current: 9.4px). Verify page count with `mdls resumes/file.pdf | grep kMDItemNumberOfPages`. Step down by 0.3px until 1 page confirmed.
- **Mid-page gap / too sparse** → increase `DEFAULT_FONT_SIZE` by 0.3px steps. Do not edit individual HTML files.

## Hard rules (never violate)

- Never fabricate metrics. All numbers come from `resume_cache.json`.
- Never drop a job entry. Reorder bullets within each job; don't remove jobs.
- Never edit `base/abhishek_mishra_base_resume.md` to fit a JD — that's the source of truth.
- Never write the full resume HTML inline — always go through `assemble_resume.py`.
- Final deliverable is **PDF only** (`resumes/abhishek_mishra_<company>.pdf`). HTML is intermediate and gets deleted by the script.
