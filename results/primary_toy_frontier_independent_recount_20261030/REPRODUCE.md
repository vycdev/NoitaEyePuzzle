# Reproduction and inventory

Run from repository root on the specified Mac with the venv. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`; set `TMPDIR` to this task's `generated/tmp` when compiling. All generated paths are disposable owned storage. The commands below reconstruct the original science, but cannot retroactively fix the pre-pilot route-test gap in the report.

```sh
D=results/primary_toy_frontier_independent_recount_20261030
mkdir -p "$D/generated/tmp"
TMPDIR="$PWD/$D/generated/tmp" clang++ -O3 -std=c++17 "$D/recount409.cpp" -o "$D/generated/recount409"
TMPDIR="$PWD/$D/generated/tmp" clang++ -O3 -std=c++17 "$D/precheck409.cpp" -o "$D/generated/precheck409"
rm -rf "$D/generated/artificial_empty" "$D/generated/reconstruction"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/pipeline409.py" prep
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/pipeline409.py" pilot
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/pipeline409.py" census
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/pipeline409.py" transfer
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/pipeline409.py" reconstruct
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/pipeline409.py" compare
```

`CELLS.jsonl` records the exact named-cell list and integer sums. `FIT.json`, `CELL_SEAL.json`, `TRANSFER.json`, `TRANSFER_SEAL.json`, `RECONSTRUCTION.json` and `PRODUCER_COMPARE.json` are the saved routes and receipts; `CLOCK.jsonl` contains stage checkpoints, `CODE_SEAL.sha256` freezes the implementation, and `INPUT_SHA256.txt` identifies every producer input used. The separate saved transfer check selected exactly TC4–TC7 in 381/main and AS8/LC8/EQ8/CW8 in 386/pilot, original rows only: 143 positive GROUPS rows and the corresponding 143 PREDICTIONS rows, plus the eight original HELDOUT summary rows. It compared keys, observation, prediction and 8 arm summary counts/values; all agreed to 1e-12. This last check was performed interactively after sealing and is not part of the pre-pilot tested producer comparator, a material limitation. Exact bytes of shared GROUPS were also verified against `git show HEAD:results/support_lateness_tradeoff_20261030/GROUPS.csv`.

The interactive comparison was run exactly as follows after both seals (the output printed zero differences):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import csv,json,math,sys
sys.path.insert(0,'results/primary_toy_frontier_independent_recount_20261030')
from pipeline409 import *
rows=json.loads((P/'TRANSFER.json').read_text()); held=json.loads((SOURCE/'HELDOUT.json').read_text())['results']; groups=list(csv.DictReader((SOURCE/'GROUPS.csv').open())); predictions=list(csv.DictReader((SOURCE/'PREDICTIONS.csv').open())); coef=json.loads((P/'FIT.json').read_text())['coefficients']; dif=[]; matched=0
for r in rows:
 p=next(x for x in held if (int(x['study']),x['stage'],x['arm'])==(r['study'],r['stage'],r['arm']))
 for x,y in [('groups','n'),('positive','triangles'),('absent','no_triangle'),('observed','median_observed')]:
  if abs(r[x]-p[y])>1e-12:dif.append((r['arm'],x,r[x],p[y]))
 for x,y in [('prediction','median_predicted'),('error','relative_error'),('hit','hit')]:
  if abs(r['rules'][0][x]-p[y])>1e-12:dif.append((r['arm'],x,r['rules'][0][x],p[y]))
for p in predictions:
 key=(int(p['study']),p['stage'],p['trial'],p['arm'])
 if (key[0],key[1],key[3]) not in IDS:continue
 g=[r for r in groups if (int(r['study']),r['stage'],r['trial'],r['arm'])==key and r['control']=='False' and int(r['support'])>0]
 if len(g)!=1:dif.append((key,'missing duplicate'));continue
 g=g[0]; val=B(83,int(g['L']))*(coef[0]+coef[1]*float(g['E8'])+coef[2]*float(g['rho8']))
 if abs(val-float(p['predicted']))>1e-12 or abs(float(g['delta'])-float(p['observed']))>1e-12:dif.append((key,'prediction'))
 matched+=1
print('transfer hits',*[sum(r['rules'][i]['hit'] for r in rows) for i in range(3)],'group predictions compared',matched,'differences',dif)
for r in rows: print(r['arm'],r['positive'],r['absent'],r['observed'],[(round(x['prediction'],9),round(x['error'],9),x['hit']) for x in r['rules']])
print('key-cells',sum(c['keys'] for c in readrows(P/'CELLS.jsonl')),'words-per-arm',sum(a**8 for n,a,arm in CELLS),'draws',sum(c['draws'] for c in readrows(P/'CELLS.jsonl')))
PY
```

## Completed continuation

The first engineering fixture invocation had a filename collision, fixed before the final freeze. The final run uses the same physics and parameters, and a separate output namespace. It was conducted after the first producer comparison had already exposed the values. The final tested comparison itself reads the seven input files listed in `INPUT_SHA256.txt`, the exact 36-cell list in `continuation_final/CELLS.jsonl`, and the eight IDs in `pipeline409.py`. The selected list covers 143 positive GROUPS and PREDICTIONS rows and eight original HELDOUT rows. `continuation_final/CODE_SEAL.sha256`, `PRECHECK.json`, `PILOT.json`, `CELL_SEAL.json`, `TRANSFER_SEAL.json`, `REPLAY.json`, `COMPARISON.json`, `VERDICT.txt`, and `CLOCK.jsonl` record the final run.

From the root, after compiling the original two executables and running `pipeline409.py prep` as above, reproduce the continuation in fresh task-owned generated storage:

```sh
D=results/primary_toy_frontier_independent_recount_20261030
TMPDIR="$PWD/$D/generated/tmp" clang++ -O3 -std=c++17 "$D/wrong_order409.cpp" -o "$D/generated/wrong_order409"
rm -rf "$D/generated/continuation_final_artificial" "$D/generated/continuation_final_reconstruction"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/continuation_final409.py" fixture
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/continuation_final409.py" pilot
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/continuation_final409.py" census
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/continuation_final409.py" transfer
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/continuation_final409.py" replay
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/continuation_final409.py" compare
```
