#!/usr/bin/env python3
"""Assemble a tailored resume PDF from cache + diff.

Usage:
    python3 execution/assemble_resume.py <company> <diff.json>

Inputs:
    base/resume_cache.json   - source of truth (built by build_resume_cache.py)
    <diff.json>              - Claude-generated overrides:
        {
          "summary": "<rewritten summary>",
          "skills_order": {
              "<category>": [<reordered skill list>],
              ...
          },
          "bullet_order": {
              "<job_id>": [<bullet index list>],
              ...
          },
          "title_overrides": {           # optional
              "<job_id>": "<aligned title>"
          }
        }

Output:
    resumes/abhishek_mishra_<company>.pdf

ATS rules baked into the template:
    - Standard headings: Summary, Professional Experience, Education & Certifications, Skills
    - No tables, columns, text boxes, graphics, headers, footers
    - Consistent Month Year date format (preserved from cache)
    - Hard skills before soft skills (order set in cache; preserved unless diff overrides)
    - Acronyms + full forms preserved from base resume
    - Clickable LinkedIn + Portfolio links in contact header
    - One A4 page, no overflow, no mid-page gaps (natural top-down flow with section margins)
    - @page A4 margin: 0  (kills Chrome default header/footer)
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "base" / "resume_cache.json"
RESUMES = ROOT / "resumes"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


DEFAULT_FONT_SIZE = 11.5  # increase if page is sparse; decrease if overflow


def build_css(font_size: float) -> str:
    fs = font_size
    fs_sm = round(fs * 0.93, 1)
    fs_h1 = round(fs * 1.9, 1)
    fs_sec = round(fs * 1.05, 1)
    return f"""
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    font-size: {fs}px;
    line-height: 1.45;
    color: #222;
    width: 210mm;
    min-height: 297mm;
    padding: 20px 20px 14px;
}}
h1 {{
    font-size: {fs_h1}px;
    font-weight: 700;
    letter-spacing: 1px;
    text-align: center;
    text-transform: uppercase;
    margin-bottom: 3px;
}}
.contact {{
    text-align: center;
    font-size: {fs_sm}px;
    margin-bottom: 8px;
}}
.contact a {{
    color: #1a0dab;
    text-decoration: underline;
}}
.section {{ margin-bottom: 8px; }}
.section-title {{
    font-size: {fs_sec}px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    border-bottom: 1px solid #444;
    padding-bottom: 1px;
    margin-bottom: 4px;
}}
.summary {{ text-align: justify; }}
.job {{ margin-bottom: 6px; }}
.job-header {{
    display: flex;
    justify-content: space-between;
    font-weight: 700;
}}
.job-sub {{
    display: flex;
    justify-content: space-between;
    font-style: italic;
    font-size: {fs_sm}px;
    margin-bottom: 2px;
}}
ul {{ list-style: disc; padding-left: 16px; }}
li {{ margin-bottom: 1px; }}
.edu-item {{ margin-bottom: 4px; }}
.edu-item .inst {{ font-weight: 700; }}
.edu-details {{ font-size: {fs_sm}px; color: #444; }}
.skill-row {{ margin-bottom: 2px; }}
.skill-row .cat {{ font-weight: 700; }}
strong {{ font-weight: 700; }}
"""


def md_to_html(text: str) -> str:
    """Convert **bold** markdown to <strong> after escaping HTML."""
    safe = html.escape(text)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)


def render_contact(contact: dict) -> str:
    parts = []
    if contact.get("phone"):
        parts.append(html.escape(contact["phone"]))
    if contact.get("email"):
        parts.append(html.escape(contact["email"]))
    for link in contact.get("links", []):
        label = html.escape(link["label"])
        url = html.escape(link["url"], quote=True)
        parts.append(f'<a href="{url}">{label}</a>')
    return " | ".join(parts)


def render_skills(skills: dict, order_override: dict) -> str:
    rows = []
    for cat, items in skills.items():
        ordered = order_override.get(cat, items) if order_override else items
        seen = set()
        deduped = []
        for s in ordered:
            if s not in seen:
                deduped.append(s)
                seen.add(s)
        for s in items:
            if s not in seen:
                deduped.append(s)
                seen.add(s)
        rows.append(
            f'<div class="skill-row"><span class="cat">{html.escape(cat)}:</span> '
            + " | ".join(html.escape(s) for s in deduped)
            + "</div>"
        )
    return "\n".join(rows)


def render_experience(jobs: list, bullet_order: dict, title_overrides: dict, bullet_rewrites: dict) -> str:
    out = []
    for job in jobs:
        jid = job["id"]
        title = title_overrides.get(jid, job["title"]) if title_overrides else job["title"]
        rewrites = (bullet_rewrites or {}).get(jid)
        # Full list replacement: if rewrites is a list, replace all bullets
        bullets = rewrites if isinstance(rewrites, list) else job["bullets"]
        order = bullet_order.get(jid) if bullet_order else None
        if order:
            seen = set()
            ordered_bullets = []
            for i in order:
                if isinstance(i, int) and 0 <= i < len(bullets) and i not in seen:
                    ordered_bullets.append(bullets[i])
                    seen.add(i)
            for i, b in enumerate(bullets):
                if i not in seen:
                    ordered_bullets.append(b)
            bullets = ordered_bullets
        bullets_html = "\n".join(f"<li>{md_to_html(b)}</li>" for b in bullets)
        out.append(f"""
<div class="job">
  <div class="job-header"><span>{html.escape(job["company"])}</span><span>{html.escape(job["location"])}</span></div>
  <div class="job-sub"><span>{html.escape(title)}</span><span>{html.escape(job["dates"])}</span></div>
  <ul>{bullets_html}</ul>
</div>""")
    return "\n".join(out)


def compute_ats_score(html_content: str, jd_keywords: list) -> dict:
    text = re.sub(r"<[^>]+>", " ", html_content).lower()
    matched = [kw for kw in jd_keywords if kw.lower() in text]
    missed = [kw for kw in jd_keywords if kw.lower() not in text]
    score = round(len(matched) / len(jd_keywords) * 100) if jd_keywords else 0
    return {"score": score, "matched": matched, "missed": missed}


def render_education(items: list) -> str:
    out = []
    for it in items:
        line = f'<div class="edu-item"><span class="inst">{html.escape(it["institution"])}</span> – {html.escape(it["degree"])}'
        if it.get("details"):
            line += f'<div class="edu-details">{html.escape(it["details"])}</div>'
        line += "</div>"
        out.append(line)
    return "\n".join(out)


def render_html(cache: dict, diff: dict) -> str:
    summary = diff.get("summary") or cache["summary"]
    skills_order = diff.get("skills_order") or {}
    bullet_order = diff.get("bullet_order") or {}
    title_overrides = diff.get("title_overrides") or {}
    bullet_rewrites = diff.get("bullet_rewrites") or {}
    font_size = float(diff.get("font_size", DEFAULT_FONT_SIZE))

    contact_html = render_contact(cache["contact"])
    exp_html = render_experience(cache["experience"], bullet_order, title_overrides, bullet_rewrites)
    edu_html = render_education(cache["education"])
    skills_html = render_skills(cache["skills"], skills_order)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(cache["name"])} - Resume</title>
<style>{build_css(font_size)}</style>
</head>
<body>
<h1>{html.escape(cache["name"])}</h1>
<div class="contact">{contact_html}</div>

<div class="section">
  <div class="section-title">Summary</div>
  <div class="summary">{html.escape(summary)}</div>
</div>

<div class="section">
  <div class="section-title">Professional Experience</div>
  {exp_html}
</div>

<div class="section">
  <div class="section-title">Education &amp; Certifications</div>
  {edu_html}
</div>

<div class="section">
  <div class="section-title">Skills</div>
  {skills_html}
</div>
</body>
</html>"""


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main(argv: list) -> int:
    if len(argv) < 3:
        print("Usage: assemble_resume.py <company> <diff.json>", file=sys.stderr)
        return 1
    company = slugify(argv[1])
    diff_path = Path(argv[2])
    if not CACHE.exists():
        print(f"Error: cache missing at {CACHE}. Run build_resume_cache.py first.", file=sys.stderr)
        return 1
    if not diff_path.exists():
        print(f"Error: diff file not found at {diff_path}", file=sys.stderr)
        return 1
    if not Path(CHROME).exists():
        print(f"Error: Chrome not found at {CHROME}", file=sys.stderr)
        return 1

    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    diff = json.loads(diff_path.read_text(encoding="utf-8"))

    RESUMES.mkdir(exist_ok=True)
    html_path = RESUMES / f"abhishek_mishra_{company}.html"
    pdf_path = RESUMES / f"abhishek_mishra_{company}.pdf"

    html_content = render_html(cache, diff)
    html_path.write_text(html_content, encoding="utf-8")

    result = subprocess.run([
        CHROME,
        "--headless",
        "--disable-gpu",
        f"--print-to-pdf={pdf_path}",
        "--print-to-pdf-no-header",
        f"file://{html_path}",
    ], capture_output=True, text=True)

    if result.returncode != 0 or not pdf_path.exists():
        print(f"Error: Chrome failed to generate PDF. stderr: {result.stderr[:500]}", file=sys.stderr)
        return 1

    html_path.unlink()
    size_kb = pdf_path.stat().st_size // 1024
    print(f"Done. PDF generated ({size_kb} KB). File: {pdf_path.relative_to(ROOT)}")

    jd_keywords = diff.get("jd_keywords", [])
    if jd_keywords:
        ats = compute_ats_score(html_content, jd_keywords)
        missed_str = ", ".join(ats["missed"]) if ats["missed"] else "None"
        print(f"ATS Score: {ats['score']}/100 | Matched {len(ats['matched'])}/{len(jd_keywords)}: {', '.join(ats['matched'])} | Missed: {missed_str}")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
