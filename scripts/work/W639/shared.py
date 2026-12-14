"""Necessary bank-size conditions on shared initial/final qualification."""
from prepare639 import D,O,prior
import csv, json, itertools, random, time
from collections import defaultdict

def source():
    _,a=prior.eyes()
    b=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            if int(x['index'])>=2:b[x['message']].append(int(x['value']))
    return a,list(b.values())

def neighborhoods(panels,reverse):
    sets=[set() for _ in range(83)]
    for p in panels:
        x=p[::-1] if reverse else p
        for a,b in zip(x,x[1:]):sets[b].add(a)
    return sets

def direct(b,reverse):
    keys=sorted(set(itertools.chain(*b)))
    return [{keys.index(p[i+reverse]) for p in b for i,z in enumerate(p)
             if z==k and 0<=i+reverse<len(p)} for k in keys]

def unions(sets,limit):
    masks=[sum(1<<j for j in c|{i}) for i,c in enumerate(sets)]
    n=len(masks)
    ans=defaultdict(int)
    def visit(i,x,k):
        for j in range(i,n):
            y=x|masks[j]
            m=bin(y).count('1')
            if m<=limit:
                ans[k+1,m]+=1
                visit(j+1,y,k+1)
    visit(0,0,0)
    return ans

def check(sets,limit):
    ans=defaultdict(int)
    q=[(len(sets),set(),0)]
    while q:
        i,t,k=q.pop()
        for j in range(i-1,-1,-1):
            u=t.union(sets[j],{j})
            if len(u)<=limit:
                ans[k+1,len(u)]+=1
                q.append((j,u,k+1))
    return ans

def packing(hist,n,limit):
    items={k:min(m for l,m in hist if l==k and m<=limit) for k,m in hist if m<=limit}
    dp=[0]
    for i in range(1,n+1):
        dp.append(max([dp[-1]]+[dp[i-m]+k for k,m in items.items() if m<=i]))
    costs=[0]
    for i in range(1,n+1):
        costs.append(min([n+1]+[costs[i-k]+m for k,m in items.items() if k<=i]))
    assert dp[-1]==max(i for i,m in enumerate(costs) if m<=n)
    return items,dp[-1]

def closure(sets):
    n=len(sets)
    low=n
    for anchor in range(n):
        for x in range(n):
            if x==anchor:continue
            bank={x,anchor}
            while True:
                u=bank.union(*(sets[y] for y in bank-{anchor}))
                if u==bank:break
                bank=u
            # Nodes reachable from x in the backward graph with the
            # anchor removed, plus that anchor.
            seen={x,anchor}
            stack=[x]
            while stack:
                y=stack.pop()
                for z in sets[y]-seen:
                    seen.add(z)
                    stack.append(z)
            assert seen==bank
            low=min(low,len(bank))
    return low

def tiny():
    rng=random.Random(63904)
    for rep in range(250):
        n=rng.randrange(2,10)
        sets=[{j for j in range(n) if rng.random()<.3} for i in range(n)]
        limit=rng.randint(1,n)
        d=defaultdict(int)
        for mask in range(1,1<<n):
            q={i for i in range(n) if mask>>i&1}
            size=len(q.union(*(sets[i] for i in q)))
            if size<=limit:d[len(q),size]+=1
        assert d==unions(sets,limit)==check(sets,limit)
        assert closure(sets)==min(len(q) for mask in range(1,1<<n)
            for q in [{i for i in range(n) if mask>>i&1}]
            if len(q)>1 and sum(not sets[i]<=q for i in q)<=1)
        packing(d,n,limit)
    for direction in (0,1):
        for L in range(3,10):
            for groups in range(1,L+1):
                # Full exposures, no consecutive equal preflags.
                # All ordered unequal bigrams appear as separate words.
                texts=[[(w[direction]%groups,c) for c in w] for w in itertools.permutations(range(L),2)]
                chart=sorted(set(itertools.chain(*texts)))
                wires=[[chart.index(x) for x in t] for t in texts]
                sets=neighborhoods(wires,direction)[:len(chart)]
                # Known bank witnesses suffice to establish a lower bound
                # on the permissive packing, even for sparse larger graphs.
                hist=defaultdict(int)
                for g in range(groups):
                    interior={i for i,(b,c) in enumerate(chart) if b==g and c%groups!=g}
                    if interior:
                        closed=interior.union(*(sets[i] for i in interior))
                        assert len(closed)<=L and all(chart[j][0]==g for j in closed)
                        hist[len(interior),len(closed)]+=1
                assert len(chart)<=L+packing(hist,len(chart),L)[1]
                if L<=6:
                    full=unions(sets,L)
                    assert all(full[u]>=v for u,v in hist.items())
                    assert len(chart)<=L+packing(full,len(chart),L)[1]
                if groups==L:assert closure(sets)<=L

def main():
    start=time.perf_counter()
    tiny()
    x,y=source()
    table={}
    for direction in [0,1]:
        sets=neighborhoods(x,direction)
        alt=direct(y,1 if direction else -1)
        assert sets==alt and all(i not in a for i,a in enumerate(sets))
        if not direction:assert min(map(len,sets))>=2
        hist=unions(sets,29)
        assert hist==check(alt,29)
        table['IF'[direction]]=dict(
            minimum_degree=min(map(len,sets)),closure=closure(sets),
            counts={f'{k},{m}':v for (k,m),v in sorted(hist.items())},
            bound={l:packing(hist,83,l) for l in [20,28,29]})
        print(table['IF'[direction]])
    table['seconds']=time.perf_counter()-start
    (O/'shared.json').write_text(json.dumps(table,indent=2)+'\n')
if __name__=='__main__':main()
