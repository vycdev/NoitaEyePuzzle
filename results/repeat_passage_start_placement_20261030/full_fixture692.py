#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,time,datetime
from fractions import Fraction as F
import placement692 as P
from pipeline_fixture692 import fixture
D=pathlib.Path(__file__).parent; G=D/'generated'; G.mkdir(exist_ok=True)
target=(F(10),F(0),F(10,2)*(F(1,97)+F(1,101)),F(0)); out={}
for kind in ('identical','shift','spread'):
 start=time.monotonic(); rows=[]
 for t in range(16384):
  for arm in P.ARMS if t<4096 else P.ARMS[:2]:
   p,r=fixture(t,arm,11 if kind=='shift' else 10,wide=kind=='spread',empty=t==0,flag=t!=1);rows.append(P.reduce_packet(p,r))
 f=G/('fixture_'+kind+'.jsonl')
 with f.open('w') as o:
  for r in rows:o.write(json.dumps(r,sort_keys=True)+'\n')
 rows=P.read_rows(f); result=P.consume(rows,target,replicates=2000 if kind=='identical' else 2)
 # Require a nonempty zero-corner stratum as well as empty/constant strata.
 assert len(rows)==45056
 m=result['groups']['all/K0/overall']['statistics']; mean=m[0]['band']; var=m[1]['band']
 if kind=='identical':assert mean==['10','10'] and var==['0','0'] and m[0]['missing']==1
 if kind=='shift':assert mean==['11','11'] and var==['0','0']
 if kind=='spread':assert mean==['10','10'] and var==['4','4']
 out[kind]=dict(mean_band=mean,variance_band=var,replicates=result['replicates'],seconds=time.monotonic()-start)
(D/'FULL_FIXTURE_CONTROLS.json').write_text(json.dumps(dict(status='PARTIAL',finished=datetime.datetime.now(datetime.timezone.utc).isoformat(),fixtures=out),indent=2)+'\n')
