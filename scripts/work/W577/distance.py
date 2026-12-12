"""Minimum fixed-position erasures for consistency. Return costs alone."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
import json
from time import perf_counter
from scan import OUT,WORDS,MODES,CELLS,plant,spans,tokens,rng
from replay import raw,spelling,replay


def cover(t,x,rule=0):
    adj = [0]*len(t)
    for i,j in combinations(range(len(t)),2):
        a,b = t[i]==t[j],x[i]==x[j]
        if a!=b and (not rule or a==(rule==1)):
            adj[i] |= 1<<j
            adj[j] |= 1<<i
    @lru_cache(None)
    def cost(mask):
        # Omit v or retain v and omit all of its remaining neighbors.
        best = 0
        for i,edges in enumerate(adj):
            if (mask>>i)&1:
                k = bin(mask&edges).count('1')
                if k>best:
                    best,v = k,i
        if not best:
            return 0
        rest = mask^(1<<v)
        return min(1+cost(rest),best+cost(rest&~adj[v]))
    return cost((1<<len(t))-1)


def intersect(t,x):
    # Independent DP. Each surviving class can meet at most one class
    # on the opposite side. Never name letters or recover a chart.
    rows = defaultdict(Counter)
    cols = defaultdict(Counter)
    for a,b in zip(t,x):
        rows[a][b] += 1
        cols[b][a] += 1
    rloss = len(x)-sum(max(v.values()) for v in rows.values())
    closs = len(x)-sum(max(v.values()) for v in cols.values())
    conflicts = {b:1<<j for j,b in enumerate(cols) if len(cols[b])>1}
    dp = {0:0}
    for v in rows.values():
        new = {}
        for used,total in dp.items():
            new[used] = max(new.get(used,0),total)
            for b,n in v.items():
                bit = conflicts.get(b,0)
                if not bit&used:
                    new[used|bit] = max(new.get(used|bit,0),total+n)
        dp = new
    return len(x)-max(dp.values()),rloss,closs


def check(t,x):
    costs = tuple(cover(t,x,k) for k in range(3))
    assert costs==intersect(t,x)
    return costs


def tiny():
    gen = rng('tiny',0)
    for n in range(1,11):
        for r in range(50):
            t,x = [[gen.randrange(4) for _ in range(n)] for _ in range(2)]
            best = [n]*3
            for mask in range(1<<n):
                retained = [i for i in range(n) if mask>>i&1]
                fails = {(t[i]==t[j],x[i]==x[j]) for i,j in combinations(retained,2)}
                a,b = (True,False) in fails,(False,True) in fails
                for k,err in enumerate([a or b,a,b]):
                    if not err:
                        best[k] = min(best[k],n-len(retained))
            assert tuple(best)==check(t,x)


def stats(rows):
    out = []
    for k in range(3):
        hist = Counter(sum(c[k] for c in costs) for key,costs in rows)
        worst = Counter(max(c[k] for c in costs) for key,costs in rows)
        first = next([key,costs] for key,costs in rows if sum(c[k] for c in costs)==min(hist))
        out.append(dict(hist=hist,best=min(hist),ties=hist[min(hist)],first=first,
                        minimax=min(worst),minimax_ties=worst[min(worst)]))
    return out


def main():
    start = perf_counter()
    y = raw()
    tiny()
    for r in range(24):
        key,p,b,_ = plant(y,r)
        for packet,loss in [(p,0),(b,1)]:
            assert sum(check(t,packet[j][i:i+len(t)])[0] for j,i,t in spans(key))==loss
    D = {}
    singles = defaultdict(list)
    for m,s in MODES:
        t = tokens(WORDS,m,s)
        u = spelling(WORDS,m,s)
        for j,x in enumerate(y):
            for i in range(1,len(x)-len(t)+1):
                z = x[i:i+len(t)]
                costs = check(t,z)
                assert costs == intersect(u,z)
                D[m,s,j,i] = costs
                singles[f'{m}{s}'].append(((m,s,j,i),[costs]))
    groups = defaultdict(list)
    for m,a,b,g in CELLS:
        for j,x in enumerate(y):
            end = len(x)-22-3*a
            if g<2:
                trials = [(i,j,i+22+3*a+g) for i in range(1,end-22-3*b-g+1)]
            else:
                trials = [(end,j+1,1)] if j<8 else []
                if j%2==0 and j<8:
                    trials.append((end,j+2,1))
            for i,h,k in trials:
                name = ('gap0','gap1','seam')[g] if h-j<2 else 'east'
                row = ((m,a,b,name,j,i,h,k),[D[m,a,j,i],D[m,b,h,k]])
                groups[name].append(row)
                if name!='east':
                    groups['all'].append(row)
                    groups[f'mode{m}'].append(row)
    assert len(replay(y,east=True)[1]) == sum(not sum(v[0] for v in c) for _,c in groups['east'])
    result = {k:stats(v) for k,v in {**singles,**groups}.items()}
    for k,v in result.items():
        print(k,[(z['best'],z['ties'],z['minimax'],z['hist'].get(0,0)) for z in v])
    result['seconds'] = perf_counter()-start
    (OUT/'distance.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
