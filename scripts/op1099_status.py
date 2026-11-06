"""Read-only progress on this task's own synthetic workers."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,datetime
root=Path(__file__).resolve().parents[1];g=root/'generated/op1099';r=root/'results/openpair_1099_20261106'
for i in range(2):
 for kind in ['plant','null']:
  for D in [9,5]:
   p=g/f'local/pilot{i}_{kind}_rung{D}.json'
   if not p.exists():continue
   try:x=json.loads(p.read_text())
   except json.JSONDecodeError:continue
   counts={s:sum(z['status']==s for z in x['checks'])for s in ['EMPTY','LOCAL_SAT','UNRESOLVED']}
   print(f"case{i} {kind} rung{D}: {len(x['samples'])}/128 paths, {len(x['checks'])} checks, EMPTY/SAT/capped={counts['EMPTY']}/{counts['LOCAL_SAT']}/{counts['UNRESOLVED']}")
for i in range(2):
 p=g/f'local{i}.log'
 if p.exists():
  line=p.read_text().splitlines()[-1]
  try:
   z=json.loads(line);print(f"active case{i}: {z.get('label',z['stage'])} {z.get('status','running')}")
  except (json.JSONDecodeError,KeyError):print(f'case{i} log: {line}')
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
if all((r/f'LOCAL{i}_OUTPUT_SEAL1099.json').exists()for i in range(2)):print('LOCAL_PILOT_DONE')
