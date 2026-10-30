"""Additional descriptive paired contrasts of sealed measurements; no selection tests."""
import json,random,sys
from pathlib import Path
D=Path(__file__).resolve().parent
rows=[json.loads(s) for s in Path(sys.argv[1]).read_text().splitlines() if s];by={(r['id'],r['trial']):r for r in rows};trials=sorted(t for a,t in by if a=='W8');assert len(trials)==16
rng=random.Random(492000492);draws=[[rng.randrange(16) for _ in trials] for _ in range(4000)]
metrics=['run13','joint','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','literal','nonliteral']+['floor_'+x for x in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')]
def val(r,k):return int(r['Lmax']>=13) if k=='run13' else int(r['hits'][k[6:]]) if k.startswith('floor_') else r[k]
out={}
for w in (4,6,8,12,16):
 for suffix in ('','_NULL'):
  a='W'+str(w)+suffix;b='W8'+suffix;out[a]={}
  for k in metrics:
   d=[val(by[a,t],k)-val(by[b,t],k) for t in trials];v=sorted(sum(d[i] for i in ix)/16 for ix in draws)
   out[a][k]={'mean_difference':sum(d)/16,'bootstrap_95':[v[int(.025*(len(v)-1))],v[int(.975*(len(v)-1))]]}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
