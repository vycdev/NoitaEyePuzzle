"""Exercise the production finalizer on synthetic known graph-rank increments."""
import json,tempfile
from pathlib import Path
from fractions import Fraction as F
import audit
from selector import graph
root=Path(__file__).parent;d=Path(tempfile.mkdtemp(dir=root/'generated'))
rows=[]
# Six independently constructed planted graphs with one destination per rank unit.
for c in range(6):
 edges=[(0,j,0,0,4) for j in range(1,c+1)]
 rank=graph([4]*6,edges)[2];assert rank==4*c
 for g in range(32):
  for m in ('TC','O3','Q4'):
   rows.append({'uid':f'{g}|{c}|{m}','group':g,'c':c,'id':m,'arm':'ABCDE'[g%5],'language':'en' if g%2==0 else 'fi','split':'train' if g<16 else 'test','source_trial':g,'rank':rank})
(d/'FEATURES.json').write_text(json.dumps(rows));audit.P=d;audit.finish();r=json.loads((d/'RESULTS.json').read_text())
assert all(r['table'][m][str(c)]['within']==16 for m in ('TC','O3','Q4') for c in range(6))
assert all(set(r['table'][m][str(c)]['predictions'])=={str(F(c,10))} for m in ('TC','O3','Q4') for c in range(6))
for p in d.iterdir():p.unlink()
d.rmdir()
print('PASS production finalizer: six known graph increments and all 288 exact predictions')
