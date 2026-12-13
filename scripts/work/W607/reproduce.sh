#!/bin/sh
# From the repository root, Apple clang, Python 3.9+. No external modules.
set -eu
d=scripts/work/W607
mkdir -p generated/work_W607 results/work/W607
export TMPDIR="$PWD/generated/work_W607"
for program in lag verse rare rare_check edits states breaks neighbors contexts subsets special local distance rotor branch soft cover discrete
do
    sh "$d/build.sh" "$program"
done
for test in trial audit bounds runlag verse rare edits states broken breaks neighbors contexts subsets special local flow distance rotor branch soft frame cover splice discrete verify
do
    printf '\n%s\n' "$test"
    python3 -B "$d/$test.py"
done
