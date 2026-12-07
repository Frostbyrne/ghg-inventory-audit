#!/usr/bin/env bash
# Fetch + convert all independent sources end to end. Data go to /tmp/ghg-data/indep.
# Usage: ingest/independent/run_all.sh [--repin]   (--repin only for the file-based sources)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=/tmp/ghg-data/venv/bin/python
if [ ! -x "$PY" ]; then
  python3 -m venv /tmp/ghg-data/venv
  PIP_CACHE_DIR=/tmp/ghg-data/pipcache /tmp/ghg-data/venv/bin/pip install -q pandas openpyxl pyarrow requests
fi
RUN="nice -n 19 $PY -I -B"; [ -e /sys/devices/system/cpu/cpu7 ] && RUN="nice -n 19 taskset -c 6,7 $PY -I -B"
cd /tmp
$RUN "$HERE/edgar/fetch.py" "$@"
$RUN "$HERE/gcb/fetch.py" "$@"
$RUN "$HERE/deng/fetch.py" "$@"
$RUN "$HERE/ctrace/fetch.py"          # ~2,250 API calls at <=2 req/s on a cold cache (~20 min)
$RUN "$HERE/coverage.py"
