import json
from pathlib import Path
from scipy.stats import beta
P=Path(__file__).resolve().parent
BASE=P.parent
old=json.loads((BASE.parent/'reader_window_bursts_20261029/STRATIFIED_INTERVALS.json').read_text()); new=json.loads((P/'FRESH_MAIN_TABLE.json').read_text()); result=[]
def bound(k,n):
    a=.0125
    return (0 if k==0 else float(beta.ppf(a/2,k,n-k+1)),1 if k==n else float(beta.ppf(1-a/2,k+1,n-k)))
for r in ['LF4','LF3','K0']:
 for c in ['k0','k1','k2','k3','k4','fixed2','free_text']:
  for e,hist in [('mask','exact_mask'),('any13','any13'),('return13','return13')]:
   curr=[z for z in new['cells'] if z['reader']==r and z['cell']==c]; curr=sorted(curr,key=lambda z:z['lang']); prior=[old[r][c][hist]['languages'][l] for l in ('en','fi')];
   bb=[bound(z[e],z['n']) for z in curr]; oo=[bound(z['hits'],z['n']) for z in prior]; low=sum(x[0] for x in bb)/2-sum(x[1] for x in oo)/2; high=sum(x[1] for x in bb)/2-sum(x[0] for x in oo)/2
   x=sum(z[e] for z in curr)/2000;y=sum(z['hits'] for z in prior)/20000
   result.append({'reader':r,'cell':c,'event':e,'new_hits':[z[e] for z in curr],'old_hits':[z['hits'] for z in prior],'difference':x-y,'conservative95_difference':[low,high]})
(P/'RATE_COMPARISON.json').write_text(json.dumps({'method':'Four 98.75% exact language-by-study intervals; average within study and subtract interval endpoints. Bonferroni gives at least 95% per comparison. Multiple comparisons not simultaneously adjusted. Corrected cohort post hoc; shared source books and modeled key law.','rows':result},indent=2)+'\n')
for r in result:
 if r['reader']=='LF4' and r['cell']=='k2' and r['event'] in ('mask','any13'): print(r)
