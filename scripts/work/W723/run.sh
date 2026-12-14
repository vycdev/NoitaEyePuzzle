#!/bin/sh
# Execute from repository root. At most two compute processes.
set -eu
gen="$PWD/generated/work_W723"
src=scripts/work/W723
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sh "$src/build.sh"
python3 -B "$src/boundary.py"
python3 -B "$src/verify.py"
python3 -B "$src/window.py"
python3 -B "$src/delays.py"
python3 -B "$src/delays.py" B &
other=$!
python3 -B "$src/delays.py" A
python3 -B "$src/bodies.py"
"$gen/bags" < "$gen/packets.txt" > "$gen/pool.csv"
sed 's/ 3 / /' "$gen/packets.txt" | "$gen/sharedbags" > "$gen/shared.csv"
python3 -B "$src/certify.py"
python3 -B "$src/ancestry.py"
python3 -B "$src/weight_run.py"
python3 -B "$src/short_check.py"
python3 -B "$src/groups.py"
python3 -B "$src/blocks.py"
python3 -B "$src/omit.py"
python3 -B "$src/hidden.py"
wait "$other"
cmp "$gen/A.txt" "$gen/B.txt"
python3 -B "$src/checks.py"
