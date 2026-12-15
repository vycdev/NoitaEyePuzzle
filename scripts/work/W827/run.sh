#!/bin/sh
# From repository root. No installation or pre-existing generated files needed.
set -eu
export PYTHONDONTWRITEBYTECODE=1
work=scripts/work/W827
sh "$work/build.sh"
run_w827(){
    python3 -B "$work/$1.py" "${2-}"
}
for script in first practice827 decision horizons check_old minimum827 shortcheck longmin six
do
    run_w827 "$script"
done
run_w827 six eye
run_w827 last
run_w827 refine
run_w827 longcheck 22249
run_w827 tie
run_w827 longcheck 22241
run_w827 overlap
run_w827 overlap eye
run_w827 overlap_practice
run_w827 individual
run_w827 individual eye
run_w827 individual_gap
run_w827 verify827
run_w827 receipt_checks
