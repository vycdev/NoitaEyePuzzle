import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import json,pathlib,hashlib,shutil,copy,time,importlib.util
import oracle as o
from runner import run_case,reduce,save,clock
from compact import Compact
P=pathlib.Path(__file__).parent; G=P/'generated'; src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/transposition_factor_known_text_20261029');a=json.loads((src/'STAGE0.json').read_text())['inputs'];b=json.loads((src/'GENERATED_MANIFEST.json').read_text())['files'];receipts=[]
clock('before authentication')
for n,A,m in [(5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)]:
 for bad in (0,1):
  name=f'tiny_n{n}_a{A}_m{m}_{bad}.txt';p=src/'generated'/name;data=p.read_bytes();h=hashlib.sha256(data).hexdigest()
  aa=[x for x in a if x['path'].endswith('/'+name)];bb=[x for x in b if x['path']=='generated/'+name];assert len(aa)==len(bb)==1 and all(x['sha256']==h and x['bytes']==len(data) for x in aa+bb),name
  (G/name).write_bytes(data);receipts.append(dict(name=name,sha256=h,bytes=len(data)))
save(P/'FIXTURES.json',receipts);clock('checkpoint authentication')
clock('before old alias supplied key')
p,_=o.fresh(367000000,4,1);keys,ok=o.enumerate_keys(p,60);assert ok and len(keys)==1
s,r,u=json.loads(keys[0]);w=dict(D=list(range(4)),S=s,r=r,U=u);o.replay(w,p)
spec=importlib.util.spec_from_file_location('oldcompact',G/'compact_old.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
statuses={}
for label,cls in [('old_F2',old.Compact),('new_F1',Compact),('new_F2',Compact)]:
 c=cls(p,label.split('_')[1],cap=60,fixed=w);statuses[label]=c.solve()['status'];c.s.delete()
assert statuses==dict(old_F2='UNSAT',new_F1='SAT',new_F2='SAT');save(P/'ALIAS.json',dict(seed=367000000,statuses=statuses,signature=keys[0]));clock('checkpoint old alias')
clock('before pilot')
rows=[run_case('pilot_old_alias',p,60)]
p,_=o.fresh(385010000,4,1);rows.append(run_case('pilot_new',p,60));bad=copy.deepcopy(p);bad['known'][1]['ct'][0]=(bad['known'][1]['ct'][0]+1)%4;rows.append(run_case('pilot_new_companion',bad,60));rows.append(run_case('pilot_n9',o.parse(G/'tiny_n9_a1_m1_0.txt'),60))
t=time.monotonic();summary=reduce(rows,[x['id'] for x in rows]);elapsed=time.monotonic()-t
save(P/'PILOT.json',dict(rows=summary,reduce_seconds=elapsed))
assert all(x['oracle']['status']=='COMPLETE' and all(x[e]['status']=='COMPLETE' and x[e]['equal'] for e in ('F1','F2')) for x in summary), 'pilot mismatch or incomplete'
clock('checkpoint pilot')
