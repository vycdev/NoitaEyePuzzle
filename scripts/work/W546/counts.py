"""Public schedule identifiability. Does not read ciphertext."""
from fractions import Fraction
from itertools import product
import json
from time import perf_counter
from trial import OUT, LABEL, WORDS, A, stream, MENU, LENGTHS

N = max(LENGTHS)-1
RANKS = [[A.index(c) for c in w] for w in WORDS]


def trace(a,b):
    # Explicit integer clock merge, one cycle only.
    i=j=1
    v=[]
    while i+j<=a+b+1:
        if i*b<=j*a:
            v.append(0)
            i+=1
        else:
            v.append(1)
            j+=1
    return v


def interval(path):
    i=j=0
    lo,hi = Fraction(0),None
    for s in path:
        q = Fraction(i+1,j+1)
        if s==0:
            lo=max(lo,q)
            i+=1
        else:
            hi=q if hi is None else min(hi,q)
            j+=1
    return lo,hi


def offsets(path,a,b,rev,swap,n):
    if rev:
        path=path[::-1]
    result=[]
    c=[0,0]
    for t in range(n):
        i=path[t%len(path)]
        count=(a,b)[i]
        word=RANKS[i^swap]
        page=count-c[i]%count if rev else 1+c[i]%count
        result.append((page+word[c[i]%len(word)])%83)
        c[i]+=1
    return result


def all_traces(target,swap,sign):
    # Ignore all ratio constraints so singleton implies a unique source trace.
    counts={(0,0):1}
    sizes=[]
    for z in target:
        new={}
        for pair,n in counts.items():
            for i in [0,1]:
                r=pair[i]
                word=RANKS[i^swap]
                if sign*(r+1+word[r%len(word)])%83==z:
                    nxt=(pair[0]+(1-i),pair[1]+i)
                    new[nxt]=new.get(nxt,0)+n
        counts=new
        sizes.append(sum(counts.values()))
    return dict(complete=sizes[-1],peak=max(sizes),nonempty=sum(x>0 for x in sizes))


def main():
    start=perf_counter()
    path=trace(81,146)
    ref = [[v%83 for v in stream(m,454)] for m in MENU]
    for j,(r,s,d) in enumerate(MENU):
        assert ref[j]==[d*v%83 for v in offsets(path,81,146,r,s,454)]
    branches={LABEL[k]:all_traces(ref[0][:N],s,d) for k,(r,s,d) in enumerate(MENU) if not r}
    ranges={n:interval(path[:n]) for n in range(min(LENGTHS)-1,N+1)}
    lo,hi=ranges[N]
    matches={k:{label:[] for label in LABEL} for k in ('FM+','RM+')}
    hardest=-1
    competitors=[]
    fractions = {c:[Fraction(j,c) for j in range(1,c+1)] for c in range(1,227)}
    for total in range(2,228):
        for a in range(1,total):
            b=total-a
            p=trace(a,b)
            q=[s for _,s in sorted([(v,0) for v in fractions[a]]+[(v,1) for v in fractions[b]])]
            assert p==q
            if total>=N:
                assert (p[:N]==path[:N])==(lo<=Fraction(a,b)<hi)
            for rev,swap in product((False,True),repeat=2):
                v=offsets(p,a,b,rev,swap,N if rev or swap else 454)
                if not rev and not swap and (a,b)!=(81,146):
                    diff=next((j for j,(x,y) in enumerate(zip(v,ref[0])) if x!=y),454)
                    if diff>hardest:
                        hardest=diff
                        competitors=[]
                    if diff==hardest:
                        competitors.append((a,b))
                for label in matches:
                    target=ref[LABEL.index(label)]
                    for d in (1,-1):
                        if d*v[0]%83!=target[0]:
                            continue
                        if all(d*x%83==y for x,y in zip(v[:N],target)):
                            matches[label][LABEL[MENU.index((rev,swap,d))]].append((a,b))
    # A direct replay beyond the finite domain for simultaneous aliases.
    for scale in [84,167]:
        a,b=81*scale,146*scale
        for j,(r,s,d) in enumerate(MENU):
            assert [d*v%83 for v in offsets(trace(a,b),a,b,r,s,N)]==ref[j][:N]
    assert ref[4][:2]==[(146+RANKS[1][0])%83,(81+RANKS[0][0])%83]
    data=dict(intervals={n:list(map(str,bounds)) for n,bounds in ranges.items()},
        aliases=matches,branches=branches,last_equal_length=hardest,last_pairs=competitors,
        reverse_first_two=ref[4][:2])
    (OUT/'counts.json').write_text(json.dumps(data,indent=2)+'\n')
    print(branches,matches,hardest,competitors,ref[4][:2],perf_counter()-start)
    print([(n,str(l),str(h)) for n,(l,h) in ranges.items() if ranges.get(n-1)!=(l,h)])


if __name__=='__main__':
    main()
