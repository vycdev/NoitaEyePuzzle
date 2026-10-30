import json,hashlib
from pathlib import Path
from collections import Counter
from fractions import Fraction
p=Path(__file__).resolve().parent
d=json.loads((p/'generated/panel.json').read_text()); producer=json.loads((p.parent/'marathon26_return_timing_20261030/THEORY.json').read_text()); arc=[]
for entry,old in zip(d['archived'],producer['counterexamples']):
 v=entry['rows'][0]['laws'][0];o=old['exact']; assert v['risk_mass']==[o['risk'][i]*3**(7-i) for i in range(8)];assert v['first_mass']==[o['first_returns'][i]*3**(7-i) for i in range(8)];assert v['early']==str(Fraction(*[o['window_returns'][0],o['window_risk'][0]])); assert v['late']==str(Fraction(*[o['window_returns'][1],o['window_risk'][1]]))
 arc.append({'N':old['N'],'early':v['early'],'late':v['late'],'H':v['H'],'all_fork_law_H':[[r['fork'],[v['H'] for v in r['laws']]] for r in entry['rows']]})
def rise(v): return v['H'] is not None and Fraction(v['H'])>1
out={'status':'AGREES','archived':arc,'acceptance':d['acceptance'],'sizes':{},'coverage':{'fresh_keys':48,'archived_keys':3,'ordered_forks_per_key':6,'words_per_fork':6561,'laws_per_fork':3,'panel_physical_paths':48*6*6561,'archived_physical_paths':3*6*6561,'panel_weighted_word_cases':48*6*6561*3}}
for n in (7,8,9):
 entries=[e for e in d['panel'] if e['N']==n];cl=[Counter() for _ in range(3)];h=[0]*3; defined=[0]*3; allfork=[0]*3; refkeys=stablefork=stablelaw=stableboth=0; allcells=0
 for e in entries:
  grid=[[rise(v) for v in row['laws']] for row in e['rows']]
  for row in e['rows']:
   for i,v in enumerate(row['laws']):
    cl[i][v['classification']]+=1;h[i]+=rise(v);defined[i]+=v['H'] is not None
  for i in range(3):allfork[i]+=all(g[i] for g in grid)
  refkeys+=grid[0][0];stablefork+=grid[0][0] and all(g[0] for g in grid);stablelaw+=grid[0][0] and all(grid[0]);stableboth+=grid[0][0] and all(all(g) for g in grid);allcells+=all(all(g) for g in grid)
 out['sizes'][str(n)]={'classification_by_law':[dict(x) for x in cl],'H_gt_1_by_law':h,'H_defined_by_law':defined,'keys_all_six_forks_H_gt_1_by_law':allfork,'reference_fork_uniform_rising_keys':refkeys,'reference_keys_surviving_all_forks_uniform':stablefork,'reference_keys_surviving_all_laws_reference_fork':stablelaw,'reference_keys_surviving_all_18_cells':stableboth,'keys_all_18_cells':allcells}
(p/'SUMMARY.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
files=['generated/panel.json','generated/empty_rebuild/panel.json']
manifest={f:{'bytes':(p/f).stat().st_size,'sha256':hashlib.sha256((p/f).read_bytes()).hexdigest()} for f in files}
(p/'GENERATED_MANIFEST.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,indent=2))
