#!/usr/bin/env bash
# Offline test: a two-cat dialogue gets per-line speakers in timing.json, renders, and packages.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v espeak-ng >/dev/null || { echo "dialogue test skipped (no espeak-ng)"; exit 0; }
python3 -c "import PIL" 2>/dev/null || { echo "dialogue test skipped (no Pillow)"; exit 0; }
trap 'rm -rf output/2000-01-01 /tmp/dlg-test.json' EXIT
python3 - <<'PY'
import json
lines = [("biscuit", "I have a plan. It cannot fail."), ("pepper", "Does it involve the sofa?"),
         ("biscuit", "It involves the sofa and gravity."), ("pepper", "Then it can fail."),
         ("biscuit", "I will fall back on plan B."), ("pepper", "Plan B is the sofa too.")] * 2
out = [{"who": w, "text": t} for w, t in lines]
out[0].update({"emote": "!", "fx": {"bowl": 0.5}})
out[2].update({"pause": 0.4, "sfx": "pop", "fx": {"bowl": 0.1}, "fx_at": 0.3})
out[3].update({"sfx": "crunch", "emote": "?"})
json.dump({"lines": out, "caption": "Dad has a plan.",
           "hashtags": ["#cats", "#shorts", "#catcomedy"]}, open("/tmp/dlg-test.json", "w"))
PY
python3 pipeline/script/save_script.py cat-comedy dlg-test /tmp/dlg-test.json --date 2000-01-01 >/dev/null
d=output/2000-01-01/cat-comedy-dlg-test
[ -s "$d/lines.json" ]
grep -q '"cast"' "$d/meta.json"
python3 pipeline/voice/voice.py "$d" --engine espeak >/dev/null 2>&1
python3 - "$d" <<'PY'
import json, sys
t = json.load(open(sys.argv[1] + "/timing.json"))["chunks"]
assert all(c.get("who") in ("biscuit", "pepper") for c in t), "every chunk needs a speaker"
assert {c["who"] for c in t} == {"biscuit", "pepper"}
assert t[0].get("emote") == "!" and t[0]["fx"] == {"bowl": 0.5}
assert any(c.get("sfx") == "crunch" for c in t)
assert all("pause" not in c for c in t), "pause is consumed by the voice step"
PY
python3 pipeline/visuals/visuals.py "$d" >/dev/null
[ -s "$d/video.mp4" ]
python3 pipeline/package/package.py "$d" >/dev/null || true
grep -q "\*\*biscuit:\*\*" "$d/REVIEW.md"
# an unknown character must be rejected at the script step
echo '{"lines":[{"who":"nobody","text":"hi"}],"caption":"x","hashtags":["#cats","#shorts","#a"]}' > /tmp/dlg-test.json
if python3 pipeline/script/save_script.py cat-comedy dlg-bad /tmp/dlg-test.json --date 2000-01-01 >/dev/null 2>&1; then echo "expected failure"; exit 1; fi
# bad effects must be rejected
echo '{"lines":[{"who":"biscuit","text":"hi","sfx":"kaboom"}],"caption":"x","hashtags":["#cats","#shorts","#a"]}' > /tmp/dlg-test.json
if python3 pipeline/script/save_script.py cat-comedy dlg-bad /tmp/dlg-test.json --date 2000-01-01 >/dev/null 2>&1; then echo "expected sfx failure"; exit 1; fi
echo "dialogue test passed"
