"""Small direct oracles, full-length truth tests, and fork distributions."""
from common import *
import arm_b,pack,statistics
import plants as P

def partitions(n):
    def go(seq,m):
        if len(seq)==n: yield seq
        else:
            for x in range(m+1): yield from go(seq+[x],max(m,x+1))
    yield from go([0],1)

def direct(ev,turn,book,s,dr):
    # Enumerate ordinal selections attainable by one draw on the exact rational grid.
    n=len(book)
    mem=L.make_pools(book)
    clock=defaultdict(list)
    for g,y,t in ev:
        cycle=book[turn[g]:]+book[:turn[g]]
        k=cycle[y]
        clock[t].append((cycle[:y].count(k),len(mem[k])))
    for t,pairs in clock.items():
        if dr:
            if not all(L.ORD[s](m,dr[t])==o for o,m in pairs):return False
        else:
            # 120 is divisible by 1..6 and by 2,4,6,8,10
            if not any(all((m*r//120 if s=='F' else ((m-1)*r+60)//120)==o for o,m in pairs) for r in range(120)):return False
    return True

def tiny():
    rng=random.Random(775); stats=Counter()
    for trial in range(120):
        n=4+trial%3
        s='RF'[trial%2]; A=1+rng.randrange(n)
        dr=L.draws(rng.choice(L.NAMED)[1],7)
        ev=sorted(set((rng.randrange(3),rng.randrange(n),rng.randrange(7)) for _ in range(rng.randint(4,23))))
        turn=list(range(n))+[0]
        cons=events(ev,turn,n)
        q,nodes=pack.pools(cons,n)
        sets=set()
        for mask in range(1,1<<n):
            if mask.bit_count()==1: continue
            pool=tuple(i for i in range(n) if mask>>i&1)
            tab=defaultdict(set)
            for g,y,t in ev:
                if (g+y)%n in pool:tab[t].add(sum((g+h)%n in pool for h in range(y)))
            if all(len(x)==1 for x in tab.values()):sets.add(pool)
        assert sets==set(q)
        stats['pool_subsets']+=(1<<n)-1-n
        books=list(partitions(n))
        stats['partitions']+=len(books)
        best=n; ok=False; dual=False
        for book in books:
            a=len(set(book))
            good=direct(ev,turn,book,s,None)
            graph,_=order_check(cons,book)
            assert not good or graph
            stats['order_only']+=int(graph and not good)
            if good:best=min(best,a)
            if a==A:
                if not ok:ok=any(direct(ev,[0,u,v],book,s,dr) for u in range(n) for v in range(n))
                if not dual:dual=any(direct(ev,x,book,s,dr) for x in itertools.product((0,1),repeat=3))
        result,selected=pack.pack(cons,n,q,s)
        assert not result['cap'] and n-result['saving']==best
        for delta,truth in [(0,ok),(1,dual)]:
            b=arm_b.run(ev,s,A,dr,2,n,delta=delta)
            assert b['result']==('SAT' if truth else 'UNSAT')
            stats['B'+str(delta)+'_'+b['result']]+=1
        stats['A_full_sat']+=int(best<=A and any(len(set(b))==A and direct(ev,turn,b,s,None) for b in books))
        stats['cases']+=1
    return stats

class Unshuffled:
    @staticmethod
    def shuffle(items):
        pass

base_books={}
def weighted_book(lang,rng):
    # The counts are a constant per language. Only the shuffle consumes RNG.
    if lang not in base_books: base_books[lang]=P.weighted_book(lang,Unshuffled)
    book=base_books[lang][:]
    rng.shuffle(book)
    return book

def material(rng,arm,lang,i,T):
    ix,f,s=SETTINGS[i%12]
    name,sig=L.NAMED[ix]
    B=P.D[name]
    book=(weighted_book if i%5<3 else P.singles_book)(lang,rng)
    rank={c:j for j,c in enumerate(W.ALPHA[lang])}
    book=[rank[c] for c in book]
    turn=slot(B) if arm=='A' else [rng.randrange(82) for _ in B]
    dr=L.draws(sig,T) if arm=='B' else [rng.randrange(1,L.P) for _ in range(T)]
    return B,f,s,book,turn,dr

def encode(B,f,s,book,turn,dr,letters):
    g=L.prev0(B,f)
    pools=L.make_pools(book)
    res=[]
    for t,l in enumerate(letters):
        a=turn[g]
        m=pools[l]
        y=sorted((c-a)%82 for c in m)[L.ORD[s](len(m),dr[t])]
        x=B[y+(y>=B.index(g))]
        res.append(x);g=x
    return res

def plants():
    rng=random.Random(775)
    rows=[]
    for arm,lang,i in itertools.product('AB',range(2),range(40)):
        cfg=material(rng,arm,lang,i,136)
        B,f,s,book,turn,dr=cfg
        txt=P.kal(lang); alpha=W.ALPHA[lang]
        ws=[]; base={}
        for j,length in enumerate(P.LENS):
            start=rng.randrange(len(txt)-400)
            letters=[alpha.index(x) for x in txt[start:start+length-f]]
            if j//3!=1:
                share=(24 if j<3 else 20)-f+1
                letters[:share]=base.setdefault(j//3,letters[:share])
            xs=encode(*cfg,letters)
            # Independent physical encipherment with explicit rotated book and deletion.
            g=L.prev0(B,f)
            for t,(x,l) in enumerate(zip(xs,letters)):
                a=turn[g]; cycle=book[a:]+book[:a]
                ranks=[y for y,c in enumerate(cycle) if c==l]
                u=Fraction(dr[t],L.P)
                o=int(len(ranks)*u if s=='F' else (len(ranks)-1)*u+Fraction(1,2))
                assert [z for z in B if z!=g][ranks[o]]==x
                g=x
            ws.append([W.C0[j],66,5][:f]+xs)
        ev=trace(ws,B,f)
        cons=events(ev,turn)
        assert validate(ev,turn,book,s,dr)
        ok,edges=order_check(cons,book);assert ok
        sizes=Counter(book)
        ones={b for b in range(82) if sizes[book[b]]==1}
        assert set(L.quick_forced(cons,dr))<=ones
        bound=L.stage2(cons,dr,s,len(alpha),verify=False)
        assert not bound['excluded'] and all(sizes[book[b]] in bound['sizes'][b] for b in cons)
        if arm=='A':
            assert validate(ev,turn,book,s)
            # Check every true pool has internally equal counts and pairwise intersecting bins.
            intervals=defaultdict(list)
            for group in L.make_pools(book).values():
                bytime=defaultdict(set)
                for b in group:
                    for y,t in cons.get(b,[]):
                        bytime[t].add(sum(0<(b-c)%82<=y for c in group))
                for t,v in bytime.items():
                    assert len(v)==1
                    intervals[t].append(bins(len(group),v.pop(),s))
            assert all(max(x for x,y in a)<min(y for x,y in a) for a in intervals.values())
        else:
            assert arm_b.run(ev,s,len(alpha),dr,3,truth=(turn,book))['result']=='SAT'
        rows.append([arm,lang,i,len(ev),len(ones),edges,float(bound['frac'])])
    return rows

def forks():
    rng=random.Random(775);rows=[]
    for arm,lang,k in itertools.product('AB',range(2),range(1,5)):
        hist=Counter()
        txt=P.kal(lang);alpha=W.ALPHA[lang]
        for j in range(2000):
            cfg=material(rng,arm,lang,j,64)
            st=rng.randrange(len(txt)-64)
            orig=[alpha.index(c) for c in txt[st:st+64]]
            edit=orig[:]
            for t in range(20,20+k):edit[t]=(orig[t]+rng.randrange(1,len(alpha)))%len(alpha)
            a,b=encode(*cfg,orig),encode(*cfg,edit)
            assert a[:20]==b[:20] and a[20]!=b[20]
            x=next((x for x in range(1,41) if a[20+x:24+x]==b[20+x:24+x]),41)
            if x<41:assert a[20+x:]==b[20+x:]
            hist[x]+=1
        row=dict(arm=arm,language=W.LANGS[lang],k=k,hist=dict(hist),le4=sum(hist[t] for t in range(1,5)),median=statistics.median(hist.elements()))
        rows.append(row); print(arm,lang,k,row['le4'],row['median'],hist[41],flush=True)
    return rows
if __name__=='__main__':
    start=time.monotonic()
    t=tiny();print(t,flush=True)
    rows=plants()
    save('controls',dict(tiny=t,fields='arm language_index trial unique_visits singletons edges bound',rows=rows,elapsed=time.monotonic()-start))
    print(len(rows),flush=True)
    start=time.monotonic();f=forks();save('forks',dict(rows=f,elapsed=time.monotonic()-start))
