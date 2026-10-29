import json,pathlib,random,sys,collections
P=pathlib.Path('results/tc_repeat_crib_precision_20261029');stage=sys.argv[1];rows=json.loads((P/(stage.upper()+'_ROWS.json')).read_text())
def arm(r): return 'uniform_A' if r['level']==0 else ('TC_TB3' if r['id']=='TB3' else 'TC_A')
def calc(rs,k,n=None):
 strata=[[r for r in rs if r['language']==lang] for lang in ('en','fi')]; strata=[s for s in strata if s]
 total=lambda v: sum(x[k][0] for x in v)/sum(x[k][1] for x in v) if sum(x[k][1] for x in v) else None
 point=total(rs); vals=[]
 for seed in range(5000):
  rng=random.Random(147500000+seed); sample=[]
  for s in strata:
   count=(n//len(strata) if n is not None else len(s))
   sample.extend(rng.choice(s) for _ in range(count))
  v=total(sample)
  if v is not None: vals.append(v)
 vals.sort(); return {'correct':sum(r[k][0] for r in rs),'asserted':sum(r[k][1] for r in rs),'precision':point,'interval':[vals[int(.025*len(vals))],vals[int(.975*len(vals))-1]] if vals else None,'trials':len(rs),'nonzero':sum(r[k][1]>0 for r in rs),'valid_bootstraps':len(vals)}
out={}
for a in ('TC_A','uniform_A','TC_TB3'):
 ar=[r for r in rows if arm(r)==a]; out[a]={}
 for lang in ('pooled','en','fi'):
  rr=[r for r in ar if lang=='pooled' or r['language']==lang]
  out[a][lang]={k:calc(rr,k,128 if stage=='pilot' and lang=='pooled' else None) for k in ('direct','closure','same_body')}
  out[a][lang]['components']={sz:[sum(r['bins'].get(sz,[0,0])[i] for r in rr) for i in (0,1)] for sz in sorted({sz for r in rr for sz in r['bins']},key=int)}
  out[a][lang]['rank']=sum(r['rank'] for r in rr);out[a][lang]['constrained']=sum(r['constrained'] for r in rr)
(P/(stage.upper()+'_STATS.json')).write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
