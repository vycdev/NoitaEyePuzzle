"""Post-output descriptive paired cluster intervals; no choices change."""
import json,pathlib,random
p=pathlib.Path('results/tc_repeat_crib_precision_20261029');rows=json.loads((p/'MAIN_ROWS.json').read_text())
def arm(r):return 'uniform_A' if r['level']==0 else ('TC_TB3' if r['id']=='TB3' else 'TC_A')
lookup={(r['trial'],arm(r)):r for r in rows}; trials=sorted({r['trial'] for r in rows}); strata=[[t for t in trials if lookup[(t,'TC_A')]['language']==lang] for lang in ('en','fi')];out={}
for other in ('uniform_A','TC_TB3'):
 out[other]={}
 for metric in ('direct','closure','same_body'):
  def diff(ts):
   def value(a):
    r=[lookup[(t,a)] for t in ts];return sum(x[metric][0] for x in r)/sum(x[metric][1] for x in r)
   return value('TC_A')-value(other)
  vals=[]
  for seed in range(5000):
   r=random.Random(147500000+seed);sample=[r.choice(s) for s in strata for _ in s];vals.append(diff(sample))
  vals.sort();out[other][metric]={'difference_TC_A_minus_other':diff(trials),'interval':[vals[125],vals[4874]],'paired_trials':len(trials)}
(p/'PAIRED_COMPARISONS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
