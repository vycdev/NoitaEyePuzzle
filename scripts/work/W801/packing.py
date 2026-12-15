"""Follow-up 1d. Grant all pairs. Bound excess via disjoint complete subsets."""
from labels import *
from main import partitions

def complete(triples):
    vertices = sorted(set(it.chain(*triples)))
    def extend(group):
        yield mask(group)
        for x in vertices:
            if x>group[-1] and all((a,b,x) in triples for a,b in it.combinations(group,2)):
                yield from extend(group+(x,))
    allsets = {x for g in triples for x in extend(g)}
    faces = set(triples)
    verify = set()
    while faces:
        verify.update(map(mask,faces))
        parents = {}
        for g in faces:parents.setdefault(g[:-1],[]).append(g[-1])
        new = set()
        for base,ends in parents.items():
            for a,b in it.combinations(sorted(ends),2):
                g = base+(a,b)
                if set(it.combinations(g,len(g)-1))<=faces:new.add(g)
        faces = new
    assert allsets==verify
    return sorted(allsets,key=lambda v:(-pop(v),v))

def pack(triples,goal=8):
    groups = complete(triples)
    cost = {g:pop(g)-2 for g in groups}
    counter = [0,0]
    def visit(live,need,route):
        counter[route]+=1
        if counter[route]>2000000:raise TimeoutError
        if need<=0:return ()
        if not live:return None
        degree = Counter(i for g in live for i in members(g))
        if len(degree)<need+2:return None
        if route==0:
            # Remove a high-degree vertex, or pay for a group using it.
            bit = 1<<max(degree,key=degree.get)
            take = [g for g in live if g&bit]
            for g in take:
                res = visit([u for u in live if not g&u],need-cost[g],0)
                if res is not None:return (g,)+res
            return visit([u for u in live if not u&bit],need,0)
        # Second proof: hit triples greedily until the residual groups
        # can retain at most two vertices, bounding total remaining excess.
        remaining = list(live)
        cover = 0
        while remaining and pop(cover)<need:
            freq = Counter(i for g in remaining for i in members(g&~cover))
            cover |= 1<<max(freq,key=freq.get)
            remaining = [g for g in remaining if pop(g&~cover)>2]
        if pop(cover)<need:
            assert all(pop(g&cover)>=cost[g] for g in live)
            return None
        # Branch on the first *group*, ordered by fewest conflicts.
        s = sorted(live,key=lambda g:sum(degree[i] for i in members(g)))
        for j,g in enumerate(s):
            res = visit([u for u in s[j+1:] if u&g==0],need-cost[g],1)
            if res is not None:return (g,)+res
        return None
    status = []
    for r in range(2):
        try:
            ans = visit(groups,goal,r)
            if ans is not None:
                assert sum(cost[g] for g in ans)>=goal
                assert not any(x&y for x,y in it.combinations(ans,2))
                assert all(set(it.combinations(members(g),3))<=triples for g in ans)
            status.append(ans is not None)
        except TimeoutError:status.append(None)
    assert None in status or status[0]==status[1]
    return dict(pass_bound=None if None in status else status[0],nodes=counter,groups=Counter(map(pop,groups)))

def controls():
    r = rng('pack')
    st = Counter()
    for i in range(64):
        size = 5+i%4
        ts = {g for g in it.combinations(range(size),3) if r.random()<(i//4+1)/16}
        maximum = 0
        for part in partitions(size):
            st['partitions']+=1
            if all(set(it.combinations(members(g),3))<=ts for g in part):
                maximum = max(maximum,sum(max(0,pop(g)-2) for g in part))
        for goal in (max(1,maximum),maximum+1):
            assert pack(ts,goal)['pass_bound']==(goal<=maximum)
            st['tests']+=1
    for i in range(48):
        book = books()[i%2,b.CHARTS[i%3],(('',)+b.KEYWORDS)[i//6]]
        m = r.sample(range(82),82)
        ts = {tuple(sorted(m[x] for x in g)) for group in pools(book).values() for g in it.combinations(group,3)}
        assert pack(ts)['pass_bound']
        st['full']+=1
    return st

def run():
    t = time.monotonic()
    info = controls()
    print(info,flush=True)
    ref1,ref2 = [json.loads((OUT/(k+'.json')).read_text())['data'] for k in ('labels','weights')]
    data = {}
    with subprocess.Popen([str(GEN/'labels')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=native) as proc:
        for name,cells in it.groupby(cases(),lambda v:v[0]):
            def needed(k,key):
                return max(ref1[name][k][key]['lower'],ref2[name][k][key]['optional'])<=37
            pooled = {}
            rec = data[name] = dict(cells={},pooled={})
            for _,cell,B,msgs,rows in cells:
                si,f,r,d = cell
                key = label(cell)
                trace = f'{stops[si][0]}-c{f}-{r}'
                if not rows or not (needed('cells',key) or needed('pooled',trace)):continue
                ps,ts,_ = task(proc,rows,tables(si)[1-d])
                assert len(ts)==ref1[name]['cells'][key]['triples']
                if needed('cells',key):rec['cells'][key] = pack(ts)
                if needed('pooled',trace):pooled.setdefault(trace,set()).update(ts)
            for trace,ts in pooled.items():
                assert len(ts)==ref1[name]['pooled'][trace]['triples']
                rec['pooled'][trace] = pack(ts)
            print(name,[Counter(u['pass_bound'] for u in v.values()) for v in rec.values()],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    info['wall'] = time.monotonic()-t
    info['python_cpu'] = time.process_time()
    info['child_cpu'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    save('packing',dict(info=info,data=data))
    print(info)
if __name__=='__main__':run()
