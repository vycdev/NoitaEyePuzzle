"""Follow-ups 1b,c. Same packets and anonymous pair/triple generator."""
from labels import *

def strengthened(proc,rows,pos):
    size = len(pos[0])
    proc.stdin.write(f'{size} {len(rows)} {len(pos)} '+ ' '.join(map(str,it.chain(*pos)))+' '+c.pack(rows)+'\n')
    proc.stdin.flush()
    t,u,p,q,i,j,*nums = proc.stdout.readline().split()
    i,j = int(i),int(j)
    assert 2*i+j==len(nums)
    pairs = [divmod(int(v),size) for v in nums[:i]]
    triples = {(*divmod(int(v)//size,size),int(v)%size) for v in nums[i:i+j]}
    flags = list(map(int,nums[i+j:]))
    strict = {g for g,v in zip(pairs,flags) if v}
    return set(pairs),triples,strict

def cert(pairs,triples,size):
    adj = [set() for _ in range(size)]
    for x,y in pairs:
        adj[x].add(y)
        adj[y].add(x)
    best = [0]*size
    def consider(live,heavy):
        nonlocal best
        if len(live)+2*len(heavy)<=sum(best):return
        remaining = [g for g in sorted(triples) if all(x in live for x in g)]
        while remaining:
            freq = Counter(it.chain(*remaining))
            x = max(freq,key=lambda x:(freq[x],len(adj[x])))
            live = live-{x}
            remaining = [g for g in remaining if x not in g]
        w = [2 if x in heavy or x in live and not adj[x]&live else int(x in live) for x in range(size)]
        if sum(w)>sum(best):best = w
    for how in range(3):
        live,heavy = set(range(size)),set()
        consider(live,heavy)
        while live:
            degree = {x:len(adj[x]&live) for x in live}
            def score(x):
                if how==0:return degree[x],x
                if how==1:return degree[x],-sum(degree[y] for y in adj[x]&live),x
                return (degree[x]+1)**2/(1+sum(degree[y] for y in adj[x]&live)),x
            v = min(live,key=score)
            heavy.add(v)
            live -= adj[v]|{v}
            consider(live,heavy)
    assert set(best)<={0,1,2}
    assert all(best[x]+best[y]<=2 for x,y in pairs)
    assert all(min(best[i] for i in g)==0 for g in triples)
    return best

def bound2(ps,ts,strict,size=82):
    # All rank edges of an actual permanent group are included.
    es = strict|{p for g in ts for p in it.combinations(g,2)}
    assert es<=ps
    wc = cert(ps,ts,size)
    wp = cert(es,ts,size)
    def report(w):
        nz = {i for i,x in enumerate(w) if x}
        heavy = {i for i,x in enumerate(w) if x>1}
        assert len(nz)+len(heavy)==sum(w)
        return (sum(w)+1)//2
    return dict(optional=report(wc),permanent=max(report(wp),bounds(es,ts,size)['lower']),
                permanent_pairs=len(strict),incident=len(set(it.chain(*es))))

def check(proc):
    st = Counter()
    rand = rng('weights')
    for j in range(60):
        size = 4+j%3
        pos = [rand.sample(range(size),size) for _ in range(1+j%10)]
        rows = [[rand.randrange(size) for _ in range(len(pos))] for _ in range(1+j%4)]
        ps,ts,strict = strengthened(proc,rows,pos)
        expected = set()
        for g in it.combinations(range(size),2):
            for a,d in it.permutations(range(size),2):
                new = [[row[a],row[d]] for row in pos]
                flat = [[g.index(x) if x in g else 2 for x in z] for z in rows]
                if legality(flat,new,3):expected.add(g)
                st['pair_injections']+=1
        assert strict==expected
        bound2(ps,ts,strict,size)
    for lang,(alpha,txt) in enumerate(sources()):
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            m = rand.sample(range(n),n)
            pos = tables(si)[1-d]
            priorities = [sorted(range(n),key=lambda x:q[m[x]]) for q in pos]
            skip = {x for x in alpha if rand.getrandbits(1)}
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                rows.append(spell(txt[k:k+L+1-f],book,priorities,skip))
            ps,ts,strict = strengthened(proc,rows,pos)
            es = strict|{p for g in ts for p in it.combinations(g,2)}
            weights = [cert(e,ts,n) for e in (ps,es)]
            for x,g in pools(book).items():
                assert set(it.combinations(g,2))<=es
                if x not in skip or len(g)==2:assert set(it.combinations(g,2))<=strict
                assert all(sum(w[i] for i in g)<=2 for w in weights)
                st['groups']+=1
            assert bound2(ps,ts,strict)['permanent']<=len(alpha)
            st['plants']+=1
    return st

def run():
    t = time.monotonic()
    ref = json.loads((OUT/'labels.json').read_text())['data']
    with subprocess.Popen([str(GEN/'labels'),'strict'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=native) as proc:
        info = check(proc)
        print(info,flush=True)
        results = {}
        for name,group in it.groupby(cases(),lambda v:v[0]):
            data = results[name] = dict(cells={},pooled={})
            union = {}
            for _,cell,B,msgs,rows in group:
                si,f,r,d = cell
                key = label(cell)
                if rows is None:
                    data['cells'][key] = dict(forbidden=True)
                    continue
                ps,ts,strict = strengthened(proc,rows,tables(si)[1-d])
                assert all(ref[name]['cells'][key][k]==v for k,v in bounds(ps,ts).items())
                data['cells'][key] = bound2(ps,ts,strict)
                sets = union.setdefault(f'{stops[si][0]}-c{f}-{r}',(set(),set(),set()))
                for x,y in zip(sets,(ps,ts,strict)):x.update(y)
            data['pooled'] = {k:bound2(*v) for k,v in union.items()}
            print(name,[[min(r[q] for r in data[k].values() if q in r) for q in ('optional','permanent')] for k in data],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    info['wall'] = time.monotonic()-t
    info['python_cpu'] = time.process_time()
    info['child_cpu'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    save('weights',dict(info=info,data=results))
    print(info)
if __name__=='__main__':run()
