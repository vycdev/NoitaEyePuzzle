#!/Users/vycdev/eyeloop/venv/bin/python
import json,collections
from instrument714 import dense
from report714 import placement,validate
from report_controls714 import fixture

def faulty_edges(bodies,mode):
 if mode=='boundary':bodies=[sum(bodies,[])]
 counts=collections.Counter()
 for body in bodies:
  for u,v in zip(body,body[1:]):counts[tuple(sorted((u,v))) if mode=='undirected' else (u,v)]+=1
 return {'T':sum(counts.values()),'D':sum(len(set(zip(b,b[1:]))) for b in bodies) if mode=='body_sum' else len(counts),'C':sum(counts.values())-len(counts) if mode=='C_equals_X' else sum(n*(n-1)//2 for n in counts.values())}
def faulty_zero(rows,target):
 out=placement(rows,target)
 for item in out.values():
  for k in ('D','C'):
   if item[k]['midquantile'] is None:item[k]['midquantile']=0
 return out
def faulty_join(rows):
 result={}
 for r in rows:result[(r['block'],r['role'])]=r
 return result
bodies=[[0,1,0,1],[0,1]]; good=dense(bodies); checks={}
for fault in ('boundary','undirected','body_sum','C_equals_X'):
 out=faulty_edges(bodies,fault);checks[fault]=any(out[k]!=good[k] for k in out)
rows=fixture();target={'D':1,'C':2};empty=[dict(r,corner=False) for r in rows];checks['zero_imputation']=faulty_zero(empty,target)!=placement(empty,target)
checks['trial_only_join']=len(faulty_join(rows))!=len(rows)
assert all(checks.values());print(json.dumps({'status':'PASS','actual_faulty_functions_detected':checks,'trial_join_fixture': 'colliding block identities across cohorts'},indent=2,sort_keys=True))
