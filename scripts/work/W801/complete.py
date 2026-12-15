"""Resolve discretionary priorities with a separate injection per group."""
from labels import *
from packing import complete
from main import partitions
sys.path.insert(0,'scripts/work/W470')
import matching
sys.path.pop(0)

class Budget:
    def __init__(self):
        self.nodes = 0
    def step(self):
        self.nodes+=1
        if self.nodes>2_000_000:raise TimeoutError

@lru_cache(maxsize=10)
def signs(table):
    N = len(table[0])
    after = [[mask(b for b in range(N) if q[b]>q[a]) for a in range(N)] for q in table]
    history = [[mask(t for t,q in enumerate(table) if q[a]<q[b]) for b in range(N)] for a in range(N)]
    return after,history

def injection(rows,pos,group,budget):
    N = len(pos[0])
    after,history = signs(pos)
    need = {(x,y):set() for x in group for y in group if x!=y}
    for z in rows:
        last = None
        for t,x in enumerate(z):
            if x not in group:continue
            for y in group:
                if x!=y and y!=last:need[x,y].add(t)
            last=x
    def domain(x,y,j):
        possible = ((1<<N)-1) ^ (1<<j)
        for t in need[x,y]:possible &= after[t][j]
        for t in need[y,x]:possible &= ~after[t][j]
        return possible
    def visit(remaining):
        budget.step()
        if not remaining:return {}
        x = min(remaining,key=lambda x:(pop(remaining[x]),-sum(len(need[x,y]) for y in remaining if y!=x)))
        for j in members(remaining[x]):
            nxt = {y:d&domain(x,y,j) for y,d in remaining.items() if y!=x}
            if all(nxt.values()):
                ans = visit(nxt)
                if ans is not None:
                    ans[x]=j
                    return ans
        return None
    sol = visit({x:(1<<N)-1 for x in group})
    if sol is not None:
        assert len(set(sol.values()))==len(group)
        for row in rows:
            last = {}
            for t,y in enumerate(row):
                if y not in sol:continue
                q = sorted(group,key=lambda v:pos[t][sol[v]])
                if q[0]!=y:
                    assert last and q[0]==max(last,key=last.get) and q[1]==y
                last[y]=t
        return sol
    # Certify a rejection independently by masks over clocks. For x
    # to be forced above y it suffices that y is not the latest print.
    req = {}
    for x,y in it.permutations(group,2):
        bits = 0
        for row in rows:
            for t,v in enumerate(row):
                if v==x and next((u for u in reversed(row[:t]) if u in group),None)!=y:
                    bits |= 1<<t
        req[x,y]=bits
    assert req=={k:mask(ts) for k,ts in need.items()}
    @lru_cache(None)
    def choices(x,y,a):
        return {b for b in range(N) if b!=a and not req[x,y]&~history[a][b] and not req[y,x]&~history[b][a]}
    def check(left):
        budget.step()
        if not left:return True
        x = max(left,key=lambda v:(-len(left[v]),v))
        for a in sorted(left[x],reverse=True):
            nxt = {y:vals&choices(x,y,a) for y,vals in left.items() if x!=y}
            if all(nxt.values()) and check(nxt):return True
        return False
    assert not check({x:set(range(N)) for x in group})
    return None

def exact(N,k,pairs,large,budget):
    # Every feasible set here is hereditary, so any cover with fewer
    # groups can be split up. In the actual caller we return exactly k.
    stats = Counter()
    @lru_cache(None)
    def match(left):
        edges = [g for g in pairs if mask(g)&left==mask(g)]
        info = matching.certificate(edges)
        cut = set(info['cut'])
        avail = set(members(left))-cut
        # Independently count the residual components for the upper bound.
        graph = {x:set() for x in avail}
        for a,b in edges:
            if a in avail and b in avail:
                graph[a].add(b)
                graph[b].add(a)
        bound = len(cut)
        while avail:
            reach = {min(avail)}
            while True:
                more = set.union(reach,*(graph[x] for x in reach))
                if more==reach:break
                reach = more
            bound += len(reach)//2
            avail -= reach
        assert bound==info['size']
        stats['matching']+=1
        return tuple(mask(e) for e in info['pairs'])
    def walk(left,slots,opts):
        budget.step()
        stats['nodes']+=1
        if pop(left)<=2*slots:
            taken = match(left)[:max(0,pop(left)-slots)]
            if len(taken)>=pop(left)-slots:
                return taken+tuple(1<<x for x in members(left^sum(taken)))
        # Every group of m>=3 contributes m-2 to the needed excess.
        need = pop(left)-2*slots
        residual = opts
        hit = 0
        while residual and pop(hit)<need:
            freq = Counter(x for g in residual for x in members(g&~hit))
            hit |= 1<<max(freq,key=freq.get)
            residual = [g for g in residual if pop(g&~hit)>2]
        if pop(hit)<need:
            assert all(len(set(members(g))-set(members(hit)))<=2 for g in opts)
            assert pop(left^hit)>2*slots and not hit&~left
            stats['bounds']+=1
            return None
        # Nonpairs selected once in increasing index order. Every possible
        # next group is explored on a rejecting branch.
        if not opts:return None
        for i,g in enumerate(opts):
            sub = [v for v in opts[i+1:] if not v&g]
            ans = walk(left^g,slots-1,sub)
            if ans is not None:return (g,)+ans
        return None
    degree = Counter(x for g in large for x in members(g))
    order = sorted(large,key=lambda g:(-pop(g),sum(degree[x] for x in members(g)),g))
    out = walk((1<<N)-1,k,order)
    if out is not None:
        assert sorted(it.chain.from_iterable(map(members,out)))==list(range(N))
        assert len(out)<=k
        assert all(g in large or pop(g)==1 or tuple(members(g)) in pairs for g in out)
    return out,stats

def controls():
    rand = rng('inject')
    st = Counter()
    for j in range(52):
        size = 4+j%3
        pos = tuple(tuple(rand.sample(range(size),size)) for _ in range(1+j%9))
        rows = [[rand.randrange(size) for _ in pos] for _ in range(2+j%3)]
        budget = Budget()
        allowed = {1<<x for x in range(size)}
        for m in range(2,size+1):
            for g in it.combinations(range(size),m):
                good = False
                for a in it.permutations(range(size),m):
                    st['injections']+=1
                    mapping = dict(zip(g,a))
                    ok = True
                    for row in rows:
                        last = None
                        for q,x in zip(pos,row):
                            if x in mapping:
                                if x!=min(g,key=lambda y:q[mapping[y]]) and (last is None or
                                    x!=min(set(g)-{last},key=lambda y:q[mapping[y]])):
                                    ok=False
                                    break
                                last = x
                        if not ok:break
                    if ok:good=True
                assert (injection(rows,pos,g,budget) is not None)==good
                if good:allowed.add(mask(g))
        vals = {len(p) for p in partitions(size) if set(p)<=allowed}
        for a in range(1,size+1):
            out,_ = exact(size,a,{tuple(members(g)) for g in allowed if pop(g)==2},
                         [g for g in allowed if pop(g)>2],budget)
            assert (out is not None)==(a in vals)
            st['widths']+=1
    for lang,(alpha,txt) in enumerate(sources()):
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            m = rand.sample(range(n),n)
            pos = tuple(map(tuple,tables(si)[1-d]))
            priorities = [sorted(range(n),key=lambda x:q[m[x]]) for q in pos]
            skip = {x for x in sorted(alpha) if rand.getrandbits(1)}
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                rows.append(spell(txt[k:k+L+1-f],book,priorities,skip))
            budget = Budget()
            for group in pools(book).values():
                assert injection(rows,pos,group,budget)
                st['groups']+=1
            st['plants']+=1
    return st

def decide(rows,arms,B,f,r,msgs):
    budget = Budget()
    pairs = set.union(*(u for u,v,p in arms))
    ts = set.union(*(v for u,v,p in arms))
    opts = complete(ts)
    def find(g):
        for ps,tr,pos in arms:
            if pop(g)==2 and tuple(members(g)) not in ps:continue
            if not set(it.combinations(members(g),3))<=tr:continue
            m = injection(rows,pos,tuple(members(g)),budget)
            if m:return m,pos
        return None
    try:
        large = [g for g in opts if pop(g)==3 or find(g)]
        answer,detail = exact(n,37,pairs,large,budget)
        rec = dict(groups=Counter(map(pop,large)),cover=answer is not None,checks=detail)
        if answer:
            sol = list(answer)
            while len(sol)<37:
                g = max(sol,key=pop)
                sol.remove(g)
                sol.extend([g&-g,g&(g-1)])
            assert len(sol)==37
            mapping = {g:find(g) for g in sol}
            owner = {x:g for g in sol for x in members(g)}
            assert len(owner)==82
            for row,msg in zip(rows,msgs):
                prev = {}
                z = []
                for t,y in enumerate(row):
                    g = owner[y]
                    lab,pos = mapping[g]
                    win = min(lab,key=lambda x:pos[t][lab[x]])
                    if win!=y:
                        assert win==prev.get(g)
                        win = min(set(lab)-{win},key=lambda x:pos[t][lab[x]])
                    prev[g]=win
                    z.append(win)
                assert z==row and physical(B,f,r,z,msg[:f])==msg==encode(B,f,r,z,msg[:f])
            rec['replayed']=sum(map(len,rows))
        rec['nodes']=budget.nodes
        return rec
    except TimeoutError:return dict(cap=True,nodes=budget.nodes)

def run():
    t = time.monotonic()
    info = controls()
    print(info,flush=True)
    ref = json.loads((OUT/'packing.json').read_text())['data']
    data = {}
    with subprocess.Popen([str(GEN/'labels')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=native) as proc:
        for name,cells in it.groupby(cases(),lambda v:v[0]):
            def needed(k,key):return ref[name][k].get(key,{}).get('pass_bound',False)
            pooled = {}
            rec = data[name] = dict(cells={},pooled={})
            for _,cell,B,msgs,rows in cells:
                si,f,r,d = cell
                key = label(cell)
                trace = f'{stops[si][0]}-c{f}-{r}'
                if not rows or not (needed('cells',key) or needed('pooled',trace)):continue
                pos = tuple(map(tuple,tables(si)[1-d]))
                ps,ts,_ = task(proc,rows,pos)
                if needed('cells',key):rec['cells'][key] = decide(rows,[(ps,ts,pos)],B,f,r,msgs)
                if needed('pooled',trace):
                    pooled.setdefault(trace,(rows,[],B,f,r,msgs))[1].append((ps,ts,pos))
            for trace,params in pooled.items():rec['pooled'][trace]=decide(*params)
            print(name,[Counter(u.get('cover') for u in v.values()) for v in rec.values()],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    info['wall'] = time.monotonic()-t
    info['python_cpu'] = time.process_time()
    info['child_cpu'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    save('complete',dict(info=info,data=data))
    print(info)
if __name__=='__main__':run()
