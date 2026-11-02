import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
OLD=ROOT/'results/solver_r2_20261102'
s=(D/'P.cpp').read_text().replace('if(now>=cap)','if(nodes>=945)')
(G/'P_replay.cpp').write_text(s)
subprocess.run(['clang++','-std=c++17','-O2',str(G/'P_replay.cpp'),'-o',str(G/'P_replay')],check=True)
items=[];rows=[]
for j in range(4):
    p=read(OLD/'generated/inputs'/f'unlock{j}.json');write(G/'inputs'/(p['id']+'.json'),p);write(G/'answers'/(p['id']+'.json'),read(OLD/'generated/answers'/(p['id']+'.json')))
    for k in (2,4):
        tag=f'anchor{j}_k{k}';op=G/'outputs'/(tag+'.json')
        item=solve(p,'P',k,90,tag=tag) if not op.exists() else dict(p=p,z=read(op),op=op,config='P',k=k,cap_s=90,tag=tag,options={})
        prior=read(OLD/'generated/outputs'/f'unlock{j}_P_k{k}.json');z=item['z'];timed=dict(status=z['status'],nodes=z['nodes'],seconds=z['seconds'])
        if prior['status']=='UNKNOWN':
            item=solve(p,'P_replay',k,600,tag=tag+'_node_replay');z=item['z']
        fields=['status','nodes','T','plaintext','domain_cuts','path_passes','conflicts','branches']
        assert all(z[f]==prior[f] for f in fields),(j,k,[(f,z[f],prior[f]) for f in fields if z[f]!=prior[f]])
        rows.append(dict(id=p['id'],k=k,nodes=z['nodes'],seconds=z['seconds'],exact_match=True,timed=timed,node_replay=prior['status']=='UNKNOWN'));items.append(item);print(rows[-1],flush=True)
seal_grade(items,'anchor_grades');write(D/'ANCHOR.json',dict(passed=True,rows=rows,qualification='Censored row replayed at historical 945-node timeout check; timed node count cannot be machine-independent. P.cpp unchanged.'))
checkpoint('anchor_complete',passed=True)
