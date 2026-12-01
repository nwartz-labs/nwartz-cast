#!/usr/bin/env bash
# Pull every audio stream out of the raw media into small working WAVs.
# Usage: bash extract-audio.sh <raw-dir> <workdir> [room-file]
set -euo pipefail

RAW="${1:?usage: extract-audio.sh <raw-dir> <workdir> [room-file]}"
WORK="${2:?usage: extract-audio.sh <raw-dir> <workdir> [room-file]}"
ROOM_ARG="${3:-}"
mkdir -p "$WORK"

shopt -s nullglob
files=("$RAW"/*)
vids=(); auds=()
for f in "${files[@]}"; do
  [ -f "$f" ] || continue
  case "$f" in *.md|*.txt|*.json) continue;; esac
  if ffprobe -v error -select_streams v:0 -show_entries stream=index -of csv=p=0 "$f" 2>/dev/null | grep -q .; then
    vids+=("$f")
  else
    auds+=("$f")
  fi
done

if [ -n "$ROOM_ARG" ]; then
  ROOM="$ROOM_ARG"
elif [ ${#auds[@]} -eq 1 ]; then
  ROOM="${auds[0]}"
elif [ ${#auds[@]} -eq 0 ]; then
  echo "!! no separate room audio: falling back to the first camera's mic (quality will suffer)" >&2
  ROOM="${vids[0]}"
else
  echo "!! more than one audio-only file, pick the room mic explicitly:" >&2
  printf '   %s\n' "${auds[@]}" >&2
  exit 1
fi

echo "room mic: $ROOM"
ffmpeg -hide_banner -loglevel error -y -i "$ROOM" -vn -ac 1 -ar 48000 -c:a pcm_s16le "$WORK/room.wav"
ffmpeg -hide_banner -loglevel error -y -i "$WORK/room.wav" -ac 1 -ar 16000 -c:a pcm_s16le "$WORK/room16k.wav"

room_dur=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$ROOM")
echo "room duration: ${room_dur}s"

json="{\"room\":\"$ROOM\",\"room_wav\":\"room.wav\",\"room_dur\":$room_dur,\"cams\":["
first=1
i=0
for f in "${vids[@]}"; do
  i=$((i+1))
  name="cam$i"
  dur=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$f")
  ffmpeg -hide_banner -loglevel error -y -i "$f" -vn -ac 1 -ar 16000 -c:a pcm_s16le "$WORK/$name.wav"
  echo "  $name <- $(basename "$f")  ${dur}s"
  [ $first -eq 1 ] || json="$json,"
  first=0
  json="$json{\"name\":\"$name\",\"src\":\"$f\",\"dur\":$dur}"
done
json="$json]}"
printf '%s\n' "$json" > "$WORK/media.json"

echo
echo "wrote $WORK/media.json ($i camera(s))"
echo "Next: python3 align.py --workdir $WORK"
