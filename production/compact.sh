#!/usr/bin/env bash
# Optional alternate encode of the longest chapter for the single-file GitHub download.
# Read the original screen captures and edit list, never a decoded video frame.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export ROOT="${ROOT:-$(dirname "$here")}"
source "$ROOT/pilot/env.sh"
dir=production/edits/08-ale
mkdir -p production/master
node "$here/video.mjs" "$dir" | ffmpeg -nostdin -hide_banner -loglevel error -y \
  -f rawvideo -pixel_format rgba -s 1920x1080 -framerate 6 -i pipe:0 \
  -i "$here/../output/phase-D/chapters/08-ale.mp4" -map 0:v -map 1:a \
  -filter_threads 1 -vf 'format=yuv420p,fps=30' -c:v libx264 -preset veryfast \
  -crf 30 -maxrate 265k -bufsize 1200k -g 360 -sc_threshold 0 -threads 3 \
  -c:a copy -movflags +faststart production/master/08-ale.mp4
