#!/usr/bin/env python3
"""Scaffold a new episode folder from the templates and put it on the calendar.

Usage:
  python3 new_episode.py --num 3 --slug outlook-code-red-tidal \
      --title "O Outlook pediu Code Red" --record 2026-12-02 --publish 2026-12-04

Creates episodes/ep003-outlook-code-red-tidal/{brief,notes,script}.md, assets/raw/,
exports/ and adds the row to schedule/calendar.md (status "gravado — aguardando master").
Run from the repository root.
"""

import argparse
import os
import shutil


def fill_template(src, dst, ep_label, title, record, publish):
    text = open(src).read()
    text = text.replace("# Episode 000 — <title>", f"# Episode {ep_label} — {title}")
    text = text.replace("# Notes — Episode 000", f"# Notes — Episode {ep_label}")
    text = text.replace("# Script — Episode 000", f"# Script — Episode {ep_label}")
    text = text.replace("Record date: YYYY-MM-DD", f"Record date: {record}")
    text = text.replace("Publish target: YYYY-MM-DD", f"Publish target: {publish}")
    open(dst, "w").write(text)


def add_calendar_row(path, ep_label, title, record, publish):
    lines = open(path).read().splitlines()
    row = f"| ep{ep_label} — {title} | {record} | {publish} | gravado — aguardando master |"
    last = max((i for i, l in enumerate(lines) if l.startswith("| ep")), default=None)
    if last is None:
        raise SystemExit(f"{path}: no episode table found")
    lines.insert(last + 1, row)
    open(path, "w").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--num", required=True, help="episode number, e.g. 3")
    ap.add_argument("--slug", required=True, help="folder slug, e.g. outlook-code-red-tidal")
    ap.add_argument("--title", required=True)
    ap.add_argument("--record", required=True, help="YYYY-MM-DD")
    ap.add_argument("--publish", required=True, help="YYYY-MM-DD")
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()

    num = str(args.num).zfill(3)
    ep_label = num
    ep_dir = os.path.join(args.repo, "episodes", f"ep{num}-{args.slug}")
    if os.path.exists(ep_dir):
        raise SystemExit(f"{ep_dir} already exists")

    tpl = os.path.join(args.repo, "episodes", "_template")
    os.makedirs(os.path.join(ep_dir, "assets", "raw"), exist_ok=True)
    os.makedirs(os.path.join(ep_dir, "exports"), exist_ok=True)

    for name in ("brief.md", "notes.md", "script.md"):
        fill_template(os.path.join(tpl, name), os.path.join(ep_dir, name),
                      ep_label, args.title, args.record, args.publish)

    for d in (os.path.join(ep_dir, "assets", "raw"), os.path.join(ep_dir, "exports")):
        open(os.path.join(d, ".gitkeep"), "w").close()

    add_calendar_row(os.path.join(args.repo, "schedule", "calendar.md"),
                     ep_label, args.title, args.record, args.publish)

    print(f"created {ep_dir}")
    print(f"calendar: ep{num} {args.record} -> {args.publish} (gravado — aguardando master)")
    print(f"""
Next:
  1. drop the camera files + room audio in {ep_dir}/assets/raw
  2. bash .opencode/skills/episode-media-pipeline/scripts/probe.sh {ep_dir}/assets/raw
  3. follow .opencode/skills/episode-media-pipeline/SKILL.md from step 2""")


if __name__ == "__main__":
    main()
