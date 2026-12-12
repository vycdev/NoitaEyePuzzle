"""Simulations for two better separated alternatives."""
import json, math, time
from collections import Counter
import conditional as cond
import screen as sc
import replay


def exact_coverage(X,g):
    inside,out = Counter(),Counter()
    for x,intervals in zip(X,g):
        t = {b-1 for a,b in intervals}
        inside.update(x[j] for j in t)
        out.update(v for j,v in enumerate(x) if j not in t)
    return sum(inside[v] for v in inside.keys()-out.keys())


def reserved(X,g,r):
    total = Counter(sum(X,[]))
    allowed = set(sc.K)-{v for x in X for v in x[:24]}
    rare = sorted(allowed,key=lambda v:(total[v],v))[:9]
    assert len(rare)==9
    Y = sc.background(X,r)
    for x in Y:
        for j in range(24,len(x)):
            if x[j] in rare:
                x[j] = r.choice([v for v in sc.K if v not in rare and v not in x[j-1:j+2]])
    sites = [(i,j) for i,m in enumerate(g) for j in sc.roles(m)[1]]
    pick = sorted(r.sample(sites,math.ceil(len(sites)/2)))
    alt = [(i,j) for i,x in enumerate(Y) for j in sorted(r.sample(range(24,len(x)),
           sum(k==i for k,_ in pick)))]
    for chosen in (pick,alt):
        Z = [x[:] for x in Y]
        for i,j in chosen:
            Z[i][j] = r.choice([v for v in rare if v not in Z[i][j-1:j+2]])
        assert all(a!=b for x in Z for a,b in zip(x,x[1:]))
        assert sum(v in rare for x in Z for v in x)==len(pick)
        yield Z


def main():
    start = time.perf_counter()
    X,G,chart = sc.load()
    C = list(cond.classes(X,G))
    orig = json.loads((sc.OUT/'conditional.json').read_text())
    out = {}
    for mode,cases in [('reserved',24),('ceiling',96)]:
        for i,(f,g) in enumerate(zip(sc.F,G)):
            arm = mode+'-'+f
            n = sum(len(sc.roles(h)[1]) for h in g)
            rows = []
            for k in range(cases):
                r = sc.rng(arm,k)
                pair = list(reserved(X,g,r)) if mode=='reserved' else cond.relabel(X,C,3*i,r)
                for tag,Z in zip(('tail','random'),pair):
                    if mode=='ceiling':
                        a = cond.evaluate(list(cond.classes(Z,G)))[f+'-tail']
                        assert a['hi']==orig['eye'][f+'-tail']['hi']
                        assert a['obs']==a['hi'] or tag=='random'
                        r = sc.rng('ceiling-shift-'+f+'-'+tag,k)
                    S = sc.shifts(Z,r)
                    d = sc.score(Z,G,S)
                    if k==0 or any(z['call'] for z in d.values()):
                        replay.check(Z,G,S,d)
                    u = d[f]
                    rows.append(dict(k=k,tag=tag,stat=u['stat'][:5],adj=u['holm'],call=u['call'],
                                     any=any(z['call'] for z in d.values()),
                                     exclusive=exact_coverage(Z,g)))
            a,b = rows[::2],rows[1::2]
            totals = dict(components=[sum(z['adj'][j]<=.05 for z in a) for j in (0,1)],
                          joint=sum(max(z['adj'])<=.05 for z in a),power=sum(z['call'] for z in a),
                          false=sum(z['any'] for z in b),
                          exclusive=[sum(z['exclusive']*2>=n for z in group) for group in (a,b)])
            out[arm] = dict(totals=totals,rows=rows)
            print(arm,totals,time.perf_counter()-start,flush=True)
    out['seconds'] = time.perf_counter()-start
    (sc.OUT/'stress.json').write_text(json.dumps(out)+'\n')

if __name__=='__main__':
    main()
