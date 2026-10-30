#!/bin/sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
D=results/k0_wf11_exact_map_counts_independent_20261030
mkdir -p "$D/generated/rebuild" "$D/generated/tmp"
export TMPDIR="$PWD/$D/generated/tmp"
clang++ -O3 -std=c++17 "$D/count494.cpp" -o "$D/generated/rebuild/count494"
for pair in '3 2' '4 2' '4 3' '5 2' '5 3'; do
 set -- $pair
 "$D/generated/rebuild/count494" "$1" "$2" "$D/generated/rebuild/K${1}_${2}" > "$D/generated/rebuild/K${1}_${2}.json"
 cmp "$D/generated/K${1}_${2}.tsv" "$D/generated/rebuild/K${1}_${2}.tsv"
 cmp "$D/generated/K${1}_${2}.json" "$D/generated/rebuild/K${1}_${2}.json"
done
/Users/vycdev/eyeloop/venv/bin/python - "$D" <<'PY2'
import pathlib,sys
p=pathlib.Path(sys.argv[1]);s=(p/'audit494.py').read_text();s=s.replace("R=pathlib.Path(__file__).resolve().parent", "R=pathlib.Path(__file__).resolve().parents[2]").replace("G=R/'generated'", "G=R/'generated'/'rebuild'");(p/'generated/rebuild/audit494.py').write_text(s)
PY2
/Users/vycdev/eyeloop/venv/bin/python "$D/generated/rebuild/audit494.py" pilot > "$D/generated/rebuild/pilot.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/generated/rebuild/audit494.py" samples > "$D/generated/rebuild/samples.json"
cmp "$D/generated/pilot.json" "$D/generated/rebuild/pilot.json"
cmp "$D/generated/samples.json" "$D/generated/rebuild/samples.json"
