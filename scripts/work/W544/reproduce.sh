#!/bin/sh
# From the repository root. Runs one process at a time.
set -eu
d=scripts/work/W544
mkdir -p generated/work_W544 results/work/W544
export TMPDIR="$PWD/generated/work_W544"
python3 -B "$d/screen.py"
python3 -B "$d/replay.py"
python3 -B "$d/graph.py"
sh "$d/build.sh" roles
python3 -B "$d/classfree.py"
sh "$d/build.sh" pool local
python3 -B "$d/demand.py"
sh "$d/build.sh" deficit optional
python3 -B "$d/verify.py"
python3 -B "$d/capacity.py"
