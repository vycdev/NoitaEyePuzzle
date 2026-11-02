import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
clock('anchor_before');rows=[];items=[]
OLD=ROOT/'results/solver_r2_20261102'
write(D/'START.json',dict(utc=START.isoformat(),deadline='2026-11-02T08:36:40Z',step=880,worker_limit=2,serial_solver_children=True,synthetic_only=True))
for j in range(4):
    p=read(OLD/'generated/inputs'/f'unlock{j}.json');write(G/'inputs'/(p['id']+'.json'),p)
    write(G/'answers'/(p['id']+'.json'),read(OLD/'generated/answers'/(p['id']+'.json')))
    for k in (2,4):
        item=solve(p,'P',k,90,tag=f'anchor{j}_k{k}');items.append(item)
        prior=read(OLD/'generated/outputs'/f'unlock{j}_P_k{k}.json');z=item['z']
        fields=['status','nodes','T','plaintext','domain_cuts','path_passes','conflicts','branches']
        assert all(z[f]==prior[f] for f in fields), (j,k,[(f,z[f],prior[f]) for f in fields if z[f]!=prior[f]])
        rows.append(dict(id=p['id'],k=k,nodes=z['nodes'],seconds=z['seconds'],exact_match=True))
        print(rows[-1],flush=True)
seal_grade(items,'anchor_grades');write(D/'ANCHOR.json',dict(passed=True,rows=rows));checkpoint('anchor_complete',passed=True)
