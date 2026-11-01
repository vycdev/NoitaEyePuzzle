#!/bin/sh
set -eu
TASK_DIR=results/marathon43_20261101
REPRO_DIR="$TASK_DIR/generated/reproduction"
test ! -e "$REPRO_DIR"
mkdir -p "$REPRO_DIR/generated/tmp" "$REPRO_DIR/generated/cache" "$REPRO_DIR/generated/logs"
for f in boot754.py PROTOCOL.md observer811.py checker811.py report811.py run811.py run811v2.py runtime811.py interrupt811.py seal811.py amend811.py budget811.py finish811.py; do
    cp "$TASK_DIR/$f" "$REPRO_DIR/$f"
done
export TMPDIR="$PWD/$REPRO_DIR/generated/tmp"
export XDG_CACHE_HOME="$PWD/$REPRO_DIR/generated/cache"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
run() {
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B "$REPRO_DIR/boot754.py" "$REPRO_DIR/runtime811.py" "$@"
}
run interrupt "$REPRO_DIR/interrupt811.py"
run freeze "$REPRO_DIR/seal811.py"
if run preflight "$REPRO_DIR/run811.py" preflight; then
    echo 'Expected preserved initial alias-isolation failure did not occur' >&2
    exit 1
fi
run amend "$REPRO_DIR/amend811.py"
run preflight2 "$REPRO_DIR/run811v2.py" preflight
run pilot "$REPRO_DIR/run811v2.py" pilot
run budget "$REPRO_DIR/budget811.py" replay
run main "$REPRO_DIR/run811v2.py" main
run rebuild "$REPRO_DIR/run811v2.py" rebuild
run final "$REPRO_DIR/finish811.py"
