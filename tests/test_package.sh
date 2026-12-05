#!/usr/bin/env bash
# Offline test: a complete folder is "ready"; fallback voice or missing video is "blocked".
set -euo pipefail
cd "$(dirname "$0")/.."
d=output/2000-01-01/philosophy-pkg-test
trap 'rm -rf output/2000-01-01' EXIT
mkdir -p "$d"
echo "Line one." > "$d/script.txt"; echo "A caption" > "$d/caption.txt"; echo "#philosophy #shorts #x" > "$d/hashtags.txt"
eng=$(sed -n 's/^- Engine: *//p' channels/philosophy/profile.md)
touch "$d/voice.mp3" "$d/video.mp4"
echo '{"channel":"philosophy","slug":"pkg-test","date":"2000-01-01","voice_engine":"'"$eng"'","voice":"v","voice_seconds":35,"video_seconds":35.6,"video_size":"1080x1920"}' > "$d/meta.json"
python3 pipeline/package/package.py "$d" --issue 5 --video-url https://example.com/v >/dev/null
grep -q "Status: \*\*ready\*\*" "$d/REVIEW.md"
grep -q "is \*\*ready\*\*" "$d/issue-comment.md"
for plat in youtube instagram x; do [ -s "$d/post-$plat.txt" ]; done
[ "$(wc -c < "$d/post-x.txt")" -le 281 ]
grep -q "### instagram" "$d/REVIEW.md"
# fallback voice must block
sed -i "s/\"$eng\"/\"espeak\"/" "$d/meta.json"
if python3 pipeline/package/package.py "$d" >/dev/null; then echo "expected block"; exit 1; fi
grep -q "Status: \*\*blocked\*\*" "$d/REVIEW.md"
# missing video must block
sed -i "s/\"espeak\"/\"$eng\"/" "$d/meta.json"; rm "$d/video.mp4"
if python3 pipeline/package/package.py "$d" >/dev/null; then echo "expected block"; exit 1; fi
grep -q "missing video.mp4" "$d/REVIEW.md"
echo "package test passed"
