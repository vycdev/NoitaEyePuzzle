#!/bin/bash
# Run from repository root with installed Python and an Apple C++17 toolchain.
# Native uniform shuffle draws depend on the C++ standard library.
set -euo pipefail
s=scripts/work/W501
o=results/work/W501
d=generated/work_W501
mkdir -p "$d" "$o"
export TMPDIR="$PWD/$d" PYTHONDONTWRITEBYTECODE=1
compiler="${CXX:-clang++}"
if [[ -x /Library/Developer/CommandLineTools/usr/bin/clang++ ]]; then
    compiler=/Library/Developer/CommandLineTools/usr/bin/clang++
    export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
fi
for name in score envelope exhaust recount; do
    "$compiler" -O3 -std=c++17 -Wall -fmodules-cache-path="$TMPDIR" "$s/$name.cpp" -o "$d/$name"
done

run_score() {
    "$d/score" "$2" < "$d/$1.in" > "$o/$3.txt"
    python3 -B "$s/check.py" "$3"
}
python3 -B "$s/source.py" plants
run_score plants primary plants
python3 -B "$s/source.py" eyes
run_score eye primary eye
run_score plants late late
run_score eye late late_eye
for name in audit oracle census order power detail certificate chance forced; do
    python3 -B "$s/$name.py"
done
for mode in known primary late; do
    run_score forced "$mode" "forced_$mode"
done
"$d/exhaust" 12 < "$d/forced.in" > "$d/tiny.txt"
"$d/exhaust" < "$d/forced.in" > "$o/exhaust.txt"
"$d/recount" < "$d/forced.in" > "$o/recount.txt"
python3 -B "$s/verify_exhaust.py"
python3 -B "$s/matched.py" generate
"$d/score" < "$d/matched.in" > "$o/matched.txt"
"$d/score" late < "$d/matched.in" > "$o/late_matched.txt"
python3 -B "$s/matched.py" evaluate
python3 -B "$s/receipt.py"
