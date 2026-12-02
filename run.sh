#!/bin/sh
# One command reproduction from a clean clone: venv, install, both charts, tests.
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt
.venv/bin/python make_charts.py
.venv/bin/python -m pytest -q
