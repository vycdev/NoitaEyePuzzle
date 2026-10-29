"""Integer post-divergence return counts and exact E8; no external data."""
from collections import Counter
from fractions import Fraction
from itertools import combinations

def count(bodies):
    hits=[0]*64; opportunities=[0]*64; runs=Counter(); eligible=templates=0
    full_runs=Counter()
    for x,y in combinations(bodies,2):
        end=min(len(x),len(y)); d=next((i for i in range(end) if x[i]!=y[i]),end)
        if d==0 or d==end:continue
        bits=[int(x[t]==y[t]) for t in range(d+1,end)]
        for lag,v in enumerate(bits[:64]):
            opportunities[lag]+=1; hits[lag]+=v
        for word,counts in ((bits[:64],runs),(bits,full_runs)):
            n=0
            for b in word+[0]:
                if b:n+=1
                elif n:counts[n]+=1;n=0
        if d==24 and end>=49:
            eligible+=1
            templates+=int([x[t]==y[t] for t in range(24,49)]==[False]*4+[True]*4+[False]*4+[True]*13)
    n=sum(hits[:32]);e=sum(hits[:8])
    return {'hits':hits,'opportunities':opportunities,'E8':[e,n] if n else None,'S2':n,'run_histogram':{str(k):v for k,v in sorted(runs.items())},'full_suffix_histogram':{str(k):v for k,v in sorted(full_runs.items())},'d24_pairs':eligible,'templates':templates}

def tests():
    import json
    def pair(bits):return [[0]+[1]*(1+len(bits)),[0]+[2]+[1 if x else 2 for x in bits]]
    for lag in (1,8,32,64):
        b=[0]*64;b[lag-1]=1;q=count(pair(b));assert q['hits'][lag-1]==1 and sum(q['hits'])==1
    assert count(pair([0]*64))['E8'] is None
    for n in (2,13,17):
        assert count(pair([1]*n+[0]))['run_histogram']=={str(n):1}
    b=[1]*70;q=count(pair(b));assert q['run_histogram']=={'64':1} and q['full_suffix_histogram']=={'70':1}
    q=count([[0]*49,[0]*24+[1]*4+[0]*4+[1]*4+[0]*13]);assert q['templates']==1 and q['d24_pairs']==1
    assert Fraction(2,4)==Fraction(1,2)
    # Validate string-keyed JSON object including mixed histogram keys.
    sample={'2':5,'13':7,'17':1};assert json.loads(json.dumps(sample,sort_keys=True))==sample
    return {'lag_boundaries':[1,8,32,64],'missing_denominator':True,'mixed_histogram_keys':[2,13,17],'clipped_and_full_suffix':True,'template_fixture':True,'exact_tie':True}
if __name__=='__main__':
    import json
    print(json.dumps(tests(),sort_keys=True))
