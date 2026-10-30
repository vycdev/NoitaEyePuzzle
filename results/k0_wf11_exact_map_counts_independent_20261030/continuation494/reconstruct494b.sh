#!/bin/sh
set -eu
D=results/k0_wf11_exact_map_counts_independent_20261030/continuation494
G="$D/generated/from_empty"
[ ! -e "$G" ]
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$G/tmp"
export TMPDIR="$PWD/$G/tmp" AUDIT494_DIR="$PWD/$G"
clang++ -O3 -std=c++17 "$D/count494b.cpp" -o "$G/count494b"
for pair in '3 2' '4 2' '4 3' '5 2' '5 3'; do
 set -- $pair
 "$G/count494b" "$1" "$2" "$G/K${1}_${2}" > "$G/K${1}_${2}.json"
done
/Users/vycdev/eyeloop/venv/bin/python "$D/audit494b.py" pilot > "$G/pilot.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/audit494b.py" samples > "$G/samples.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/probe494b.py" > "$G/probes.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/route494b.py" report "$G" > "$G/report.json"
/Users/vycdev/eyeloop/venv/bin/python "$D/route494b.py" verify "$G"
/Users/vycdev/eyeloop/venv/bin/python - "$D" "$G" <<'PY'
import json,hashlib,sys,pathlib
p,g=map(pathlib.Path,sys.argv[1:]);seal=json.loads((p/'SEAL.json').read_text())
for name,info in seal['files'].items():
 f=g/pathlib.Path(name).name;h=hashlib.sha256()
 with f.open('rb') as z:
  for b in iter(lambda:z.read(1048576),b''):h.update(b)
 assert f.stat().st_size==info['bytes'] and h.hexdigest()==info['sha256'],name
print('All regenerated artifacts match committed seal; no original generated table was read.')
PY
