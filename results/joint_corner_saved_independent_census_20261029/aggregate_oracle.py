"""Separate reconstruction of cohort decisions and onset pairing."""
import math
from collections import defaultdict
from aggregate import SCALAR_TARGET,MARGINAL_TARGET,STRUCT

def run(rows):
    buckets=defaultdict(list)
    for r in rows:buckets[(r['id'],r['control'])].append(r)
    result={}
    def endpoint(data,threshold,lower=False):
        v=sorted(x for x in data if x is not None)
        if not v:return (None,None,None,None)
        n=len(v);lo=v[math.ceil(n/40)-1];hi=v[math.ceil(39*n/40)-1]
        med=v[(n-1)//2] if lower or n%2 else (v[n//2-1]+v[n//2])/2
        return med,lo,hi,lo<=threshold<=hi if threshold is not None else None
    for (name,control),rs in buckets.items():
        n=len(rs);need=(n+9)//10;floors={}
        for k in STRUCT:
            low=sum(r['hits'][k] is True for r in rs);high=n-sum(r['hits'][k] is False for r in rs)
            floors[k]=(low,high,True if low>=need else False if high<need else None)
        scalar={k:endpoint([r[k] for r in rs],target,True) for k,target in SCALAR_TARGET.items()}
        card=all(v[3] for v in scalar.values()) and all(v[2] is True for v in floors.values()) and sum(r['doubles'] for r in rs)==0
        s2=endpoint([r['S2'] for r in rs],66);e8=endpoint([r['E8'] for r in rs],.227);e8exact=endpoint([r['E8'] for r in rs],15/66)
        marginal={k:endpoint([r['marginals'][k] for r in rs],target) for k,target in MARGINAL_TARGET.items()}
        result[name+('-control' if control else '')]={'onsets':sum(r['onset'] for r in rs),'scalar':scalar,'floors':floors,'S2':s2,'E8':e8,'C6':endpoint([r['C6'] for r in rs],32.5091324),'marginals':marginal,'v3':bool(card and s2[3] and e8exact[3]),'v5':bool(card and s2[3] and e8[3] and all(v[3] for v in marginal.values()))}
    return result

def compare(summary,rows):
    other=run(rows);assert set(other)==set(summary['cells']);problems=[]
    for name,a in summary['cells'].items():
        b=other[name]
        for k in ('onsets','v3','v5'):
            if a[k]!=b[k]:problems.append([name,k,a[k],b[k]])
        for k in ('S2','E8','C6'):
            z=a[k];w=b[k]
            if [z['median'],*(z['endpoints'] or [None,None]),z['contains']]!=list(w):problems.append([name,k,z,w])
        for k,z in a['structure'].items():
            if (z['lower'],z['upper'],z['pass'])!=b['floors'][k]:problems.append([name,'floor.'+k])
        for k,z in a['scalars'].items():
            if [z['median'],*z['endpoints'],z['contains']]!=list(b['scalar'][k]):problems.append([name,'scalar.'+k])
        for k,z in a['marginals'].items():
            if [z['median'],*(z['endpoints'] or [None,None]),z['contains']]!=list(b['marginals'][k]):problems.append([name,'marginal.'+k])
    pairs=[('DP2-S0','TB3-S0'),('GX-S0','TB3-S0'),('DP2-S1','TB3-S1'),('GX-S1','TB3-S1'),('TB3-S1','TB3-S0'),('DP2-S1','DP2-S0'),('GX-S1','GX-S0')]
    lookup={(r['trial'],r['id']):r['onset'] for r in rows if not r['control']}
    trials=sorted({r['trial'] for r in rows})
    for alt,ref in pairs:
        counts=[sum((bool(lookup[t,ref]),bool(lookup[t,alt]))==state for t in trials) for state in ((False,False),(True,False),(False,True),(True,True))]
        if counts!=summary['paired'][alt+'_vs_'+ref]:problems.append([alt,ref,'paired'])
    return problems
