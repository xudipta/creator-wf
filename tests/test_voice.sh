#!/usr/bin/env bash
# Offline test: espeak narration for a saved script, meta.json updated. Skips if espeak-ng is missing.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v espeak-ng >/dev/null || { echo "voice test skipped (no espeak-ng)"; exit 0; }
d=output/2000-01-01/philosophy-voice-test
trap 'rm -rf output/2000-01-01' EXIT
mkdir -p "$d"
python3 -c "print(' '.join(['If a tree falls in a forest and nobody hears it, who is responsible for the noise?']*3))" > "$d/script.txt"
echo '{"channel":"philosophy","slug":"voice-test"}' > "$d/meta.json"
python3 pipeline/voice/voice.py "$d" --engine espeak 2>/dev/null
[ -s "$d/voice.mp3" ]
grep -q '"voice_engine": "espeak"' "$d/meta.json"
grep -q '"voice_seconds"' "$d/meta.json"
echo "voice test passed"
