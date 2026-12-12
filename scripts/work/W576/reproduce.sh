#!/bin/sh
# Run from repository root. Serial execution also respects the two-process cap.
set -eu
d=scripts/work/W576
mkdir -p results/work/W576 generated/work_W576
export TMPDIR="$PWD/generated/work_W576"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for name in count shape orders; do
    sh "$d/build.sh" "$name"
done
python3 -B "$d/screen576.py"
python3 -B "$d/census576.py"
for shard in 1 0; do
    python3 -B "$d/census576.py" 30 0 "$shard" 2 1850
done
python3 -B "$d/distribution.py"
python3 -B "$d/distribution.py" hubs
for script in sparse local576 shape reverse transfer rejection uncertainty graphtransfer audit selection policy verify; do
    python3 -B "$d/$script.py"
done
