#!/usr/bin/env python3
"""Block-stratified descriptive consumer of step 694 compact counts."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,collections,math
import numpy as np
from instrument694 import terms, consume
from render694 import render
D=pathlib.Path(__file__).resolve().parent

def report(rows,out,resamples=2000,seed=6941030,mutation=None):
    # The shared production row validator enforces exact role coverage.
    consume(rows,mutation)
    grouped=collections.defaultdict(dict)
    for r in rows:grouped[r['trial']][r['arm']]=r
    trials=sorted(grouped); strata=collections.defaultdict(list)
    for ix,t in enumerate(trials):
        R,K=grouped[t]['R'],grouped[t]['K']
        if (R['language'],R['book'])!=(K['language'],K['book']):raise ValueError('stratum mismatch')
        strata[(R['language'],R['book'])].append(ix)
    rng=np.random.default_rng(seed); weights=np.zeros((resamples,len(trials)),dtype=np.int32)
    for indices in strata.values():
        indices=np.array(indices); draw=rng.choice(indices,size=(resamples,len(indices)),replace=True)
        for b in range(resamples):weights[b]+=np.bincount(draw[b],minlength=len(trials)).astype(np.int32)
    output={}; lines=['# Retained-body flatness','',f'{resamples} fixed-seed whole-block resamples within language/book.','']
    for scope in ('all','en','fi'):
      for subset in ('all','own','both','Ronly','Konly','neither'):
        vec={}; mask={}; details={}
        for a in ('R','K'):
            rr=[grouped[t][a] for t in trials]; values=[];select=[]
            for i,t in enumerate(trials):
                r=rr[i];rc=grouped[t]['R']['corner'];kc=grouped[t]['K']['corner'];yes={'all':True,'own':r['corner'],'both':rc and kc,'Ronly':rc and not kc,'Konly':kc and not rc,'neither':not rc and not kc}[subset]
                select.append(bool(yes and (scope=='all' or r['language']==scope)))
                v=r['value']; lab=np.sort(np.asarray(v['labels']))[::-1]; b=v['b']; shares=[float(sum(lab[:k])/b) if b>1e-12 else np.nan for k in (1,5,10,20)]
                values.append([b,*v['self'],*v['pairs'],*v['alloc'],*lab,*shares])
            vec[a]=np.asarray(values);mask[a]=np.asarray(select,dtype=bool)
            z=vec[a][mask[a]];means=(np.nanmedian(z,axis=0) if mutation=='median' else np.nanmean(z,axis=0)) if len(z) else np.full(142,np.nan)
            if mutation=='median' and len(z): means[0]=sum(means[1:10])+sum(means[10:46])
            ordered=np.sort(z[:,0]); ranks=[float(ordered[max(0,math.ceil(q*len(z))-1)]) for q in (.025,.5,.975)] if len(z) else [None]*3
            details[a]={'n':int(mask[a].sum()),'b':float(means[0]) if len(z) else None,'self':means[1:10].tolist() if len(z) else None,'pairs':means[10:46].tolist() if len(z) else None,'alloc':means[46:55].tolist() if len(z) else None,'ranked_labels':means[55:138].tolist() if len(z) else None,'rank_shares':[None if not np.isfinite(x) else float(x) for x in means[138:142]],'b_nearest_rank_025_50_975':ranks}
        # Per-resample means recompute selected denominators and missing rank shares.
        boots={}
        for a in ('R','K'):
            aweights=weights*mask[a]; den=aweights.sum(axis=1);v=vec[a]; finite=np.isfinite(v); nums=aweights@np.nan_to_num(v); dens=aweights@finite.astype(float);boots[a]=np.divide(nums,dens,out=np.full_like(nums,np.nan),where=dens>0)
        diff=boots['K']-boots['R']; intervals=[]
        for j in range(diff.shape[1]):
            valid=np.sort(diff[:,j][np.isfinite(diff[:,j])]);intervals.append({'valid':len(valid),'low':float(valid[max(0,math.ceil(.025*len(valid))-1)]) if len(valid) else None,'high':float(valid[max(0,math.ceil(.975*len(valid))-1)]) if len(valid) else None})
        key=scope+'/'+subset;output[key]={'arms':details,'difference_intervals':intervals}
        R,K=details['R'],details['K'];lines.append(f"{key}: R n={R['n']}, K n={K['n']}; mean b R={R['b']} K={K['b']}; interval K−R={intervals[0]}")
    out.mkdir(parents=True,exist_ok=True)
    (out/'summary.json').write_text(json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+'\n');(out/'tables.md').write_text('\n'.join(lines)+'\n'); (out/'details.md').write_text(render(output))
    return output
