import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import bisect,collections,json,math,statistics
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'
rows=[json.loads(x) for x in (G/'selected.jsonl').open()]; lookup={r['uid']:r for r in rows}; split=json.loads((P/'SPLITS.json').read_text()); n=len(split['train']); raw=[[lookup[x]['values'][j] for x in split['train']] for j in range(4)]; maps=[]
for data in raw:
 counts=collections.Counter(data); v=sorted(counts); below=0; probs=[]
 for x in v:
  probs.append((below+counts[x]/2)/n); below+=counts[x]
 maps.append((v,probs))
def calc(vals):
 z=[]
 for x,(v,p) in zip(vals,maps):
  if len(v)==1: z.append(0);continue
  i=bisect.bisect_right(v,x)
  if not i: q=p[0]
  elif i==len(v):q=p[-1]
  else:q=p[i-1]+(p[i]-p[i-1])*(x-v[i-1])/(v[i]-v[i-1])
  z.append(statistics.NormalDist().inv_cdf(max(.5/(n+1),min(1-.5/(n+1),q))))
 return z[0]-z[1]+z[2]-z[3]
a=[json.loads(x) for x in (G/'scored.jsonl').open()]; cal=[calc(r['values']) for r in a if r['kind']=='calibration']; discrepancies=[]; err=0; ties=[]
for r in a:
 s=calc(r['values']); err=max(err,abs(s-r['score']))
 if 'numerator' in r:
  num=1+sum(c>=s for c in cal)
  if num!=r['numerator']: discrepancies.append({'uid':r['uid'],'kind':r['kind'],'expected':r['numerator'],'actual':num,'decision_changing':(num/257<=.01)!=(r['numerator']/257<=.01)})
  for idx,(c,ref) in enumerate(zip(cal,[x for x in a if x['kind']=='calibration'])):
   if abs(c-s)<=1e-12 and ((ref['score']>=r['score'])!=(c>=s)):
    ties.append({'query':r['uid'],'kind':r['kind'],'calibration':ref['uid'],'primary_delta':ref['score']-r['score'],'independent_delta':c-s})
summary={}
for kind in sorted(set(r['kind'] for r in a)):
 t=[r for r in a if r['kind']==kind];scores=sorted(r['score'] for r in t); ps=[r['numerator']/r['denominator'] for r in t if 'numerator' in r];summary[kind]={'n':len(t),'score_min':scores[0],'score_median':statistics.median(scores),'score_max':scores[-1],'exact_score_ties':len(scores)-len(set(scores)),'p_min':min(ps) if ps else None,'p_median':statistics.median(ps) if ps else None,'p_max':max(ps) if ps else None}
(P/'POSTHOC_VERIFICATION.json').write_text(json.dumps({'max_abs_score_error':err,'numerator_discrepancies':discrepancies,'ordering_ambiguities':ties,'distribution':summary},indent=2)+'\n')
