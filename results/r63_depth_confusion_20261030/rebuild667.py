"""Separate saved-vector aggregation, source-block bootstrap, and renderer."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import collections,json,pathlib,time
import numpy as np
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';F=json.loads((D/'FREEZE.json').read_text());arms=F['arms'];scopes=F['strata'];source=json.loads((G/'vectors.json').read_text());records=source['records'];blocks=collections.defaultdict(set)
for x in source['universe']:blocks[(x['language'],str(x['book']['id']))].add(x['trial'])
index={};offset=0
for k in sorted(blocks):
 for t in sorted(blocks[k]):index[k[0],k[1],t]=offset;offset+=1
rng=np.random.default_rng(667);W=np.zeros((2000,offset),dtype=np.uint16)
for key in sorted(blocks):
 ix=[index[key[0],key[1],t] for t in sorted(blocks[key])]
 for b in range(2000):
  for i,count in enumerate(np.bincount(rng.integers(len(ix),size=len(ix)),minlength=len(ix))):W[b,ix[i]]=count
hist=lambda x:dict(sorted(collections.Counter(str(z) for z in x).items()))
result={'cells':{},'cross_R_K':{},'bootstrap_replicates':2000,'bootstrap_source_blocks':offset,'bootstrap_conditions':'within language/book all source blocks, including no-target blocks; references fixed'}
t0=time.monotonic()
for scope in scopes:
 for arm in arms:
  subset=[r for r in records if r['scope']==scope and r['arm']==arm];w=W[:,[index[r['language'],r['book'],r['trial']] for r in subset]].astype(float)
  for ref in arms:
   scores=[r['values'][ref] for r in subset];good=[v for v in scores if v is not None];ps=[v['p'] for v in good];presence=np.asarray([v is not None for v in scores],float);den=w@presence
   rejections={}
   for cutoff in (0.05,0.01):
    h=sum(p<cutoff for p in ps);numer=w@np.asarray([v is not None and v['p']<cutoff for v in scores],float);dist=numer[den>0]/den[den>0];rejections[str(cutoff)]={'count':h,'n':len(good),'fraction':h/len(good) if good else None,'bootstrap95':np.quantile(dist,[.025,.975]).tolist() if len(dist) else None}
   bins=[sum(p==0 for p in ps),sum(0<p<.01 for p in ps),sum(.01<=p<.05 for p in ps),sum(.05<=p<.5 for p in ps),sum(.5<=p<1 for p in ps),sum(p>=1 for p in ps)]
   result['cells']['|'.join((scope,arm,ref))]={'n_targets':len(subset),'undefined':len(scores)-len(good),'reference_sizes':hist(v['n'] for v in good),'p_histogram_zero_0to01_01to05_05to5_5to1_1':bins,'outside_counts':hist(v['outside'] for v in good),'target_missing_features':sum(v['target_missing'] for v in good),'target_infinite_features':sum(v['target_inf'] for v in good),'reference_missing_features':sum(v['ref_missing'] for v in good),'reference_infinite_features':sum(v['ref_inf'] for v in good),'mid_tie_count':hist(v['equal'] for v in good),'calibration_counts_target_weighted':{str(i):sum(v['calibration'][i] for v in good) for i in range(17)},'rejection':rejections}
  for cutoff in (.05,.01):
   labels=[]
   for r in subset:
    a=r['values']['R_6_3'];b=r['values']['K0']
    labels.append('undefined' if a is None or b is None else ('reject' if a['p']<cutoff else 'accept')+'/'+('reject' if b['p']<cutoff else 'accept'))
   denominator=w@np.array([s!='undefined' for s in labels],dtype=float);interval={}
   for label in ('accept/accept','accept/reject','reject/accept','reject/reject'):
    numerator=w@np.array([s==label for s in labels],dtype=float);dist=numerator[denominator>0]/denominator[denominator>0];interval[label]=np.quantile(dist,[.025,.975]).tolist() if len(dist) else None
   result['cross_R_K']['|'.join((scope,arm,str(cutoff)))]={'counts':dict(collections.Counter(labels)),'bootstrap95':interval}
assert result==json.loads((D/'CONFUSION.json').read_text())
lines=['|Scope|Target|Reference|Targets|Undefined|p < .05|p < .01|','|---|---|---|---:|---:|---|---|']
for scope in scopes:
 for arm in arms:
  for ref in arms:
   c=result['cells']['|'.join((scope,arm,ref))];vals=[]
   for threshold in ('0.05','0.01'):
    q=c['rejection'][threshold];vals.append('undefined' if q['fraction'] is None else f"{q['count']}/{q['n']} ({q['fraction']:.4f}; {q['bootstrap95'][0]:.4f}–{q['bootstrap95'][1]:.4f})")
   lines.append('|'+ '|'.join([scope,arm,ref,str(c['n_targets']),str(c['undefined']),*vals])+'|')
md='\n'.join(lines)+'\n';assert md==(D/'TABLES.md').read_text();out=G/'independent_empty_rebuild';out.mkdir(exist_ok=False);(out/'CONFUSION.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n');(out/'TABLES.md').write_text(md);assert (out/'CONFUSION.json').read_bytes()==(D/'CONFUSION.json').read_bytes()
(D/'REBUILD.json').write_text(json.dumps({'status':'PASS','cells':len(result['cells']),'cross_tabs':len(result['cross_R_K']),'bootstrap_draws':2000,'json_byte_equal':True,'markdown_byte_equal':True,'seconds':time.monotonic()-t0,'method':'separate aggregation and rendering from saved vectors with independent reconstruction of source-block random draws'},indent=2)+'\n')
print('PASS independent rebuild',time.monotonic()-t0)
