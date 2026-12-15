#!/bin/sh
# From the repository root. Requires Python, NumPy and SciPy.
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export TMPDIR="$PWD/generated/work_W794"
mkdir -p "$TMPDIR" results/work/W794
printf '*\n' > "$TMPDIR/.gitignore"
if test -x "$HOME/eyeloop/venv/bin/python"; then
    export PATH="$HOME/eyeloop/venv/bin:$PATH"
fi
run_w794_script() {
    program="$1"
    shift
    "${W794_PYTHON:-python}" -B "scripts/work/W794/$program.py" "$@"
}
run_w794_languages() {
    script="$1"
    shift
    run_w794_script "$script" EN "$@" &
    en_pid=$!
    run_w794_script "$script" FI "$@" &
    fi_pid=$!
    fail=0
    wait "$en_pid" || fail=1
    wait "$fi_pid" || fail=1
    test "$fail" = 0
}
for script in base simulate controls forks; do
    run_w794_script "$script"
done
run_w794_script decide controls
run_w794_script decide target
run_w794_script placement
run_w794_languages fresh
for script in large_controls large_decide ceiling verify; do
    run_w794_script "$script"
done
run_w794_script partition pilot
run_w794_languages partition 10000
run_w794_languages condition 5000 pilot
run_w794_languages condition 500000
run_w794_script check_condition
run_w794_script designer pilot
run_w794_languages designer 20000
run_w794_languages recheck
run_w794_script matched
run_w794_languages aware
run_w794_script forget pilot
run_w794_languages forget 2000000
run_w794_languages replay_forget
run_w794_script visible pilot
run_w794_script visible short
run_w794_languages visible 3000000
run_w794_languages focus
run_w794_script sd_bound
run_w794_languages replay_aware
run_w794_script audit
run_w794_script tables
run_w794_script manifest
