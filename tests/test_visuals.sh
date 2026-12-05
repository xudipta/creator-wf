#!/usr/bin/env bash
# Offline test: build a video from a script and espeak narration, check size and audio. Skips without espeak-ng.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v espeak-ng >/dev/null || { echo "visuals test skipped (no espeak-ng)"; exit 0; }
d=output/2000-01-01/philosophy-visuals-test
trap 'rm -rf output/2000-01-01' EXIT
mkdir -p "$d"
echo "If a tree falls and nobody hears it, who pays for the noise? Obviously the tree. Trees are litigious." > "$d/script.txt"
echo '{"channel":"philosophy","slug":"visuals-test"}' > "$d/meta.json"
python3 pipeline/voice/voice.py "$d" --engine espeak 2>/dev/null >/dev/null
python3 pipeline/visuals/visuals.py "$d" >/dev/null
info=$(ffprobe -v error -show_entries stream=codec_name,width,height -of csv=p=0 "$d/video.mp4")
echo "$info" | grep -q "h264,1080,1920"
echo "$info" | grep -q "aac"
grep -q '"video_seconds"' "$d/meta.json"
echo "visuals test passed"
