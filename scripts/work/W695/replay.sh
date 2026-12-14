#!/bin/bash
# From the repository root. Runs at most two single-thread jobs at once.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$PWD/generated/work_W695"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
mkdir -p "$TMPDIR" results/work/W695
printf '*\n' > "$TMPDIR/.gitignore"
w=scripts/work/W695
py=${PYTHON:-"$HOME/eyeloop/venv/bin/python"}
build() {
    clang++ -O3 -std=c++17 -Wall -Wextra "$w/$1.cpp" -o "$TMPDIR/$1"
}
case "${1:-all}" in
    all)
        for task in primary slots inplace period checked_prefix extra audit; do
            bash "$w/replay.sh" "$task"
        done ;;
    primary) "$py" -B -u "$w/rewind.py" ;;
    slots) "$py" -B -u "$w/slots.py" ;;
    inplace) "$py" -B -u "$w/inplace.py" ;;
    period)
        build period
        "$py" -B -u "$w/period.py" period ;;
    checked_prefix)
        build queue
        "$py" -B -u "$w/parts.py" 0 ;;
    # Optional verification from scratch. The original staggered run
    # did not finish the second partition. Never invoked by "all".
    forward)
        build queue
        "$py" -B -u "$w/parts.py" 0 &
        job=$!
        "$py" -B -u "$w/parts.py" 1
        wait "$job"
        "$py" -B -u "$w/parts.py" ;;
    extra)
        build tapes
        "$py" -B -u "$w/support.py"
        "$py" -B -u "$w/peaks.py"
        build vertices
        build polygons
        "$py" -B -u "$w/regions.py" ;;
    audit) "$py" -B -u "$w/verify.py" ;;
    *) exit 2 ;;
esac
