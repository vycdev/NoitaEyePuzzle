"""Cross-panel edge label recurrence, without fitting any label subset."""
from collections import Counter
import json, time
import screen as sc
import conditional as cond
import replay

KEYS = cond.KEYS


def masks(G):
    out = []
    for family in G:
        pairs = [sc.roles(g)[:2] for g in family]
        out.extend([[t for h,t in pairs],[h for h,t in pairs],
                    [sorted(set(t+h)) for h,t in pairs]])
    return out


def matching(values):
    counts = [0]*83
    pairs = 0
    for group in values:
        for v in group:
            pairs+=counts[v]
        for v in group:
            counts[v]+=1
    return pairs


def simulate(X,M,S):
    out = []
    for mask in M:
        by_panel = [[[x[24+(j-24+s)%(len(x)-24)] for j in g] for s in range(len(x)-24)]
                    for x,g in zip(X,mask)]
        out.append([matching(t[j] for t,j in zip(by_panel,s)) for s in S])
    return out


def exact(X,M):
    h = [Counter(x[24:]) for x in X]
    means = []
    for m in M:
        mu = 0
        for i in range(9):
            for j in range(i):
                mu+=len(m[i])*len(m[j])*sum(h[i][v]*h[j][v] for v in sc.K)/(
                    (len(X[i])-24)*(len(X[j])-24))
        means.append(mu)
    return means


def independent(S):
    X,G,_ = replay.inputs()
    out = []
    for f in G:
        for role in ('tail','head','both'):
            pairs = []
            for x,g in zip(X,f):
                ends = {len(x)-b for a,b in g} if role!='head' else set()
                starts = {len(x)-1-a for a,b in g} if role!='tail' else set()
                tape = x[::-1][:-24]
                pairs.append([[tape[(j-s)%len(tape)] for j in ends|starts] for s in range(len(tape))])
            def count(s):
                groups = [p[j] for p,j in zip(pairs,s)]
                return sum(v==u for i,g in enumerate(groups) for b in groups[:i] for v in g for u in b)
            out.append(list(map(count,S)))
    return out


def conditional(X,G,M):
    C = list(cond.classes(X,G))
    r = sc.rng('reuse-fixed')
    result = [[] for m in M]
    for k in range(2000):
        maps = [{} for x in X]
        for i,names,rare,w in C:
            a = names[:]
            if k:
                r.shuffle(a)
            maps[i].update(zip(names,a))
        for m,col in zip(M,result):
            col.append(matching([mp[x[j]] for j in g] for x,mp,g in zip(X,maps,m)))
    return result


def summarize(rows):
    p = [sum(v>=a[0] for v in a)/len(a) for a in rows]
    return dict(obs=[a[0] for a in rows],means=[sum(a[1:])/(len(a)-1) for a in rows],
                p=p,holm=sc.holm(p))


def plant(X,m,k,r):
    Y = sc.background(X,r)
    d = Counter(sum(Y,[]))
    pool = sorted(sc.K,key=lambda v:(d[v],v))[:k]
    sites = [(i,j) for i,t in enumerate(m) for j in t]
    chosen = sorted(r.sample(sites,(len(sites)+1)//2))
    random = [(i,j) for i,x in enumerate(Y) for j in sorted(r.sample(range(24,len(x)),
              sum(h==i for h,_ in chosen)))]
    for positions in (chosen,random):
        A = [x[:] for x in Y]
        for i,j in positions:
            x = A[i]
            x[j] = r.choice([v for v in pool if v!=x[j-1] and x[j+1:j+2]!=[v]])
        assert all(v!=u for x in A for v,u in zip(x,x[1:]))
        yield A


def main():
    start = time.perf_counter()
    X,G,chart = sc.load()
    M = masks(G)
    S = sc.shifts(X,sc.rng('reuse'))
    rows = simulate(X,M,S)
    assert rows==independent(S)
    eye = summarize(rows)
    eye['exact'] = exact(X,M)
    fixed = summarize(conditional(X,G,M))
    assert fixed['obs']==eye['obs']
    print(eye,fixed,flush=True)
    data = dict(keys=KEYS,eye=eye,fixed=fixed)
    for i,f in enumerate(sc.F):
        for size in (3,9):
            arm = f'reuse-{f}-{size}'
            pairs = []
            for case in range(24):
                r = sc.rng(arm,case)
                pair = []
                for A in plant(X,M[3*i],size,r):
                    pair.append(summarize(simulate(A,M,sc.shifts(A,r))))
                pairs.append(pair)
            power = sum(a['holm'][3*i]<=.05 for a,b in pairs)
            false = sum(min(b['holm'])<=.05 for a,b in pairs)
            print(arm,power,false,flush=True)
            data[arm] = dict(power=power,false=false,pairs=pairs)
    data['seconds'] = time.perf_counter()-start
    print(data['seconds'])
    (sc.OUT/'reuse.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
