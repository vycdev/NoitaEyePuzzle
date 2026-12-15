"""python3 -B scripts/work/W801/main.py from repository root."""
from decision import *
import resource
import statistics

def partitions(size):
    if size==0:
        yield ()
        return
    for p in partitions(size-1):
        yield p+(1<<(size-1),)
        for i in range(len(p)):
            yield p[:i]+(p[i]|1<<(size-1),)+p[i+1:]

def exhaustive(rows,order,size,st):
    # Enumerate anonymous books and every nonsingleton policy, then
    # physically strike the skipped spelling from each priority list.
    feasible = set()
    for part in partitions(size):
        st['partitions']+=1
        many = [g for g in part if pop(g)>1]
        locations = {x:g for g in part for x in members(g)}
        for bits in it.product((0,1),repeat=len(many)):
            skip = set(it.compress(many,bits))
            st['settings']+=1
            ok = True
            for z in rows:
                last = {}
                for row,y in zip(order,z):
                    g = locations[y]
                    allowed = [x for x in row if locations[x]==g]
                    if g in skip and g in last:allowed.remove(last[g])
                    if allowed[0]!=y:
                        ok = False
                        break
                    last[g] = y
                if not ok:break
            if ok:
                st['valid']+=1
                feasible.add(len(part))
    return feasible

def tiny():
    rand = rng('tiny')
    st = Counter()
    for i in range(120):
        size = 4+i%3
        t = i//3%10
        order = [rand.sample(range(size),size) for _ in range(t)]
        pos = [invert(row) for row in order]
        rows = [[rand.randrange(size) for _ in range(t)] for _ in range(1+i//30)]
        rec = summary(rows,order,pos,size,range(1,size+1))
        expected = exhaustive(rows,order,size,st)
        checks,_ = get_groups(rows,order,pos,size)
        for g in range(1,(1<<size)):
            group = set(members(g))
            policies = 0
            for k in (0,1):
                valid = True
                for z in rows:
                    prev = None
                    for y,q in zip(z,order):
                        if y in group:
                            if y!=next(x for x in q if x in group and
                                       (not k or x!=prev or len(group)==1)):
                                valid = False
                            prev = y
                if valid:policies |= 1<<k
            assert policies==(3 if len(group)==1 else checks.get(g,0))
            st['subsets']+=1
        for a,res in rec['decisions'].items():
            assert res['pass_cover']==(a in expected)
            st['yes' if a in expected else 'no']+=1
        st['packets']+=1
    return st

def plants():
    st = Counter()
    ds = w.decks()
    for lang,(alphabet,txt) in enumerate(sources()):
        rand = rng(f'plants/{lang}')
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            order,pos = tables(si)[d],tables(si)[1-d]
            B = ds[stops[si][0]]
            chart,key = b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3%9]
            book = books()[lang,chart,key]
            if j%3==1:
                book = ''.join(rand.sample(book,82))
            groups = pools(book)
            many = sorted(x for x,g in groups.items() if len(g)>1)
            skip = [set(many),set(many[::2]),set()][j%3]
            a = many[0]
            segments,rows,msgs = [],[],[]
            for panel,L in enumerate(lengths):
                off = rand.randrange(len(txt)-L+1)
                m = txt[off:off+L+1-f]
                if panel==0:
                    m = a+m[1:61].replace(a,many[1])+a+m[62:]
                segments.append(m)
                z = spell(m,book,order,skip)
                rows.append(z)
                head = [b.C0[panel],66,5][:f]
                msgs.append(encode(B,f,r,z,head))
                assert ''.join(book[y] for y in z)==m
                last = {}
                for t,x in enumerate(m):
                    if x not in last:st['first']+=1
                    elif len(groups[x])==1:st['singleton']+=1
                    else:
                        st['skip' if x in skip else 'ordinary']+=1
                        if t-last[x]>=60:st['gap60']+=1
                        if x in skip and z[t]!=next(y for y in order[t] if book[y]==x):
                            st['changed']+=1
                    last[x]=t
                for q,v in [(pos,order),(order,pos)]:
                    result = literal(z,book,q)
                    assert result==check_literal(z,book,v)
                    if len(skip)==len(many) and q is pos:
                        assert result==(len(z),'ok')
                        st['literal']+=1
            assert rows==observe(B,f,r,msgs)
            graph = relation(rows,pos,n)
            edges,events = independent(rows,order,n)
            assert graph==list(map(mask,edges))
            wrong = False
            for x,g in groups.items():
                u = mask(g)
                assert all(not ((u^(1<<y))&~graph[y]) for y in g)
                h = legality(rows,pos,u)
                assert h==scan(events,u) and (h & (2 if x in skip else 1))
                if not legality(rows,order,u)&(2 if x in skip else 1):wrong=True
                st['groups']+=1
            assert wrong
            st['wrong_direction_failed']+=1
            checks = {mask(g):legality(rows,pos,mask(g)) for g in groups.values() if len(g)>1}
            for a,sol,rec in decisions(n,[len(groups)],checks):
                assert sol and set(sol)=={mask(g) for g in groups.values()}
                replay(rows,order,*as_book(n,sol,checks))
            st['packets']+=1
            st['events']+=sum(map(len,rows))
    return st

def forks():
    records = {}
    for lang,(alpha,txt) in enumerate(sources()):
        variants = [v for k,v in books().items() if k[0]==lang]
        for k in (1,2,3,4):
            rand = rng(f'fork/{lang}/{k}')
            data = {reader:[] for reader in READ}
            for j in range(2000):
                si,f,r,d = settings[j%36]
                # Traverse the product before repeating any (cell,book).
                book = variants[(j//36+j%36)%27]
                B,order = w.decks()[stops[si][0]],tables(si)[d]
                off = rand.randrange(len(txt)-64+1)
                a = txt[off:off+64]
                edit = ''.join(rand.choice(alpha.replace(x,'')) for x in a[20:20+k])
                pair = [a,a[:20]+edit+a[20+k:]]
                head = [b.C0[0],66,5][:f]
                out = []
                for m in pair:
                    z = spell(m,book,order,alpha)
                    v = physical(B,f,r,z,head)
                    if j<72:
                        assert v==encode(B,f,r,z,head)
                        assert check_literal(z,book,order)==(64,'ok')
                    out.append(v[f:])
                x,y = out
                assert x[:20]==y[:20] and x[20]!=y[20]
                fork = next((i for i in range(1,40) if x[20+i:24+i]==y[20+i:24+i]),40)
                data[r].append(fork)
            data['all'] = list(it.chain.from_iterable(data.values()))
            records[f'{lang}/{k}'] = {r:dict(n=len(v),median=statistics.median(v),short=sum(x<=4 for x in v),
                           censored=v.count(40),hist=Counter(v)) for r,v in data.items()}
    return records

def controls():
    t = time.process_time()
    info = dict(books=len(books()),distinct=len(set(books().values())),
                partitions=len({tuple(sorted(pools(v).values())) for v in books().values()}),
                sources=list(len(t) for a,t in sources()),tiny=tiny(),plants=plants())
    print(info,flush=True)
    info['forks'] = forks()
    info['cpu'] = time.process_time()-t
    save('controls',info)
    return info

def experiment():
    t = time.process_time()
    records = {}
    for name,cell,B,msgs,rows in cases():
        si,f,r,d = cell
        key = label(cell)
        rec = records.setdefault(name,{})
        if rows is None:
            rec[key] = dict(forbidden=True)
            continue
        order,pos = tables(si)[d],tables(si)[1-d]
        bylang = {}
        for (lang,chart,keyword),book in books().items():
            stats = bylang.setdefault(lang,dict(hist=Counter(),cause=Counter(),complete=0,best=-1,all9=0))
            good = 0
            for j,z in enumerate(rows):
                h = literal(z,book,pos)
                assert h==check_literal(z,book,order)
                k,reason = h
                stats['hist'][k]+=1
                stats['cause'][reason]+=1
                if k>stats['best']:
                    stats.update(best=k,example=[chart,keyword,j])
                if reason=='ok':
                    stats['complete']+=1
                    good+=1
                    txt = ''.join(book[y] for y in z)
                    assert spell(txt,book,order,set(book))==z
                    assert physical(B,f,r,z,msgs[j][:f])==msgs[j]
                    print('READ',name,key,lang,chart,keyword,j,txt,flush=True)
            stats['all9']+=int(good==9)
        rec[key] = dict(literal=bylang,trace=sha(b''.join(map(bytes,rows))))
    lt = time.process_time()-t
    save('literal',dict(cpu=lt,data=records))
    print('Literal CPU',lt,flush=True)
    results = {}
    for name,cell,B,msgs,rows in cases():
        si,f,r,d = cell
        key = label(cell)
        rec = results.setdefault(name,{})
        if rows is None:
            rec[key]=dict(forbidden=True)
            continue
        assert records[name][key]['trace']==sha(b''.join(map(bytes,rows)))
        order,pos = tables(si)[d],tables(si)[1-d]
        rec[key] = summary(rows,order,pos)
        if name=='eyes':
            print(key,rec[key]['edges'],rec[key]['policy'],flush=True)
    save('cover',dict(cpu=time.process_time()-t-lt,data=results))

if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(1500,1500))
    t = time.monotonic()
    controls()
    experiment()
    print('wall',time.monotonic()-t,'cpu',time.process_time())
