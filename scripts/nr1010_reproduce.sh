#!/bin/zsh
set -eu
NR1010_REPO=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$NR1010_REPO"
export PYTHONDONTWRITEBYTECODE=1
export NR1010_OUTPUT_ROOT="$NR1010_REPO/results/natural_redteam_1010_20261104/generated/reproduction_$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$NR1010_OUTPUT_ROOT/generated/tmp" "$NR1010_OUTPUT_ROOT/generated/cache"
export TMPDIR="$NR1010_OUTPUT_ROOT/generated/tmp"
export XDG_CACHE_HOME="$NR1010_OUTPUT_ROOT/generated/cache"
NR1010_PY=/Users/vycdev/eyeloop/venv/bin/python
"$NR1010_PY" scripts/nr1010_tree.py --controls
"$NR1010_PY" scripts/nr1010_tree.py
"$NR1010_PY" scripts/nr1010_sources.py
"$NR1010_PY" scripts/nr1010_solver.py --build
"$NR1010_PY" scripts/nr1010_solver.py
"$NR1010_PY" scripts/nr1010_replay.py freeze
"$NR1010_PY" scripts/nr1010_replay.py solve
"$NR1010_PY" scripts/nr1010_replay.py compare
"$NR1010_PY" scripts/nr1010_actions.py
"$NR1010_PY" scripts/nr1010_extra_menus.py
if [[ "${1:-}" == --with-eye ]]; then
  "$NR1010_PY" scripts/nr1010_eye.py freeze
  "$NR1010_PY" scripts/nr1010_eye.py nulls
  "$NR1010_PY" scripts/nr1010_eye.py replay
fi
print -r -- "Reproduction outputs: $NR1010_OUTPUT_ROOT"
