"""Ordered subsequences via independent slack domains and greedy certificates."""
import itertools as it
import time, json
from collections import Counter,defaultdict
from screen import inputs,menu,rng,OUT,legal


def domains(ts,ys):
    choices = {}
    for c in sorted(set(''.join(ts))):
        blocks = []
        for t,y in zip(ts,ys):
            loc = [i for i,d in enumerate(t) if d==c]
            if not loc:
                continue
            groups = defaultdict(list)
            for i,v in enumerate(y):
                groups[v].append(i)
            options = defaultdict(list)
            for v,places in groups.items():
                for take in it.combinations(places,len(loc)):
                    # slack = skipped positions before each constrained letter
                    z = tuple(i-j for i,j in zip(take,loc))
                    if z[0]>=0 and z[-1]<=len(y)-len(t) and tuple(sorted(z))==z:
                        options[v].append(z)
            blocks.append(options)
        choices[c] = [(v,tuple(it.chain.from_iterable(tup))) for v in sorted(set.intersection(*map(set,blocks)))
                      for tup in it.product(*(block[v] for block in blocks))]
    return choices


def hall(D):
    owner = {}
    def place(c,seen):
        for v,_ in D[c]:
            if v not in seen:
                seen.add(v)
                if v not in owner or place(owner[v],seen):
                    owner[v]=c
                    return True
        return False
    return all(place(c,set()) for c in sorted(D,key=lambda c:len(D[c])))


def solve(ts,D):
    loc = {c:[(h,i) for h,t in enumerate(ts) for i,a in enumerate(t) if a==c] for c in D}
    # Binary compatibility means the union remains nondecreasing on each track.
    def ok(c,z,d,w):
        return all(p!=q or (i-j)*(u-v)>=0 for ((p,i),u) in zip(loc[c],z)
                   for ((q,j),v) in zip(loc[d],w))
    def visit(dom):
        if not dom:
            return {}
        c = min(dom,key=lambda d:len(dom[d]))
        for v,z in dom[c]:
            nxt = {}
            for d,opts in dom.items():
                if c!=d:
                    nxt[d]=[(u,w) for u,w in opts if u!=v and ok(c,z,d,w)]
                    if not nxt[d]:
                        break
            else:
                ans = visit(nxt)
                if ans is not None:
                    ans[c]=(v,z)
                    return ans
        return None
    return visit(D)


def replay(ts,ys,letters):
    # Direct greedy embedding is exact once constrained labels are specified.
    # A wildcard consumes any single position, independently of other wildcards.
    def fits(d):
        for t,y in zip(ts,ys):
            k = 0
            for c in t:
                if c in d:
                    try:
                        k = y.index(d[c],k)
                    except ValueError:
                        return False
                if k>=len(y):
                    return False
                k+=1
        return True
    pool = sorted(set(it.chain(*ys)))
    opts = {c:[v for v in pool if fits({c:v})] for c in letters}
    def dfs(rest,d):
        if not rest:
            return fits(d)
        c = min(rest,key=lambda a:(len(opts[a]),a))
        for v in opts[c]:
            if v not in d.values():
                d[c]=v
                if fits(d) and dfs(rest-{c},d):
                    return True
                del d[c]
        return False
    return dfs(set(letters),{})


def inspect(ts,ys):
    D = domains(ts,ys)
    repeated = sorted((c for c in D if ''.join(ts).count(c)>1),key=lambda c:len(D[c]))
    result = dict(hall=hall(D),sizes={c:len(D[c]) for c in repeated})
    R = {c:D[c] for c in repeated}
    if solve(ts,R) is None:
        for size in range(1,len(R)+1):
            for subset in it.combinations(R,size):
                if solve(ts,{c:D[c] for c in subset}) is None:
                    assert not replay(ts,ys,subset)
                    return dict(result,conflict=''.join(subset))
        raise AssertionError
    ans = solve(ts,D)
    if ans is None:
        assert not replay(ts,ys,D)
        return dict(result,conflict='singleton')
    path = []
    for h,t in enumerate(ts):
        for i,c in enumerate(t):
            r = sum(z.count(c) for z in ts[:h])+t[:i].count(c)
            path.append(1+i+ans[c][1][r])
    assert result['hall']
    return dict(result,witness=path)


def controls():
    for i in range(240):
        r = rng('tiny',i+1)
        ts = [''.join(r.choices('ABCD',k=3+i%2)) for _ in range(1+i%2)]
        ys = [tuple(r.choices(range(5),k=6)) for _ in ts]
        s = ''.join(ts)
        def ok(y):
            return all((s[i]==s[j])==(y[i]==y[j]) for i in range(len(s)) for j in range(i))
        truth = any(ok(sum(z,())) for z in it.product(*(it.combinations(y,len(t)) for y,t in zip(ys,ts))))
        assert truth==(solve(ts,domains(ts,ys)) is not None)==replay(ts,ys,s)
    xs = inputs()
    for i in range(24):
        r = rng('padded',i+1)
        k,a,b,h = list(menu())[i%4]
        ts = [a+b[h:]] if h else [a,b]
        while True:
            d = dict(zip(sorted(set(a+b)),r.sample(range(83),len(set(a+b)))))
            ys = []
            for j,t in enumerate(ts):
                y = list(xs[(i+j)%9])
                for l,c in zip(sorted(r.sample(range(1,len(y)),len(t))),t):
                    y[l]=d[c]
                ys.append(tuple(y))
            if all(map(legal,ys)):
                break
        ys = [y[1:] for y in ys]
        w = inspect(ts,ys)['witness']
        z = iter(w)
        vals = [y[next(z)-1] for t,y in zip(ts,ys) for c in t]
        s = ''.join(ts)
        assert all((s[i]==s[j])==(vals[i]==vals[j]) for i in range(len(s)) for j in range(i))


def main():
    start = time.monotonic()
    controls()
    xs = [x[1:] for x in inputs()]
    out = {}
    for key,a,b,h in menu():
        rows = {}
        for p,x in enumerate(xs):
            for q,y in enumerate(xs):
                if (q==p)==bool(h):
                    rows[f'{p},{q}'] = inspect([a+b[h:]],[x]) if h else inspect([a,b],[x,y])
        out[key] = rows
        print(key,Counter(row.get('conflict','ok') for row in rows.values()),sum(row['hall'] for row in rows.values()),flush=True)
    out['elapsed'] = time.monotonic()-start
    print(out['elapsed'])
    (OUT/'padding.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
