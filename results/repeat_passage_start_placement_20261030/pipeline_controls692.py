#!/Users/vycdev/eyeloop/venv/bin/python
import json, pathlib, datetime, copy
from fractions import Fraction as F
import placement692 as P
from endpoints692 import stream
D=pathlib.Path(__file__).parent; G=D/'generated'; G.mkdir(exist_ok=True)
def h(a,b,length=1):return dict(i=0,j=1,start=a,end=a+length,other_start=b,other_end=b+length,length=length)
def fixture(t,arm,x=10,wide=False,empty=False,flag=True):
 book=dict(id=(t%3)+1,language=('en' if t%2==0 else 'fi'),start=t)
 p=dict(id=arm,trial=t,language=book['language'],book=book,H=[] if empty else [h(x-2 if wide else x,x+2 if wide else x)])
 r=dict(id=arm,trial=t,language=book['language'],book=book,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,lag_counts=[1]*32+[0]*32,opportunities=[36]*64,group_corner=flag)
 # 32 hits is outside the corner. Use 2 in each bin; first bin <=6, next >=8.
 r['lag_counts']=[1]*4+[2]*28+[0]*32
 if not flag:r['passages']=0
 return p,r
p,r=fixture(0,'K0'); baseline=P.reduce_packet(p,r)
assert baseline['corner'] and baseline['values'][0]==[10,1] and baseline['values'][1]==[0,1]
for mutate in ('identity','stored_corner','malformed','duplicate'):
 pp,rr=copy.deepcopy(p),copy.deepcopy(r)
 if mutate=='identity':rr['trial']+=1
 if mutate=='stored_corner':rr['group_corner']=False
 if mutate=='malformed':pp['H'][0]['end']+=1
 if mutate=='duplicate':pp['H'].append(pp['H'][0].copy())
 try:P.reduce_packet(pp,rr)
 except ValueError:pass
 else:raise AssertionError(mutate)
# Mutate the actual reducer feeding the placement route; literal route must catch each.
orig=P.stream
for mutation in ('c0','one_endpoint','sample_variance','wrong_body_length'):
 def faulty(H,mutation=mutation):
  z=list(orig(H))
  if mutation=='c0':z[0]+=1
  if mutation=='one_endpoint':z[0]+=F(1,2)
  if mutation=='sample_variance':z[1]+=1
  if mutation=='wrong_body_length':z[2]+=F(1,97)
  return tuple(z)
 P.stream=faulty
 try:P.reduce_packet(p,r)
 except ValueError:pass
 else:raise AssertionError(mutation)
P.stream=orig
# Allocate exact requested roles and pass coherent packets through actual serialized reducer.
rows=[];expected=[]
for t in range(16384):
 for a in P.ARMS if t<4096 else P.ARMS[:2]:
  p,r=fixture(t,a,empty=t==0,flag=t!=1);rows.append(P.reduce_packet(p,r));expected.append((a,t))
assert len(rows)==45056; P.validate_allocation(rows,expected)
f=G/'control_rows.jsonl'
with f.open('w') as out:
 for r in rows:out.write(json.dumps(r,sort_keys=True)+'\n')
rows=P.read_rows(f);P.validate_allocation(rows,expected)
for bad in (rows[:-1],rows+[rows[0]], [dict(rows[0],id='bad')]+rows[1:]):
 try:P.validate_allocation(bad,expected)
 except ValueError:pass
 else:raise AssertionError('allocation fault')
target=(F(10),F(0),F(10,2)*(F(1,97)+F(1,101)),F(0))
# Small bootstrap smoke test; full consumer stress and independent renderer remain required.
z=P.consume(rows,target,replicates=2);zr=P.consume(list(reversed(rows)),target,replicates=2)
# Sorting trial strata ensures this must be invariant to serialization order.
assert P.markdown(z)==P.markdown(zr)
assert z['groups']['all/K0/overall']['statistics'][0]['missing']==1
(D/'PIPELINE_CONTROLS.json').write_text(json.dumps(dict(status='PARTIAL',timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),allocation_roles=len(rows),serialized=True,faults_rejected=['identity','corner flag','malformed','duplicate window','c0 conversion','one endpoint','sample variance','body length','missing role','duplicate role','unknown arm'],bootstrap_smoke_replicates=2,remaining=['actual faulty row conversion rather than simulated aggregate mutation','2,000-resample stress','shift/spread full fixture','independent consumer/renderer','orientation and all branch coverage']),indent=2)+'\n')
