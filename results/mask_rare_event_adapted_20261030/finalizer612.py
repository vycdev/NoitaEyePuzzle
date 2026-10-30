"""Actual serialized-row reducer and ordered verdict; no simulation imports."""
import json,math
from pathlib import Path
import numpy as np
FAMILIES=('K0','LF4-TC6','QT_TC6_3');CELLS=('T1/S1','T1/S2','T2/S2','T3/S2')
def log(x):return math.log10(x) if x>0 else -math.inf
def quantile(x,p):
    # Inverted-CDF empirical quantile avoids NaN interpolation with -infinity.
    return float(np.sort(x)[max(0,math.ceil(len(x)*p)-1)])
def summarize(rows,seed=612990000):
    groups={};seen=set()
    for r in rows:
        ident=(r['family'],r['language'],r['cell'],r['unit'],r['replicate'])
        if ident in seen:raise ValueError('duplicate row')
        seen.add(ident)
        if not 0<=r['estimate']<=1 or not math.isfinite(r['estimate']):raise ValueError('invalid estimate')
        if r['replicate'] not in (0,1):raise ValueError('replicate')
        groups.setdefault(ident[:3],{}).setdefault(r['unit'],[]).append(r)
    result={};r=np.random.Generator(np.random.PCG64(seed))
    for key,units in sorted(groups.items()):
        if any(len(v)!=2 for v in units.values()):raise ValueError('missing replicate')
        values=np.array([sum(x['estimate'] for x in units[u])/2 for u in sorted(units)])
        means=values[r.integers(len(values),size=(10000,len(values)))].mean(1)
        logs=np.full(len(means),-np.inf);np.log10(means,out=logs,where=means>0)
        mean=float(values.mean());total=float(values.sum())
        result['|'.join(key)]={'family':key[0],'language':key[1],'cell':key[2],'units':len(units),'mean':mean,
            'log10_mean':log(mean),'log10_interval':[quantile(logs,.025),quantile(logs,.975)],
            'zero_bootstraps':int((means==0).sum()),'median_unit_log10':log(float(np.median(values))),
            'extinct_inner':sum(x['estimate']==0 for v in units.values() for x in v),'inner_total':2*len(units),
            'zero_units':int((values==0).sum()),'top_three_share':float(np.sort(values)[-3:].sum()/total) if total else None,
            'unit_estimates':values.tolist()}
    return result
def ratios(table,seed=612990001):
    r=np.random.Generator(np.random.PCG64(seed));out={}
    for lang in ('en','fi'):
        base=table.get('K0|'+lang+'|T2/S2')
        if not base:continue
        b=np.array(base['unit_estimates'])
        for fam in FAMILIES[1:]:
            other=table.get(fam+'|'+lang+'|T2/S2')
            if not other:continue
            v=np.array(other['unit_estimates'])
            if len(v)!=len(b):raise ValueError('unpaired families')
            ix=r.integers(len(b),size=(10000,len(b)));x=v[ix].mean(1);y=b[ix].mean(1)
            z=np.full(10000,np.nan);ok=(x>0)&(y>0);z[ok]=np.log10(x[ok]/y[ok]);z[(x==0)&(y>0)]=-np.inf;z[(x>0)&(y==0)]=np.inf
            if np.isnan(z).any():interval=[-math.inf,math.inf]
            else:interval=[quantile(z,.025),quantile(z,.975)]
            point=log(float(v.mean()))-log(float(b.mean())) if b.mean()>0 and v.mean()>0 else None
            out[fam+'|'+lang]={'log10_ratio':point,'interval':interval,'undefined_bootstraps':int(np.isnan(z).sum())}
    return out
def verdict(table,ratio,control_pass=True,power_pass=True):
    if not control_pass:return {'verdict':'FAILED_CONTROL','weights':{}}
    if not power_pass:return {'verdict':'UNPOWERED','weights':{}}
    primary=[table[f+'|'+l+'|T2/S2'] for f in FAMILIES for l in ('en','fi')]
    if any(x['top_three_share'] is not None and x['top_three_share']>.5 for x in primary):return {'verdict':'TAIL_DOMINATED','weights':{}}
    if all(x['log10_interval'][1]<=-4 for x in primary):return {'verdict':'ALL_RARE','weights':{'Unknown':2,'Letter-dependent':-1,'Context':-1}}
    for fam in FAMILIES[1:]:
        rs=[ratio[fam+'|'+l] for l in ('en','fi')]
        if any(x['log10_ratio'] is None for x in rs):continue
        direction=1 if rs[0]['log10_ratio']>0 else -1
        if all(direction*x['log10_ratio']>=2 and (x['interval'][0]>=1 if direction>0 else x['interval'][1]<=-1) for x in rs):
            return {'verdict':'FAMILY_SEPARATES','family':fam,'direction':direction,'weights':{'Context':2*direction,'Letter-dependent':-2*direction}}
    if all(table['K0|'+l+'|T2/S2']['log10_interval'][0]>=-3 for l in ('en','fi')) and all(-1<=x['interval'][0]<=x['interval'][1]<=1 for x in ratio.values()):
        return {'verdict':'REACHABLE_NOT_SEPARATING','weights':{'Letter-dependent':1,'Unknown':-1}}
    return {'verdict':'INCONCLUSIVE','weights':{}}
def real_finalizer(path,control_pass=True,power_pass=True):
    rows=[json.loads(s) for s in Path(path).read_text().splitlines() if s]
    table=summarize(rows);ratio=ratios(table)
    return dict(table=table,ratios=ratio,decision=verdict(table,ratio,control_pass,power_pass))
