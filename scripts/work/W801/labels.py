"""sh scripts/work/W801/build.sh labels && python3 -B scripts/work/W801/labels.py"""
from decision import *
import subprocess
import resource

def native():
    resource.setrlimit(resource.RLIMIT_CPU,(1450,1450))

def task(proc,rows,pos):
    size = len(pos[0])
    proc.stdin.write(f'{size} {len(rows)} {len(pos)} '+ ' '.join(map(str,it.chain(*pos)))+' '+c.pack(rows)+'\n')
    proc.stdin.flush()
    line = proc.stdout.readline()
    t,u,p,q,i,j,*nums = line.split()
    i,j = int(i),int(j)
    assert i+j==len(nums)
    def unpack(x,k):
        group = []
        for _ in range(k):
            x,r = divmod(x,size)
            group.append(r)
        assert not x and group==sorted(set(group),reverse=True)
        return tuple(reversed(group))
    pairs = {unpack(int(v),2) for v in nums[:i]}
    triples = {unpack(int(v),3) for v in nums[i:]}
    assert len(pairs)==i and len(triples)==j
    return pairs,triples,dict(primary=float(t),check=float(u),pair_injections=int(p),triple_trials=int(q))

def bounds(pairs,triples,size=82):
    # Every feasible set of size >=3 gives a complete set of feasible
    # triples. A transversal of these triples leaves groups of size <=2.
    seen = set(it.chain(*pairs))
    hit = []
    left = sorted(triples)
    while left:
        x = Counter(it.chain(*left)).most_common(1)[0][0]
        hit.append(x)
        left = [v for v in left if x not in v]
    other = set(range(size))-set(hit)
    assert all(len(set(g)&other)<=2 for g in triples)
    assert all(set(it.combinations(g,2))<=pairs for g in triples)
    components = [{x} for x in range(size)]
    for x,y in sorted(pairs):
        push = [v for v in components if x in v or y in v]
        components = [v for v in components if v not in push]+[set.union(*push)]
    assert sum(map(len,components))==size
    assert all(any(set(e)<=v for v in components) for e in pairs)
    # No nontrivial group can span components. Each component stripped
    # of hit ranks needs >=ceil(remaining/2), and at least one group.
    lower = sum(max(1,(len(group&other)+1)//2) for group in components)
    assert lower>=max(size-len(seen)+(bool(seen)),(size-len(hit)+1)//2)
    return dict(pairs=len(pairs),triples=len(triples),incident=len(seen),hit=len(hit),lower=lower)

def tiny(proc):
    rand = rng('label-tiny')
    st = Counter()
    for j in range(84):
        size = 4+j%3
        pos = [rand.sample(range(size),size) for _ in range(1+j%10)]
        rows = [[rand.randrange(size) for _ in range(len(pos))] for _ in range(1+j%4)]
        pairs,triples,meta = task(proc,rows,pos)
        ok = [set(),set()]
        for k in (2,3):
            for g in it.combinations(range(size),k):
                for mapped in it.permutations(range(size),k):
                    st['injections']+=1
                    m = dict(zip(g,mapped))
                    yes = True
                    for z in rows:
                        last = None
                        for t,x in enumerate(z):
                            if x not in m:continue
                            order = sorted(g,key=lambda v:pos[t][m[v]])
                            if x!=order[0] and not (order[0]==last and order[1]==x):
                                yes = False
                                break
                            last = x
                        if not yes:break
                    if yes:ok[k-2].add(g)
                    if yes and k==2:st['pair_injections']+=1
        assert ok==[pairs,triples]
        st['native_pairs']+=meta['pair_injections']
        bounds(pairs,triples,size)
        st['packets']+=1
    assert st['pair_injections']==st['native_pairs']
    return st

def plants(proc):
    st = Counter()
    for lang,(alpha,txt) in enumerate(sources()):
        rand = rng('label-test/'+str(lang))
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            m = rand.sample(range(n),n)
            pos = tables(si)[1-d]
            priorities = [sorted(range(n),key=lambda x:q[m[x]]) for q in pos]
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                z = []
                last = {}
                for t,x in enumerate(txt[k:k+L+1-f]):
                    omit = last.get(x,-1) if rand.getrandbits(1) and len(pools(book)[x])>1 else -1
                    y = next(y for y in priorities[t] if book[y]==x and y!=omit)
                    last[x] = y
                    z.append(y)
                rows.append(z)
            pairs,triples,_ = task(proc,rows,pos)
            for k,options in ((2,pairs),(3,triples)):
                legal = {u for g in pools(book).values() for u in it.combinations(g,k)}
                assert legal<=options
                st[f'size{k}']+=len(legal)
            assert bounds(pairs,triples)['lower']<=len(alpha)
            st['plants']+=1
    return st

def run():
    t = time.monotonic()
    with subprocess.Popen([str(GEN/'labels')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=native) as proc:
        info = dict(tiny=tiny(proc),plants=plants(proc))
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
                ps,ts,meta = task(proc,rows,tables(si)[1-d])
                data['cells'][key] = {**bounds(ps,ts),**meta}
                pair,triple = union.setdefault(f'{stops[si][0]}-c{f}-{r}',(set(),set()))
                pair.update(ps)
                triple.update(ts)
            data['pooled'] = {k:bounds(*v) for k,v in union.items()}
            print(name,[(k,min(r['lower'] for r in data[k].values() if 'lower' in r),
                        max(r['triples'] for r in data[k].values() if 'lower' in r)) for k in data],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    info['wall'] = time.monotonic()-t
    info['python_cpu'] = time.process_time()
    info['child_cpu'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    save('labels',dict(info=info,data=results))
    print(info)
if __name__=='__main__':run()
