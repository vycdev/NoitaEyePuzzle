#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
base="$(cd "$(dirname "$0")" && pwd)"
dest="$base/generated/reconstruction"
[ ! -e "$dest" ] || { echo 'destination must be empty'; exit 1; }
mkdir -p "$dest/generated"
cp "$base"/export423.py "$base"/rebuild423.py "$base"/analyze423.py "$base"/compare423.py "$base"/fixture423.py "$base"/prose423.py "$base"/alignment423.py "$base"/two_alignment423.py "$base"/ordered423.cpp "$base"/PLANT_METADATA.json "$dest/"
py=/Users/vycdev/eyeloop/venv/bin/python
"$py" "$dest/export423.py" "$dest/generated/export" > "$dest/generated/export_receipt.txt"
"$py" "$dest/rebuild423.py" controls "$dest/generated/controls"
"$py" "$dest/fixture423.py" "$dest/generated/fixtures"
"$py" "$dest/rebuild423.py" pool "$dest/generated/export/export.json" 289100001 "$dest/generated/pool001.json"
for tag in 289100003 289100005 289100007; do "$py" "$dest/rebuild423.py" pool "$dest/generated/export/export.json" "$tag" "$dest/generated/pool${tag}.json"; done
clang++ -O2 -std=c++17 "$dest/ordered423.cpp" -o "$dest/generated/ordered423"
"$dest/generated/ordered423" "$dest/generated/ordered_counts.txt"
"$py" "$dest/analyze423.py" > "$dest/generated/analysis_stdout.json"
"$py" "$dest/compare423.py" > "$dest/generated/comparison_stdout.json"
"$py" "$dest/prose423.py"
"$py" "$dest/alignment423.py"
"$py" "$dest/two_alignment423.py"
"$py" - "$base" "$dest" <<'PY'
import pathlib,sys,hashlib,json
base=pathlib.Path(sys.argv[1])/'generated'; dest=pathlib.Path(sys.argv[2])/'generated'
paths=['export/export.json','pool001.json','pool289100003.json','pool289100005.json','pool289100007.json','ordered_counts.txt','own_measurements.json','analysis_stdout.json','comparison.json','numeric_prose.txt','alignment.json','two_alignment.json']
for folder in ('controls','fixtures'):
 paths.extend(str(p.relative_to(base)) for p in sorted((base/folder).rglob('*')) if p.is_file())
failed=[p for p in paths if (base/p).read_bytes()!=(dest/p).read_bytes()]
result={'deterministic_files':len(paths),'mismatches':failed}
(base/'reconstruction_receipt.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(result)
assert not failed
PY
