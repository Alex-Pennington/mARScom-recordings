#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
take="takes/${1:?Give the name of a completed take}"
out="${2:-output}"
mkdir -p "$out/proof" logs
python pilot/inspect_take.py "$take" >"$out/capture.txt"
python pilot/edit.py "$take" "$out"
python pilot/storyboard.py "$take" "$out"
node pilot/video.mjs "$take" "$out" proof
node pilot/video.mjs "$take" "$out" | ffmpeg -loglevel warning -stats -nostdin -y \
 -f rawvideo -pixel_format rgba -video_size 1920x1080 -framerate 30 -i pipe:0 -i "$out/T1-link.wav" \
 -map 0:v -map 1:a -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" \
 -c:v libx264 -preset veryfast -crf 14 -threads 3 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -af volume=-9dB -c:a aac -b:a 256k -ar 48000 -movflags +faststart \
 -metadata title="mARScom | T1 message and receipt" -metadata:s:a:0 title="Station A left, Station B right" "$out/T1-preview.mp4"
