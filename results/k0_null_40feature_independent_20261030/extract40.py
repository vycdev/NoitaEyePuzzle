"""Independent implementation of the step 320 THEORY 40-feature subset."""
from collections import Counter, defaultdict
from itertools import combinations
from bisect import bisect_left

NAMES=([f'P.lagbin_{i:02}' for i in range(15)]+[f'P.autocorr_{i:02}' for i in range(1,9)]+[f'T.pooled_cat{i}' for i in range(5)]+[f'S.recurrence_bin{i}' for i in range(8)]+['S.context3_opportunities','S.context3_consistent_pairs','S.context3_consistency','S.context3_has_opportunity'])
MASK=[24,24,24,5,9,5,20,20,20]
def extract(S):
    assert len(S)==9
    hits=[0]*15; opp=[0]*15; trans=[[0]*4 for _ in range(8)]
    for a,b in combinations(S,2):
        end=min(len(a),len(b)); d=next((i for i in range(end) if a[i]!=b[i]),end)
        r=[int(a[i]==b[i]) for i in range(d+1,end)]
        for i,x in enumerate(r):
            j=bisect_left([1,2,3,4,5,6,7,8,16,24,32,48,64,96],i+1);opp[j]+=1;hits[j]+=x
        for lag in range(1,9):
            for i in range(len(r)-lag):trans[lag-1][2*r[i]+r[i+lag]]+=1
    out=[h/n if n else 0. for h,n in zip(hits,opp)]
    for n00,n01,n10,n11 in trans:out.append((n11+.5)/(n10+n11+1)-(n01+.5)/(n00+n01+1))
    cats=[0]*5
    for ii,jj,kk in [(0,1,2),(6,7,8)]:
        a,b,c=S[ii],S[jj],S[kk];end=min(map(len,(a,b,c)))
        d=next((i for i in range(end) if not a[i]==b[i]==c[i]),end)
        for i in range(d+1,end):
            x,y,z=a[i],b[i],c[i]
            cat=4 if x==y==z else 1 if x==y else 2 if x==z else 3 if y==z else 0
            cats[cat]+=1
    out += [x/sum(cats) if sum(cats) else 0. for x in cats]
    gaps=[0]*8;op=co=0
    for s,mask in zip(S,MASK):
        s=s[mask:]; last={}; contexts=defaultdict(list)
        for i,x in enumerate(s):
            if x in last:gaps[bisect_left([1,2,3,4,8,16,32],i-last[x])]+=1
            last[x]=i
        for i in range(len(s)-3):contexts[tuple(s[i:i+3])].append(s[i+3])
        for values in contexts.values():
            n=len(values);op+=n*(n-1)//2
            co+=sum(v*(v-1)//2 for v in Counter(values).values())
    out += [x/sum(gaps) if sum(gaps) else 0. for x in gaps]
    out += [op,co,co/op if op else 0.,int(op>0)]
    assert len(out)==40
    return dict(zip(NAMES,out))
