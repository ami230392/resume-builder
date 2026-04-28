#!/usr/bin/env python3
"""Extract clean JD text from a LinkedIn job URL.

Usage:
    python3 execution/scrape_jd.py <linkedin_url>

LinkedIn redirects unauthenticated browsers to login for /jobs/view/<id>,
but the public guest endpoint /jobs-guest/jobs/api/jobPosting/<id> returns
the JD HTML without auth. We extract the job ID from the URL and hit that.

Output:
    .tmp/jd_<jobid>.txt  - cleaned JD plain text
    Single summary line on stdout. Non-zero exit on failure (Claude falls
    back to asking the user to paste the JD).
"""
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / ".tmp"

GUEST_API = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


class TextExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "noscript", "head"}
    BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "br", "section", "article"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self.skip_depth += 1
        elif tag in self.BLOCK_TAGS and self.skip_depth == 0:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1
        elif tag in self.BLOCK_TAGS and self.skip_depth == 0:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.skip_depth == 0:
            self.parts.append(data)

    def text(self) -> str:
        raw = "".join(self.parts)
        lines = [re.sub(r"\s+", " ", l).strip() for l in raw.splitlines()]
        return "\n".join(l for l in lines if l)


def extract_job_id(url: str) -> Optional[str]:
    patterns = [
        r"/jobs/view/(\d+)",
        r"currentJobId=(\d+)",
        r"/jobs-guest/jobs/api/jobPosting/(\d+)",
        r"^(\d{8,})$",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


def fetch(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status}")
        return resp.read().decode("utf-8", errors="replace")


def main(argv: list) -> int:
    if len(argv) < 2:
        print("Usage: scrape_jd.py <linkedin_url>", file=sys.stderr)
        return 1
    url = argv[1].strip()
    job_id = extract_job_id(url)
    if not job_id:
        print(f"Error: could not parse LinkedIn job ID from URL: {url}", file=sys.stderr)
        print("Hint: paste the JD text directly instead.", file=sys.stderr)
        return 2

    api_url = GUEST_API.format(job_id=job_id)
    last_err = None
    for attempt in range(2):
        try:
            html_text = fetch(api_url)
            break
        except Exception as e:
            last_err = e
            time.sleep(1.5)
    else:
        print(f"Error: LinkedIn fetch failed ({last_err}). Paste the JD text directly.", file=sys.stderr)
        return 3

    parser = TextExtractor()
    parser.feed(html_text)
    text = parser.text()

    if len(text) < 200:
        print(f"Error: extracted text too short ({len(text)} chars). LinkedIn may have blocked the request — paste the JD text directly.", file=sys.stderr)
        return 4

    TMP.mkdir(exist_ok=True)
    out = TMP / f"jd_{job_id}.txt"
    out.write_text(text, encoding="utf-8")
    word_count = len(text.split())
    print(f"Done. JD extracted ({word_count} words). File: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
