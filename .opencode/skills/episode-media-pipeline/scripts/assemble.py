#!/usr/bin/env python3
"""Assemble the episode master from the aligned cameras + the room audio.

Builds a cut list from align.json (one camera on screen at a time, black for any hole),
renders each segment with identical encode settings, concatenates them, normalizes the
audio two passes and muxes everything.

Usage:
  # 1. dry run: prints the cut list and the exact ffmpeg commands
  python3 assemble.py --workdir .tmp/ep003 --ep-dir episodes/ep003-slug

  # 2. actually render (long: roughly real time or faster)
  python3 assemble.py --workdir .tmp/ep003 --ep-dir episodes/ep003-slug --run

  # include an audio-only intro before the first camera becomes available
  python3 assemble.py ... --lead-in 0

Reads  : <workdir>/media.json, <workdir>/align.json, <workdir>/room.wav (or room-clean.wav)
Writes : <ep-dir>/exports/{epXXX-master-1080p.mp4, epXXX-podcast-final.m4a, .mp3}
         <workdir>/render/*  and <workdir>/assemble-report.json
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

VIDEO_CODEC = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
               "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18",
               "-g", "120", "-keyint_min", "120", "-sc_threshold", "0"]


def run(cmd, dry, log=None):
    shown = " ".join(cmd)
    if dry:
        print(f"  $ {shown}")
        return
    print(f"  $ {shown[:160]}{' ...' if len(shown) > 160 else ''}", flush=True)
    lf = open(log, "a") if log else subprocess.DEVNULL
    try:
        subprocess.run(cmd, check=True, stdout=lf, stderr=lf)
    finally:
        if log:
            lf.close()


def loudness(path, start, dur, target, tp, lra, dry):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
           "-i", path, "-af", f"loudnorm=I={target}:TP={tp}:LRA={lra}:print_format=json",
           "-f", "null", "-"]
    if dry:
        print(f"  $ {' '.join(cmd)}")
        return None
    p = subprocess.run(cmd, capture_output=True, text=True)
    blocks = re.findall(r"\{[^{}]*\}", p.stderr)
    if not blocks:
        print("!! could not read loudness measurement (silent audio?)")
        return None
    return json.loads(blocks[-1])


def build_cuts(align, lead_in):
    cams = sorted(align["cams"], key=lambda c: c["offset"])
    if not cams:
        sys.exit("align.json has no aligned camera")
    room_dur = align.get("room_dur")

    if lead_in == "cam":
        start = cams[0]["offset"]
    elif lead_in == "room":
        start = 0.0
    else:
        start = float(lead_in)
    start = max(0.0, start)

    segs, cursor = [], start
    if cursor < cams[0]["offset"] - 0.05:
        segs.append({"kind": "black", "start": cursor, "end": cams[0]["offset"]})
        cursor = cams[0]["offset"]

    for cam in cams:
        s = max(cam["offset"], cursor)
        e = cam["end"]
        if room_dur and e > room_dur:
            print(f"  ({cam['name']} runs {e - room_dur:.1f}s past the room audio: trimmed)")
            e = room_dur
        if e - s < 0.5:
            print(f"  ({cam['name']} skipped: already covered)")
            continue
        if s - cursor > 0.05:
            segs.append({"kind": "black", "start": cursor, "end": s})
        segs.append({"kind": "cam", "name": cam["name"], "src": cam["src"],
                     "ss": round(s - cam["offset"], 3), "start": s, "end": e})
        cursor = e

    return start, cursor, segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--ep-dir", required=True, help="episodes/epXXX-slug")
    ap.add_argument("--run", action="store_true", help="render for real (default: dry run)")
    ap.add_argument("--lead-in", default="cam",
                    help='"cam" (start at the first camera), "room" (0s) or seconds')
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--video-lufs", type=float, default=-14.0)
    ap.add_argument("--pod-lufs", type=float, default=-16.0)
    ap.add_argument("--tp", type=float, default=-1.5)
    ap.add_argument("--lra", type=float, default=11.0)
    ap.add_argument("--audio", default=None, help="default: room-clean.wav if present, else room.wav")
    args = ap.parse_args()
    dry = not args.run

    work = args.workdir
    align_path = os.path.join(work, "align.json")
    if not os.path.exists(align_path):
        sys.exit(f"{align_path} not found (run align.py first)")
    align = json.load(open(align_path))

    audio = args.audio or (
        os.path.join(work, "room-clean.wav") if os.path.exists(os.path.join(work, "room-clean.wav"))
        else os.path.join(work, "room.wav"))

    ep = os.path.basename(args.ep_dir.rstrip("/"))
    num = re.search(r"ep(\d+)", ep)
    prefix = f"ep{num.group(1)}" if num else ep
    exp = os.path.join(args.ep_dir, "exports")
    rdir = os.path.join(work, "render")
    os.makedirs(rdir, exist_ok=True)
    if not dry:
        os.makedirs(exp, exist_ok=True)

    start, end, segs = build_cuts(align, args.lead_in)
    total = end - start

    print(f"episode   : {ep}  ->  {prefix}")
    print(f"audio     : {audio} ({align['room_dur']:.1f}s)")
    print(f"master    : {start:.2f}s -> {end:.2f}s on the room timeline  ({total/60:.2f} min)")
    print(f"cut list  : {len(segs)} segment(s)\n")

    for s in segs:
        d = s["end"] - s["start"]
        if s["kind"] == "black":
            print(f"  black  {s['start']:9.2f} -> {s['end']:9.2f}  ({d:7.2f}s)  no camera")
        else:
            print(f"  {s['name']:5s}  {s['start']:9.2f} -> {s['end']:9.2f}  ({d:7.2f}s)  "
                  f"from {os.path.basename(s['src'])} @ {s['ss']:.2f}s")

    big = [s for s in segs if s["kind"] == "black" and s["end"] - s["start"] > 30]
    for s in big:
        print(f"  !! {s['end'] - s['start']:.0f}s of black at {s['start']/60:.1f} min — "
              f"is there footage missing?")

    vf = (f"fps={args.fps},scale={args.width}:{args.height}:force_original_aspect_ratio=decrease,"
          f"pad={args.width}:{args.height}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p")

    # 1. render every segment with the same settings, so the concat can be a stream copy
    rendered = []
    for i, s in enumerate(segs):
        out = os.path.join(rdir, f"seg{i:02d}.mp4")
        d = s["end"] - s["start"]
        if s["kind"] == "cam":
            cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                   "-ss", f"{s['ss']:.3f}", "-t", f"{d:.3f}", "-i", s["src"],
                   "-an", "-vf", vf, "-r", str(args.fps), *VIDEO_CODEC, out]
        else:
            cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                   "-f", "lavfi", "-i",
                   f"color=c=black:s={args.width}x{args.height}:r={args.fps}:d={d:.3f}",
                   "-an", "-vf", vf, "-r", str(args.fps), *VIDEO_CODEC, out]
        run(cmd, dry)
        rendered.append(out)

    # 2. concat
    concat_list = os.path.join(rdir, "concat.txt")
    if not dry:
        with open(concat_list, "w") as f:
            for p in rendered:
                f.write(f"file '{os.path.abspath(p)}'\n")
    else:
        print(f"  (write {concat_list})")
    video_only = os.path.join(rdir, "video_only.mp4")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
         "-safe", "0", "-i", concat_list, "-c", "copy", "-fflags", "+genpts", video_only], dry)

    # 3. audio: two-pass loudnorm, video-loudness track (stereo) and podcast track (mono)
    print("\n== audio")
    for target, tag, channels, extra in (
        (args.video_lufs, "master", 2, ["-c:a", "aac", "-b:a", "256k"]),
        (args.pod_lufs, "podcast", 1, ["-c:a", "aac", "-b:a", "192k"]),
    ):
        m = loudness(audio, start, total, target, args.tp, args.lra, dry)
        if dry:
            continue
        if m is None:
            sys.exit("loudness measurement failed: check that the room audio has sound")
        af = (f"loudnorm=I={target}:TP={args.tp}:LRA={args.lra}"
              f":measured_I={m['input_i']}:measured_LRA={m['input_lra']}"
              f":measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}"
              f":offset={m['target_offset']}:linear=true")
        out = os.path.join(rdir, f"audio-{tag}.m4a")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-ss", f"{start:.3f}", "-t", f"{total:.3f}", "-i", audio,
             "-af", af, "-ar", "48000", "-ac", str(channels), *extra, out], dry)
        print(f"  {tag}: target {target} LUFS, measured {m['input_i']} LUFS, "
              f"true peak {m['input_tp']} dBTP")

    if dry:
        print("\n(dry run: nothing rendered; add --run to execute)")
        return

    # 4. mux + podcast exports
    master = os.path.join(exp, f"{prefix}-master-1080p.mp4")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-i", video_only, "-i", os.path.join(rdir, "audio-master.m4a"),
         "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-shortest",
         "-movflags", "+faststart", master], dry)

    pod_m4a = os.path.join(exp, f"{prefix}-podcast-final.m4a")
    pod_mp3 = os.path.join(exp, f"{prefix}-podcast-final.mp3")
    shutil.copy(os.path.join(rdir, "audio-podcast.m4a"), pod_m4a)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-i", pod_m4a, "-c:a", "libmp3lame", "-b:a", "192k", pod_mp3], dry)

    def dur(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=nw=1:nk=1", p], capture_output=True, text=True)
        return float(r.stdout.strip() or 0)

    report = {
        "episode": ep, "master": master, "podcast_m4a": pod_m4a, "podcast_mp3": pod_mp3,
        "start": round(start, 2), "end": round(end, 2),
        "duration": round(dur(master), 2),
        "segments": segs,
    }
    json.dump(report, open(os.path.join(work, "assemble-report.json"), "w"), indent=1)

    print("\n== result")
    for label, p in (("master", master), ("audio m4a", pod_m4a), ("audio mp3", pod_mp3)):
        print(f"  {label:10s} {dur(p)/60:6.2f} min  {os.path.getsize(p)/1e6:8.1f} MB  {p}")
    if abs(dur(master) - total) > 5:
        print(f"!! master is {dur(master) - total:+.1f}s off the planned {total:.1f}s")
    print(f"\nwrote {os.path.join(work, 'assemble-report.json')}")
    print("Check: watch 3 cuts (start, middle, end) and the first 30s of the opening.")


if __name__ == "__main__":
    main()
