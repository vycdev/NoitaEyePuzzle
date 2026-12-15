"""Necessary constraints for arbitrary spelling distances before an intact core."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from local825 import OUT
from data815 import L, CORE, EDGES, CELLS, stream, model, physical
from packets import Case, SEED, insert
from charts import tester
from run import Timer
from screen import save
from cross import crossed
from search import cap


def overlay(f,g):
    # f and g are sets of (x,y) pairs. Parallel edges make a 2-cycle.
    adj = defaultdict(list)
    for x,y in (*f,*g):
        adj[x].append(83+y)
        adj[83+y].append(x)
    cost = 0
    while adj:
        todo = [next(iter(adj))]
        n = edges = 0
        while todo:
            u = todo.pop()
            if u in adj:
                v = adj.pop(u)
                edges += len(v)
                n += 1
                todo.extend(v)
        assert edges//2 in (n-1,n)
        cost += edges//4-int(n==edges//2)
    return cost


def direct(a,b,breaks):
    intervals = []
    lo = 0
    for ix,hi in enumerate((*breaks,len(a))):
        x,y = a[lo:hi],b[lo:hi]
        if any((x[i]==x[j])!=(y[i]==y[j]) for i,j in combinations(range(len(x)),2)):
            return False
        edges = set(zip(x,y))
        if hi<len(a) and (a[hi],b[hi]) in edges:
            return False
        if edges:
            for j,other in intervals:
                if overlay(edges,other)>2*(ix-j):
                    return False
            intervals.append((ix,edges))
        lo = hi+1
    return True


def word_rows(ct,n):
    return [bytes(ct[p][c-1-n:c+28]) for p,c in CORE]


def accepted(rows,n):
    options = []
    for i,j in EDGES:
        a,b = rows[i],rows[j]
        test = tester(a,b,0,len(a)-1)
        good = []
        for mask in range(1<<n):
            cuts = tuple(k+1 for k in range(n) if (mask>>k)&1)
            ok = direct(a,b,cuts)
            assert ok==(test(cuts)==2)
            if ok:
                good.append(mask)
        options.append(set(good))
    return options


def patterns():
    classes = set()
    for col in product(range(4),repeat=4):
        classes.add(tuple(int(col[i]!=col[j]) for i,j in EDGES))
    assert len(classes)==15
    groups = sorted(classes)
    for row in product(groups,repeat=5):
        yield tuple(sum(b<<k for k,b in enumerate(v)) for v in zip(*row))


def independent(allowed):
    # For every triangle whose first two edges are a and b, the third
    # edge must include a XOR b and must be contained in a OR b.
    @lru_cache(None)
    def possibilities(a,b,r):
        return [v for v in allowed[r] if (v&(a^b))==a^b and (v|(a|b))==a|b]
    for a,b,c in product(*allowed[:3]):
        for d in possibilities(a,b,3):
            for e in possibilities(a,c,4):
                for f in possibilities(d,e,5):
                    if f in possibilities(b,c,5):
                        yield a,b,c,d,e,f


def summarize(accepted_rows):
    cnt = Counter()
    marginal = [Counter() for _ in range(4)]
    for row in accepted_rows:
        cnt['all']+=1
        if not all(row):
            continue
        cnt['distinct']+=1
        ds = [m.bit_count() for m in row]
        roles = [[v for q,v in zip(EDGES,ds) if i in q] for i in range(4)]
        e3 = roles[0]
        marginal[0][max(e3)]+=1
        marginal[1][sum(e3)]+=1
        marginal[2][min(map(max,roles))]+=1
        marginal[3][min(map(sum,roles))]+=1
        cnt['e3_all_two']+=all(d==2 for d in e3)
        cnt['e3_all_three']+=all(d==3 for d in e3)
    return dict(counts=cnt,e3_max=marginal[0],e3_total=marginal[1],
                best_max=marginal[2],best_total=marginal[3])


def check_controls():
    out = {}
    for lang,act in CELLS:
        count = Counter()
        for i in range(50):
            case = Case(lang,act,i,f'{SEED}/masks')
            for arm in ('RR','FF','arbitrary'):
                if arm=='arbitrary':
                    n = 1+i%10
                    g = stream(*case.args,'changes')
                    template = bytearray(case.template)
                    template[10-n] = case.K-1
                    segs = [bytearray(template) for _ in range(4)]
                    for j in range(11-n,11):
                        pool = g.sample(range(case.K-1),4)
                        for s in segs:
                            s[j] = g.choice(pool)
                else:
                    n = 5
                    segs = crossed(case,arm,1)
                tx = insert(case.base,segs)
                ct = model.encode(tx,case.key)
                assert ct==physical(tx,case.key)
                rows = word_rows(ct,n)
                masks = []
                for p,q in EDGES:
                    a,b = rows[p],rows[q]
                    cuts = tuple(k for k,(x,y) in enumerate(zip(segs[p][10-n:],segs[q][10-n:])) if x!=y)
                    assert all(1<=k<=n for k in cuts)
                    assert direct(a,b,cuts) and tester(a,b,0,len(a)-1)(cuts)==2
                    count['checks']+=1
                    masks.append(sum(1<<(k-1) for k in cuts))
                if n==5:
                    assert [tuple(masks)]==list(independent([{a} for a in masks]))
                count[arm]+=1
        out[lang+str(act)] = count
    return out


def run():
    t = Timer()
    controls = check_controls()
    summaries = {}
    for n in range(1,11):
        opts = accepted(word_rows(L.EYES,n),n)
        summaries[n] = [dict(n=len(v),minimum=min(m.bit_count() for m in v),
                            last=sorted({m.bit_length() for m in v}),
                            distance=Counter(m.bit_count() for m in v)) for v in opts]
        if n==5:
            a = {m for m in patterns() if all(z in o for z,o in zip(m,opts))}
            b = set(independent(opts))
            assert a==b
            four = summarize(a)
            keep = [sorted(o) for o in opts]
        print(n,[v['minimum'] for v in summaries[n]],t.end(),flush=True)
    save('masks',dict(edges=EDGES,summary=summaries,allowed5=keep,
         controls=controls,partitions5=four,timing=t.end()))
    print(four)


if __name__=='__main__':
    cap()
    run()
