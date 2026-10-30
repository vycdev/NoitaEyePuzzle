"""Separate consumer/reducer and renderer; does not import production consumer."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import collections,math,numpy as np
from scipy.stats import binom

def rebuild(rows,plan,seed,identities,draws=2000):
 expected={x['trial']:x for x in plan};d={}
 for r in rows:
  t,a=r['trial'],r['id'];assert {k:r[k] for k in ('source_hash','deck_hash','core_hash','key_hash')}==identities[f'{t}:{a}'];assert (t,a) not in d and t in expected and a in ('R_6_3','K0');assert (r['language'],r['book'])==(expected[t]['language'],expected[t]['book']);h,o=r['lag_hits'],r['lag_opportunities']; assert len(h)==len(o)==64 and all(0<=x<=y for x,y in zip(h,o));g=r;assert r['S2']==sum(h[:32]);assert r['E8']==(sum(h[:8])/r['S2'] if r['S2'] else None)
  j=None if g['closure_status']=='UNKNOWN' else g['passages']>=18 and g['extras']>=13 and g['closures']>=69 and g['noncommuting']>=119 and g['triangle_agreements']>=25 and g['triangle_failures']==0
  c=None if j is None or not sum(o[:4]) or not sum(o[4:8]) else bool(j and r['doubles']==0 and 45<=sum(h[:32])<=95 and 144*sum(h[:4])<=6*sum(o[:4]) and 144*sum(h[4:8])>=8*sum(o[4:8]));assert (j,c)==(r['J5'],r['C5']);d[t,a]=r
 pairs={};missing=[]
 for t,q in expected.items():
  if (t,'R_6_3') in d and (t,'K0') in d:
   a,b=d[t,'R_6_3'],d[t,'K0'];assert all(a[k]==b[k] for k in ('source_hash','deck_hash','core_hash'))
   if a['C5'] is not None and b['C5'] is not None and a['J5'] is not None and b['J5'] is not None:pairs[t]=(a,b);continue
  missing.append(q)
 def calc(jobs):
  pp=[pairs[j['trial']] for j in jobs if j['trial'] in pairs]; n=len(pp);N=len(jobs); states={f'{x}{y}':sum(int(a['C5'])==x and int(b['C5'])==y for a,b in pp) for x in (0,1) for y in (0,1)}; differ=states['10']-states['01'];groups=collections.defaultdict(list);planned=collections.Counter((j['language'],j['book']) for j in jobs)
  for p in pp:groups[p[0]['language'],p[0]['book']].append(p)
  languages=sorted(set(k[0] for k in planned));counts=collections.Counter(k[0] for k in planned);empty=[list(k) for k in sorted(planned) if not groups[k]];estimate=None if empty or not languages else sum(sum(int(a['C5'])-int(b['C5']) for a,b in groups[k])/len(groups[k])/counts[k[0]]/len(languages) for k in planned)
  low=high=0.
  for k,num in planned.items():
   delta=sum(int(a['C5'])-int(b['C5']) for a,b in groups[k]);m=num-len(groups[k]);w=1/(len(languages)*counts[k[0]]*num);low+=(delta-m)*w;high+=(delta+m)*w
  arms={}
  for i,name in enumerate(('R_6_3','K0')):
   rr=[p[i] for p in pp];es=[r['E8'] for r in rr if r['E8'] is not None]
   arms[name]={'J5':sum(r['J5'] for r in rr),'C5':sum(r['C5'] for r in rr),'S2_mean':sum(r['S2'] for r in rr)/n if n else None,'E8_mean':sum(es)/len(es) if es else None,'lag_hits':[sum(r['lag_hits'][k] for r in rr) for k in range(64)],'lag_opportunities':[sum(r['lag_opportunities'][k] for r in rr) for k in range(64)]}
  return {'planned':N,'n':n,'missing':N-n,'states':states,'arms':arms,'paired_p':float(binom.sf(states['10']-1,states['01']+states['10'],.5)) if states['01']+states['10'] else 1.,'allocation_difference':differ/n if n else None,'equal_language_book_difference':estimate,'planned_worst_allocation':[(differ-(N-n))/N,(differ+(N-n))/N] if N else None,'planned_worst_standardized':[low,high] if N else None,'empty_strata':empty}
 keys=sorted({(j['language'],j['book']) for j in plan}); out={'full':calc(plan),'languages':{},'books':{},'deletions':{},'missing':missing}
 for l in sorted({x[0] for x in keys}):out['languages'][l]=calc([j for j in plan if j['language']==l])
 for l,b in keys:
  out['books'][str(b)]=calc([j for j in plan if (j['language'],j['book'])==(l,b)]);out['deletions'][str(b)]=calc([j for j in plan if j['book']!=b])
  if {j['language'] for j in plan}=={'en','fi'} and {j['language'] for j in plan if j['book']!=b}!={'en','fi'}:out['deletions'][str(b)]['equal_language_book_difference']=None
 by={k:sorted([p for p in pairs.values() if (p[0]['language'],p[0]['book'])==k],key=lambda p:p[0]['trial']) for k in keys}; rng=np.random.default_rng(seed); matrix={}
 for key in keys:
  v=by[key]
  if not v:continue
  sample=rng.integers(0,len(v),size=(draws,len(v)));values=np.array([[int(a['C5']),int(b['C5']),int(a['J5']),int(b['J5']),a['S2'],b['S2'],a['E8'] or 0,b['E8'] or 0] for a,b in v],dtype=float);matrix[key]=values[sample].mean(axis=1)
 arrays={}
 for name,ks in [('full',keys)]+[(f'language:{l}',[k for k in keys if k[0]==l]) for l in sorted({k[0] for k in keys})]+[(f'delete:{b}',[k for k in keys if k[1]!=b]) for l,b in keys]:
  if not ks or any(k not in matrix for k in ks) or (name.startswith('delete:') and {j['language'] for j in plan}=={'en','fi'} and {k[0] for k in ks}!={'en','fi'}):arrays[name]=None;continue
  langs=sorted({k[0] for k in ks});arr=sum(matrix[k]/(len(langs)*sum(z[0]==k[0] for z in ks)) for k in ks);arrays[name]=arr.tolist();s=out['full'] if name=='full' else out['languages'][name[9:]] if name.startswith('language:') else out['deletions'][name[7:]];s['bootstrap_difference95']=np.quantile(arr[:,0]-arr[:,1],[.025,.975]).tolist()
 return out,arrays

def render(out):
 text='| Scope | Planned / complete | J5 R/K | C5 R/K | 00/01/10/11 | Allocation | Equal book | 95% |\n|---|---:|---:|---:|---|---:|---:|---|\n'
 groups=[('full',out['full'])]+[(f'language:{k}',v) for k,v in out['languages'].items()]+[(f'book:{k}',v) for k,v in out['books'].items()]+[(f'delete:{k}',v) for k,v in out['deletions'].items()]
 for name,v in groups:
  a,b=v['arms']['R_6_3'],v['arms']['K0'];state='/'.join(str(v['states'][k]) for k in ('00','01','10','11'));text+=f"| {name} | {v['planned']} / {v['n']} | {a['J5']} / {b['J5']} | {a['C5']} / {b['C5']} | {state} | {v['allocation_difference']} | {v['equal_language_book_difference']} | {v.get('bootstrap_difference95')} |\n"
 return text
