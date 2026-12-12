"""Finite sample bias after endpoint deletion."""
from collections import Counter
import math, json, time
import screen as sc


def expectation(x,d,k,dual=False):
    n,m = len(x),sum(d.values())
    c,u = Counter(x),Counter(x[24:])
    N = n-24
    den = math.comb(N,k)
    def cell(v):
        # If R is the removed count, integrate abs or histogram overlap.
        vals = range(max(0,k+u[v]-N),min(k,u[v])+1)
        if dual:
            # Instead of choosing removed copies, place all u marked cells
            # among positions with a fixed deleted subset of size k.
            return sum(math.comb(k,r)*math.comb(N-k,u[v]-r)*min((c[v]-r)*m,d[v]*(n-k))
                       for r in vals)/math.comb(N,u[v])
        return sum(math.comb(u[v],r)*math.comb(N-u[v],k-r)*abs((c[v]-r)*m-d[v]*(n-k))
                   for r in vals)/den
    z = math.fsum(map(cell,sc.K))/(m*(n-k))
    return 1-z if dual else z/2


def diagnose(X,groups,eye=False):
    masks = list(map(sc.roles,groups))
    tables = sc.tables(X,masks)
    by_panel = []
    for x,d,mask,T in zip(X,sc.refs(X),masks,tables):
        row = []
        for j in (0,1):
            k = len(mask[j])
            mu = expectation(x,d,k)
            if eye:
                assert abs(mu-expectation(x,d,k,True))<1e-14
            base = T[0][3]
            row.append([T[0][4+j]-base,mu-base,sum(p[4+j] for p in T)/len(T)-base])
        by_panel.append(row)
    summary = [[sum(col)/9 for col in zip(*(p[j] for p in by_panel))] for j in (0,1)]
    return dict(mean=summary,panels=by_panel if eye else None)


def summarize(rows):
    vals = [row['diag']['mean'][1] for row in rows]
    metrics = [row['metrics'] for row in rows]
    totals = [sum(a[j]<=.05 for a in metrics) for j in (0,1)]
    joint = sum(max(a[:2])<=.05 for a in metrics)
    calls = sum(a[2] for a in metrics)
    anycalls = sum(a[3] for a in metrics)
    return dict(component=totals,joint=joint,calls=calls,anycalls=anycalls,
                beats=[sum(z[0]<ref-1e-12 for z,ref in zip(vals,col))
                       for col in [[0]*len(vals),*[list(c) for c in list(zip(*vals))[1:]]]],
                average=[sum(col)/len(vals) for col in zip(*vals)])


def main():
    start = time.perf_counter()
    d = json.loads((sc.OUT/'screen.json').read_text())
    X,sets,_ = sc.load()
    result = {}
    for f,G in zip(sc.F,sets):
        result[f] = diagnose(X,G,True)
        print(f,result[f]['mean'],flush=True)
    for arm,frac in [('main',.5),('full',1)]:
        rows = []
        for i,(f,k,tag,Z,sites,S) in enumerate(sc.packets(X,sets,arm,24,frac)):
            res = d['controls'][i]['result'] if arm=='main' else sc.score(Z,sets,S)
            diag = diagnose(Z,sets[sc.F.index(f)])
            assert abs(diag['mean'][1][0]+res[f]['stat'][4])<1e-12
            rows.append(dict(f=f,k=k,tag=tag,diag=diag,metrics=res[f]['holm']+
                             [res[f]['call'],any(r['call'] for r in res.values())],
                             result=res if arm=='full' else None))
        result[arm] = rows
        for f in sc.F:
            for tag in ('tail','random'):
                summary = summarize([p for p in rows if p['f']==f and p['tag']==tag])
                result[arm+'-'+f+'-'+tag] = summary
                print(arm,f,tag,summary,flush=True)
    result['seconds'] = time.perf_counter()-start
    print(result['seconds'])
    (sc.OUT/'bias.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':
    main()
