#!/usr/bin/env bash
# Offline test: every channel cast.json validates and renders; unknown cast names are rejected.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -c "import PIL" 2>/dev/null || { echo "cast test skipped (no Pillow)"; exit 0; }
python3 - <<'PY'
import glob, json, sys
sys.path.insert(0, "pipeline/visuals/characters")
import cast
n = 0
for f in glob.glob("channels/*/cast.json"):
    specs = json.load(open(f))
    for name, spec in specs.items():
        assert not cast.validate(name, spec), cast.validate(name, spec)
    for idx in range(8):  # every action must render without error
        for since in (0.0, 0.5):
            cast.render_strip(specs, list(specs), 1.0, 0.5, 96, {"idx": idx, "since": since, "dur": 2.0})
    strip = cast.render_strip(specs, list(specs), 1.0, 0.5, 120, {"idx": 0, "since": 0.2, "dur": 2.0})
    assert strip.size == (120 * len(specs), 120), strip.size
    assert strip.getbbox(), "empty render"
    n += len(specs)
assert n > 0, "no characters found"
print(f"{n} characters ok")
PY
d=output/2000-01-01/philosophy-cast-test
trap 'rm -rf output/2000-01-01' EXIT
mkdir -p "$d"; echo "A short line." > "$d/script.txt"; touch "$d/voice.mp3"
echo '{"channel":"philosophy","slug":"cast-test","cast":["nobody"]}' > "$d/meta.json"
if python3 pipeline/visuals/visuals.py "$d" >/dev/null 2>&1; then echo "expected failure for unknown cast"; exit 1; fi
echo "cast test passed"
