"""Ordered subsequences, two independent decision procedures."""
from collections import Counter
from itertools import combinations
import json,time
import screen,replay

def lcs(a,b):
    v=[0]*(len(b)+1)
    for x in a:
        u=[0]
        for j,y in enumerate(b):
            u.append(v[j]+1 if x==y else max(u[-1],v[j+1]))
        v=u
    return v[-1]

def chain(w,g):
    # (first index,second index) chains with the first second-leg cell fixed.
    pairs=[(i,j) for i,j in combinations(range(len(w)),2) if w[i]==w[j] and j-i>g]
    best=0
    for start in {j for i,j in pairs}:
        dp={}
        for i,j in pairs:
            if i>=start-g or j<start:
                continue
            dp[i,j]=1+max((v for (u,z),v in dp.items() if u<i and z<j),default=0)
            best=max(best,dp[i,j])
    return best

def maximum(w,g):
    v=max(lcs(w[:i],w[i+g:]) for i in range(len(w)-g+1))
    assert v==chain(w,g)
    return v

def tuples(w,t,relax=False):
    # Enumeration ordered by multiplicity, then first appearance.
    fixed={-1:-1,len(t):len(w)}
    groups=[[i for i,x in enumerate(t) if x==c] for c,_ in Counter(t).most_common()]
    by={x:[i for i,c in enumerate(w) if c==x] for x in set(w)}
    def go(z,used):
        if z==len(groups) or (relax and len(groups[z])==1):
            return [fixed.get(i) for i in range(len(t))]
        idx=groups[z]
        intervals=[]
        for i in idx:
            lo=max(j for j in fixed if j<i)
            hi=min(j for j in fixed if j>i)
            intervals.append((fixed[lo]+i-lo,fixed[hi]+i-hi))
        for x,pos in by.items():
            if (not relax and x in used) or len(pos)<len(idx):
                continue
            for pick in combinations(pos,len(idx)):
                if any(not l<=p<=h for p,(l,h) in zip(pick,intervals)):
                    continue
                if any(v-u<j-i for i,j,u,v in zip(idx,idx[1:],pick,pick[1:])):
                    continue
                fixed.update(zip(idx,pick))
                hit=go(z+1,used|{x})
                if hit is not None:
                    return hit
                for i in idx:
                    del fixed[i]
        return None
    return go(0,set())

def left(w,t,relax=False):
    # At every step check that all still-required copies can fit.
    counts=[Counter(w[i:]) for i in range(len(w)+1)]
    need=[Counter(t[i:]) for i in range(len(t)+1)]
    prior=[t.find(c) for c in t]
    def walk(pick,start):
        i=len(pick)
        if i==len(t):
            return pick
        if relax and t.count(t[i])==1:
            return walk(pick+[start],start+1)
        for j in range(start,len(w)-len(t)+i+1):
            if counts[j][w[j]]<need[i][t[i]]:
                continue
            if prior[i]<i:
                if w[j]!=w[pick[prior[i]]]:
                    continue
            elif not relax and any(w[u]==w[j] for u in pick):
                continue
            # Earliest possible future completion of already seen
            # types. Treat all unbound types as unconstrained fillers.
            pending=pick+[j]
            k=j+1
            for h in range(i+1,len(t)):
                if prior[h]<=i:
                    try:
                        k=w.index(w[pending[prior[h]]],k)
                    except ValueError:
                        break
                if k+len(t)-h>len(w):
                    break
                k+=1
            else:
                hit=walk(pending,j+1)
                if hit is not None:
                    return hit
            if prior[i]<i:
                # Any later occurrence of this rank leaves less room.
                break
        return None
    return walk([],0)

def verify(w,t,p,relax):
    assert len(p)==len(t)
    for i,j in combinations(range(len(t)),2):
        if p[i] is None or p[j] is None:
            assert relax and t.count(t[i] if p[i] is None else t[j])==1
            continue
        assert p[j]-p[i]>=j-i
        if t[i]==t[j]:
            assert w[p[i]]==w[p[j]]
        elif not relax:
            assert w[p[i]]!=w[p[j]]

def check(w,mode,cut,relax):
    t=screen.tokens(screen.MODES[mode])[cut:]
    s=replay.phrases(screen.MID)[mode][cut:]
    a=tuples(w,t,relax)
    b=left(w,s,relax) if relax or left(w,s,True) is not None else None
    assert (a is None)==(b is None)
    if a is not None:
        for p in (a,b):
            verify(w,t,p,relax)
        return [v+1 if v is not None else None for v in a]

def main():
    start=time.monotonic()
    report={}
    for m,s in enumerate(replay.phrases(screen.MID)):
        for cut in (0,8):
            w=sum(([v,35+i] for i,v in enumerate(replay.sig(s[cut:]))),[])
            for relax in (True,False):
                assert check(w,m,cut,relax)
                bad=w.copy()
                bad[-2]=81
                assert not check(bad,m,cut,relax)
            if cut==0:
                assert maximum(w,14)>=7
    for k,b in screen.load()[0].items():
        w=b[1:]
        d=report[k]={'gap0':maximum(w,0),'gap14':maximum(w,14)}
        for m in range(2):
            for cut in (0,8):
                for relax in (True,False):
                    d[f'{screen.MODES[m]}_{cut}_{relax}']=check(w,m,cut,relax)
        print(k,d,flush=True)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (screen.OUT/'skips.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
