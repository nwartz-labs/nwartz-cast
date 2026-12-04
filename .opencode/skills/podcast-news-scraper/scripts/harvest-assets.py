#!/usr/bin/env python3
"""Fetch og:image / og:description for a list of article URLs.

Usage:
  python3 harvest-assets.py --urls .tmp/picks.txt --out .tmp/assets.json

Reads one URL per line (blank lines and # comments ignored). Writes JSON:
  {"<url>": {"title": ..., "image": ..., "description": ..., "error": null}}

Why: an item without a print never airs (see topics/digest-insights.md). The digest
needs a direct image URL, not the article link.
"""

import argparse
import html
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def meta(html_text, prop):
    for pat in (
        rf'<meta[^>]+property=["\']{prop}["\'][^>]+content=["\']([^"\']+)',
        rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']{prop}["\']',
        rf'<meta[^>]+name=["\']{prop}["\'][^>]+content=["\']([^"\']+)',
    ):
        m = re.search(pat, html_text, re.I)
        if m:
            return html.unescape(m.group(1)).strip()
    return None


def fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
        with urllib.request.urlopen(req, timeout=25) as r:
            raw = r.read(600_000)
            charset = r.headers.get_content_charset() or "utf-8"
        text = raw.decode(charset, "replace")
        title = meta(text, "og:title") or meta(text, "twitter:title")
        if not title:
            m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
            title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else None
        return url, {
            "title": title,
            "image": meta(text, "og:image") or meta(text, "twitter:image"),
            "description": meta(text, "og:description") or meta(text, "description"),
            "error": None,
        }
    except Exception as e:
        return url, {"title": None, "image": None, "description": None, "error": str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--urls", required=True)
    ap.add_argument("--out", default=".tmp/assets.json")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    urls = [l.strip() for l in open(args.urls) if l.strip() and not l.strip().startswith("#")]
    print(f"{len(urls)} urls")
    out = {}
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for f in as_completed([ex.submit(fetch, u) for u in urls]):
            url, rec = f.result()
            out[url] = rec
            flag = "ERR" if rec["error"] else ("img" if rec["image"] else "no-img")
            print(f"  {flag:6s} {url[:100]}")

    json.dump(out, open(args.out, "w"), ensure_ascii=False, indent=1)
    ok = sum(1 for r in out.values() if r["image"])
    print(f"\n{ok}/{len(urls)} with image -> {args.out}")


if __name__ == "__main__":
    main()
