"""Common-order minimum nontext count by two representations of ragged columns."""
from collections import defaultdict
from joint import *
from itertools import combinations
from functools import lru_cache


def physical(wires,keys,valid):
    m=len(keys)
    intervals=[]
    for w in wires:
        q,r=divmod(len(w),m)
        costs={}
        for i,(_,l) in enumerate(keys):
            pref=[0]
            for x in w:
                pref.append(pref[-1]+(valid[(x-l)%83]=='0'))
            for y in range(min(i,r)+1):
                s=i*q+y
                for extra in range(2):
                    if s+q+extra<=len(w):
                        costs[i,y,extra]=pref[s+q+extra]-pref[s]
        intervals.append((r,(1<<r)-1,costs))

    @lru_cache(None)
    def recurse(mask,mincol):
        i=bin(mask).count('1')
        if i==m:
            return 0
        nxt=i+1<m and keys[i][0]==keys[i+1][0]
        tall=[bin(mask&rm).count('1') for _,rm,_ in intervals]
        low=10**6
        for c in range(mincol,m):
            if (mask>>c)&1:
                continue
            cost=sum(t[i,y,c<r] for (r,rm,t),y in zip(intervals,tall))
            low=min(low,cost+recurse(mask|(1<<c),c+1 if nxt else 0))
        return low

    ans=recurse(0,0)
    recurse.cache_clear()
    return ans


def prefixes(wires,keys,valid):
    # S is the set of emission slots assigned to the first r physical columns.
    # Within ties these must be initial segments. Any nested chain of ideals
    # can be realized by sorting each set difference by emission index.
    m=len(keys)
    rows=defaultdict(list)
    for w in wires:
        rows[len(w)%m].append(w)
    dp={0:0}
    last=0
    for r,pack in sorted(rows.items()):
        layer={}
        for selected in combinations(range(m),r):
            mask=sum(1<<j for j in selected)
            if any(j and keys[j-1][0]==keys[j][0] and j-1 not in selected for j in selected):
                continue
            previous=min(dp[v] for part in combinations(selected,last)
                         for v in [sum(1<<j for j in part)] if v in dp)
            z=0
            for w in pack:
                pos=0
                for j,(_,l) in enumerate(keys):
                    h=len(w)//m+int(j in selected)
                    for x in w[pos:pos+h]:
                        z+=valid[(x-l)%83]=='0'
                    pos+=h
                assert pos==len(w)
            layer[mask]=previous+z
        dp,last=layer,r
    return min(dp.values())


def tiny():
    for i in range(24):
        g=rng('min',i)
        m=4+i%3
        entries=list(zip((S if i%2 else L)[:m],L[:m]))
        w=[[g.randrange(83) for _ in range(g.randrange(10,21))] for j in range(4)]
        v=alphabet(i%3==0)
        def brute(seq):
            count=0
            for row in w:
                src=iter(row)
                for j in sorted(range(m),key=lambda j:seq[j][0]):
                    for _ in range(j,len(row),m):
                        count+=v[(next(src)-seq[j][1])%83]=='0'
            return count
        best=min(map(brute,permutations(entries)))
        assert physical(w,sorted(entries),v)==prefixes(w,sorted(entries),v)==best


if __name__=='__main__':
    before=time.monotonic()
    tiny()
    report={}
    for punct in (False,True):
        for v in (L,S):
            keys=sorted(zip(v,L))
            wires=labels()
            valid=alphabet(punct)
            ans=physical(wires,keys,valid)
            assert ans==prefixes(wires,keys,valid)
            tag=('P' if punct else 'L')+('l' if v==L else 's')
            printed=sum(valid[x]=='0' for w in wires for x in other(w,('len' if v==L else 'sum',1,0)))
            solo=[prefixes([w],keys,valid) for w in wires]
            assert sum(solo)<=ans<=printed
            report[tag]=dict(shared=ans,solo=solo,printed=printed)
            print(tag,ans,solo,sum(solo),printed,time.monotonic()-before)
    report['seconds']=time.monotonic()-before
    (OUT/'shared.json').write_text(json.dumps(report)+'\n')
