#!/usr/bin/env python3
import json,sys
from pathlib import Path
import numpy as np
base=Path(__file__).parent
raw=json.loads((base/'generated/main.json').read_text()); pilot=json.loads((base/'generated/pilot.json').read_text()); out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
ks=[4,6,8,12,16,24,32,40]
def group(rows):
 result={}
 for k in ks:
  sk=str(k); x={}
  for typ in ('natural','letter','word'):
   x[typ]={}
   for cat in ('total','inherited','cross','same'):
    a=np.array([r[typ]['lengths'][sk][cat] for r in rows]);x[typ][cat]={'median':float(np.median(a)),'q05':float(np.quantile(a,.05)),'q95':float(np.quantile(a,.95)),'mean':float(np.mean(a))}
  den=sum(r['natural']['lengths'][sk]['total'] for r in rows);num=sum(r['word']['lengths'][sk]['total'] for r in rows)
  x['word_survival']=num/den if den else None
  result[sk]=x
 m=[r['natural']['max_window'] for r in rows]
 return {'n':len(rows),'max_window':{'median':float(np.median(m)),'q05':float(np.quantile(m,.05)),'q95':float(np.quantile(m,.95)),'maximum':max(m)},'lengths':result}
groups={}
for l in ('en','fi'):groups['language_'+l]=group([r for r in raw if r['language']==l])
for book in sorted({r['book'] for r in raw}):groups['book_'+str(book)]=group([r for r in raw if r['book']==book])
rng=np.random.default_rng(550400000);boots={}
for k in ks:
 en=np.array([r['natural']['lengths'][str(k)]['cross']/867 for r in raw if r['language']=='en']);fi=np.array([r['natural']['lengths'][str(k)]['cross']/867 for r in raw if r['language']=='fi'])
 diffs=np.mean(rng.choice(fi,(4000,len(fi)),replace=True),axis=1)-np.mean(rng.choice(en,(4000,len(en)),replace=True),axis=1)
 boots[str(k)]={'fi_minus_en_mean':float(fi.mean()-en.mean()),'interval95':[float(z) for z in np.quantile(diffs,[.025,.975])]}
report={'definition':'Diagnostic variant only: P.source base, BE3 tree and 12% substitutions; no A motif or TB3 splices. Coverage counts post-opening positions, 867 per packet. Inherited is same-offset cross-body literal match; cross is other-offset cross-body; same is within-body; categories can overlap. Quantiles linear. Word survival is ratio of pooled word-shuffle to natural total counts. Nulls shuffle each complete body independently. Max is longest repeated literal substring anywhere, overlap allowed.', 'book_and_language':groups,'bootstrap_4000':boots,'bootstrap_seed':550400000,'cutoff':{l:next((k for k in ks if groups['language_'+l]['lengths'][str(k)]['natural']['cross']['median']/867<.01),None) for l in ('en','fi')}}
(out/'TABLES.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
pilotout={}
for l in ('en','fi'):
 rows=[r for r in pilot if r['language']==l];a=[r['natural']['lengths']['8']['total'] for r in rows];b=[r['letter']['lengths']['8']['total'] for r in rows]
 pilotout[l]={'natural':a,'letter':b,'wins':sum(x>y for x,y in zip(a,b)),'spread':max(a)-min(a),'pass':max(a)>min(a) and sum(x>y for x,y in zip(a,b))>=6}
(out/'PILOT.json').write_text(json.dumps(pilotout,sort_keys=True,indent=2)+'\n')
