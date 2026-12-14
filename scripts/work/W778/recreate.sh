#!/bin/sh
# From the repository root. Recreate only W778, with the published seeds.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/generated/work_W778"
mkdir -p "$TMPDIR" results/work/W778
interpreter="${W778_PYTHON:-$HOME/eyeloop/venv/bin/python}"
run_w778_script() {
    program="$1"
    shift
    "$interpreter" -B "scripts/work/W778/$program.py" "$@"
}
for program in calibrate nulls own_plants forks; do
    run_w778_script "$program"
done
run_w778_script decision controls
run_w778_script exact_null
run_w778_script decision target
for program in replay joint bitspace verify_bits geometry envelope verify_envelope ordered_deal reproduce allocation orders audit ceiling branch verify_ceiling check; do
    run_w778_script "$program"
done
