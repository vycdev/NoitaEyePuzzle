"""Run from repository root with python3 -B scripts/work/W481/screen.py."""
import csv, hashlib, json, math, random, sys, time
from collections import Counter
from pathlib import Path
sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W481')
A = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
NAMES = [x[0].upper()+x[-1] for x in corpus.NAMES]
F = ('row','atlas')
K = range(83)
CUT = 24


def rng(arm, case=0):
    return random.Random(int(hashlib.sha256(f'W481|{arm}|{case}'.encode()).hexdigest(),16))


def load():
    src = corpus.load()
    with open('data/derived/trigrams.csv') as fp:
        csvrows = list(csv.DictReader(fp))
    bodies, rows, atlas = [], [], [[] for _ in NAMES]
    for name in corpus.NAMES:
        obj = src[name]
        tri = corpus.triangles(obj['rows'])
        assert tri == obj['trigrams']
        assert obj['values'] == [x['value'] for x in tri]
        rec = [x for x in csvrows if x['message']==name]
        assert len(rec)==len(tri)
        pairs = {}
        for j,(x,y) in enumerate(zip(tri,rec)):
            assert all(str(x[k])==y[k] for k in ('index','type','row_pair','value'))
            assert ''.join(map(str,x['digits'])) == y['digits_base5']
            if j:
                pairs.setdefault(x['row_pair'],[]).append(j-1)
        bodies.append(obj['values'][1:])
        rows.append([(min(s),max(s)+1) for s in pairs.values()])
    assert sum(map(len,bodies))==1027 and len(csvrows)==1036
    chart = sorted(set(sum(bodies,[])))
    assert len(chart)==83 and all(x[0]==66 for x in bodies)
    ar = json.loads(A.read_text())['rows']
    assert len(ar)==18
    for r in ar:
        for n,(a,b) in zip(r['bodies'],r['coordinates']):
            i = NAMES.index(n)
            assert 0<=a<b<=len(bodies[i])
            atlas[i].append((a,b))
    sets = [[sorted(set((a,b) for a,b in g if a>=CUT and b-a>=8)) for g in fam]
            for fam in (rows,atlas)]
    return [[chart.index(v) for v in x] for x in bodies],sets,chart


def roles(g):
    return [sorted(set(a for a,b in g)),sorted(set(b-1 for a,b in g)),
            sorted({(a+b)//2+d for a,b in g for d in (-1,0)})]


def background(X,r):
    Y = []
    for x in X:
        y = x[CUT:]
        while True:
            r.shuffle(y)
            if all(a!=b for a,b in zip([x[CUT-1]]+y,y)):
                break
        Y.append(x[:CUT]+y)
    return Y


def refs(X):
    total = Counter(sum(X,[]))
    return [total-Counter(x) for x in X]


def plant(X,masks,r,frac=.5):
    sites = [(i,j) for i,m in enumerate(masks) for j in m[1]]
    pick = sorted(r.sample(sites,math.ceil(frac*len(sites))))
    alt = [(i,j) for i,x in enumerate(X) for j in sorted(r.sample(range(CUT,len(x)),
           sum(k==i for k,_ in pick)))]
    low = [sorted(K,key=lambda v:(c[v],v))[:9] for c in refs(X)]
    for chosen in (pick,alt):
        Y = [x[:] for x in X]
        for i,j in chosen:
            y = Y[i]
            y[j] = r.choice([v for v in low[i] if v not in y[j-1:j+2]])
        yield Y,chosen


def tv(c,n,d,m):
    return sum(abs(c[v]*m-d[v]*n) for v in K)/(2*n*m)


def tables(X,masks):
    tables = []
    for x,d,mask in zip(X,refs(X),masks):
        c,n,m = Counter(x),len(x),sum(d.values())
        base = tv(c,n,d,m)
        rare = [math.log((m+83)/(d[v]+1)) for v in x]
        def at(s):
            groups = [[CUT+(j-CUT+s)%(n-CUT) for j in g] for g in mask]
            def stripped(g):
                if not g:
                    return base
                cc = c.copy()
                cc.subtract(x[j] for j in g)
                return tv(cc,n-len(g),d,m)
            return [sum(rare[j] for j in g) for g in groups]+[base]+[stripped(g) for g in groups[:2]]
        tables.append([at(s) for s in range(n-CUT)])
    return tables


def holm(p):
    q = [0]*len(p)
    hi = 0
    for k,i in enumerate(sorted(range(len(p)),key=p.__getitem__)):
        hi = max(hi,min(1,(len(p)-k)*p[i]))
        q[i] = hi
    return q


def shifts(X,r,B=1999):
    return [[0]*9]+[[r.randrange(len(x)-CUT) for x in X] for _ in range(B)]


def score(X,sets,S,detail=False,build=tables):
    out,p = {},[]
    for name,gs in zip(F,sets):
        masks = list(map(roles,gs))
        counts = [sum(map(len,g)) for g in zip(*masks)]
        T = build(X,masks)
        def aggregate(s):
            h,t,m,b,u,v = [sum(z)/k for z,k in zip(zip(*(t[j] for t,j in zip(T,s))),counts+[9]*3)]
            return [t-h,u-v,t-m,h-m,b-v,b-u,h,t,m,b,u,v]
        stats = list(map(aggregate,S))
        z = stats[0]
        hits = [sum(a[i]>=z[i]-1e-12 for a in stats) for i in range(2)]
        p.extend(h/len(S) for h in hits)
        out[name] = dict(counts=counts,stat=z,hits=hits)
        if detail:
            out[name].update(panels=[t[0] for t in T],
                null95=[[s[int(.025*len(s))],s[int(.975*len(s))]]
                        for s in (sorted(col[1:]) for col in zip(*stats))])
    q = holm(p)
    for i,name in enumerate(F):
        z = out[name]['stat']
        adj = q[2*i:2*i+2]
        out[name].update(p=p[2*i:2*i+2],holm=adj,
                        call=max(adj)<=.05 and min(z[0],z[1],z[2],z[4])>0)
    return out


def packets(X,sets,arm='main',cases=24,frac=.5):
    for name,g in zip(F,sets):
        for k in range(cases):
            r = rng(arm+'-'+name,k)
            Y = background(X,r)
            for tag,(Z,sites) in zip(('tail','random'),plant(Y,list(map(roles,g)),r,frac)):
                yield name,k,tag,Z,sites,shifts(Z,r)


def main():
    start = time.perf_counter()
    X,sets,chart = load()
    data = dict(chart=chart,names=NAMES,sets=sets,controls=[])
    print(sets,flush=True)
    for name,k,tag,Z,sites,S in packets(X,sets):
        res = score(Z,sets,S)
        data['controls'].append(dict(family=name,k=k,tag=tag,sites=sites,result=res))
    for f in F:
        for tag in ('tail','random'):
            print(f,tag,Counter(tuple(n for n in F if row['result'][n]['call'])
                for row in data['controls'] if row['family']==f and row['tag']==tag))
    data['eye'] = score(X,sets,shifts(X,rng('eye')),True)
    data['seconds'] = time.perf_counter()-start
    print(data['eye'],data['seconds'])
    (OUT/'screen.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
