#!/usr/bin/env bash
# Offline test: run.py chains all steps with espeak; the fallback-free package check blocks espeak only if profile engine differs.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v espeak-ng >/dev/null || { echo "run test skipped (no espeak-ng)"; exit 0; }
python3 -c "import PIL" 2>/dev/null || { echo "run test skipped (no Pillow)"; exit 0; }
trap 'rm -rf output/2000-01-01 /tmp/run-test.json' EXIT
python3 - <<'PY'
import json
json.dump({"script": " ".join(["Nobody ever hears the tree fall, and nobody pays for the noise."] * 8),
           "caption": "Trees are litigious.", "hashtags": ["#philosophy", "#shorts", "#trees"]},
          open("/tmp/run-test.json", "w"))
PY
set +e
python3 pipeline/run.py philosophy run-test /tmp/run-test.json --date 2000-01-01 --issue 1 --voice-engine espeak >/dev/null 2>&1
code=$?
set -e
d=output/2000-01-01/philosophy-run-test
[ "$code" -le 1 ]            # 0 ready, 1 blocked (espeak is not the profile engine); anything else is a step failure
[ -s "$d/video.mp4" ]
[ -s "$d/REVIEW.md" ]
[ -s "$d/issue-comment.md" ]
echo "run test passed"
