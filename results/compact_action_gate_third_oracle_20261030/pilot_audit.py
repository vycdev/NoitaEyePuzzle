import json, pathlib, copy, time, hashlib
import oracle as o
from runner import run_case,reduce,compact,save,clock,digest,repr_test
P=pathlib.Path(__file__).parent;G=P/'generated';clock('before pilot audit')
rows=[json.loads((G/(s+'.json')).read_text()) for s in ('pilot_original','pilot_fresh','pilot_bad')]
p=rows[1]['observation'];k=json.loads(rows[1]['oracle']['keys'][0]);w=dict(D=list(range(4)),S=k[0],r=k[1],U=k[2]);o.replay(w,p)
from compact import Compact
fixed={}
for enc in ('F1','F2'):
 c=Compact(p,enc,cap=30,fixed=w);z=c.solve();fixed[enc]=z['status'];c.s.delete()
# Search only the development namespace for a multiple-projection control.
for seed in range(367000001,367000101):
 p2,_=o.fresh(seed,4,2);keys,done=o.enumerate_keys(p2,30)
 if done and len(keys)>1:break
else:raise AssertionError('multiple-key control absent')
x=run_case('control_multiple',p2);rows.append(x)
faults={}
for name in ('duplicate','missing','bad_action','altered_observation'):
 z=copy.deepcopy(rows)
 if name=='duplicate':z[0]['F1']['keys'].append(z[0]['F1']['keys'][0])
 elif name=='missing':z.pop()
 elif name=='bad_action':
  q=json.loads(z[0]['F1']['keys'][0]);q[2][0][0]=q[2][0][1];z[0]['F1']['keys'][0]=json.dumps(q,separators=(',',':'))
 else:z[0]['observation']['known'][0]['ct'][0]=(z[0]['observation']['known'][0]['ct'][0]+1)%5
 f=G/('fault_'+name+'.json');save(f,z)
 try:reduce(json.loads(f.read_text()),[r['id'] for r in rows]);rejected=False
 except (AssertionError,ValueError,IndexError):rejected=True
 faults[name]={'rejected':rejected,'recomputed_sha256':digest(f)}
assert all(v['rejected'] for v in faults.values())
# Repeat pilot timing with identical inputs; preserve original outputs.
repeat=[]
for x in rows[:2]:repeat.append(run_case('repeat_'+x['id'],x['observation']))
summary=reduce(rows,[x['id'] for x in rows]);rep=reduce(repeat,[x['id'] for x in repeat]);assert repr_test()
save(P/'PILOT_AUDIT.json',{'pilot':summary,'repeat':rep,'multiple_seed':seed,'faults':faults,'fixed_witness':fixed,'forecast':'Not established: required exact pilot equality failed; timing extrapolation would not authorize census.'})
clock('checkpoint pilot audit')
