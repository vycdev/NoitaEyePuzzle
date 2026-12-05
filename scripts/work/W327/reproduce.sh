#!/bin/sh
# Regenerate W327 from the two named local public texts into empty task directories.
set -eu

cd "$(dirname "$0")/../../.."
w327_python="$HOME/eyeloop/venv/bin/python"
w327_scripts="scripts/work/W327"
w327_results="results/work/W327"
w327_bulk="generated/work_W327"

mkdir -p "$w327_results" "$w327_bulk"
if [ -n "$(ls -A "$w327_results")" ] || [ -n "$(ls -A "$w327_bulk")" ]; then
    printf '%s\n' 'W327 regeneration requires an empty results directory and bulk directory.' >&2
    exit 2
fi

export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for source in partition price_check cover_native
do
    c++ -O3 -std=c++20 -Wall -Wextra -pedantic "$w327_scripts/$source.cpp" -o "$w327_bulk/$source"
done

run() {
    w327_driver="$1"
    shift
    "$w327_python" -B "$w327_scripts/$w327_driver" "$@"
}

run audit.py qualify
for phase in calibrate draw select grade
do
    run bench.py "$phase"
done
run audit.py replay
run optimize.py run
run optimize.py verify

for phase in calibrate draw select grade
do
    run conditional.py "$phase"
done
run conditional_audit.py
for phase in calibrate draw select transfer_select grade transfer_grade replay transfer_replay
do
    run transfer.py "$phase"
done

for phase in calibrate draw select grade
do
    run flat.py "$phase"
done
run flat_audit.py
run clock_control.py
run population.py

for driver in constrained profiles
do
    for phase in qualify fit grade audit
    do
        run "$driver.py" "$phase"
    done
done
for phase in qualify fit combine
do
    run native_legal.py "$phase"
done

run incidence.py population
for phase in draw select grade
do
    for mode in english flat
    do
        run incidence.py "$phase" --mode "$mode"
    done
done
run incidence_audit.py
run incidence_prices.py

for driver in orientation orientation_slips
do
    for phase in draw fit grade audit
    do
        run "$driver.py" "$phase"
    done
done
