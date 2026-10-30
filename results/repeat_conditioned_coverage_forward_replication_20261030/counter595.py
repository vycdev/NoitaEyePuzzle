from itertools import combinations
from collections import defaultdict

def signature(w):
    labels={}
    return tuple(labels.setdefault(x,len(labels)) for x in w)

def direct(a,b):
    for i in range(len(a)):
        for j in range(i):
            if (a[i]==a[j]) != (b[i]==b[j]): return False
    return True

def count(b,L,cuts=None,protected=None,slow=False):
    cuts=cuts or {}; protected=protected or [0]*len(b)
    raw=[set() for _ in b]; cond=[set() for _ in b]; matches=eligible=0
    strata={k:[0,0] for k in ('3-4','5-7','8+')}
    def group(r): return '3-4' if r<5 else '5-7' if r<8 else '8+'
    windows=[[(p,x[p:p+L],L-len(set(x[p:p+L]))) for p in range(len(x)-L+1)] for x in b]
    for i,j in combinations(range(len(b)),2):
        cut=cuts.get((i,j),0); a=[x for x in windows[i] if x[0]>=cut]; c=[x for x in windows[j] if x[0]>=cut]
        ea=[x for x in a if x[2]>=3]; ec=[x for x in c if x[2]>=3]
        eligible+=len(ea)*len(ec)
        for _,_,r in ea: strata[group(r)][1]+=len(ec)
        index=defaultdict(list)
        if not slow:
            for q,y,r in c:index[signature(y)].append((q,y,r))
        for p,x,r in a:
            candidates=c if slow else index.get(signature(x),[])
            for q,y,s in candidates:
                if slow and not direct(x,y):continue
                raw[i].update(range(p,p+L));raw[j].update(range(q,q+L))
                if r>=3 and s>=3:
                    matches+=1;strata[group(r)][0]+=1
                    cond[i].update(range(p,p+L));cond[j].update(range(q,q+L))
    den=sum(len(x)-protected[i] for i,x in enumerate(b))
    return {'conditioned_positions':sum(sum(p>=protected[i] for p in v) for i,v in enumerate(cond)), 'raw_positions':sum(sum(p>=protected[i] for p in v) for i,v in enumerate(raw)), 'denominator':den,'match_pairs':matches,'eligible_pairs':eligible,'match_rate':matches/eligible if eligible else None,'strata':strata,'eligible_windows_by_body':[sum(r>=3 for _,_,r in x) for x in windows], 'unions':[sorted(x) for x in cond], 'raw_unions':[sorted(x) for x in raw]}
