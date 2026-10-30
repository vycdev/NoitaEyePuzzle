"""Independent nearest-rank interval reconstruction from serialized draws."""
import json, math, pathlib, time
from study713 import D,G,clock,save

def interval(values):
 v=sorted(x for x in values if x is not None);n=len(v)
 return {'interval':[v[math.ceil(.025*n)-1],v[math.ceil(.975*n)-1]] if n else None,'undefined':2000-n}
def frac(a,b):return a/b if b else None
def check(a,b,key):
 assert a['undefined']==b['undefined'],key
 if a['interval'] is None:assert b['interval'] is None,key
 else:
  assert b['interval'] is not None and all(abs(x-y)<1e-12 for x,y in zip(a['interval'],b['interval'])),key
clock('interval_audit_before');t=time.monotonic();s=json.loads((D/'SUMMARY.json').read_text());d=json.loads((G/'draws.json').read_text());checks=0
for key,z in d['cells'].items():
 target=s['intervals'][key];records=z['counts']
 for lo,hi in ((1,8),(9,16),(17,32),(33,64),(1,64)):
  odd=[];even=[];diff=[]
  for x in records:
   o=frac(sum(x[k-1] for k in range(lo,hi+1) if k%2),sum(x[64+k-1] for k in range(lo,hi+1) if k%2));e=frac(sum(x[k-1] for k in range(lo,hi+1) if k%2==0),sum(x[64+k-1] for k in range(lo,hi+1) if k%2==0));odd.append(o);even.append(e);diff.append(e-o if e is not None and o is not None else None)
  for name,vals in [('odd_rate',odd),('even_rate',even),('D',diff)]:check(interval(vals),target[f'{lo}-{hi}'][name],(key,lo,hi,name));checks+=1
 for k in range(64):
  check(interval([frac(x[k],x[64+k]) for x in records]),target['occupancy_curve'][k],(key,k,'occupancy'));checks+=1
  check(interval([frac(x[128+k],x[192+k]) for x in records]),target['first_hazard_curve'][k],(key,k,'hazard'));checks+=1
 check(interval([frac(x,y) for x,y in zip(z['group_D_sum'],z['group_D_n'])]),target['group_mean_D'],(key,'mean'));checks+=1
for scope in ('all','en','fi'):
 k=d['cells'][scope+'/K0/all'];r=d['cells'][scope+'/R_6_3/all'];v=[]
 for a,an,b,bn in zip(k['group_D_sum'],k['group_D_n'],r['group_D_sum'],r['group_D_n']):v.append(b/bn-a/an if an and bn else None)
 if scope=='all':check(interval(v),{'interval':s['primary_interval'],'undefined':s['primary_undefined']},'primary')
 print(scope,interval(v),flush=True)
save(D/'INTERVAL_AUDIT.json',{'status':'PASS','cells_checked':checks,'draws_per_cell':2000,'tolerance_absolute':1e-12,'seconds':time.monotonic()-t});clock('interval_audit_checkpoint')
