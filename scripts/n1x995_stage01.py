"""Pins and wall anatomy; no Eye arrays are read or hashed."""
from n1x995_common import *
def pins():
 clock('stage0_begin');paths=[ROOT/'AGENTS.md',ROOT/'scripts/clrt992_engine.cpp',ROOT/'scripts/clrt992_common.py',ROOT/'results/cl_fn_redteam_992_20261104/ENGINE_SPEC992.md',ROOT/'scripts/cll988_fallback_models.py',ROOT/'scripts/cll988_fallback_build.py',ROOT/'scripts/fpm991_physical.py',ROOT/'results/free_prior_menu_991_20261104/FREEZE991_V2.json',ROOT/'scripts/fpm991_corrected_freeze.py',ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json',ROOT/'scripts/form944_menu.py',ROOT/'results/form_templates_20261102/MENU_BUILD.json',ROOT/'results/form_templates_20261102/MENU_RULE.md',ROOT/'results/c1k1_eye_run_20261102/EYE_INPUT933.md',ROOT/'scripts/c1k1_eye_frame933.py',ROOT/'scripts/clrt992_nulls.py',ROOT/'scripts/lfn981_null_kernel.cpp',ROOT/'scripts/lfn981_null_detect.cpp']
 paths += list((ROOT/'results/cl_fn_redteam_992_20261104').glob('ARCH*.json'))
 paths +=[ROOT/'scripts/fpm991_models.py',Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/form_templates_20261102/generated/MENU_CANDIDATE.json')]
 for i in range(4):
  for cap in [60,300]:paths.append(ROOT/f'results/cl_fn_redteam_992_20261104/generated/s4_p{i}_c{cap}.jsonl')
 for i in range(4):
  paths +=[S981/f'inputs/ladder2_{i}_plant.in',S981/f'answers/ladder2_{i}.json',S981/f'inputs/whole{i}.in',S981/f'answers/whole{i}.json']
 index=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')
 paths +=[ROOT/index[k]['path']for k in ['A27_real','A27_decoy']]
 # Literal public-menu output paths are obtained from its committed builder.
 for p in [ROOT/'results/form_templates_20261102/generated/menu_A27.json',ROOT/'results/form_templates_20261102/generated/menus.json']:
  if p.exists():paths.append(p)
 rows=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in paths]
 write(R/'PINS995.json',dict(rows=rows,eye_values_read_or_hashed=False,lane2_readonly=True))
 write(R/'LABELS995.json',dict(wall='HEAVY_TAIL iff >=2 of plants0-2 exhaust under at least one of 8 seeded30s orderings; otherwise BIG_SUBTREE',variant='VAR_CUTS_1X >=3/4exact exhausted in60s; VAR_PARTIAL exactly2/4; otherwise VAR_SAME_WALL',ladder='P_1X >=3/4exact within60s and every wrong/null exhaustive empty; P_1X_SLOW exact only overcap; otherwise P_NONE',owner='991V2: selected complete witness within cap, >=98% plus legal equivalence and exact separate replay, >=3/4; all negatives exhaustive empty',workers=1,machine_minutes=200,awake_minutes=240))
 clock('stage0_complete',pins=len(rows))
def run():
 clock('stage1_begin');rows=[]
 for i in range(4):
  p=dev(i);p.update(cap=60,profile=1);_,s=solve(f'anatomy_p{i}',**p);rows.append(s)
 for i in range(3):
  for k in range(8):
   p=dev(i);p.update(cap=30,seed=995100000+100*i+k,profile=1);_,s=solve(f'order_p{i}_{k}',**p);rows.append(s)
 seal('WALL_OUTPUT_SEAL995.json',rows)
 for row in rows:
  i=int(row['name'].split('_p')[1].split('_')[0]);ans=read(S981/f'answers/ladder2_{i}.json');got=[json.loads(x)for x in(G/'outputs'/(row['name']+'.jsonl')).read_text().splitlines()][:-1]
  row['exact_truth_found']=any(w['keyword']==ans['w']and w['q']==ans['q']for w in got)
  if row['status']=='EXHAUSTIVE':assert row['exact_truth_found'],'FAILED_CONTROL omitted planted key'
 cuts=[i for i in range(3)if any(x['name'].startswith(f'order_p{i}_')and x['status']=='EXHAUSTIVE'for x in rows)]
 label='HEAVY_TAIL'if len(cuts)>=2 else'BIG_SUBTREE'
 write(R/'WALL995.json',dict(label=label,exhausted_capped_plants=cuts,rows=rows,branching='Each letter chooses a distinct reader card, so surviving letter and card counts coincide. Histograms count branching nodes; by_depth includes immediate conflicts.'))
 clock('stage1_complete',label=label,cuts=cuts)
if __name__=='__main__':
 if '--pins'in sys.argv:pins()
 else:run()
