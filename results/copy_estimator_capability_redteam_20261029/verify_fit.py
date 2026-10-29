import json
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict
from estimator import predict,grid
P=Path(__file__).parent;rows=json.loads((P/'FEATURES.json').read_text());r=json.loads((P/'RESULTS.json').read_text())
for m in ('TC','O3','Q4'):
 curve=[(x,F(y)) for x,y in r['models'][m]];ys=defaultdict(list)
 for z in rows:
  if z['split']=='train' and z['id']==m:ys[z['rank']].append(F(z['c'],10))
 assert [x for x,y in curve]==sorted(ys) and all(a[1]<=b[1] for a,b in zip(curve,curve[1:]))
 # Least-squares isotonic KKT: residual cumulative sums are nonnegative
 # inside each block and zero at block end, including equal neighboring blocks.
 residual=F();
 for k,(x,y) in enumerate(curve):
  residual+=sum((v-y for v in ys[x]),F());assert residual>=0
  if k+1==len(curve) or curve[k+1][1]!=y:assert residual==0
 for c in range(6):
  subset=[z for z in rows if z['split']=='test' and z['id']==m and z['c']==c];assert len(subset)==16
  pred=[predict(curve,z['rank']) for z in subset];cell=r['table'][m][str(c)]
  assert [str(x) for x in pred]==cell['predictions']
  assert cell['within']==sum(abs(x-F(c,10))<=F(7,100) for x in pred)
  assert cell['confusion']==[sum(grid(x)==j for x in pred) for j in range(6)]
(P/'VERIFY_FIT.json').write_text(json.dumps({'status':'PASS','blocks':'exact rational KKT','predictions':288,'table_cells':18,'denominator':16},indent=2)+'\n');print('PASS PAVA KKT, heldout predictions, denominators')
