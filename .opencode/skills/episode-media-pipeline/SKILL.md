---
name: Episode Media Pipeline
description: Turns a new episode's raw recordings (two camera files + room audio, sometimes per-host mics) into the finished master, podcast audio, speaker-labelled transcript, clip markers, notes and publish kit. Use when raw files land in episodes/<ep>/assets/raw, or the user says "raw", "novo episódio", "processar a gravação", "montar o master", "subiu o material", "fazer o episódio".
---

# Episode Media Pipeline

You are the post-production editor for **nwartz-cast**. The hosts drop raw files and the episode
has to come out the other side as: master 1080p60, podcast audio, transcript with speakers,
notes with clip markers and shorts, publish kit, calendar and metrics updated.

This skill encodes what was actually done for ep001 and ep002 — including the failures. Follow the
order; every step has a cheap check that saves an hour of rendering.

## What lands in the raw folder

`episodes/epXXX-slug/assets/raw/` — anything from one to three camera files plus one audio file:

| File | Typical | Notes |
|---|---|---|
| Camera A | `A001_<date>_C0xx.mov` HEVC 1080p60, 6–7 GB / 50 min | long clip, internal mic |
| Camera B | another camera body, similar | different framing; starts when A stops or later |
| Room audio | `room-audio.m4a` AAC 44.1 kHz mono | the only audio that goes in the master |

Per-host mics (ep001 had `audio-augusto.m4a`, `audio-thiago.m4a`) are **not** used in the master —
keep them for voiceprint bootstrapping (step 5).

## Ground rules

- **Never commit media.** `.gitignore` already excludes `*.mov|mp4|m4a|wav|pcm`, `assets/raw/` and `exports/`.
  Commit only docs: brief, notes, transcript, publish kit, calendar.
- Work in `.tmp/<ep>/` for every intermediate. It is gitignored and disposable.
- Run commands from the repository root; scripts use the paths you pass them.
- The master is **one camera on screen at a time**. Two simultaneous framings on a cut look like an
  accident (ep002 notes: "a virada aparece no corte"). Cut only where the picture changes anyway.
- Everything published is in **Portuguese** except tags and the image prompts.

## Steps

### 0 — Intake and scaffold

New episode folder + calendar row:

```bash
python3 .opencode/skills/episode-media-pipeline/scripts/new_episode.py \
  --num 3 --slug outlook-code-red-tidal \
  --title "O Outlook pediu Code Red" --record 2026-12-02 --publish 2026-12-04
```

Then look at what arrived before decoding anything:

```bash
bash .opencode/skills/episode-media-pipeline/scripts/probe.sh episodes/ep003-*/assets/raw
```

Check: one audio-only file (the room mic), the camera count, and the **room LUFS**. ep002's room
mic came in at **−36.8 LUFS** — 15 dB below any sane level. If it is under −30 LUFS the take is
usable but you must boost before anything else (step 3), and you should tell the hosts before the
next recording.

### 1 — Extract audio (cheap, always first)

```bash
bash .opencode/skills/episode-media-pipeline/scripts/extract-audio.sh \
  episodes/ep003-*/assets/raw .tmp/ep003
```

Produces `room.wav` (48 kHz mono), `room16k.wav`, `cam1.wav`, `cam2.wav` (16 kHz, for alignment)
and `media.json`. 6.8 GB of HEVC becomes ~250 MB of WAV — from here on everything is fast.

No separate room mic? The script falls back to the first camera's mic and warns. Quality drops;
say so instead of silently shipping it.

### 2 — Align the cameras to the room audio

```bash
uv run --python 3.12 --with numpy python3 .opencode/skills/episode-media-pipeline/scripts/align.py \
  --workdir .tmp/ep003
```

Correlates energy envelopes (100 fps) and writes `align.json`. Read the coverage table it prints:

- `gap` — no camera for that stretch. Keep it as black (or drop the stretch entirely).
- `overlap` — the cut eats that much of the incoming camera. Fine, but check where the cut lands.
- `spread > 1s` or `NO reliable match` — the room mic did not capture that room, or the file is a
  duplicate. Do not guess; listen at the reported timestamp.

ep002: cam1 at ~20.6 s, cam2 at ~2932 s, cams overlapped ~41 s and there was a **34 s hole** at the
handover (rendered as black, `seg_black.mp4`).

A **negative offset** is normal: it means the camera started rolling before the room mic. Those
leading seconds have no room audio, so the assemble step drops them — the opening that lives before
0 s of the room timeline is gone unless the camera mic was used, and that is exactly why the
opening has to be checked at intake.

### 3 — Clean and level the room audio (before transcription)

If the room mic is quiet or noisy:

```bash
ffmpeg -y -i .tmp/ep003/room.wav \
  -af "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-24dB:ratio=3:attack=10:release=250" \
  -ac 1 -ar 48000 -c:a pcm_s16le .tmp/ep003/room-clean.wav
```

`assemble.py` prefers `room-clean.wav` when it exists. Do not over-denoise: `afftdn` at `nf=-25`
is enough; `arnndn` eats consonants. Final levels are handled by the two-pass `loudnorm` in step 6,
so never "boost by ear" here.

Transcribe from `room.wav`, not from the cleaned one: Whisper handles a bit of noise fine, and the
denoiser can invent artifacts that turn into hallucinated words.

### 4 — Transcribe

Write `.tmp/ep003/whisper-prompt.txt` first: the episode's proper nouns (people, brands, teams,
products) plus the hosts' names. Without it every product is mangled and you fix it by hand later.
Borrow the structure from ep002's prompt (it lists Nvidia, Tidal, Todoist, GTA 6, FalleN, BLG…).

```bash
python3 .opencode/skills/episode-media-pipeline/scripts/transcribe.py \
  --wav .tmp/ep003/room.wav --outdir .tmp/ep003/whisper \
  --prompt-file .tmp/ep003/whisper-prompt.txt
```

300 s chunks, resumable (re-run to retry only the failed ones), `mlx-whisper large-v3`.
ep002: 19 chunks, 2033 segments, ~66k characters, 90 min of audio.

Check the output for `!! ... gap without text` lines — a 30 s+ hole is usually a lost chunk or a
hallucination loop, not a pause.

### 5 — Diarize and name the hosts

Bootstrap the voiceprints **once** per lineup (do this from per-host mics when they exist, otherwise
from a finished episode whose cluster naming you trust):

```bash
uv run --with numpy --with torch --with scikit-learn --with scipy --with speechbrain \
  python3 .opencode/skills/episode-media-pipeline/scripts/diarize.py --build-profiles \
  --host Augusto=episodes/ep001-*/assets/raw/audio-augusto.m4a \
  --host Thiago=episodes/ep001-*/assets/raw/audio-thiago.m4a \
  --out profiles/voices.npz
```

Then label the new episode:

```bash
uv run --with numpy --with torch --with scikit-learn --with scipy --with speechbrain \
  python3 .opencode/skills/episode-media-pipeline/scripts/diarize.py \
  --workdir .tmp/ep003 --segs .tmp/ep003/whisper/segs_raw.json \
  --profiles profiles/voices.npz
```

Windows are 2 s / 1 s hop, ECAPA embeddings, k-means (+ median filter) for the clusters, then a
continuity prior (Viterbi) so speakers don't alternate every line. ep002: 3931 voiced windows,
2156/1775 split, and the cosine to the ep001 voiceprints was only **0.19–0.38** — barely separated.

Sanity-check before trusting it: talk time should be roughly balanced (ep002: 73 vs 103 paragraphs).
If one host owns 80% of the episode, the labels are swapped — re-run with `--names "0=Thiago,1=Augusto"`
or fix `profiles/voices.npz`.

### 6 — Assemble the master

```bash
# always dry run first: prints the cut list and every ffmpeg command
python3 .opencode/skills/episode-media-pipeline/scripts/assemble.py \
  --workdir .tmp/ep003 --ep-dir episodes/ep003-slug
```

Then, when the cut list looks right:

```bash
python3 .opencode/skills/episode-media-pipeline/scripts/assemble.py \
  --workdir .tmp/ep003 --ep-dir episodes/ep003-slug --run
```

What it does: renders each segment at 1080p60 (H.264 high, CRF 18, identical GOP so the concat is a
stream copy), fills holes with black, two-pass `loudnorm` on the room audio, muxes the master
(−14 LUFS, stereo) and exports the podcast (−16 LUFS, mono m4a + mp3).

- `--lead-in cam` (default) starts at the first camera. Use `--lead-in 0` (or `room`) to keep an
  audio-only opening over black — ep002 did exactly that, with the first 34 s on black and a boosted
  prelude, because the "bem-vindos" happened before the cameras rolled.
- A cut lands where the camera starts; if that lands mid-sentence, adjust `--lead-in` or the cut
  point in `align.json` and re-run.
- Expect roughly real time to render a 90 min episode.

Check afterwards: `assemble-report.json`, watch the first 30 s, the two cuts and the last 30 s.

### 7 — Transcript

Optional `index.json` (chapters) and `fixes.json` (regex → replacement for names Whisper missed):

```bash
python3 .opencode/skills/episode-media-pipeline/scripts/build_transcript.py \
  --segs .tmp/ep003/segs_labeled.json --outdir episodes/ep003-slug \
  --episode 003 --title "O título do vídeo" --date 2026-12-02 \
  --index .tmp/ep003/index.json --fixes .tmp/ep003/fixes.json
```

Writes `transcript.md` (paragraphs with `[mm:ss] Speaker:`) and `transcript.srt`.
`--offset` shifts everything when the master does not start at 0 of the room audio.

Then **read the transcript** — this is the step that produces the rest of the deliverables. Mark:

- the funny lines (they become clip markers in `notes.md`, with the timestamp);
- 4–6 shorts of 30–90 s (a self-contained bit, a reaction, a running gag);
- the chapter boundaries for `index.json` / `publish.md` (ep002 had 22 chapters);
- names and terms that came out wrong (add them to `fixes.json` for the next run).

### 8 — Publish kit and notes

Copy `templates/publish.md` to `episodes/epXXX-slug/publish.md` and fill it: title, YouTube
description in Portuguese (one paragraph per week's themes, ending with the show line), the chapter
list, tags, and the file list. Reference the real numbers from `assemble-report.json`.

`notes.md`: recording date and real duration, planned vs actual per block, clip markers with master
timestamps, shorts chosen, what worked, what to fix. The "what to fix" list is what the hosts act on
before the next take — be specific and blunt.

### 9 — Close the loop

- `schedule/calendar.md`: status `gravado — aguardando master` → `master pronto` → `publicado`,
  with the real publish date when it goes out.
- `schedule/metrics.md`: fill 7 days after publishing (views, watch time, CTR, new subs, best clip).
- Commit only docs:

```bash
git add episodes/epXXX-slug/*.md episodes/epXXX-slug/transcript.srt schedule/calendar.md
git commit -m "Add epXXX: transcript, notes and publish kit"
git push origin main
```

## Definition of done

- [ ] `exports/epXXX-master-1080p.mp4` — 1080p60, audio −14 LUFS, duration matches the plan ±5 s
- [ ] `exports/epXXX-podcast-final.m4a` + `.mp3` — mono, −16 LUFS
- [ ] `transcript.md` + `transcript.srt` — speakers look right, names fixed
- [ ] `brief.md` — real duration, cold open, thumbnail
- [ ] `notes.md` — markers, shorts, what worked / what to fix
- [ ] `publish.md` — title, description, chapters, tags
- [ ] `schedule/calendar.md` updated, `metrics.md` row queued
- [ ] no media in `git status`

## Gotchas from ep001/ep002

- **Room audio is the only audio.** Camera mics are for alignment only; mixing them in doubles the
  room tone and the echo.
- **A quiet room mic is the default failure.** Measure LUFS at intake; ep002 was −36.8 LUFS.
- **Camera framing changes at the cut.** Confirm both cameras are framed the same before recording;
  if not, cut on a topic change, never mid-sentence.
- **The opening often happens before the cameras roll.** Recover it from the room audio and lead
  with black; do not lose the "bem-vindos".
- **Verify focus after any break.** ep002 had a soft take after the technical pause because nobody
  checked ("tá desfocado?").
- **Do not trust the calendar.** It said ep002 was "master pronto" on the day the master had not
  been rendered yet; the folders are the truth.
- **`moov atom not found`** on a rendered segment = the encode died (disk full or interrupted).
  Re-run only that segment.
- **Whisper hallucinates in silence.** `hallucination-silence-threshold 2` plus the gap warning
  catches most of it; a suspiciously fluent 20 s paragraph during a break is invented.
- **Diarization is the weakest link.** Always eyeball talk time and a few random paragraphs.

## Files

| Path | What |
|---|---|
| `scripts/probe.sh` | intake report: durations, codecs, LUFS, camera count |
| `scripts/extract-audio.sh` | room + per-camera WAVs, `media.json` |
| `scripts/align.py` | camera offsets on the room timeline → `align.json` |
| `scripts/transcribe.py` | chunked resumable Whisper → `segs_raw.json` |
| `scripts/diarize.py` | speaker windows, clustering, voiceprints, → `segs_labeled.json` |
| `scripts/build_transcript.py` | `transcript.md` + `transcript.srt` (+ chapter index) |
| `scripts/assemble.py` | cut list, master, podcast audio, report |
| `scripts/new_episode.py` | episode folder from templates + calendar row |
| `templates/publish.md` | publish kit skeleton |
