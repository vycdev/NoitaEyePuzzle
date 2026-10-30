"""Independent identity, standardized CDF, deletion and ranking reconstruction."""
import collections,itertools,math
from reduce626 import METRICS
def rebuilt(rows):
 grouped=collections.defaultdict(list)
 for r in rows:grouped[r['study'],r['family']].append(r)
 for (s,f),rs in grouped.items():
  assert len({r['trial'] for r in rs})==len(rs)
  for r in rs:assert r['language'] in ('en','fi') and r['book']
 for s in ('570','582'):
  gs=[r for (study,f),r in grouped.items() if study==s]
  if gs:
   identities=[{(r['trial'],r['language'],r['book']) for r in group} for group in gs];assert all(ids==identities[0] for ids in identities)
 def stats(rs,m,omit=None):
  cells=collections.defaultdict(list)
  for r in rs:
   key=(r['language'],str(r['book']))
   if key!=omit:cells[key].append(r)
  nbooks={l:sum(key[0]==l for key in cells) for l in ('en','fi')}
  if not all(nbooks.values()):return None
  sample=[]
  for key,rr in cells.items():
   w=1/(2*nbooks[key[0]]*len(rr))
   sample.extend((float(r[m]),w) for r in rr if r[m] is not None)
  total=sum(w for v,w in sample)
  if not total:return None
  sample.sort();cum=0;qs={}
  for v,w in sample:
   cum+=w
   for p in (.025,.5,.975):
    if p not in qs and cum>=p*total-1e-14:qs[p]=v
  return {'mean':sum(v*w for v,w in sample)/total,'q025':qs[.025],'median':qs[.5],'q975':qs[.975],'observed_weight':total}
 out={}
 for (s,f),rs in grouped.items():
  books=sorted({(r['language'],str(r['book'])) for r in rs});out[s,f]={}
  for m in METRICS:out[s,f][m]={'full':stats(rs,m),'delete':{':'.join(b):stats(rs,m,b) for b in books}}
 return out
def compare(rows,original,ranks):
 x=rebuilt(rows);checks=0
 def same(a,b):return a is b if a is None or b is None else all(abs(float(a[k])-float(b[k]))<1e-11 for k in a)
 for (s,f),z in x.items():
  source=original['cells'][s+':'+f]
  for m,v in z.items():
   q=source['metrics'][m];assert same(v['full'],q['standardized']);checks+=1
   for book,d in v['delete'].items():
    assert same(d,q['delete'][book]);effect=v['full']['mean']-d['mean'] if d and v['full'] else None
    if effect is not None:assert abs(effect-q['effects'][book])<1e-11
    checks+=1
 # Reconstruct paired differences directly from same-trial original rows.
 by=collections.defaultdict(dict)
 for r in rows:by[r['study'],r['family']][r['trial']]=r
 for label,z in original['contrasts'].items():
  study,pair=label.split(':');a,b=pair.split('-');left=by[study,a];right=by[study,b];assert left.keys()==right.keys()
  delta=[]
  for t in sorted(left):
   u,v=left[t],right[t];assert (u['language'],u['book'])==(v['language'],v['book']);r=dict(u,study='D',family='D')
   for m in METRICS:r[m]=float(u[m])-float(v[m]) if u[m] is not None and v[m] is not None else None
   delta.append(r)
  d=rebuilt(delta)['D','D']
  for m,q in z.items():
   v=d[m];assert same(v['full'],q['full'])
   for book,w in v['delete'].items():assert same(w,q['delete'][book])
   assert q['reversals']==[book for book,w in v['delete'].items() if v['full'] and w and v['full']['mean']*w['mean']<0]
   assert q['ties']==[book for book,w in v['delete'].items() if w and abs(w['mean'])<1e-12];checks+=1
 for sk,ref in ranks.items():
  s,m=sk.split(':'); fam={f:v[m] for (st,f),v in x.items() if st==s};situations=['FULL']+list(next(iter(fam.values()))['delete'])
  for situation in situations:
   val={f:(v['full'] if situation=='FULL' else v['delete'][situation]) for f,v in fam.items()};val={f:v['mean'] for f,v in val.items() if v is not None};rank={f:1+sum(t>v+1e-12 for t in val.values()) for f,v in val.items()};assert rank==ref['ranks'][situation]
   tied=[f for f,r in rank.items() if list(rank.values()).count(r)>1];assert tied==ref['tied'][situation];checks+=1
  for b in situations[1:]:assert [f for f in ref['ranks']['FULL'] if ref['ranks'][b].get(f)!=ref['ranks']['FULL'][f]]==ref['changed'][b];checks+=1
 return checks
