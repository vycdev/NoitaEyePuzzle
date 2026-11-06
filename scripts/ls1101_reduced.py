"""Reduced puzzle encoder and complete 10,800-key law, copied read-only lineage."""
from ls1101_common import *
def layouts(n=5,a=2):
    out=[]
    for r in itertools.permutations(range(n),a):
        if any((p+1)%n in r for p in r):continue
        if sum((r[(j+1)%a]-r[j])%n for j in range(a))!=n:continue
        X=sorted(r);Y=sorted(set(range(n))-set(r))
        for ys in itertools.product(list(itertools.combinations(Y,2)),repeat=a):
            maps=[]
            for pair in ys:
                mm=list(range(n));x,y=X;mm[x]=y;mm[y]=x;x,y=pair;mm[x]=y;mm[y]=x
                maps+=mm
            out.append((list(r),maps))
    return out
def codec(D,r,T,source=None,cipher=None):
    out=[];n=len(D);a=len(r)
    for tape in source if source is not None else cipher:
        deck=list(D);row=[]
        for t,x in enumerate(tape):
            if source is None:
                q=deck.index(x)
                if q not in r:return None
                v=(r.index(q)-sum(z+1 for z in row[-3:]))%a;row.append(v)
            else:
                v=x;row.append(deck[r[(v+sum(z+1 for z in tape[max(0,t-3):t]))%a]])
            deck=deck[1:]+deck[:1]
            if t>=3:
                driver=tape[t-3] if source is not None else row[t-3]
                old=deck[:];deck=[old[T[driver*n+q]] for q in range(n)]
        out.append(row)
    return out
