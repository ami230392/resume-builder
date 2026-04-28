#!/usr/bin/env python3
"""Parse base/abhishek_mishra_base_resume.md into a compact JSON cache.

Run whenever the base resume changes. Output: base/resume_cache.json
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_MD = ROOT / "base" / "abhishek_mishra_base_resume.md"
CACHE_JSON = ROOT / "base" / "resume_cache.json"


def parse_contact(line: str) -> dict:
    parts = [p.strip() for p in line.split("|")]
    out = {"phone": None, "email": None, "links": []}
    for p in parts:
        m = re.match(r"\[(.+?)\]\((.+?)\)", p)
        if m:
            out["links"].append({"label": m.group(1), "url": m.group(2)})
        elif "@" in p:
            out["email"] = p
        else:
            out["phone"] = p
    return out


def split_sections(md: str) -> dict:
    sections = {}
    current = None
    buf = []
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+)$", line)
        if m:
            if current:
                sections[current] = "\n".join(buf).strip()
            current = m.group(1).strip().upper()
            buf = []
        elif line.startswith("---"):
            continue
        else:
            buf.append(line)
    if current:
        sections[current] = "\n".join(buf).strip()
    return sections


def parse_experience(text: str) -> list:
    jobs = []
    blocks = re.split(r"\n(?=\*\*[^*]+\*\*,\s)", text)
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        lines = [l for l in block.splitlines() if l.strip()]
        m1 = re.match(r"\*\*(.+?)\*\*,\s*(.+)", lines[0])
        m2 = re.match(r"\*\*(.+?)\*\*\s*\|\s*(.+)", lines[1]) if len(lines) > 1 else None
        if not (m1 and m2):
            continue
        company = m1.group(1).strip()
        location = m1.group(2).strip()
        title = m2.group(1).strip()
        dates = m2.group(2).strip()
        bullets = []
        for l in lines[2:]:
            if l.lstrip().startswith("- "):
                bullets.append(l.lstrip()[2:].strip())
        slug = re.sub(r"[^a-z0-9]+", "_", company.lower()).strip("_")
        jobs.append({
            "id": slug,
            "company": company,
            "location": location,
            "title": title,
            "dates": dates,
            "bullets": bullets,
        })
    return jobs


def parse_education(text: str) -> list:
    items = []
    blocks = re.split(r"\n(?=\*\*)", text)
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        lines = [l for l in block.splitlines() if l.strip()]
        m = re.match(r"\*\*(.+?)\*\*\s*[–-]\s*(.+)", lines[0])
        if not m:
            continue
        item = {
            "institution": m.group(1).strip(),
            "degree": m.group(2).strip(),
        }
        if len(lines) > 1:
            item["details"] = " ".join(l.strip() for l in lines[1:])
        items.append(item)
    return items


def parse_skills(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        m = re.match(r"\*\*(.+?):\*\*\s*(.+)", line)
        if m:
            cat = m.group(1).strip()
            skills = [s.strip() for s in m.group(2).split("|") if s.strip()]
            out[cat] = skills
    return out


def main() -> int:
    if not BASE_MD.exists():
        print(f"Error: base resume not found at {BASE_MD}", file=sys.stderr)
        return 1
    md = BASE_MD.read_text(encoding="utf-8")
    lines = md.splitlines()
    name = lines[0].lstrip("#").strip()
    contact_line = next(l for l in lines[1:5] if "|" in l)
    sections = split_sections(md)

    cache = {
        "name": name,
        "contact": parse_contact(contact_line),
        "summary": sections.get("SUMMARY", "").strip(),
        "experience": parse_experience(sections.get("PROFESSIONAL EXPERIENCE", "")),
        "education": parse_education(sections.get("EDUCATION & CERTIFICATIONS", "")),
        "skills": parse_skills(sections.get("SKILLS", "")),
    }

    CACHE_JSON.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    n_jobs = len(cache["experience"])
    n_bullets = sum(len(j["bullets"]) for j in cache["experience"])
    n_skill_cats = len(cache["skills"])
    print(f"Done. Cache built: {n_jobs} jobs, {n_bullets} bullets, {n_skill_cats} skill groups. File: {CACHE_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
