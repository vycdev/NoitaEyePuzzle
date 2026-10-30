#!/usr/bin/env python3
"""Separate count-to-report verification path; no imports from producer or consumer."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,math,itertools,collections
import numpy as np

def reconstruct(rows,out,resamples=2000,seed=6941030):
 by={}
 for r in rows:
  key=(r['trial'],r['arm']);assert key not in by;by[key]=r
 trials=sorted({k[0] for k in by}); assert all((t,a) in by for t in trials for a in ('R','K')) and len(by)==2*len(trials)
 strata=collections.defaultdict(list)
 for i,t in enumerate(trials):
  R,K=(by[t,a] for a in ('R','K'));assert (R['language'],R['book'])==(K['language'],K['book']);strata[R['language'],R['book']].append(i)
 rng=np.random.default_rng(seed); weights=np.zeros((resamples,len(trials)),dtype=np.int32)
 for ix in strata.values():
  draw=rng.choice(np.array(ix),size=(resamples,len(ix)),replace=True)
  for j in range(resamples):weights[j]+=np.bincount(draw[j],minlength=len(trials))
 data={};lines=['# Retained-body flatness','',f'{resamples} fixed-seed whole-block resamples within language/book.','']
 for scope in ('all','en','fi'):
  for subset in ('all','own','both','Ronly','Konly','neither'):
   vals={};masks={};arms={}
   for arm in ('R','K'):
    masks[arm]=[];vals[arm]=[]
    for t in trials:
     r=by[t,arm];rc=by[t,'R']['corner'];kc=by[t,'K']['corner'];sel=(subset=='all' or subset=='own' and r['corner'] or subset=='both' and rc and kc or subset=='Ronly' and rc and not kc or subset=='Konly' and kc and not rc or subset=='neither' and not rc and not kc);masks[arm].append(sel and (scope=='all' or r['language']==scope))
     c=np.array(r['counts'],dtype=np.int64); n=c.sum(axis=1);N=n.sum();x=83*c-n[:,None];s=x.sum(axis=0);div=83*N
     labels=s*s/div; selfv=(x*x).sum(axis=1)/div;pair=[2*int(x[i]@x[j])/div for i,j in itertools.combinations(range(9),2)]; alloc=x@s/div;b=labels.sum();sort=np.sort(labels)[::-1];shares=[sum(sort[:k])/b if b>1e-12 else np.nan for k in (1,5,10,20)]
     vals[arm].append([b,*selfv,*pair,*alloc,*sort,*shares])
    vals[arm]=np.array(vals[arm]);masks[arm]=np.array(masks[arm]);z=vals[arm][masks[arm]];N=len(z)
    mean=np.nanmean(z,axis=0) if N else np.full(142,np.nan);ordered=np.sort(z[:,0]);qr=[float(ordered[max(0,math.ceil(q*N)-1)]) for q in (.025,.5,.975)] if N else [None]*3
    arms[arm]={'n':N,'b':float(mean[0]) if N else None,'self':mean[1:10].tolist() if N else None,'pairs':mean[10:46].tolist() if N else None,'alloc':mean[46:55].tolist() if N else None,'ranked_labels':mean[55:138].tolist() if N else None,'rank_shares':[float(x) if np.isfinite(x) else None for x in mean[138:142]],'b_nearest_rank_025_50_975':qr}
   boots={}
   for a in ('R','K'):
    w=weights*masks[a]; v=vals[a];den=w@np.isfinite(v).astype(float);num=w@np.nan_to_num(v);boots[a]=np.divide(num,den,out=np.full_like(num,np.nan),where=den>0)
   dif=boots['K']-boots['R'];intervals=[]
   for col in dif.T:
    z=np.sort(col[np.isfinite(col)]);n=len(z);intervals.append({'valid':n,'low':float(z[max(0,math.ceil(.025*n)-1)]) if n else None,'high':float(z[max(0,math.ceil(.975*n)-1)]) if n else None})
   key=scope+'/'+subset;data[key]={'arms':arms,'difference_intervals':intervals};R,K=arms['R'],arms['K'];lines.append(f"{key}: R n={R['n']}, K n={K['n']}; mean b R={R['b']} K={K['b']}; interval K−R={intervals[0]}")
 out.mkdir(parents=True,exist_ok=True);(out/'details.md').write_text(detail_independent(data));(out/'summary.json').write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n');(out/'tables.md').write_text('\n'.join(lines)+'\n');return data

def compare(a,b,path='root'):
 if isinstance(a,dict):
  assert a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+str(k))
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif isinstance(a,(int,float)) and not isinstance(a,bool):assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-9),(path,a,b)
 else:assert a==b,(path,a,b)


def detail_independent(data):
 lines=['# Full retained-body decomposition','','Means are per selected group. Signed pairs are ordered 1–2, 1–3, …, 8–9. Shares are means of per-group shares.','']
 for key in sorted(data):
  record=data[key];lines.extend(['## '+key,''])
  for arm in ('R','K'):
   z=record['arms'][arm];f=lambda v:', '.join('null' if n is None else format(n,'.9f') for n in v)
   if not z['n']:
    lines.append(f'{arm}: n=0; statistics undefined.');continue
   lines.extend([f"{arm}: n={z['n']}; mean b={z['b']:.9f}; mean self={sum(z['self']):.9f}; mean signed cross={sum(z['pairs']):.9f}; nearest-rank b 2.5%/median/97.5% = {f(z['b_nearest_rank_025_50_975'])}; top 1/5/10/20 shares = {f(z['rank_shares'])}.",f"  Nine body allocations: {f(z['alloc'])}.",f"  Nine body self terms: {f(z['self'])}.",f"  36 body-pair terms: {f(z['pairs'])}."])
  r=record['arms']['R'];k=record['arms']['K'];v=record['difference_intervals'][0]
  if r['n'] and k['n'] and v['valid']:
   lines.append(f"K − R mean b = {k['b']-r['b']:.9f}; self = {sum(k['self'])-sum(r['self']):.9f}; cross = {sum(k['pairs'])-sum(r['pairs']):.9f}; bootstrap 95% interval for mean b difference = [{v['low']:.9f}, {v['high']:.9f}] ({v['valid']} valid).")
  else:lines.append(f"K − R mean b undefined; bootstrap valid = {v['valid']}.")
  lines.append('')
 return '\n'.join(lines).rstrip()+'\n'
