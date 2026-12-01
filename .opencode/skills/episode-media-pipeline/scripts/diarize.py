#!/usr/bin/env python3
"""Speaker diarization for 2 hosts, anchored on stored voiceprints.

Two modes.

1. Bootstrap the voiceprint file once, from per-host raw mics (best case) or from a
   finished episode where you know which cluster is who:

     python3 diarize.py --build-profiles \
         --host Augusto=episodes/ep001-*/assets/raw/audio-augusto.m4a \
         --host Thiago=episodes/ep001-*/assets/raw/audio-thiago.m4a \
         --out profiles/voices.npz

2. Label a new episode's transcript segments:

     python3 diarize.py --workdir .tmp/ep003 \
         --segs .tmp/ep003/whisper/segs_raw.json \
         --profiles profiles/voices.npz \
         --out .tmp/ep003/segs_labeled.json

Reads  : <workdir>/room16k.wav, the segments JSON, and the voiceprint .npz
Writes : <segs_labeled.json> (start, end, text, speaker) + <workdir>/clusters.json

Needs: uv run --with numpy --with torch --with scikit-learn --with scipy --with librosa \
       --with speechbrain python3 diarize.py ...   (first run downloads the ECAPA model)
"""

import argparse
import json
import os
import wave

import numpy as np
import torch
from scipy.ndimage import median_filter
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from speechbrain.inference.speaker import EncoderClassifier

SR = 16000
torch.set_num_threads(max(1, min(12, os.cpu_count() or 4)))


def load_wav(path):
    with wave.open(path, "rb") as w:
        if w.getframerate() != SR or w.getnchannels() != 1:
            raise SystemExit(f"{path}: expected 16 kHz mono (run extract-audio.sh)")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return x


def get_encoder():
    return EncoderClassifier.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir=os.path.join(".tmp", "sb"),
        run_opts={"device": "cpu"},
    )


def encode(enc, segs, batch=64):
    out = []
    for i in range(0, len(segs), batch):
        with torch.no_grad():
            e = enc.encode_batch(torch.from_numpy(np.stack(segs[i:i + batch]))).squeeze(1).numpy()
        out.append(e)
    E = np.concatenate(out)
    return E / np.linalg.norm(E, axis=1, keepdims=True)


def win2s(x, s, d, pad=0.0):
    a = int(max(0, s - pad) * SR)
    b = int((s + d + pad) * SR)
    seg = x[a:b]
    n = 2 * SR
    if len(seg) < n:
        seg = np.pad(seg, (0, n - len(seg)))
    else:
        st = (len(seg) - n) // 2
        seg = seg[st:st + n]
    return seg.astype(np.float32)


def build_profiles(args):
    enc = get_encoder()
    prof = {}
    for spec in args.host:
        if "=" not in spec:
            raise SystemExit(f"--host expects Name=path, got {spec}")
        name, path = spec.split("=", 1)
        x = load_wav(path)
        wins, hop = [], SR
        for s in range(0, len(x) - 2 * SR, hop):
            seg = x[s:s + 2 * SR]
            if np.sqrt((seg ** 2).mean()) > 0.01:
                wins.append(seg)
        if len(wins) < 20:
            raise SystemExit(f"{path}: not enough speech to build a voiceprint")
        idx = np.linspace(0, len(wins) - 1, 200).astype(int)
        E = encode(enc, [wins[i] for i in idx])
        v = E.mean(axis=0)
        prof[name] = v / np.linalg.norm(v)
        print(f"{name}: {len(wins)} windows from {path}")

    names = list(prof)
    print("\nsimilarity between the new voiceprints (want low, < 0.5):")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            print(f"  {a} vs {b}: {float(prof[a] @ prof[b]):.3f}")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    np.savez(args.out, **prof)
    print(f"\nwrote {args.out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir")
    ap.add_argument("--segs")
    ap.add_argument("--profiles", default="profiles/voices.npz")
    ap.add_argument("--out", default=None)
    ap.add_argument("--names", default="", help='manual cluster naming, e.g. "0=Thiago,1=Augusto"')
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--build-profiles", action="store_true")
    ap.add_argument("--host", action="append", default=[])
    args = ap.parse_args()

    if args.build_profiles:
        if len(args.host) < 2:
            raise SystemExit("give at least two --host Name=path")
        return build_profiles(args)

    if not (args.workdir and args.segs):
        raise SystemExit("usage: diarize.py --workdir <workdir> --segs <segs_raw.json>")
    out = args.out or os.path.join(args.workdir, "segs_labeled.json")
    segs = json.load(open(args.segs))
    if not segs:
        raise SystemExit("empty transcript")

    z = np.load(args.profiles) if os.path.exists(args.profiles) else None
    if z is None:
        print(f"!! {args.profiles} not found: clusters will be named Host1..HostN.\n"
              f"   Build it once with --build-profiles, then re-run with --names.")

    enc = get_encoder()
    y = load_wav(os.path.join(args.workdir, "room16k.wav"))

    win, hop = 2.0, 1.0
    starts = np.arange(0, max(0.0, len(y) / SR - win), hop)
    voiced = [(s, y[int(s * SR):int((s + win) * SR)]) for s in starts
              if np.sqrt((y[int(s * SR):int((s + win) * SR)] ** 2).mean()) > 0.005]
    print(f"windows {len(starts)} voiced {len(voiced)}")
    E = encode(enc, [v[1] for v in voiced])
    km = KMeans(args.k, n_init=10, random_state=0).fit(E)
    lab = median_filter(km.labels_, size=5)
    starts_v = np.array([v[0] for v in voiced])

    cents = {}
    for c in range(args.k):
        m = E[lab == c].mean(axis=0)
        cents[c] = m / (np.linalg.norm(m) + 1e-9)

    manual = {}
    for part in filter(None, (p.strip() for p in args.names.split(","))):
        k, v = part.split("=", 1)
        manual[int(k)] = v.strip()

    if manual:
        mapping = manual
        sims = {}
    elif z is not None:
        names = list(z.keys())
        M = np.array([[float(cents[c] @ z[n]) for n in names] for c in range(args.k)])
        rows, cols = linear_sum_assignment(-M)
        mapping = {int(r): names[c] for r, c in zip(rows, cols)}
        sims = {mapping[c]: round(float(M[c][names.index(mapping[c])]), 3) for c in mapping}
        print("cluster -> host cosine:")
        for c in range(args.k):
            print("  cluster %d: %s" % (c, "  ".join(f"{n} {M[c][i]:.3f}" for i, n in enumerate(names))))
        worst = min(sims.values()) if sims else 0
        if worst < 0.30:
            print(f"!! weakest match is only {worst:.3f}: check clusters before trusting the labels")
    else:
        mapping = {c: f"Host{c + 1}" for c in range(args.k)}
        sims = {}

    # per-segment assignment with a continuity prior (people don't alternate every line)
    names = [mapping[c] for c in range(args.k)]

    def seg_audio(s):
        return win2s(y, s["start"], min(s["end"] - s["start"], 6), pad=0.2)

    emb = []
    for i in range(0, len(segs), 64):
        emb.append(encode(enc, [seg_audio(s) for s in segs[i:i + 64]]))
    Eseg = np.concatenate(emb)

    S = np.stack([Eseg @ cents[c] for c in range(args.k)], axis=1)
    logp, lam = S * 12.0, 6.0
    n = len(segs)
    dp = np.zeros((n, args.k))
    bp = np.zeros((n, args.k), dtype=int)
    dp[0] = logp[0]
    for i in range(1, n):
        for s in range(args.k):
            stay = dp[i - 1, s]
            best_switch = int(np.argmax(dp[i - 1] + (np.arange(args.k) != s) * -lam))
            switch = dp[i - 1, best_switch] - lam
            if stay >= switch:
                dp[i, s] = stay + logp[i, s]
                bp[i, s] = s
            else:
                dp[i, s] = switch + logp[i, s]
                bp[i, s] = best_switch
    state = int(np.argmax(dp[-1]))
    path = [0] * n
    for i in range(n - 1, -1, -1):
        path[i] = state
        state = bp[i, state]
    for s, p in zip(segs, path):
        s["speaker"] = names[p]

    json.dump(segs, open(out, "w"), ensure_ascii=False)
    runs = 1 + sum(1 for i in range(1, n) if path[i] != path[i - 1])
    print(f"\n{n} segments, {runs} speaker runs, mean {n / runs:.1f} segments per run")
    print("mapping:", mapping, "cosine:", sims)

    np.save(os.path.join(args.workdir, "win_starts.npy"), starts_v)
    np.save(os.path.join(args.workdir, "win_lab.npy"), lab)
    np.save(os.path.join(args.workdir, "win_embs.npy"), E)
    json.dump({"mapping": {str(k): v for k, v in mapping.items()}, "cosine": sims},
              open(os.path.join(args.workdir, "clusters.json"), "w"), ensure_ascii=False, indent=1)

    from collections import Counter
    secs = Counter()
    for s in segs:
        secs[s["speaker"]] += s["end"] - s["start"]
    print("talk time:", {k: round(v / 60, 1) for k, v in secs.items()}, "(minutes)")
    print(f"wrote {out}")
    print(f"Next: python3 build_transcript.py --segs {out} --outdir <episode dir> ...")


if __name__ == "__main__":
    main()
