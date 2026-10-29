#!/usr/bin/env python3
"""Frozen specification-first pairwise oracle, independent of historical code."""
import hashlib, json, itertools
from fractions import Fraction
from pathlib import Path
import numpy as np
P=Path(__file__).parent

def direct(a,b):
    n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),None)
    if d is None or d==0: return None
    opp=[int(d+k<n) for k in range(1,65)]
    hits=[int(d+k<n and a[d+k]==b[d+k]) for k in range(1,65)]
    return d,opp,hits

def vector(a,b):
    n=min(len(a),len(b)); aa=np.array(list(a[:n])); bb=np.array(list(b[:n])); diff=np.flatnonzero(aa!=bb)
    if not len(diff) or diff[0]==0: return None
    d=int(diff[0]); ix=d+np.arange(1,65); valid=ix<n
    hits=np.zeros(64,dtype=int); hits[valid]=(aa[ix[valid]]==bb[ix[valid]])
    return d,valid.astype(int).tolist(),hits.tolist()

def pair(length, returns):
    a=['a','b']+['x']*(length-2); b=['a','c']+['y']*(length-2)
    for k in returns: a[1+k]=b[1+k]='z'
    return ''.join(a),''.join(b)

def fraction(a,b): return None if not b else str(Fraction(a,b))

def metrics(pairs):
    valid=[direct(*p) for p in pairs]; valid=[x for x in valid if x is not None]
    opp=[sum(x[1][i] for x in valid) for i in range(64)]; hits=[sum(x[2][i] for x in valid) for i in range(64)]
    first=[next((i+1 for i,v in enumerate(x[2][:32]) if v),None) for x in valid]
    n32=sum(x is not None for x in first); n8=sum(x is not None and x<=8 for x in first)
    return {'eligible_pairs':len(valid),'opportunities':opp,'returns':hits,'S2':sum(hits[:32]),'E8':fraction(sum(hits[:8]),sum(hits[:32])),'P8':fraction(n8,n32),'P8_numerator':n8,'P8_denominator':n32}

# Hand-defined contracts, not derived from any implementation.
cases=[('no_common_opening',('abc','xbc'),None,[],0),('identical',('abc','abc'),None,[],0),('final_mismatch',('abc','abx'),2,[],0),('no_returns',pair(66,[]),1,[],64)]
for k in [1,4,5,8,9,16,17,32,33,64]: cases.append((f'return_{k}',pair(66,[k]),1,[k],64))
cases += [('several',pair(66,[1,5,9,33]),1,[1,5,9,33],64),('beyond32',pair(66,[33,64]),1,[33,64],64),('truncated', (pair(12,[1,4,9])[0],pair(12,[1,4,9])[1][:8]),1,[1,4],6)]
records=[]
for name,p,d,ret,nopp in cases:
    x=direct(*p); y=vector(*p); assert x==y,(name,x,y)
    if d is None: assert x is None
    else: assert x[0]==d and sum(x[1])==nopp and [i+1 for i,v in enumerate(x[2]) if v]==ret
    m=metrics([p]); s2=len([k for k in ret if k<=32]); early=len([k for k in ret if k<=8]); first=min(ret) if ret else None
    assert m['S2']==s2 and m['E8']==fraction(early,s2)
    assert m['P8']==(None if first is None or first>32 else str(int(first<=8)))
    records.append({'name':name,'body_a':p[0],'body_b':p[1],'expected_d':d,'expected_opportunity_count':nopp,'expected_return_lags':ret,'expected_S2':s2,'expected_E8':fraction(early,s2),'expected_P8':m['P8']})
# Pair aggregation fixtures: a zero-return pair is eligible but contributes no denominator.
a=pair(66,[1]); b=pair(66,[]); mixed=metrics([a,b]); assert mixed['eligible_pairs']==2 and mixed['S2']==1 and mixed['E8']=='1' and mixed['P8']=='1'
# Explicit three-body construction: pair AB returns at 1, AC at 9, BC at 1,9.
# All fork at 1, with per-lag equality partitions chosen independently.
bodies=['ab'+'xx'+'x'*6+'x'+'x'*55,'ac'+'xy'+'y'*6+'y'+'y'*55,'ad'+'yy'+'y'*6+'x'+'y'*55]
# Hand check: AB lag1; BC lag2..8 and 10..64; AC lag9. This deliberately
# makes pooled E8 = 8/32, while mean pair E8=(1+0+7/30)/3=37/90 and P8=2/3.
ps=list(itertools.combinations(bodies,2)); mm=metrics(ps)
assert mm['S2']==32 and mm['E8']=='1/4' and mm['P8']=='2/3',mm
means=[metrics([p])['E8'] for p in ps]; assert sum(Fraction(x) for x in means)/3==Fraction(37,90),means
out={'contract':{'d':'first mismatch in common prefix; eligible iff 0 < d < min length','lags':'d+k, k=1..64, divergence excluded; opportunity only within both bodies','S2':'sum return counts lags 1..32','E8':'pooled return counts lags 1..8 / S2, undefined if S2=0','P8':'pairs first returning by lag 8 / pairs first returning by lag 32, undefined if denominator zero','median_onset':'median of first-return lags among pairs returning by 32; even n arithmetic mean; undefined if none','pair_count':'unordered body pairs; count eligible pairs separately from pairs returning by 32','translations':'historical names must map explicitly to these quantities; no implicit padding'},'fixtures':records,'undefined_plus_returning':mixed,'multi_body':{'bodies':bodies,'expected_S2':32,'expected_E8':'1/4','expected_mean_pair_E8':'37/90','expected_P8':'2/3','metrics':mm}}
(P/'FIXTURE_EXPECTATIONS.json').write_text(json.dumps(out,indent=2)+'\n')
print('oracle fixtures pass',len(records),'multi',means)
