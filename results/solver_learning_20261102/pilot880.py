import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
from verdict880 import *
clock('pilot_before');items=[]
assert read(D/'CONTROLS.json')['passed'] and read(D/'TINY.json')['passed']
for j in range(2):
 p=read(G/'inputs'/f'unlock{j}.json')
 for k in (4,8):
  for arm in ('P','PI','PIN'):
   i=solve(p,arm,k,90,tag=f'pilot{j}_{arm}_k{k}');items.append(i);print(i['tag'],i['z']['status'],i['z']['nodes'],i['z']['seconds'],flush=True);checkpoint('pilot_case',tag=i['tag'])
rows=seal_grade(items,'pilot');by={(r['id'],r['k'],r['config']):r for r in rows};checks=[];ratios=[]
for j in range(2):
 for k in (4,8):
  P=by[(f'unlock{j}',k,'P')];PI=by[(f'unlock{j}',k,'PI')];PIN=by[(f'unlock{j}',k,'PIN')]
  ratio=(PI['nodes']/PI['seconds'])/(P['nodes']/P['seconds']);ratios.append(ratio if k==8 else 0)
  checks.append(dict(id=f'unlock{j}',k=k,PI_P_nps_ratio=ratio,speed_pass=k==8 and ratio>=10,PIN_k8_advantage=k==8 and PIN['pass'] and not P['pass'],PIN_node_advantage=PIN['pass'] and PI['pass'] and PIN['nodes']<=.1*PI['nodes']))
passed=any(c['speed_pass'] or c['PIN_k8_advantage'] or c['PIN_node_advantage'] for c in checks)
write(D/'PILOT_DECISION.json',dict(passed=passed,checks=checks,max_k8_speed_ratio=max(ratios),label_if_stop=verdict(pilot_pass=passed)));checkpoint('pilot_complete',passed=passed)
