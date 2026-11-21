#!/usr/bin/env python3
import os, glob, re, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

RAW = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "topics", "news", ".raw")
# resolve
base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
RAW = os.path.join(base, "topics", "news", ".raw")

def text(el):
    return (el.text or "").strip() if el is not None else ""

def local(tag):
    return tag.split("}")[-1]

def parse_rss(path):
    items=[]
    try:
        tree=ET.parse(path)
    except Exception:
        # try latin-1 (some BR feeds)
        try:
            with open(path, 'rb') as fh:
                data = fh.read().decode('latin-1')
            root = ET.fromstring(data)
            tree = ET.ElementTree(root)
        except Exception as e:
            return items, str(e)
    root=tree.getroot()
    # RSS
    for item in root.iter():
        if local(item.tag)=="item":
            title=link=date=None
            for c in item:
                t=local(c.tag)
                if t=="title": title=text(c)
                elif t=="link": link=text(c)
                elif t in ("pubDate","published","updated","date"): 
                    if date is None: date=text(c)
            if title: items.append((title,link or "",date or ""))
    # Atom entries
    if not items:
        for entry in root.iter():
            if local(entry.tag)=="entry":
                title=link=date=None
                for c in entry:
                    t=local(c.tag)
                    if t=="title": title=text(c)
                    elif t=="link":
                        href=c.get("href")
                        if href: link=href
                    elif t in ("published","updated"): 
                        if date is None: date=text(c)
                if title: items.append((title,link or "",date or ""))
    return items, None

for path in sorted(glob.glob(os.path.join(RAW,"*.xml"))):
    name=os.path.basename(path)
    items,err=parse_rss(path)
    print(f"\n===== {name} ({len(items)} items) =====")
    for t,l,d in items[:15]:
        print(f"- {t}")
        print(f"  date: {d}")
        print(f"  link: {l}")