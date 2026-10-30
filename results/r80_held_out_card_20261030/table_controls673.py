"""Schema-only table instruments; these are not physical source samples."""
import json,pathlib,time
from depth673 import H,calibrate
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';start=time.monotonic()
def row(v):return {f:v for f in H}
def table(mode):
 z=[]
 for i in range(4096):
  for arm in ('R_8_0','K0'):
   value=0 if mode!='separate' or arm=='R_8_0' else 10
   z.append({'trial':i,'arm':arm,'corner':i<256,'H':row(value)})
 return z
cases={}
for mode in ('identical','separate'):
 p=G/('table_'+mode+'.json');p.write_text(json.dumps(table(mode),separators=(',',':'))+'\n')
 data=json.loads(p.read_text());assert len(data)==8192 and len({x['trial'] for x in data})==4096
 refs={a:[r['H'] for r in data if r['arm']==a and r['corner']] for a in ('R_8_0','K0')};assert [len(v) for v in refs.values()]==[256,256]
 same={a:calibrate(row(0 if a=='R_8_0' or mode=='identical' else 10),v) for a,v in refs.items()};assert all(q['p']==.5 and q['count']==0 for q in same.values())
 shifted=calibrate(row(1),refs['R_8_0']);assert shifted['p']==0 and shifted['count']==16
 cases[mode]={'packets':len(data),'blocks':4096,'paired_corners':256,'corner_counts':{a:len(v) for a,v in refs.items()},'same':same,'shifted_R':shifted}
refs=[row(None) for _ in range(64)];target=row(0);z=calibrate(target,refs);assert z['count']==0 and z['p']==1
# Missing target is outside even when the defined reference band is absent; no mid-quantile exists.
z2=calibrate(row(None),[row(0) for _ in range(64)]);assert z2['count']==16 and z2['p']==0
refs=[row('INF') for _ in range(64)];z3=calibrate(row('INF'),refs);assert z3['count']==0 and z3['p']==.5
cases['exceptional']={'finite_against_missing':z,'missing_against_finite':z2,'infinite_equality':z3}
(D/'TABLE_CONTROLS.json').write_text(json.dumps({'status':'PASS','interpretation':'Serialized H table sensitivity only; not physical source power.','cases':cases,'seconds':time.monotonic()-start},sort_keys=True,indent=2)+'\n')
