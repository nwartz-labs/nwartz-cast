#!/usr/bin/env python3
"""Collect fresh candidates from the raw feeds into one JSON, per area.

Usage:
  python3 collect.py --days 7 --out .tmp/candidates.json
  python3 collect.py --area tech --days 3 --out .tmp/tech.json

Reads  : topics/news/.raw/<area>-<source>.xml (written by fetch-feeds.sh)
Writes : JSON list of {area, source, title, link, date}

Does the boring half of workflow step 3: date filter, HTML cleanup, dedupe by title.
It does not score or judge — that is editorial work.
"""

import argparse
import difflib
import glob
import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
RAW = os.path.join(ROOT, "topics", "news", ".raw")


def local(tag):
    return tag.split("}")[-1]


def parse_date(raw):
    raw = (raw or "").strip()
    if not raw:
        return None
    for fn in (parsedate_to_datetime, datetime.fromisoformat):
        try:
            d = fn(raw.replace("Z", "+00:00"))
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d.astimezone(timezone.utc)
        except Exception:
            pass
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            d = datetime.strptime(raw, fmt)
            return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)
        except Exception:
            pass
    return None


def parse_feed(path):
    try:
        root = ET.parse(path).getroot()
    except Exception:
        try:
            root = ET.fromstring(open(path, "rb").read().decode("latin-1"))
        except Exception:
            return []

    items = []
    for node in root.iter():
        name = local(node.tag)
        if name not in ("item", "entry"):
            continue
        title = link = date = ""
        for c in node:
            t = local(c.tag)
            if t == "title":
                title = (c.text or "").strip()
            elif t == "link":
                link = (c.text or "").strip() or (c.get("href") or "")
            elif t in ("pubDate", "published", "updated", "date", "dc:date") and not date:
                date = (c.text or "").strip()
        if title:
            items.append((title, link, date))
    return items


def clean_title(t):
    t = html.unescape(t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--area", default=None, help="tech | design | sports | popnews")
    ap.add_argument("--out", default=".tmp/candidates.json")
    ap.add_argument("--keep-undated", action="store_true")
    args = ap.parse_args()

    cutoff = datetime.now(timezone.utc) - timedelta(days=args.days)
    rows, undated = [], []
    for path in sorted(glob.glob(os.path.join(RAW, "*.xml"))):
        base = os.path.basename(path)[:-4]
        area, _, source = base.partition("-")
        if args.area and area != args.area:
            continue
        for title, link, rawdate in parse_feed(path):
            title = clean_title(title)
            if len(title) < 15:
                continue
            d = parse_date(rawdate)
            row = {"area": area, "source": source, "title": title,
                   "link": link, "date": d.date().isoformat() if d else None}
            if d is None:
                undated.append(row)
            elif d >= cutoff:
                rows.append(row)

    if args.keep_undated:
        rows += undated

    rows.sort(key=lambda r: (r["area"], r["date"] or "", r["source"]))
    seen, out = [], []
    for r in rows:
        key = re.sub(r"[^a-z0-9 ]", "", r["title"].lower())
        if any(difflib.SequenceMatcher(None, key, s).ratio() > 0.86 for s in seen):
            continue
        seen.append(key)
        out.append(r)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    json.dump(out, open(args.out, "w"), ensure_ascii=False, indent=1)

    by_area = {}
    for r in out:
        by_area.setdefault(r["area"], []).append(r)
    for area, items in sorted(by_area.items()):
        print(f"{area:10s} {len(items):3d} unique")
        for r in items[:25]:
            print(f"  {r['date']}  {r['source'][:14]:14s} {r['title'][:105]}")
        if len(items) > 25:
            print(f"  ... {len(items) - 25} more")
    print(f"\n{len(out)} candidates -> {args.out}   (dropped {len(undated)} undated)")


if __name__ == "__main__":
    main()
