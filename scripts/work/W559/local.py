"""Directed local routing, a fixed-mechanism sensitivity check."""
from screen import *
from minimum import determinant


def prepare(x):
    keys = sorted(set(x)-{x[-1]})
    dist = {x[-1]:0}
    out = defaultdict(list)
    for u,v in zip(x,x[1:]):
        if u!=x[-1]:
            out[u].append(v)
    # Bellman relaxations, independent of minimum.py
    for _ in keys:
        for u in keys:
            dist[u] = 1+min(dist.get(v,len(x)) for v in out[u])
    good = {(u,v) for u in keys for v in out[u] if dist[u]==dist[v]+1}
    return keys,out,good


def polynomial(x):
    keys,out,good = prepare(x)
    # Each coefficient is bounded by the number of all exit choices.
    base = 1+math.prod(len(out[u]) for u in keys)
    weights = Counter()
    for u in keys:
        for v in out[u]:
            weights[u,v]+=base if (u,v) in good else 1
    mat = []
    for u in keys:
        diag = sum(weights[u,v] for v in set(out[u]))
        mat.append([(diag if u==v else 0)-weights[u,v] for v in keys])
    val = determinant(mat)
    hist = []
    for _ in range(len(keys)+1):
        val,t = divmod(val,base)
        hist.append(t)
    assert val==0 and hist[-1]>0
    return hist


def brute(x):
    keys,out,good = prepare(x)
    hist = [0]*(len(keys)+1)
    for choices in itertools.product(*(out[k] for k in keys)):
        parent = dict(zip(keys,choices))
        if len(distances(parent,x[-1]))==len(keys)+1:
            hist[sum(edge in good for edge in parent.items())]+=1
    return hist


def tiny_local():
    seen = set()
    rows = []
    for seq in itertools.product(range(3),repeat=8):
        if len(set(seq))!=3 or any(u==v for u,v in zip(seq,seq[1:])):
            continue
        table = tuple(sorted(zip(seq,seq[1:])))
        if table in seen:continue
        row = brute(seq)
        if sum(v>0 for v in row)<2:continue
        seen.add(table)
        assert row==polynomial(seq)
        rows.append([''.join(map(str,seq)),row])
        if len(rows)==24:break
    assert len(rows)==24
    for case in json.loads((OUT/'controls.json').read_text())['tiny']:
        x = list(map(int,case['walk']))
        assert brute(x)==polynomial(x)
    return rows


def summary(hist,w,actual):
    h = [v*w**i for i,v in enumerate(hist)]
    n = sum(h)
    mean = sum(i*v for i,v in enumerate(h))/n
    first = sum(i*v for i,v in enumerate(h))
    second = sum(i*i*v for i,v in enumerate(h))
    var = (second*n-first*first)/(n*n)
    return dict(mean=mean,sd=math.sqrt(var),lower=sum(h[:actual+1])/n,upper=sum(h[actual:])/n)


def draw(x,w,j,actual,hist):
    keys,out,good = prepare(x)
    tickets = {u:[v for v in out[u] for _ in range(w if (u,v) in good else 1)] for u in keys}
    g = rng(f'local-{w}',j)
    depths,counts = [],[]
    for _ in range(9999):
        # Record the most recent successor during the walk, then follow it
        # from the start to recover the loop-erased path.
        tree = {x[-1]:0}
        parent = {}
        preferred = 0
        for start in keys:
            if start in tree:continue
            u = start
            while u not in tree:
                parent[u] = g.choice(tickets[u])
                u = parent[u]
            path = []
            u = start
            while u not in tree:
                path.append(u)
                u = parent[u]
            for u in reversed(path):
                preferred+=int((u,parent[u]) in good)
                tree[u]=1+tree[parent[u]]
        assert len(tree)==len(keys)+1
        counts.append(preferred)
        depths.append(sum(tree.values()))
    exact = summary(hist,w,actual)
    mean = statistics.mean(counts)
    assert abs(exact['mean']-mean)<=6*exact['sd']/math.sqrt(len(depths))+1e-12
    return depths,dict(sample_mean=mean,exact=exact,depth=statistics.mean(depths))


def main():
    t = time.monotonic()
    tiny = tiny_local()
    ref = json.loads((OUT/'banks.json').read_text())
    check = json.loads((OUT/'minimum.json').read_text())['packet']
    seqs = [b[24:] for b in eyes()]
    panels = {}
    joint = [1]
    total = 0
    for name,x in zip(BODY_NAMES,seqs):
        keys,out,good = prepare(x)
        p = dict(zip(x,x[1:]))
        actual = sum((u,p[u]) in good for u in keys)
        hist = polynomial(x)
        assert hist[-1]==check[name]['optimal_trees'] and sum(hist)==check[name]['trees']
        new = [0]*(len(joint)+len(hist)-1)
        for i,k in enumerate(joint):
            for j,v in enumerate(hist):
                new[i+j]+=k*v
        joint = new
        total+=actual
        panels[name]=dict(hist=hist,actual=actual,
            always=sum(all((u,v) in good for v in out[u]) for u in keys))
    result = dict(tiny=tiny,panels=panels,actual=total,arms={})
    print('observed',total,flush=True)
    for w in (1,2,4):
        rows = []
        for j,(name,x) in enumerate(zip(BODY_NAMES,seqs)):
            p = panels[name]
            d,p[w] = draw(x,w,j,p['actual'],p['hist'])
            rows.append(d)
        med = ref['medians']
        calls = sum(sum(a)<=ref['top'] and sum(t<m for t,m in zip(a,med))>=7 for a in zip(*rows))
        stats = summary(joint,w,total)
        result['arms'][w]=dict(stats=stats,calls=calls,packets=9999,
            mean_depth=sum(map(statistics.mean,rows))/ref['den'])
        print(w,result['arms'][w],flush=True)
    result['seconds'] = time.monotonic()-t
    (OUT/'local.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
