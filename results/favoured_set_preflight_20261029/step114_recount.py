import json,collections,hashlib,datetime
from pathlib import Path
r=Path('results/favoured_set_preflight_20261029'); source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/generated/confirm_packets.jsonl')
selections=[json.loads(l) for l in (r/'generated/confirm_estimates.jsonl').read_text().splitlines()]
starts=[24,24,24,5,9,5,20,20,20]; groups=[{0,1,2},{3,4},{5},{6,7,8}]; checked=0
with source.open() as f:
 for line in f:
  x=json.loads(line); cell=x['id']; cohort=[e for e in selections if e['cohort']==cell]
  if cell not in ('TC-m16-L2','TC-m16-L3'): continue
  e=next((z for z in cohort[:16] if z['trial']==x['trial']),None)
  if e is None: continue
  bodies=x['S']; masked=[body[start:] for body,start in zip(bodies,starts)]; assert sum(map(len,masked))==876
  def pick(indices):
   c=collections.Counter(v for i in indices for v in masked[i]); return sorted(range(83),key=lambda v:(-c[v],v))[:41]
  assert pick(range(9))==e['all']
  hits=0
  for j,g in enumerate(groups):
   chosen=pick(set(range(9))-g); assert chosen==e['folds'][j]
   hits+=sum(v in chosen for i in g for v in masked[i])
  assert hits==e['heldout_hits'] and e['denominator']==876
  checked+=1
assert checked==32
print(json.dumps({'independent_counter_checked':checked,'all_full_and_fold_selections_match':True,'all_holdout_counts_match':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2))
