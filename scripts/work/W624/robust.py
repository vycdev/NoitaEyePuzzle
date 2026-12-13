"""Location and transition controls."""
from fifo import *
sys.path.insert(0,'scripts')
from lag4_isomorph_precision import EulerSampler

def shuffle(m,positions,r):
    y = m.copy()
    bag = [m[i] for i in positions]
    while True:
        for i,k in zip(positions,r.sample(bag,len(bag))):
            y[i] = k
        if not any(y[i]==y[j] for i in positions for j in (i-1,i+1) if 0<=j<len(y)):
            return y

def trails(m):
    adj = defaultdict(Counter)
    for a,b in zip(m,m[1:]):
        adj[a][b] += 1
    path = [m[0]]
    def extend():
        if len(path)==len(m):
            yield tuple(path)
            return
        a = path[-1]
        for b in adj[a]:
            if adj[a][b]:
                adj[a][b] -= 1
                path.append(b)
                yield from extend()
                path.pop()
                adj[a][b] += 1
    return extend()

def main():
    x,f,spans = setup()
    pos = [[i for i in range(len(m)) if i not in fixed] for m,fixed in zip(x,f)]
    samplers = [EulerSampler(x[p][l:h]) for p,l,h in spans]
    support = {}
    for j,(p,l,h) in enumerate(spans):
        if len(visits(x[p][l:h]))<=8:
            support[j] = set()
            for u in trails(x[p][l:h]):
                assert len(support[j])<100000 and u not in support[j]
                support[j].add(u)
    out = dict(short={j:dict(size=len(s),scores=Counter(count(u)[0] for u in s))
                      for j,s in support.items()})
    obs,rows = evaluate(x,spans)
    def omit(rows):
        total = sum(v[0] for v in rows)
        return [total]+[total-sum(v[0] for (p,l,h),v in zip(spans,rows) if p==i)
                        for i in range(9)]
    target = omit(rows)
    for arm in ['packet','span','edge']:
        start = time.perf_counter()
        vals,omissions = [],[]
        for case in range(9999):
            r = rng(arm,case)
            if arm=='packet':
                y = [shuffle(m,z,r) for m,z in zip(x,pos)]
            else:
                y = [m.copy() for m in x]
                for j,(p,l,h) in enumerate(spans):
                    if arm=='span':
                        y[p] = shuffle(y[p],list(range(l,h)),r)
                    else:
                        t = samplers[j].draw(r)
                        assert j not in support or tuple(t) in support[j]
                        y[p][l:h] = t
            assert all(clean(m) for m in y)
            v,rows = evaluate(y,spans)
            vals.append(v)
            omissions.append(omit(rows))
        report = dict(metrics=dict(zip(KEYS,map(summary,zip(*vals)))),omissions={})
        for name,t,a in zip(['none']+NAMES,target,zip(*omissions)):
            report['omissions'][name] = dict(obs=t,p=(1+sum(i>=t for i in a))/10000,
                                               **summary(a))
        report['seconds'] = time.perf_counter()-start
        out[arm] = report
        print(arm,report['omissions']['none'],report['omissions']['W3'],report['seconds'],flush=True)
        (OUT/'robust.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
