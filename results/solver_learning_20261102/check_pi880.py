import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
clock('build_before');items=[];rows=[]
for j in range(4):
 p=read(G/'inputs'/f'unlock{j}.json')
 for k in (2,4):
  if j==1 and k==4:continue
  i=solve(p,'PI',k,90,tag=f'pi_anchor{j}_k{k}');items.append(i);old=read(G/'outputs'/f'anchor{j}_k{k}.json');z=i['z']
  fields=['status','nodes','T','plaintext','domain_cuts','path_passes','conflicts','branches']
  assert all(z[f]==old[f] for f in fields),(j,k,[(f,z[f],old[f]) for f in fields if z[f]!=old[f]])
  rows.append(dict(id=p['id'],k=k,nodes=z['nodes'],seconds=z['seconds'],P_seconds=old['seconds'],speed_ratio=old['seconds']/z['seconds'],node_for_node=True));print(rows[-1],flush=True)
# All four capped cells compared at the same deterministic DFS boundary.
for j,k,limit in [(1,4,945),(0,8,545),(1,8,561),(2,8,369),(3,8,497)]:
 p=read(G/'inputs'/f'unlock{j}.json');cpp=(D/'PI.cpp').read_text().replace('if(now>=cap)',f'if(nodes>={limit})');(G/'PI_replay.cpp').write_text(cpp)
 subprocess.run(['clang++','-std=c++17','-O2',str(G/'PI_replay.cpp'),'-o',str(G/'PI_replay')],check=True)
 i=solve(p,'PI_replay',k,600,tag=f'pi_replay{j}_k{k}');z=i['z'];items.append(i);old=read(ROOT/'results/solver_r2_20261102/generated/outputs'/f'unlock{j}_P_k{k}.json')
 fields=['status','nodes','T','plaintext','domain_cuts','path_passes','conflicts','branches']
 assert all(z[f]==old[f] for f in fields),(j,k,[(f,z[f],old[f]) for f in fields if z[f]!=old[f]])
 rows.append(dict(id=p['id'],k=k,nodes=z['nodes'],seconds=z['seconds'],P_seconds=old['seconds'],speed_ratio=old['seconds']/z['seconds'],node_for_node=True,replay=True));print(rows[-1],flush=True)
seal_grade(items,'pi_comparison');write(D/'PI_MATCH.json',dict(passed=True,rows=rows));checkpoint('pi_complete',passed=True)
