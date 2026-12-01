#!/usr/bin/env python3
"""Align each camera clip against the continuous room audio.

Works on energy envelopes (100 frames/s), so it is fast even for 40-minute 4K clips.
For every camera it correlates several probes against the room envelope, keeps the
consistent ones and writes the offset in seconds on the room timeline.

Usage:
  python3 align.py --workdir .tmp/ep003
  python3 align.py --workdir .tmp/ep003 --probe 60 --json align.json

Reads  : <workdir>/media.json, <workdir>/room16k.wav, <workdir>/cam<N>.wav
Writes : <workdir>/align.json

Needs numpy only:  uv run --with numpy python3 align.py ...
"""

import argparse
import json
import os
import sys
import wave

import numpy as np

STEP = 160          # 16000 Hz / 160 = 100 envelope frames per second
ENV_FPS = 16000 / STEP


def load_env(path):
    with wave.open(path, "rb") as w:
        if w.getframerate() != 16000 or w.getnchannels() != 1:
            sys.exit(f"{path}: expected 16 kHz mono (run extract-audio.sh)")
        n = w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    m = (len(x) // STEP) * STEP
    e = np.sqrt((x[:m].reshape(-1, STEP) ** 2).mean(axis=1) + 1e-12)
    return np.log(e + 1e-6), len(x) / 16000.0


def xcorr(room, probe):
    """NCC[k] = normalized correlation of probe against room starting at frame k.

    Normalized per window (not by the norm of the whole room), otherwise a long
    room track makes every score look weak and the threshold becomes meaningless.
    """
    a = room - room.mean()
    b = probe - probe.mean()
    m = len(b)
    n = 1 << int(np.ceil(np.log2(len(a) + m)))
    cc = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)[: len(a) - m + 1]
    cs = np.concatenate(([0.0], np.cumsum(a * a)))
    win = np.sqrt(np.maximum(cs[m:] - cs[:-m], 1e-12))
    return cc / (win * np.linalg.norm(b) + 1e-9)


def peak(cc):
    k = int(np.argmax(cc))
    if 0 < k < len(cc) - 1:
        y0, y1, y2 = cc[k - 1], cc[k], cc[k + 1]
        den = y0 - 2 * y1 + y2
        d = 0.5 * (y0 - y2) / den if abs(den) > 1e-12 else 0.0
    else:
        d = 0.0
    return k, float(cc[k]), d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--media", default=None, help="default <workdir>/media.json")
    ap.add_argument("--json", default=None, help="default <workdir>/align.json")
    ap.add_argument("--probe", type=float, default=40.0, help="probe length in seconds")
    ap.add_argument("--min-corr", type=float, default=0.35)
    args = ap.parse_args()

    work = args.workdir
    media_path = args.media or os.path.join(work, "media.json")
    out_path = args.json or os.path.join(work, "align.json")
    if not os.path.exists(media_path):
        sys.exit(f"{media_path} not found (run extract-audio.sh first)")
    media = json.load(open(media_path))

    room, room_dur = load_env(os.path.join(work, "room16k.wav"))
    print(f"room: {room_dur:.1f}s ({len(room)} envelope frames @ {ENV_FPS:g} fps)")

    probe_len = int(args.probe * ENV_FPS)
    fractions = [0.06, 0.22, 0.40, 0.60, 0.78, 0.94]
    cams = []

    for cam in media["cams"]:
        name = cam["name"]
        path = os.path.join(work, f"{name}.wav")
        env, dur = load_env(path)
        plen = min(probe_len, max(int(dur / 10 * ENV_FPS), 4 * int(ENV_FPS)))
        if len(env) < plen * 2:
            print(f"{name}: only {dur:.1f}s, skipping (too short to align)")
            continue

        probes = []
        for frac in fractions:
            start = int(frac * (len(env) - plen))
            p = env[start:start + plen]
            if p.std() < 1e-4:          # dead air / muted clip region
                continue
            cc = xcorr(room, p)
            k, corr, d = peak(cc)
            if corr < args.min_corr:
                continue
            probes.append({
                "at": round(start / ENV_FPS, 2),
                "room": round((k + d) / ENV_FPS, 2),
                "offset": round((k + d - start) / ENV_FPS, 2),
                "corr": round(corr, 3),
            })

        if not probes:
            print(f"{name}: NO reliable match (corr < {args.min_corr}) — check that the room mic "
                  f"actually captured this camera's room")
            continue

        best = max(p["corr"] for p in probes)
        keep = [p for p in probes if p["corr"] >= max(args.min_corr, 0.55 * best)]
        offsets = np.array([p["offset"] for p in keep])
        offset = float(np.median(offsets))
        spread = float(offsets.max() - offsets.min())

        rec = {
            "name": name,
            "src": cam["src"],
            "dur": round(dur, 2),
            "offset": round(offset, 2),
            "end": round(offset + dur, 2),
            "corr": round(best, 3),
            "spread": round(spread, 2),
            "probes": probes,
        }
        cams.append(rec)

        flag = "  !! inconsistent, inspect probes" if spread > 1.0 else ""
        print(f"{name}: starts at {offset:8.2f}s  end {offset + dur:8.2f}s  "
              f"corr {best:.3f}  spread {spread:.2f}s{flag}")
        if offset < -0.5:
            print(f"  !! negative offset: the camera started before the room mic by {-offset:.1f}s")

    cams.sort(key=lambda c: c["offset"])
    print("\n== coverage on the room timeline")
    cursor = 0.0
    for c in cams:
        if c["offset"] > cursor + 0.5:
            print(f"  gap   {cursor:8.2f}s -> {c['offset']:8.2f}s "
                  f"({c['offset'] - cursor:.1f}s with no camera, black or audio only)")
        elif c["offset"] < cursor - 0.5:
            print(f"  overlap {c['offset']:8.2f}s -> {cursor:8.2f}s "
                  f"({cursor - c['offset']:.1f}s of {c['name']} dropped at the cut)")
        print(f"  {c['name']:5s} {c['offset']:8.2f}s -> {c['end']:8.2f}s")
        cursor = max(cursor, c["end"])
    if cursor < room_dur - 0.5:
        print(f"  tail  {cursor:8.2f}s -> {room_dur:8.2f}s ({room_dur - cursor:.1f}s without camera)")

    json.dump({"room_dur": round(room_dur, 2), "cams": cams}, open(out_path, "w"), indent=1)
    print(f"\nwrote {out_path}")
    print("Next: python3 assemble.py --workdir <workdir> --ep-dir <episode dir>   (dry run)")


if __name__ == "__main__":
    main()
