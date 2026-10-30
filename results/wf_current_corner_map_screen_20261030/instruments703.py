"""Full allocation mathematical report instruments, not legal cipher packets."""
import pathlib,json,copy,time,datetime
from report703 import tables,render,validate,ratio
D=pathlib.Path(__file__).resolve().parent;A=json.loads((D/'ALLOCATION.json').read_text())
# Declared before execution: identical roles yield 0 for every contrast; shift raises
# WF joint/corner/Q/E and R,J,M by exactly 1, with bootstrap intervals [1,1].
def make(shift=False):
 rows=[]
 for t in A['main']:
  for name in (('WF11','WF11_NULL','K0','K0_NULL') if t in set(A['null_subset']) else ('WF11','K0')):
   flag=shift and name=='WF11'
   rows.append(dict(trial=t,id=name,language='en' if t%9<3 else 'fi',book=str(t%9),status='ok',joint=flag,corner=flag,Q=flag,E=flag,run13=False,mask_exact=False,S2=50,E8=.2,R=363 if flag else 362,J=111 if flag else 110,M=252,first=[0]*64,risk=[36]*64,lag=[0]*64,opportunities=[36]*64,passage_lengths=[]))
 return rows
start=time.monotonic();a=make();validate(a,A)
# Exercise serial JSON and rendering path at full allocation, including null subset.
G=D/'generated';G.mkdir(exist_ok=True);p=G/'instrument_rows.json';p.write_text(json.dumps(a));a=json.loads(p.read_text())
z=tables(a,A);from rebuild703 import build,markdown
assert build(a,A)==z and markdown(z)==render(z)
assert all(v['point']==0 and v['bootstrap95']==[0,0] for k,v in z['contrasts'].items() if not k.startswith('corner_') and k!='H');assert z['contrasts']['corner_H']['undefined_draws']==2000;assert z['summaries']['WF11/all/own_corner']['observed']==0
b=make(True);z2=tables(b,A);assert build(b,A)==z2 and markdown(z2)==render(z2);assert all(z2['contrasts'][k]['point']==1 and z2['contrasts'][k]['bootstrap95']==[1,1] for k in ('joint','corner','Q','E','R','J'));assert render(z2)==render(json.loads(json.dumps(z2)))
# Role swap, duplicate and missing rows must actually be rejected by the consumer.
caught=[]
for name,mut in [('swapped',lambda x:x.__setitem__(slice(0,2),x[1::-1])),('duplicate',lambda x:x.__setitem__(1,x[0])),('missing',lambda x:x.pop())]:
 x=copy.deepcopy(a);mut(x)
 try:validate(x,A)
 except AssertionError:caught.append(name)
assert len(caught)==3
assert ratio(0,0) is None and ratio(1,0)=='INF'
# A null cap remains allocated, and has a sharp [0,1/256] completion range.
x=copy.deepcopy(a);row=next(r for r in x if r['id']=='WF11_NULL');row['status']='CAP';z3=tables(x,A,2);v=z3['summaries']['WF11_NULL/all/all'];assert v['capped']==1 and v['joint']['completion_bounds']==[0,1/256]
(D/'INSTRUMENTS.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'n_blocks':1024,'null_blocks':256,'draws':2000,'zero_effect':'all contrasts 0','shift':'joint/corner/Q/E/R/J = 1','caught':caught,'cap_and_empty_corner':'pass','scope':'mathematical serialized reporting instruments; not legal cipher samples','remaining':['actual wrong lag/opening/denominator mutations']},indent=2)+'\n')
print('PASS allocation instruments, role/order/duplicate/missing, empty corner and cap')
