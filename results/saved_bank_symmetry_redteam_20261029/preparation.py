"""Step 232 bounded preparation; these checks do not authorize a census."""
import importlib.util, json, hashlib
from pathlib import Path
p=Path('results/saved_bank_symmetry_redteam_20261029')
spec=importlib.util.spec_from_file_location('first_spec',p/'first_spec.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks={}
def check(name,cond):
    if not cond: raise AssertionError(name)
    checks[name]=True
check('empty_selection',list(m.runs('abc','xyz',0,0))==[])
check('exact_24',list(m.runs('a'*24,'a'*24,0,0))==[(0,0,24)])
check('clip_both_cuts',(0,6,25) in list(m.runs('x'+'a'*30,'y'+'a'*30,4,6)))
check('forward_collision',m.streaming([1,1],[2,3])==m.kernel([1,1],[2,3])==1)
check('reverse_collision',m.streaming([1,2],[3,3])==m.kernel([1,2],[3,3])==1)
a=list(range(83)); b=a[7:]+a[:7]; mapping=m.cyclic_map(a,b)
check('full_map',all(mapping[x]==y for x,y in zip(a,b)))
check('puncture',len(m.bank(a,2,27))==27 and 2 not in m.bank(a,2,27))
check('omission_break',any(mapping[x]!=y for x,y in zip(m.bank(a,2,27),m.bank(b,10,27))))
check('short_codec',all(m.decode(a,8,27,m.encode(a,8,27,i))==i for i in range(27)))
closure=json.loads(Path('results/saved_bank_symmetry_census_20261029/CODE_CLOSURE.json').read_text())
bad=[]
for x in closure:
    path=Path(x['path'])
    if not path.exists(): bad.append({'path':str(path),'status':'missing'});continue
    h=hashlib.sha256(path.read_bytes()).hexdigest()
    if h!=x['sha256']: bad.append({'path':str(path),'status':'hash mismatch','actual':h})
check('producer_closure_pins',not bad)
(p/'PREPARATION_PARTIAL.json').write_text(json.dumps({'status':'INCOMPLETE','checks':checks,'scope':'preliminary primitives only; no complete production exporter/finalizer, state fixtures, two independent tracers, or census'},indent=2)+'\n')
print(json.dumps(checks))
