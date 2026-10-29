import copy,json,time
from pathlib import Path
from rebuild_310 import scan,structure,tiny_controls
from certificates_310 import verify,slow_scan
from inference_310 import controls
from production_310 import inputs,compute,encode,analysis
D=Path(__file__).parent/'generated'
# Three equal-kernel bodies, three distinct maps and one simple closure.
S=[[3*i+j%3 for j in range(30)] for i in range(3)]
H=[]
for i,j in ((0,1),(0,2),(1,2)):
 H.append(dict(i=i,j=j,start=0,end=30,other_start=0,other_end=30,offset=0,length=30,strength=27,distinct=3,literal_equalities=0,arrows=[[3*i+k,3*j+k] for k in range(3)]))
g=structure(S,H);assert (g['closures'],g['closure_status'],g['triangle_agreements'],g['triangle_failures'],g['noncommuting'])==(1,'EXACT',3,0,0);verify(S,H,g)
for key,value in [('triangle_failures',1),('triangle_agreements',4),('closure_certificates',[[0,1]])]:
 bad=copy.deepcopy(g);bad[key]=value
 try:verify(S,H,bad)
 except (AssertionError,IndexError,KeyError):pass
 else:raise AssertionError('bad graph certificate accepted '+key)
assert controls()=='PASS' and tiny_controls()=='PASS'
rows=[];t=time.monotonic()
for q in inputs():
 if sum(r['language']==q['language'] for r in rows)>=4:continue
 rows.append(compute(q));print('full route rehearsal',len(rows),flush=True)
 if len(rows)==8:break
assert len(rows)==8
(D/'full_route_pilot.json').write_bytes(encode({'status':'PASS','packet_seconds':time.monotonic()-t,'max_seconds_forecast_basis':json.loads((D/'graph_pilot.json').read_text())['eight'],'packets':8,'characters':sum(r['nchar'] for r in rows),'closure_certificates':sum(len(r['graph']['closure_certificates']) for r in rows),'synthetic_triangle':'PASS','corruptions_rejected':3}))
