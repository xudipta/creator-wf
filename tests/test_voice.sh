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
[ -s "$d/timing.json" ]
python3 - "$d" <<'PY'
import json, sys
d = sys.argv[1]
t = json.load(open(d + "/timing.json"))["chunks"]
secs = json.load(open(d + "/meta.json"))["voice_seconds"]
assert len(t) >= 2, "expected several chunks"
assert all(a["end"] <= b["start"] + 1e-6 for a, b in zip(t, t[1:])), "chunks overlap"
assert abs(t[-1]["end"] - secs) < 0.2, (t[-1]["end"], secs)
assert all(w["end"] >= w["start"] for c in t for w in c["words"])
PY
echo "voice test passed"
