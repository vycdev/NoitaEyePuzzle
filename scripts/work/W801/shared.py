"""A single anonymous rank-to-shuffle permutation across groups. No key output."""
from complete import *

def mappings(rows,pos,pairs,triples,reverse=False):
    N = len(pos[0])
    after,history = signs(pos)
    result = {}
    ok = {}
    visits = [[] for _ in range(N)]
    for p,z in enumerate(rows):
        for t,x in enumerate(z):visits[x].append((p,t))
    # Pair lists by clock intersections or signatures, including absent labels.
    for x,y in sorted(pairs):
        if not reverse:
            needed = {x:set(),y:set()}
            for z in rows:
                last = None
                for t,v in enumerate(z):
                    if v==x or v==y:
                        if last==v or last is None:needed[v].add(t)
                        last=v
            for a in range(N):
                js = ((1<<N)-1) ^ (1<<a)
                for t in needed[x]:js &= after[t][a]
                for t in needed[y]:js &= ~after[t][a]
                if js:ok[x,y,a]=js
        else:
            def relevant(u,v):
                return mask(set(t for p,t in visits[u] if v not in rows[p][:t] or
                        (u in rows[p][:t] and rows[p][:t][::-1].index(u)<rows[p][:t][::-1].index(v))))
            h,l = relevant(x,y),relevant(y,x)
            for b in range(N):
                aa = mask(a for a in range(N) if a!=b and not h&~history[a][b] and not l&~history[b][a])
                if aa:ok[y,x,b]=aa
        g = (1<<x)|(1<<y)
        table = result[g] = {}
        for a in range(N):
            for d in members(ok.get((y,x,a) if reverse else (x,y,a),0)):
                table[(1<<a)|(1<<d)] = (d,a) if reverse else (a,d)
        assert table
    for g in complete(triples):
        seq = list(members(g))
        projected = [sorted((t,x) for x in seq for p,t in visits[x] if p==i) for i in range(len(rows))]
        def extend(rest,assigned):
            if not rest:
                if reverse:
                    for part in projected:
                        last = {}
                        for t,x in part:
                            higher = [y for y in seq if pos[t][assigned[y]]<pos[t][assigned[x]]]
                            if higher and (not last or higher!=[max(last,key=last.get)]):return
                            last[x]=t
                else:
                    for part in projected:
                        previous = None
                        for t,x in part:
                            if any(pos[t][assigned[y]]<pos[t][assigned[x]] for y in seq if y!=previous):return
                            previous=x
                result.setdefault(g,{})[mask(assigned.values())]=tuple(assigned[x] for x in seq)
                return
            x = rest[0]
            cand = (1<<N)-1
            for y,j in assigned.items():cand &= ok.get((y,x,j),0)
            for v in members(cand):
                assigned[x]=v
                extend(rest[1:],assigned)
                del assigned[x]
        extend(seq[::-1] if reverse else seq,{})
    return result

def combined(N,k,domains,alt):
    # A row uses the lower N bits for ranks and upper N for labels.
    rows = sorted({g|h<<N for g,team in domains.items() for h in team},reverse=alt)
    big = [g for g in rows if pop(g)>4]
    small = [g for g in rows if pop(g)==4]
    freq = Counter(x for g in big for x in members(g))
    big.sort(key=lambda g:(-pop(g),sum(freq[x] for x in members(g))))
    by = [0]*(2*N)
    for i,g in enumerate(small):
        for x in members(g):by[x]|=1<<i
    def exclude(live,g):
        for x in members(g):live &= ~by[x]
        return live
    st = Counter()
    budget = Budget()
    side = (1<<N)-1
    def pairs(active,live,need):
        budget.step()
        st['pair_nodes']+=1
        if need<=0:return ()
        ranks,labels = active&side,active>>N
        if min(pop(ranks),pop(labels))<need*2:return None
        best = 1+len(small)
        column = None
        for x in members(active):
            q = by[x]&live
            degree = q.bit_count() if hasattr(int,'bit_count') else pop(q)
            if degree<best or (alt and degree==best):
                best,column = degree,x
                if best==0:break
        x = column
        q = by[x]&live
        for i in members(q):
            g = small[i]
            ans = pairs(active^g,exclude(live,g),need-1)
            if ans is not None:return (g,)+ans
        # A surplus rank or column may be left out. Their counts are
        # automatically equal when the target number of pairs is taken.
        if pop(labels if x>=N else ranks)>2*need:
            return pairs(active^(1<<x),live&~by[x],need)
        return None
    def search(active,candidates,live,slots):
        budget.step()
        st['large_nodes']+=1
        left = pop(active)//2
        if left<=2*slots:
            ans = pairs(active,live,left-slots)
            if ans is not None:return ans
        else:
            need = left-2*slots
            # Any disjoint selection is disjoint on each projection.
            for shift in ((N,0) if alt else (0,N)):
                live_sets = {(g>>shift)&side for g in candidates}
                hit = 0
                while live_sets and pop(hit)<need:
                    deg = Counter(x for g in live_sets for x in members(g&~hit))
                    hit |= 1<<max(deg,key=deg.get)
                    live_sets = {g for g in live_sets if pop(g&~hit)>2}
                if pop(hit)<need:
                    assert all(pop(((g>>shift)&side)&~hit)<=2 for g in candidates)
                    st['label_bound' if shift else 'rank_bound']+=1
                    return None
        for j,g in enumerate(candidates):
            tail = [a for a in candidates[j+1:] if not a&g]
            ans = search(active^g,tail,exclude(live,g),slots-1)
            if ans is not None:return (g,)+ans
        return None
    try:
        answer = search((1<<(2*N))-1,big,(1<<len(small))-1,k)
    except TimeoutError:
        st['cap']=True
        return None,dict(st)
    if answer is None:return None,dict(st)
    left = (1<<(2*N))-1
    out = []
    for g in answer:
        assert g&left==g
        left ^= g
        rankset,lab = g&side,g>>N
        out.append(dict(zip(members(rankset),domains[rankset][lab])))
    out += [{x:a} for x,a in zip(members(left&side),members(left>>N))]
    while len(out)<k:
        h = max(out,key=len)
        x = min(h)
        out.append({x:h.pop(x)})
    assert len(out)==k
    return out,dict(st)

def replay_global(rows,pos,answer):
    N = len(pos[0])
    assert sorted(x for h in answer for x in h)==list(range(N))
    assert sorted(a for h in answer for a in h.values())==list(range(N))
    book = {x:j for j,h in enumerate(answer) for x in h}
    schedule = [[sorted(h,key=lambda x:q[h[x]]) for q in pos] for h in answer]
    for z in rows:
        last = {}
        out = []
        for t,x in enumerate(z):
            j = book[x]
            order = schedule[j][t]
            win = order[0]
            if win!=x:
                assert last.get(j)==win
                win = order[1]
            last[j]=win
            out.append(win)
        assert out==z

def control():
    rand = rng('shared')
    st = Counter()
    for j in range(36):
        N = 4+j%3
        pos = tuple(tuple(rand.sample(range(N),N)) for _ in range(1+j%9))
        rows = [[rand.randrange(N) for _ in pos] for _ in range(1+j%3)]
        groups = [g for k in (2,3) for g in it.combinations(range(N),k)]
        ps,ts = [{g for g in groups if len(g)==k and injection(rows,pos,g,Budget())} for k in (2,3)]
        maps = mappings(rows,pos,ps,ts)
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
            for alt in (0,1):
                ans,_ = combined(N,k,maps,alt)
                assert (ans is not None)==(k in good)
                if ans:replay_global(rows,pos,ans)
                st['decisions']+=1
    for lang,(alpha,txt) in enumerate(sources()):
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            m = rand.sample(range(n),n)
            pos = tuple(map(tuple,tables(si)[1-d]))
            priorities = [sorted(range(n),key=lambda x:q[m[x]]) for q in pos]
            skip = {x for x in alpha if rand.getrandbits(1)}
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                rows.append(spell(txt[k:k+L+1-f],book,priorities,skip))
            assigned = {mask(g):{mask(m[x] for x in g):tuple(m[x] for x in g)}
                        for g in pools(book).values() if len(g)>1}
            ans,_ = combined(n,len(alpha),assigned,j%2)
            assert ans
            replay_global(rows,pos,ans)
            st['plants']+=1
    return st

def run():
    t = time.monotonic()
    info = control()
    print(info,flush=True)
    ref = json.loads((OUT/'complete.json').read_text())['data']
    data = {}
    cache = {}
    with subprocess.Popen([str(GEN/'labels')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=native) as proc:
        for name,cell,B,msgs,rows in cases():
            key = label(cell)
            if not ref[name]['cells'].get(key,{}).get('cover'):continue
            si,f,r,d = cell
            pos = tuple(map(tuple,tables(si)[1-d]))
            order = list(dict.fromkeys(it.chain(*rows)))
            assert len(order)==n
            canon = (si,d,tuple(tuple(order.index(y) for y in z) for z in rows))
            rec = data[name+'/'+key] = {}
            if canon in cache:
                original,vocab,answer = cache[canon]
                rec['alias'] = original
                if answer:answer = [{order[vocab.index(y)]:a for y,a in h.items()} for h in answer]
            else:
                ps,ts,_ = task(proc,rows,pos)
                opt = mappings(rows,pos,ps,ts)
                reverse = mappings(rows,pos,ps,ts,True)
                assert {k:set(v) for k,v in opt.items()}=={k:set(v) for k,v in reverse.items()}
                rec['domains'] = Counter(pop(g) for g,v in opt.items() for _ in v)
                print(name,key,rec,flush=True)
                answer,a = combined(n,37,opt,False)
                check,b0 = combined(n,37,reverse,True)
                assert (answer is None)==(check is None) or a.get('cap') or b0.get('cap')
                if check:replay_global(rows,pos,check)
                rec.update(primary=a,checker=b0)
                cache[canon]=(name+'/'+key,order,answer)
            rec['cover'] = answer is not None
            if answer:
                replay_global(rows,pos,answer)
                assert all(physical(B,f,r,z,m[:f])==m==encode(B,f,r,z,m[:f]) for z,m in zip(rows,msgs))
                rec['events']=sum(map(len,rows))
            print(name,key,rec,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    info['wall'] = time.monotonic()-t
    info['python_cpu'] = time.process_time()
    info['child_cpu'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    save('shared',dict(info=info,data=data))
    print(info)
if __name__=='__main__':run()
