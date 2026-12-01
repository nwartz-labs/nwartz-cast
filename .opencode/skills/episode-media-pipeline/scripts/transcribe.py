#!/usr/bin/env python3
"""Chunked, resumable Whisper transcription of the room audio (mlx-whisper on Apple Silicon).

Usage:
  python3 transcribe.py --wav .tmp/ep003/room.wav --outdir .tmp/ep003/whisper \
      --prompt-file .tmp/ep003/whisper-prompt.txt

  # resume / re-run: already finished chunks are skipped
  python3 transcribe.py --wav ... --outdir ... --prompt-file ...

Reads  : the room WAV (48 kHz or 16 kHz mono)
Writes : <outdir>/chunks/NNN.wav, <outdir>/parts/NNN.json, <outdir>/segs_raw.json

Notes:
- 300 s chunks keep each Whisper call short and make failures cheap.
- --prompt-file carries the episode's proper nouns (names, brands, teams). Without it
  Whisper mangles every product name and you will fix them by hand later.
- Needs ffmpeg + uv (mlx-whisper is installed on the fly by uvx).
"""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

GENERIC_PROMPT = (
    "Podcast brasileiro de tecnologia, design, futebol, esportes e cultura pop, "
    "apresentado por Augusto e Thiago."
)


def chunk_audio(wav, outdir, chunk):
    cdir = os.path.join(outdir, "chunks")
    os.makedirs(cdir, exist_ok=True)
    existing = sorted(f for f in os.listdir(cdir) if f.endswith(".wav"))
    if existing:
        print(f"chunks already there: {len(existing)}")
        return cdir
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", wav,
        "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        "-f", "segment", "-segment_time", str(chunk), "-reset_timestamps", "1",
        "-start_number", "0", os.path.join(cdir, "%03d.wav"),
    ], check=True)
    return cdir


def transcribe_one(i, cdir, pdir, model, lang, prompt, words):
    out = os.path.join(pdir, f"{i:03d}.json")
    if os.path.exists(out):
        return i, "skip"
    cmd = [
        "uvx", "--from", "mlx-whisper", "mlx_whisper", os.path.join(cdir, f"{i:03d}.wav"),
        "--model", model, "--language", lang,
        "--condition-on-previous-text", "False",
        "--hallucination-silence-threshold", "2",
        "--initial-prompt", prompt,
        "--output-dir", pdir, "--output-format", "json",
        "--output-name", f"{i:03d}", "--verbose", "False",
    ]
    if words:
        cmd[cmd.index("--condition-on-previous-text"):cmd.index("--condition-on-previous-text")] = \
            ["--word-timestamps", "True"]
    with open(os.path.join(pdir, f"{i:03d}.log"), "w") as lf:
        r = subprocess.run(cmd, stdout=lf, stderr=lf)
    return i, "ok" if r.returncode == 0 else f"fail:{r.returncode}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--chunk", type=int, default=300)
    ap.add_argument("--model", default="mlx-community/whisper-large-v3-mlx")
    ap.add_argument("--language", default="pt")
    ap.add_argument("--prompt-file", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--no-words", action="store_true", help="skip word timestamps (faster)")
    args = ap.parse_args()

    if not os.path.exists(args.wav):
        sys.exit(f"{args.wav} not found")
    os.makedirs(args.outdir, exist_ok=True)
    pdir = os.path.join(args.outdir, "parts")
    os.makedirs(pdir, exist_ok=True)

    prompt = GENERIC_PROMPT
    if args.prompt_file and os.path.exists(args.prompt_file):
        prompt = open(args.prompt_file).read().strip()
    elif args.prompt_file:
        print(f"!! {args.prompt_file} not found, using the generic prompt")

    cdir = chunk_audio(args.wav, args.outdir, args.chunk)
    n = len([f for f in os.listdir(cdir) if f.endswith(".wav")])
    todo = [i for i in range(n) if not os.path.exists(os.path.join(pdir, f"{i:03d}.json"))]
    print(f"{len(todo)}/{n} chunks to transcribe with {args.model}")

    failed = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(transcribe_one, i, cdir, pdir, args.model, args.language,
                          prompt, not args.no_words) for i in todo]
        for f in as_completed(futs):
            i, status = f.result()
            print(f"  chunk {i:03d}: {status}", flush=True)
            if status.startswith("fail"):
                failed.append(i)
    if failed:
        print(f"!! failed chunks: {failed} — inspect .log files, re-run to retry only those")

    segs = []
    for i in range(n):
        p = os.path.join(pdir, f"{i:03d}.json")
        if not os.path.exists(p):
            continue
        off = i * args.chunk
        for s in json.load(open(p)).get("segments", []):
            text = s.get("text", "").strip()
            if text:
                segs.append({
                    "start": round(s["start"] + off, 2),
                    "end": round(s["end"] + off, 2),
                    "text": text,
                })
    segs.sort(key=lambda s: s["start"])
    out = os.path.join(args.outdir, "segs_raw.json")
    json.dump(segs, open(out, "w"), ensure_ascii=False)

    dur = segs[-1]["end"] if segs else 0
    print(f"\n{len(segs)} segments, last one at {dur/60:.1f} min -> {out}")

    # a long silent hole is usually a lost chunk or a hallucination, not a pause
    gaps = [(a["end"], b["start"]) for a, b in zip(segs, segs[1:]) if b["start"] - a["end"] > 30]
    for a, b in gaps:
        print(f"!! {b - a:.0f}s gap without text at {a/60:.1f} min — check that chunk")
    print("Next: python3 diarize.py --segs <outdir>/segs_raw.json --workdir ...")


if __name__ == "__main__":
    main()
