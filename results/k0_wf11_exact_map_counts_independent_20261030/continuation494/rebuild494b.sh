#!/bin/sh
set -eu
D=results/k0_wf11_exact_map_counts_independent_20261030/continuation494
G="$D/generated/rebuild"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$G" "$D/generated/tmp"
export TMPDIR="$PWD/$D/generated/tmp" AUDIT494_DIR="$PWD/$G"
clang++ -O3 -std=c++17 "$D/count494b.cpp" -o "$G/count494b"
for pair in '3 2' '4 2' '4 3' '5 2' '5 3'; do
 set -- $pair
 "$G/count494b" "$1" "$2" "$G/K${1}_${2}" > "$G/K${1}_${2}.json"
 cmp "$D/generated/K${1}_${2}.tsv" "$G/K${1}_${2}.tsv"
 cmp "$D/generated/K${1}_${2}.json" "$G/K${1}_${2}.json"
done
/Users/vycdev/eyeloop/venv/bin/python "$D/audit494b.py" pilot > "$G/pilot.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/audit494b.py" samples > "$G/samples.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/probe494b.py" > "$G/probes.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/route494b.py" report "$G" > "$G/report.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/route494b.py" verify "$G"
for name in pilot samples probes report; do cmp "$D/generated/$name.json" "$G/$name.json"; done
