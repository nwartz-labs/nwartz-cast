#!/usr/bin/env python3
"""Build transcript.md + transcript.srt from labeled segments.

Usage:
  python3 build_transcript.py --segs .tmp/ep003/segs_labeled.json \
      --outdir episodes/ep003-slug --episode 003 \
      --title "O título que vai no vídeo" --date "2026-12-02" \
      --index .tmp/ep003/index.json --fixes .tmp/ep003/fixes.json

  # timestamps relative to the trimmed master instead of the room audio:
  ... --offset 34.5

Optional files:
  index.json  [[ "00:00", "Abertura" ], ...]  chapters (added to the md, times shifted)
  fixes.json  [[ "regex", "replacement" ], ...]  names/brands Whisper gets wrong

Writes: <outdir>/transcript.md, <outdir>/transcript.srt
"""

import argparse
import json
import os
import re
import sys
from collections import Counter

DEFAULT_FIXES = [
    [r"\bcold red\b", "Code Red"],
]


def ts(t):
    t = max(0, int(round(t)))
    return f"{t // 60:02d}:{t % 60:02d}"


def srt_time(t):
    h, m, s = int(t // 3600), int(t % 3600 // 60), int(t % 60)
    return f"{h:02d}:{m:02d}:{s:02d},{int((t - int(t)) * 1000):03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segs", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--episode", required=True, help='label, e.g. "003"')
    ap.add_argument("--title", required=True)
    ap.add_argument("--date", required=True, help="record date, YYYY-MM-DD")
    ap.add_argument("--offset", type=float, default=0.0,
                    help="seconds to subtract (master starts later than the room audio)")
    ap.add_argument("--index", default=None)
    ap.add_argument("--fixes", default=None)
    ap.add_argument("--intro", default=None, help="extra line for the header (optional)")
    args = ap.parse_args()

    segs = json.load(open(args.segs))
    if not segs:
        sys.exit("no segments")
    for s in segs:
        s["start"] = max(0.0, s["start"] - args.offset)
        s["end"] = max(0.0, s["end"] - args.offset)

    fixes = DEFAULT_FIXES
    if args.fixes and os.path.exists(args.fixes):
        fixes = json.load(open(args.fixes))
    elif args.fixes:
        print(f"!! {args.fixes} not found, using the default fix list")

    def clean(t):
        t = re.sub(r"\s+", " ", t).strip()
        for a, b in fixes:
            t = re.sub(a, b, t)
        return (t[0].upper() + t[1:]) if t else t

    paras, cur = [], None
    for s in segs:
        if cur and cur["speaker"] == s["speaker"] and s["start"] - cur["end"] < 4.0 \
                and s["end"] - cur["start"] < 50 and len(cur["text"]) < 700:
            cur["text"] += " " + s["text"]
            cur["end"] = s["end"]
        else:
            cur = {"start": s["start"], "end": s["end"], "speaker": s["speaker"], "text": s["text"]}
            paras.append(cur)

    index = []
    if args.index and os.path.exists(args.index):
        for t, desc in json.load(open(args.index)):
            m, sec = t.split(":")
            index.append((ts(max(0, int(m) * 60 + int(sec) - int(args.offset))), desc))

    md = [f"# Transcrição — Episódio {args.episode}", "", f"**{args.title}**", "",
          f"- Gravado em {args.date}",
          f"- Duração: {ts(segs[-1]['end'])}",
          "- Transcrição automática (Whisper large-v3) sobre o áudio da sala.",
          "- Locutores atribuídos por diarização automática (SpeechBrain ECAPA + clustering).",
          "  Erros de reconhecimento e trocas de locutor são possíveis."]
    if args.intro:
        md.append(f"- {args.intro}")
    md.append("")
    if index:
        md += ["## Índice", "", "| Tempo | Bloco |", "|---|---|"]
        md += [f"| {t} | {d} |" for t, d in index]
        md += ["", "---", ""]

    for p in paras:
        md += [f"**[{ts(p['start'])}] {p['speaker']}:** {clean(p['text'])}", ""]

    os.makedirs(args.outdir, exist_ok=True)
    open(os.path.join(args.outdir, "transcript.md"), "w").write("\n".join(md))

    lines = []
    for i, s in enumerate(segs, 1):
        lines += [str(i), f"{srt_time(s['start'])} --> {srt_time(s['end'])}", clean(s["text"]), ""]
    open(os.path.join(args.outdir, "transcript.srt"), "w").write("\n".join(lines))

    talk = Counter()
    for p in paras:
        talk[p["speaker"]] += p["end"] - p["start"]
    print(f"{len(segs)} segments -> {len(paras)} paragraphs, {len(''.join(p['text'] for p in paras))} chars")
    print("talk time:", {k: f"{v/60:.1f} min" for k, v in talk.items()})
    print(f"wrote {os.path.join(args.outdir, 'transcript.md')} and transcript.srt")
    print("Now skim transcript.md for: wrong speaker runs, mangled names, the funny lines "
          "(they become clip markers in notes.md)")


if __name__ == "__main__":
    main()
