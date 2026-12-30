#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export ROOT="${ROOT:-$(dirname "$here")}"
source "$ROOT/pilot/env.sh"
dest="$here/../output/phase-D/chapters"
mkdir -p "$dest"
for n in "$@"; do
  python "$here/edit.py" "$n"
  match=(production/edits/$(printf '%02d' "$n")-*)
  dir=${match[0]}
  out="$dest/$(basename "$dir").mp4"
  mkdir -p "$dir/proof"
  node "$here/video.mjs" "$dir" proof
  if [ "${PROOF:-0}" == 1 ];then continue;fi
  # Limit repeated keyframes on long chapters while keeping the original 1080p layout.
  rate=6
  if [ "$n" = 13 ];then rate=30;fi
  keyint=240
  case "$n" in 9|11|12) keyint=360 ;; esac
  node "$here/video.mjs" "$dir" | ffmpeg -hide_banner -loglevel error -y -f rawvideo -pixel_format rgba -s 1920x1080 -framerate "$rate" -i pipe:0 -i "$dir/link.wav" -filter_threads 1 -vf 'format=yuv420p,fps=30' -c:v libx264 -preset veryfast -crf "${CRF:-24}" -g "$keyint" -threads 3 -af 'volume=-9dB' -c:a aac -b:a 160k -movflags +faststart "$dir/chapter.mp4"
  cp "$dir/chapter.mp4" "$out"
done
