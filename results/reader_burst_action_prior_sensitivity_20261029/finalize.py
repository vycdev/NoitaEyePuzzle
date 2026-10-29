#!/usr/bin/env python3
"""Frozen whole-group estimator. Inputs are serialized synthetic groups."""
import json, sys, pathlib, csv, hashlib
import numpy as np
from scipy.stats import beta
CELLS=['k0','k1','k2','k3','k4','fixed2','free_text']
READERS=['K0','LF3','LF4']
PRIORS=['wrong','core']
EVENTS=['mask','any13','return13']
METRICS=EVENTS+[f'burst_{i}' for i in range(1,25)]+['burst_ge25','censored_runs','censored_pairs','opportunity_pairs','guards']

def count(x,y,guards):
    eq=[a==b for a,b in zip(x,y)]
    if len(eq)!=49: raise ValueError('wrong length')
    post=eq[24:]; first=next((i for i,v in enumerate(post) if not v),None)
    def run13(seq):
        streak=0
        for v in seq:
            streak=streak+1 if v else 0
            if streak>=13: return 1
        return 0
    out=np.zeros(len(METRICS),dtype=np.int32)
    out[:3]=[eq==([True]*24+[False]*4+[True]*4+[False]*4+[True]*13),run13(post),run13(post[first+1:]) if first is not None else 0]
    i=0; cens=0
    while i<25:
        if post[i]: i+=1;continue
        j=i
        while j<25 and not post[j]: j+=1
        if j==25: cens+=1
        elif i==0 and not eq[23]: raise ValueError('missing left flank')
        else: out[3+min(j-i,25)-1]+=1
        i=j
    out[-4:]=[cens,int(cens>0),int(first is not None),guards]
    return out

def cp(k,n,alpha=.05):
    return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]

def build(src,dest,seed=352200000,draws=1000):
    data=[]
    with open(src) as f:
        for line in f: data.append(json.loads(line))
    n=len(data); assert n%2==0 and n>0
    v=np.zeros((n,3,7,2,len(METRICS)),dtype=np.int32)
    for idx,g in enumerate(data):
        assert g['rep']==idx and g['lang']==idx%2 and len(g['rows'])==42
        seen=set()
        for row in g['rows']:
            ri=READERS.index(row['reader']);ci=CELLS.index(row['cell']);pi=PRIORS.index(row['prior']); ident=(ri,ci,pi)
            assert ident not in seen;seen.add(ident)
            v[idx,ri,ci,pi]=count(row['x'],row['y'],row['guards'])
        assert len(seen)==42
        assert (v[idx,:,0,:,0]==0).all() and (v[idx,:,0,:,1]==1).all() and (v[idx,:,0,:,2:-1]==0).all()
    rng=np.random.default_rng(seed); half=n//2
    # Whole-replicate weights shared by all coordinates, independent by language.
    weights=[]
    for lang in range(2):
        picks=rng.integers(0,half,size=(draws,half));w=np.zeros((draws,half),np.float64)
        for j in range(draws): w[j]=np.bincount(picks[j],minlength=half)
        weights.append(w)
    delta=v[:,:,:,1,:]-v[:,:,:,0,:]
    flat=delta.reshape(n,-1).astype(np.float64)
    boot=(weights[0]@flat[0::2]+weights[1]@flat[1::2])/n
    bounds=np.quantile(boot,[.025,.975],axis=0).reshape(2,3,7,len(METRICS))
    table=[]
    for ri,reader in enumerate(READERS):
      for ci,cell in enumerate(CELLS):
       for mi,metric in enumerate(METRICS):
        values=v[:,ri,ci,:,mi]; langs=[]
        for language in range(2):
            totals=values[language::2].sum(axis=0).astype(int).tolist()
            rec={'language':['EN','FI'][language],'n':half,'wrong_count':totals[0],'core_count':totals[1], 'wrong_rate':totals[0]/half,'core_rate':totals[1]/half}
            if mi<3: rec['wrong_exact95']=cp(totals[0],half);rec['core_exact95']=cp(totals[1],half)
            langs.append(rec)
        changes=delta[:,ri,ci,mi];row={'reader':reader,'cell':cell,'metric':metric,'languages':langs,'wrong_balanced_rate':float(values[:,0].mean()),'core_balanced_rate':float(values[:,1].mean()),'change':float(changes.mean()),'pointwise_bootstrap95':[float(bounds[0,ri,ci,mi]),float(bounds[1,ri,ci,mi])]}
        if mi<3:
            row['event_2x2_wrong_by_core']=[[int(((values[:,0]==w)&(values[:,1]==c)).sum()) for c in range(2)] for w in range(2)]
            for pi,prior in enumerate(PRIORS): row[prior+'_balanced_conservative95']=[sum(cp(x[prior+'_count'],half,.025)[i] for x in langs)/2 for i in range(2)]
        table.append(row)
    d=pathlib.Path(dest);d.mkdir(parents=True,exist_ok=True)
    result={'n':n,'pairs':n*42,'seed':seed,'draws':draws,'metrics':METRICS,'table':table}
    (d/'TABLES.json').write_text(json.dumps(result,indent=2)+'\n')
    with (d/'CASE_TABLE.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['reader','cell','metric','wrong','core','core_minus_wrong','bootstrap_low','bootstrap_high','2x2_wrong_rows_core_columns'])
        for r in table:w.writerow([r['reader'],r['cell'],r['metric'],r['wrong_balanced_rate'],r['core_balanced_rate'],r['change'],*r['pointwise_bootstrap95'],json.dumps(r.get('event_2x2_wrong_by_core'))])
    return result
if __name__=='__main__':build(*sys.argv[1:])
