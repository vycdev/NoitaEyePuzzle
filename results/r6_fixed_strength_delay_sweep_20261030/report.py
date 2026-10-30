"""Descriptive reducers; paired resampling is within observed language/book strata."""
import collections,statistics,json,math
import numpy as np
from reducer import FLOORS
ARMS=['K0']+[f'R_6_{d}' for d in range(1,6)]
BINS=['1_4','5_8','9_16','17_32','33_64']
def book(r):
 b=r['book'];return str(b.get('id')) if isinstance(b,dict) else str(b)
def median(v):
 x=[a for a in v if a is not None];return statistics.median(x) if x else None
def summarize(rows):
 out={}
 for a in ARMS:
  out[a]={}
  for lang in ('all','en','fi'):
   rs=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)]
   if not rs:out[a][lang]={'status':'MISSING'};continue
   h=[sum(r['lag_counts'][i] for r in rs) for i in range(64)];o=[sum(r['opportunities'][i] for r in rs) for i in range(64)]
   out[a][lang]={'status':'OK','n':len(rs),'floor_hits':{f:sum(r['hits'][f] for r in rs) for f in FLOORS},'floor_median':{f:median([r[f] for r in rs]) for f in FLOORS},'J':sum(r['joint'] for r in rs),'C':sum(r['corner'] for r in rs),'S2':median([r['S2'] for r in rs]),'E8':median([r['E8'] for r in rs]),'E8_undefined':sum(r['E8'] is None for r in rs),'occupancy':{b:median([r['occupancy_'+b] for r in rs]) for b in BINS},'pooled_lag_1_16':[h[i]/o[i] if o[i] else None for i in range(16)],'lag_counts_1_16':h[:16],'opportunities_1_16':o[:16],'doubles':sum(r['doubles'] for r in rs),'closure_unknown':sum(r['closure_status']=='UNKNOWN' for r in rs),'offset_ge4_report_only':sum(r['max_offsets']>=4 for r in rs),'books':dict(collections.Counter(book(r) for r in rs))}
 return out
def contrasts(rows,rep=10000):
 by={(r['trial'],r['id']):r for r in rows};ts=sorted({r['trial'] for r in rows});assert all((t,a) in by for t in ts for a in ARMS)
 strata=collections.defaultdict(list)
 for t in ts:
  x=by[t,'K0'];strata[x['language'],book(x)].append(t)
 rng=np.random.default_rng(654900000);ix=np.concatenate([rng.choice(v,size=(rep,len(v))) for _,v in sorted(strata.items())],axis=1)
 vals={};fields=['S2','E8','joint','corner']+['occupancy_'+b for b in BINS]
 for x,y in [(f'R_6_{i+1}',f'R_6_{i}') for i in range(1,5)]+[(f'R_6_{i}','R_6_3') for i in (1,2,4,5)]:
  z={}
  for f in fields:
   dif={t:(float(by[t,x][f])-float(by[t,y][f])) if by[t,x][f] is not None and by[t,y][f] is not None else np.nan for t in ts};arr=np.array([dif[t] for t in ts]);sample=np.array([[dif[int(t)] for t in row] for row in ix]);
   if np.isnan(arr).any():z[f]={'status':'UNDEFINED','missing':int(np.isnan(arr).sum())}
   else:
    bm=sample.mean(axis=1);z[f]={'status':'OK','mean':float(arr.mean()),'interval95':[float(q) for q in np.quantile(bm,[.025,.975])]}
  vals[x+' minus '+y]=z
 return {'seed':654900000,'replicates':rep,'strata':{str(k):len(v) for k,v in strata.items()},'contrasts':vals}
def markdown(summary):
 s=['|Arm/language|n|P/X/C/NC/T hits|J|C|median S2|median E8|occupancy bins 1–4/5–8/9–16/17–32/33–64|','|---|---:|---|---:|---:|---:|---:|---|']
 for a in ARMS:
  for lang in ('all','en','fi'):
   r=summary[a][lang]
   if r['status']!='OK':s.append(f'|{a}/{lang}|—|MISSING|—|—|—|—|—|');continue
   fm='/'.join(str(r['floor_hits'][f]) for f in FLOORS);oc='/'.join('NA' if r['occupancy'][b] is None else f"{r['occupancy'][b]:.4f}" for b in BINS);e='NA' if r['E8'] is None else f"{r['E8']:.4f}"
   s.append(f"|{a}/{lang}|{r['n']}|{fm}|{r['J']}|{r['C']}|{r['S2']}|{e}|{oc}|")
 return '\n'.join(s)+'\n'
def render_status(status,rows):
 if status!='OK':return json.dumps({'status':status,'summary':None},sort_keys=True),f'|Status|{status}|\n'
 z=summarize(rows);return json.dumps({'status':'OK','summary':z},sort_keys=True,allow_nan=False),markdown(z)
