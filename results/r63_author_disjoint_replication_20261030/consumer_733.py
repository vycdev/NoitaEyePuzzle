"""Serialized primitive-row paired analysis, with planned missingness."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import collections,json,pathlib,math
import numpy as np
from scipy.stats import binom
import measure_733 as M
ARMS=('R_6_3','K0')

def paired_p(plus,minus):return float(binom.sf(plus-1,plus+minus,.5)) if plus+minus else 1.0

def join(rows,plan,identities):
 planned={j['trial']:j for j in plan};assert len(planned)==len(plan);group=collections.defaultdict(dict)
 for r in rows:
  t=r['trial'];a=r['id'];assert t in planned and a in ARMS and a not in group[t];q=planned[t];assert {k:r[k] for k in ('source_hash','deck_hash','core_hash','key_hash')}==identities[f'{t}:{a}'];assert (r['book'],r['language'])==(q['book'],q['language']);assert len(r['lag_hits'])==len(r['lag_opportunities'])==64 and all(0<=h<=o for h,o in zip(r['lag_hits'],r['lag_opportunities']))
  assert r['S2']==sum(r['lag_hits'][:32]);assert r['E8']==(sum(r['lag_hits'][:8])/r['S2'] if r['S2'] else None)
  g={k:r[k] for k in ['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures']};j,c=M.flags(g,r['lag_hits'],r['lag_opportunities'],r['doubles']);assert (j,c)==(r['J5'],r['C5']);group[t][a]=r
 pairs=[];missing=[]
 for t,q in planned.items():
  g=group[t]
  if len(g)==2:assert all(g[ARMS[0]][k]==g[ARMS[1]][k] for k in ('source_hash','deck_hash','core_hash'))
  if len(g)!=2 or any(g[a]['J5'] is None or g[a]['C5'] is None for a in g):missing.append(q)
  else:pairs.append((g[ARMS[0]],g[ARMS[1]]))
 return pairs,missing

def stats(pairs,plan):
 states={f'{a}{b}':0 for a in (0,1) for b in (0,1)}
 for x,y in pairs:states[f"{int(x['C5'])}{int(y['C5'])}"]+=1
 n=len(pairs);p=len(plan);d=states['10']-states['01'];by=collections.defaultdict(list);planned=collections.Counter((x['language'],x['book']) for x in plan)
 for pair in pairs:by[pair[0]['language'],pair[0]['book']].append(pair)
 langs=sorted({l for l,b in planned});cnt=collections.Counter(l for l,b in planned); empty=[list(k) for k in sorted(planned) if not by[k]]
 def diff(v):return sum(int(x['C5'])-int(y['C5']) for x,y in v)
 standard=sum(diff(by[k])/len(by[k])/cnt[k[0]]/len(langs) for k in planned if by[k]) if not empty and langs else None
 low=high=0.
 for key,num in planned.items():
  m=num-len(by[key]);w=1/(len(langs)*cnt[key[0]]*num);low+=(diff(by[key])-m)*w;high+=(diff(by[key])+m)*w
 arms={}
 for i,a in enumerate(ARMS):
  rr=[q[i] for q in pairs];arms[a]={'J5':sum(x['J5'] for x in rr),'C5':sum(x['C5'] for x in rr),'S2_mean':sum(x['S2'] for x in rr)/n if n else None,'E8_mean':sum(x['E8'] for x in rr if x['E8'] is not None)/sum(x['E8'] is not None for x in rr) if any(x['E8'] is not None for x in rr) else None,'lag_hits':[sum(x['lag_hits'][k] for x in rr) for k in range(64)],'lag_opportunities':[sum(x['lag_opportunities'][k] for x in rr) for k in range(64)]}
 return {'planned':p,'n':n,'missing':p-n,'states':states,'arms':arms,'paired_p':paired_p(states['10'],states['01']),'allocation_difference':d/n if n else None,'equal_language_book_difference':standard,'planned_worst_allocation':[(d-(p-n))/p,(d+(p-n))/p] if p else None,'planned_worst_standardized':[low,high] if p else None,'empty_strata':empty}

def report(rows,plan,seed,identities,draws=2000):
 pairs,missing=join(rows,plan,identities);keys=sorted({(j['language'],j['book']) for j in plan});by={k:sorted([p for p in pairs if (p[0]['language'],p[0]['book'])==k],key=lambda p:p[0]['trial']) for k in keys};out={'full':stats(pairs,plan),'languages':{},'books':{},'deletions':{},'missing':missing}
 for l in sorted({x[0] for x in keys}):out['languages'][l]=stats([p for p in pairs if p[0]['language']==l],[j for j in plan if j['language']==l])
 for l,b in keys:
  out['books'][str(b)]=stats(by[(l,b)],[j for j in plan if (j['language'],j['book'])==(l,b)])
  out['deletions'][str(b)]=stats([p for p in pairs if p[0]['book']!=b],[j for j in plan if j['book']!=b])
  if {j['language'] for j in plan}=={'en','fi'} and {j['language'] for j in plan if j['book']!=b}!={'en','fi'}:out['deletions'][str(b)]['equal_language_book_difference']=None
 rng=np.random.default_rng(seed);draws_by={}
 for key in keys:
  v=by[key]
  if not v:continue
  values=np.array([[int(x['C5']),int(y['C5']),int(x['J5']),int(y['J5']),x['S2'],y['S2'],x['E8'] or 0,y['E8'] or 0] for x,y in v],dtype=float);ix=rng.integers(0,len(v),size=(draws,len(v)));draws_by[key]=values[ix].mean(axis=1)
 arrays={}
 for name,select in [('full',lambda k:True)]+[(f'language:{l}',lambda k,l=l:k[0]==l) for l in sorted({x[0] for x in keys})]+[(f'delete:{b}',lambda k,b=b:k[1]!=b) for l,b in keys]:
  ks=[k for k in keys if select(k)];langs=sorted({k[0] for k in ks})
  if any(k not in draws_by for k in ks) or not ks or (name.startswith('delete:') and {j['language'] for j in plan}=={'en','fi'} and {k[0] for k in ks}!={'en','fi'}):arrays[name]=None;continue
  arr=sum(draws_by[k]/(len(langs)*sum(z[0]==k[0] for z in ks)) for k in ks);arrays[name]=arr.tolist()
  point=out['full'] if name=='full' else out['languages'][name[9:]] if name.startswith('language:') else out['deletions'][name[7:]]
  point['bootstrap_difference95']=np.quantile(arr[:,0]-arr[:,1],[.025,.975]).tolist()
 return out,arrays

def markdown(out):
 lines=['| Scope | Planned / complete | J5 R/K | C5 R/K | 00/01/10/11 | Allocation | Equal book | 95% |','|---|---:|---:|---:|---|---:|---:|---|']
 scopes=[('full',out['full'])]+[(f'language:{k}',v) for k,v in out['languages'].items()]+[(f'book:{k}',v) for k,v in out['books'].items()]+[(f'delete:{k}',v) for k,v in out['deletions'].items()]
 for name,s in scopes:
  r,k=(s['arms'][a] for a in ARMS);lines.append(f"| {name} | {s['planned']} / {s['n']} | {r['J5']} / {k['J5']} | {r['C5']} / {k['C5']} | {'/'.join(str(s['states'][x]) for x in ('00','01','10','11'))} | {s['allocation_difference']} | {s['equal_language_book_difference']} | {s.get('bootstrap_difference95')} |")
 return '\n'.join(lines)+'\n'
