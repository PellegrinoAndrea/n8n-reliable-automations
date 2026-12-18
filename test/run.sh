#!/usr/bin/env bash
# Usage: test/run.sh  (needs n8n >= 2 on PATH, Node >= 24). Builds mock versions and runs them.
set -u
D=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d)
python3 "$D/test/build_tests.py" "$T" "$D" >/dev/null
for f in "$T"/*.json; do n8n import:workflow --input="$f" >/dev/null 2>&1; done
python3 "$D/test/check.py" "$T"
