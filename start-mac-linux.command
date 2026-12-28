#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! python3 --version >/dev/null 2>&1; then
  echo "Python is missing. Install it from python.org, then open this file again."
  exit 1
fi
[ -x .venv/bin/python ] || python3 -m venv .venv || { echo "On Ubuntu or Debian, first run: sudo apt install python3-venv"; exit 1; }
.venv/bin/python -c "import pypdf" 2>/dev/null || .venv/bin/python -m pip install --quiet pypdf
exec .venv/bin/python app.py
