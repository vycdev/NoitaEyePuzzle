print('STEP873 INPUT SCHEMAS',flush=True)
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
for name,p in [('866',Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_lawful_support_parity_20261102/generated/main/part0/rows.jsonl')),('868A',ROOT/'results/marathon50_20261102/generated/main_A/rows.jsonl'),('868B',ROOT/'results/marathon50_20261102/generated/main_B/rows.jsonl'),('788',Path('/Users/vycdev/code/NoitaEyePuzzle/results/arc_parity_20261101/generated/main/part0/rows.jsonl'))]:
 c=collections.Counter();first=None
 for l in p.open():
  r=json.loads(l);c[r.get('arm',r.get('id'))]+=1
  if first is None:first=r
 print(name,dict(c),sorted(first))
p=ROOT/'results/source_gap_shape_20261102/generated/main_C/packets.jsonl';r=json.loads(next(p.open()));print('packet872',sorted(r))
