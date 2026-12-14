#!/bin/sh
# From the repository root. Runs serially, never writes outside the W700 paths.
set -eu
src=scripts/work/W700
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/generated/work_W700"
mkdir -p "$TMPDIR" results/work/W700
python3 -B "$src/tape.py"
python3 -B "$src/summarize.py"
for part in intervals triples affine clocks warm sets phase stride reset history depth long; do
    sh "$src/build.sh" "$part"
    case "$part" in
        intervals) python3 -B "$src/intervals.py" 1 82 ;;
        triples) python3 -B "$src/input.py" | "$TMPDIR/triples" > results/work/W700/triples.txt ;;
        phase|stride|history)
            python3 -B "$src/$part.py" 1
            python3 -B "$src/$part.py" -1 ;;
        *) python3 -B "$src/$part.py" ;;
    esac
    if [ "$part" = intervals ]; then python3 -B "$src/components.py"; fi
done
python3 -B "$src/audit.py"
