#!/usr/bin/env python3
"""Pre-seal training-only writer and independently fitted scorer rehearsal."""
import bisect,json,math,time,datetime,collections
from pathlib import Path
from scipy.special import ndtri
from redteam import fit,fit_sorted,score,export,finalize,write,numerator,shift
P=Path(__file__).resolve().parent
B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
I=json.loads((B/'INPUTS.json').read_text()); sp=json.loads((B/'SPLITS.json').read_text()); wanted=set(sp['train']);rows={}
for l in open(I['cache']['path']):
 x=json.loads(l)
 if x.get('uid') not in wanted:continue
 rows[x['uid']]=[x[k] for k in ('b','S2','C6','E8')]
assert set(rows)==wanted
train=[rows[k] for k in sp['train']];m=fit(train);m2=fit_sorted(train)
def independent(model,row):
 n,tables=model;z=0.
 for v,t,sign in zip(row,tables,(1,-1,1,-1)):
  if len(t)==1:continue
  i=bisect.bisect_left([x for x,p in t],v)
  if i==0:p=t[0][1]
  elif i==len(t):p=t[-1][1]
  else:
   x0,p0=t[i-1];x1,p1=t[i];p=p0+(p1-p0)*(v-x0)/(x1-x0)
  z+=sign*float(ndtri(max(.5/(n+1),min(1-.5/(n+1),p))))
 return z
assert m==m2
err=max(abs(score(m,x)-independent(m2,x)) for x in train)
cal=[score(m,x) for x in train]; arms={'writer_training_only':[(k,rows[k]) for k in sp['train'][:8]]}
t0=time.monotonic();out=export(m,cal,arms);write(P/'generated'/'training_writer_pilot.json',out);status=finalize(m,cal,arms,P/'generated'/'training_writer_pilot.json');elapsed=time.monotonic()-t0
checks={'table_agreement':m==m2,'all_training_scores_agree':err<1e-12,'training_writer_eight':status=='COMPLETE' and len(out['writer_training_only'])==8,'training_rank_direct':all(r['numerator']==1+sum(independent(m2,x)>=independent(m2,r['raw']) for x in train) for r in out['writer_training_only'])}
# Exercise the exporter/finalizer on the actual discrete boundaries, not only arithmetic.
tiny=fit([[0,0,0,0],[1,1,0,0]]);query=[1,0,0,0];s=score(tiny,query)
for n,above,name,expected in [(99,0,'exact_100',True),(256,1,'pass_257',True),(256,2,'fail_257',False)]:
 c=[s]*above+[s-1]*(n-above); a={name:[('boundary',query)]};o=export(tiny,c,a);p=P/'generated'/(name+'.json');write(p,o)
 checks[name]=finalize(tiny,c,a,p)=='COMPLETE' and o[name][0]['detected']==expected and o[name][0]['denominator']==n+1
checks['training_only']=all(k in wanted for k,_ in arms['writer_training_only'])
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'max_training_score_error':err,'eight_writer_seconds':elapsed,'scope':'training records only; calibration here is a rehearsal fixture and is not the frozen calibration split','pass':all(checks.values())}
write(P/'TRAINING_WRITER_REHEARSAL.json',result);print(json.dumps(result,indent=2));assert result['pass']
