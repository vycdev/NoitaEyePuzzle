"""Read-only progress receipts for the two timed TCFIRST puzzle workers."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
r=root/'results/tcfirst_1297_20261111';g=root/'generated/tf1297'
active={}
for line in (r/'BATCH_CHILDREN.jsonl').read_text().splitlines():
    row=json.loads(line)
    if row['event']=='launch':active[row['tag']]=row
    elif row['event']=='reap':active.pop(row['tag'],None)
for tag in active:
    path=g/'tmp'/(tag+'_native.log')
    progress=path.read_text().splitlines() if path.exists() else []
    if progress:print(tag+': retained candidate '+progress[-1].removeprefix('PROGRESS '))
    else:print(tag+': initialization running; first native progress report pending.')
if not active:print('No active TCFIRST numerical workers recorded.')
import sys
if len(sys.argv)>1 and (r/sys.argv[1]).exists():
    print(json.dumps(json.loads((r/sys.argv[1]).read_text()),sort_keys=True))
    raise SystemExit(42)
