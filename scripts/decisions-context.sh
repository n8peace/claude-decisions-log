#!/bin/sh

root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
python3 -I "$(dirname "$0")/decisions_context.py" "$root"
