#!/usr/bin/env bash
# Inspect an episode's raw folder before touching anything.
# Usage: bash probe.sh episodes/ep003-slug/assets/raw
set -euo pipefail

RAW="${1:?usage: probe.sh <raw-dir>}"
[ -d "$RAW" ] || { echo "no such dir: $RAW" >&2; exit 1; }

probe() { ffprobe -v error -show_entries "$2" -of default=nw=1 "$1" 2>/dev/null; }

echo "== $RAW"
shopt -s nullglob
files=("$RAW"/*)
[ ${#files[@]} -gt 0 ] || { echo "empty folder"; exit 1; }

for f in "${files[@]}"; do
  [ -f "$f" ] || continue
  case "$f" in *.md|*.txt|*.json) continue;; esac
  size=$(du -h "$f" | cut -f1)
  dur=$(probe "$f" "format=duration" | cut -d= -f2)
  streams=$(probe "$f" "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels" | tr '\n' ' ')
  printf "%-42s %7s  %10s  %s\n" "$(basename "$f")" "$size" "${dur:-?}" "$streams"
done

echo
echo "== loudness of the audio sources (integrated LUFS / true peak)"
for f in "${files[@]}"; do
  [ -f "$f" ] || continue
  has_video=$(ffprobe -v error -select_streams v:0 -show_entries stream=index -of csv=p=0 "$f" 2>/dev/null | head -1)
  type=$(ffprobe -v error -show_entries format=format_name -of default=nw=1:nk=1 "$f" 2>/dev/null)
  [ -n "$has_video" ] && continue
  [ -n "$type" ] || continue
  out=$(ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -d ' ')
  printf "%-42s %s\n" "$(basename "$f")" "$(echo "$out" | tr '\n' ' ')"
done

echo
echo "== checks"
vids=$(for f in "${files[@]}"; do ffprobe -v error -select_streams v:0 -show_entries stream=index -of csv=p=0 "$f" 2>/dev/null | head -1 | sed "s|^|$f|"; done | wc -l | tr -d ' ')
echo "camera files: $vids"
[ "$vids" -ge 1 ] || echo "!! no camera file found"
[ "$vids" -ge 2 ] || echo "!! single camera: the cut will be one long shot (check framing)"
echo
echo "Next: bash extract-audio.sh <raw-dir> .tmp/<ep>"
