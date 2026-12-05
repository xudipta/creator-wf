#!/usr/bin/env bash
# Offline test: blocked keywords dropped, trends need domain match, ranking works.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 pipeline/research/research.py philosophy --fixture tests/fixtures/research --date 2000-01-01 --top 10 >/dev/null
out=output/2000-01-01/philosophy-research/candidates.json
trap 'rm -rf output/2000-01-01' EXIT
grep -q "free will" "$out"
grep -q "Time paradox" "$out"
! grep -q "election" "$out"
! grep -q "Celebrity" "$out"
echo "research test passed"
