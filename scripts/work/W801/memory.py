"""Follow-up 2. First appearances and arbitrary skipping of seen ranks."""
from weights import cert
import weighted
from decision import *

def pairs(rows,positions,size):
    # Forbid an unseen partner x if every option prefers x to y.
    adj = [((1<<size)-1) ^ (1<<x) for x in range(size)]
    for row in rows:
        first = dict(reversed(list(zip(row,range(len(row))))))
        for t,y in enumerate(row):
            h = [pos[t] for pos in positions]
            for x in list(members(adj[y])):
                if t<first.get(x,len(row)) and all(p[x]<p[y] for p in h):
                    adj[y] ^= 1<<x
                    adj[x] ^= 1<<y
    return adj

def independent_pairs(rows,orders,size):
    ban = [0]*size
    for row in rows:
        unseen = (1<<size)-1
        for t,y in enumerate(row):
            avoid = unseen
            for order in orders:
                q = order[t]
                avoid &= mask(q[:q.index(y)])
            ban[y] |= avoid
            unseen &= ~(1<<y)
    return [{x for x in range(size) if x!=y and not ban[y]>>x&1 and not ban[x]>>y&1}
            for y in range(size)]

def test(rows,positions,g):
    group = list(members(g))
    for row in rows:
        first = {x:row.index(x) if x in row else len(row) for x in group}
        for t,y in enumerate(row):
            if y not in first:continue
            if not any(all(first[x]<t or pos[t][y]<=pos[t][x] for x in group) for pos in positions):
                return False
    return True

def strike(rows,orders,g):
    group = set(members(g))
    for row in rows:
        seen = set()
        for t,y in enumerate(row):
            if y in group:
                if not any(next(x for x in order[t] if x in group and (x==y or x not in seen))==y
                           for order in orders):return False
                seen.add(y)
    return True

def build(rows,orders,size=n,tiny=False):
    pos = [[invert(q) for q in order] for order in orders]
    adj = pairs(rows,pos,size)
    sets = independent_pairs(rows,orders,size)
    assert adj==[mask(s) for s in sets]
    ps = {(x,y) for y,s in enumerate(sets) for x in s if x<y}
    possible = {(x,y,z) for x,y in ps for z in sets[x]&sets[y] if y<z}
    ts = {g for g in possible if test(rows,pos,mask(g))}
    assert ts=={g for g in possible if strike(rows,orders,mask(g))}
    if tiny:
        for g in range(1,1<<size):
            direct = strike(rows,orders,g)
            assert test(rows,pos,g)==direct
            if pop(g) in (2,3):assert (tuple(members(g)) in (ps if pop(g)==2 else ts))==direct
    return ps,ts

def bound(rows,arms,ps,ts,size=n):
    w = cert(ps,ts,size)
    # After removing zero-weight vertices each component is covered
    # by singletons and pairs. Components with no remainder cost one too.
    adj = [0]*size
    for x,y in ps:
        adj[x]|=1<<y
        adj[y]|=1<<x
    left = (1<<size)-1
    lower = 0
    while left:
        component = left&-left
        while True:
            new = component
            for x in members(component):new |= adj[x]
            if new==component:break
            component = new
        left ^= component
        lower += max(1,(sum(w[x] for x in members(component))+1)//2)
    assert lower>=(sum(w)+1)//2
    rec = dict(pairs=len(ps),triples=len(ts),lower=lower)
    if lower<=max(widths) and size==n:
        groups = {}
        candidates = set()
        for i,g in enumerate(cliques(adj)):
            if i>=2000000:
                rec['cap']=True
                return rec
            candidates.add(g)
            for orders in arms:
                pos = [[invert(q) for q in order] for order in orders]
                yes = test(rows,pos,g)
                assert strike(rows,orders,g)==yes
                if yes:
                    groups[g] = 1
                    break
        assert candidates==set(level_sets([set(members(a)) for a in adj]))
        rec['covers'] = {}
        for a in widths:
            sol,count = weighted.solve(groups,w,a)
            rec['covers'][a] = count
            if sol:
                assert all(any(strike(rows,orders,g) for orders in arms) for g in sol)
    return rec

def controls():
    rand = rng('memory')
    st = Counter()
    for i in range(96):
        size = 4+i%4
        orders = [[rand.sample(range(size),size) for t in range(1+i%9)] for _ in range(1+i//4%2)]
        rows = [[rand.randrange(size) for t in range(1+i%9)] for _ in range(1+i//9%4)]
        ps,ts = build(rows,orders,size,True)
        bound(rows,[orders],ps,ts,size)
        st['small_sets']+=(1<<size)-1
    for lang,(alpha,txt) in enumerate(sources()):
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            order = tables(si)
            orders = order if j%3==0 else [order[d]]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                z = []
                seen = set()
                for t,x in enumerate(txt[k:k+L+1-f]):
                    group = [y for y in rand.choice(orders)[t] if book[y]==x]
                    while len(group)>1 and group[0] in seen and rand.random()<0.8:
                        group.pop(0)
                    if len(pools(book)[x])-len(group)>1:st['multi']+=1
                    z.append(group[0])
                    seen.add(z[-1])
                rows.append(z)
            ps,ts = build(rows,orders)
            w = cert(ps,ts,n)
            for g in pools(book).values():
                assert strike(rows,orders,mask(g))
                assert set(it.combinations(g,2))<=ps and set(it.combinations(g,3))<=ts
                assert sum(w[x] for x in g)<=2
            st['plants']+=1
    assert st['multi']
    return st

def run():
    t = time.process_time()
    info = dict(memory=controls(),weighted=weighted.control())
    print(info,flush=True)
    data = {}
    for name,cells in it.groupby(cases(),lambda v:v[0]):
        combined = {}
        result = data[name] = dict(fixed={},both={},pooled={})
        for _,cell,B,msgs,rows in cells:
            si,f,r,d = cell
            if rows is None:continue
            key = f'{stops[si][0]}-c{f}-{r}'
            orders = [tables(si)[d]]
            ps,ts = build(rows,orders)
            result['fixed'][label(cell)] = bound(rows,[orders],ps,ts)
            a,both,arms,_ = combined.setdefault(key,(set(),set(),[],rows))
            a.update(ps)
            both.update(ts)
            arms.append(orders)
            if not d:
                orders2 = tables(si)
                result['both'][label(cell)[:-2]] = bound(rows,[orders2],*build(rows,orders2))
        for key,(ps,ts,arms,rows) in combined.items():
            result['pooled'][key] = bound(rows,arms,ps,ts)
        print(name,[min(v['lower'] for v in group.values()) for group in result.values()],flush=True)
    save('memory',dict(cpu=time.process_time()-t,controls=info,data=data))
if __name__=='__main__':run()
