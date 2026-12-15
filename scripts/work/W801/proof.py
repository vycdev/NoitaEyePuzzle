"""Different decomposition of a common-permutation rejection."""
from shared import *

def proof(N,k,domains):
    budget = Budget()
    stats = Counter()
    # Disjoint column numbers avoid any dependence on combined masks.
    items = [frozenset([*members(g),*(N+x for x in members(h))]) for g,v in domains.items() for h in v]
    two = [p for p in items if len(p)==4]
    large = [p for p in items if len(p)>4]
    def finish(left,choices,count):
        budget.step()
        stats['tail']+=1
        if not left:return count>=0
        if len(left)>4*count:return False
        options = {x:[] for x in left}
        for p in choices:
            for x in p:options[x].append(p)
        x = min(options,key=lambda y:len(options[y]))
        for p in options[x]:
            if finish(left-p,[q for q in choices if p.isdisjoint(q)],count-1):return True
        if len(left)<4*count:
            for v in left:
                if (v<N)!=(x<N):
                    if finish(left-{x,v},[q for q in choices if v not in q and x not in q],count-1):return True
        return False

    def check(left,candidates,slots):
        budget.step()
        stats['nodes']+=1
        diff = len(left)//2-2*slots
        if diff<=0 and finish(left,[g for g in two if g<=left],slots):return True
        if not candidates:return False
        for offset in (0,N):
            triples = {g for item in candidates for g in it.combinations(sorted(x for x in item if offset<=x<offset+N),3)}
            taken = set()
            while triples and len(taken)<diff:
                y = Counter(it.chain(*triples)).most_common(1)[0][0]
                triples = {p for p in triples if y not in p}
                taken.add(y)
            if len(taken)<diff:
                assert all(len(item-taken)<=len(item)//2+2 for item in candidates)
                stats['rank' if not offset else 'label']+=1
                return False
        x = Counter(y for item in candidates for y in item if y<N).most_common(1)[0][0]
        if check(left,[g for g in candidates if x not in g],slots):return True
        for p in candidates:
            if x in p and check(left-p,[q for q in candidates if p.isdisjoint(q)],slots-1):return True
        return False
    result = check(set(range(N*2)),large,k)
    return result,stats

def run():
    t = time.process_time()
    rand = rng('proof')
    st = Counter()
    for j in range(32):
        N = 4+j%3
        pos = tuple(tuple(rand.sample(range(N),N)) for _ in range(1+j%9))
        rows = [[rand.randrange(N) for _ in pos] for _ in range(1+j%3)]
        ps,ts = [{g for g in it.combinations(range(N),k) if injection(rows,pos,g,Budget())} for k in (2,3)]
        opts = mappings(rows,pos,ps,ts,True)
        good = set()
        for perm in it.permutations(range(N)):
            legal = set()
            for u in range(1,1<<N):
                valid = True
                g = list(members(u))
                for z in rows:
                    last = -1
                    for t,x in enumerate(z):
                        if x in g:
                            order = sorted(g,key=lambda v:pos[t][perm[v]])
                            if x!=order[0] and not (order[0]==last and order[1]==x):valid=False
                            last=x
                if valid:legal.add(u)
            for p in partitions(N):
                st['books']+=1
                if set(p)<=legal:good.add(len(p))
        for k in range(1,N+1):
            yes,_ = proof(N,k,opts)
            assert yes==(k in good)
            st['tiny']+=1
    print(st,flush=True)
    ref = json.loads((OUT/'shared.json').read_text())['data']
    data = {}
    with subprocess.Popen([str(GEN/'labels')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=native) as proc:
        for name,cell,B,msgs,rows in cases():
            key = name+'/'+label(cell)
            if key not in ref or 'alias' in ref[key]:continue
            si,f,r,d = cell
            pos = tuple(map(tuple,tables(si)[1-d]))
            ps,ts,_ = task(proc,rows,pos)
            opts = mappings(rows,pos,ps,ts,True)
            yes,stats = proof(82,37,opts)
            assert yes==ref[key]['cover']
            data[key] = dict(cover=yes,stats=stats)
            print(key,data[key],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    save('proof',dict(controls=st,cpu=time.process_time()-t,data=data))
if __name__=='__main__':run()
