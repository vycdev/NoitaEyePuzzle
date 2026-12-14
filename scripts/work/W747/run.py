"""From root, python3 -B scripts/work/W747/run.py controls|eyes."""
import sys
sys.path.insert(0,'scripts/work/W732')
import common as c
import controls as ctl
import eyes
sys.path.pop(0)
from collections import Counter
import itertools, json, math, resource, subprocess, time
from pathlib import Path
from random import Random

OUT=Path('results/work/W747')
GEN=Path('generated/work_W747')
CAP=5_000_000
def save(k,v):
    (OUT/(k+'.json')).write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')

def menu():
    for deck,rule in c.RULES:
        for origin in c.STOPS[deck]:
            for mode in (1,0):
                yield (deck,rule,origin,mode)

def tag(deck,rule,origin,mode):
    return c.name(deck,rule)+'@'+str(origin)+'FR'[mode]

def child():
    resource.setrlimit(resource.RLIMIT_CPU,(1800,1800))

def execute(cases,cap=CAP,local=0):
    specs=[]
    for n,origin,mode,rows,upper,queries in cases:
        specs.append(f'{n} {origin} {mode} {local} {len(rows)} {upper} {cap} {len(queries)} '+c.pack(rows)+' '+c.pack(queries))
    r=subprocess.run([str(GEN/'solve')],input='\n'.join(specs)+'\n',text=True,
                     stdout=subprocess.PIPE,check=True,preexec_fn=child)
    lines=iter(r.stdout.splitlines())
    for n,origin,mode,rows,upper,queries in cases:
        q=[]
        for _ in queries:
            t,x=next(lines).split()
            assert t=='Q'
            q.append(int(x))
        stats=[]
        pools=[]
        for size in range(2,upper+1):
            t,*v=next(lines).split()
            if t=='CAP':
                assert int(v[0])==size
                stats.append([size,int(v[1])])
                break
            assert t=='S'
            v=list(map(int,v))
            assert v[0]==size and v[7]==math.comb(n,size)
            assert sum(v[4:7])+len(v)-10==v[3]+n-size+1
            stats.append(v[:10]+[len(v)-10])
            pools.extend(v[10:])
        end,hz,ticks=next(lines).split()
        assert end=='END' and int(hz)==1_000_000 and int(ticks)<1800*int(hz)
        yield q,stats,pools,int(ticks)
    assert not list(lines)

def bits(u):
    return bin(u).count('1')

def mask(pool):
    return sum(1<<y for y in pool)

def covers(n,a,pools,cap):
    # Disjoint nonsingletons must save exactly n-a slots. Alternative
    # checker chooses the next rank to cover rather than the next pool.
    union=0
    for p in pools:union|=p
    nodes=0
    def charge():
        nonlocal nodes
        if nodes>=cap:raise TimeoutError()
        nodes+=1
    def pick(i,available,want):
        charge()
        if want==0:return True
        live=[j for j in range(i,len(pools)) if not pools[j]&~available and bits(pools[j])<=want+1]
        support=0
        for j in live:support|=pools[j]
        if bits(support)<=want:return False
        return any(pick(j+1,available^pools[j],want-bits(pools[j])+1) for j in live)
    def fill(left,k):
        charge()
        if k==0 or left==0:return k==left==0
        if k>bits(left):return False
        if k==bits(left):return True
        eligible=[p for p in pools if p&left==p]
        forced=left
        for p in eligible:forced &= ~p
        if bits(forced)>=k:return False
        r=1<<(left.bit_length()-1)
        return any(fill(left^p,k-1) for p in eligible+[r] if p&r)
    try:
        x=pick(0,(1<<n)-1,n-a)
        y=fill((1<<n)-1,a)
        assert x==y
        return x,bits(union),nodes
    except TimeoutError:
        return None,bits(union),nodes

def direct(book,rows,origin,mode):
    loc={y:j for j,p in enumerate(book) for y in p}
    for row in rows:
        ords=[0]*len(book)
        s=origin
        for y in row:
            s=c.step(s)
            if y not in loc:continue
            j=loc[y]
            pool=book[j]
            ords[j]=(ords[j]+c.ordinal(s,len(pool),mode))%len(pool)
            if pool[ords[j]]!=y:return False
    return True

def synth(book,texts,origin,mode):
    rows=[]
    counts=Counter()
    for msg in texts:
        u=[0]*len(book)
        row=[]
        for t,x in enumerate(msg):
            pool=book[x]
            s=origin*pow(c.G,t+1,c.P)%c.P
            step=int((len(pool)-mode)*(s/c.P)+0.5*mode)
            assert step==c.ordinal(s,len(pool),mode)
            if len(pool)>1:
                counts['zeros']+=step==0
                counts['wraps']+=u[x]+step>=len(pool)
            else:counts['singleton']+=1
            u[x]=(u[x]+step)%len(pool)
            row.append(pool[u[x]])
        rows.append(row)
    assert direct(book,rows,origin,mode)
    seen=set(itertools.chain(*rows))
    counts['unseen']=sum(y not in seen for pool in book for y in pool)
    counts['events']=sum(map(len,rows))
    return rows,counts

def plants(rng,local=0):
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for deck,rule,origin,mode in menu():
            # Keep space singleton. Force a nontrivial pool for a rare letter,
            # then deliberately omit that letter.
            sizes=[2]*(a-1)+[1]
            for _ in range(82-sum(sizes)):sizes[rng.randrange(a-1)]+=1
            perm=list(range(82));rng.shuffle(perm)
            book=[[perm.pop() for _ in range(m)] for m in sizes]
            base=c.w.decks()[deck]
            start=c.w.start_of(*rule)
            texts=[]
            for j,n in enumerate(c.LENS):
                length=n+1-start
                off=rng.randrange(len(text)-length)
                raw=(('AA A ' if j%2 else 'A AA ')+text[off:off+length])[:length].replace('Z','S')
                texts.append([alphabet.index(x) for x in raw])
            if local:
                rows,h=[],Counter()
                for msg in texts:
                    permuted=[]
                    for pool in book:
                        v=pool[:]
                        rng.shuffle(v)
                        off=rng.randrange(len(v))
                        permuted.append(v[off:]+v[:off])
                    one,h1=synth(permuted,[msg],origin,mode)
                    rows.extend(one)
                    h.update(h1)
                h['unseen']=82-len(set(itertools.chain(*rows)))
            else:
                rows,h=synth(book,texts,origin,mode)
            assert min(h[k] for k in ('singleton','zeros','wraps','unseen'))>0
            msgs=[]
            for j,row in enumerate(rows):
                head=[base[74+j],66,5][:start]
                if rule[0]=='SD':msgs.append(c.w.enc_sd(base,row,start,head))
                else:msgs.append(c.w.enc_machine(base,row,rule[1],head))
            c.replay(base,rule,rows,msgs)
            yield (82,origin,mode,rows,1,book),h

def control(local=0):
    rng=Random(747)
    tiny=Counter()
    cases=[]
    n=5
    for mode in [0,1]:
        for origin in [1,c.P-1,*c.STOPS['D9'],*c.STOPS['D']]:
            for j in range(26):
                if j==0:rows=[[],[]]
                elif j<16:rows=[[rng.randrange(n) for _ in range(j)] for _ in range(1+j%4)]
                else:
                    a=rng.randrange(1,n+1)
                    book=rng.choice(list(ctl.ordered_books(n,a)))
                    rows,_=synth(book,[[rng.randrange(a) for _ in range(j)] for _ in range(4)],origin,mode)
                cases.append((n,origin,mode,rows,n,[]))
    books=[list(ctl.ordered_books(n,a)) for a in range(1,n+1)]
    for case,(q,stats,pools,ticks) in zip(cases,execute(cases,local=local)):
        n,s,mode,rows,_,_=case
        assert len(stats[-1])==11
        actual=set()
        for m in range(2,n+1):
            for subset in itertools.combinations(range(n),m):
                groups=[[row] for row in rows] if local else [rows]
                counts=[sum(direct([pool],group,s,mode) for pool in itertools.permutations(subset)) for group in groups]
                if all(counts):actual.add(mask(subset))
                tiny['pool_orders']+=math.factorial(m)*len(groups)
        assert sorted(actual)==sorted(pools)
        for a,items in enumerate(books,1):
            for limit in (2,3,n):
                allowed=[p for p in pools if bits(p)<=limit]
                if local:
                    ok=any(max(map(len,book))<=limit and all(len(p)==1 or mask(p) in actual for p in book) for book in items)
                else:
                    ok=sum(max(map(len,book))<=limit and direct(book,rows,s,mode) for book in items)
                result,_,_=covers(n,a,allowed,CAP)
                assert result==bool(ok)
                tiny['accepted' if ok else 'rejected']+=1
                tiny['book_limit_pairs']+=len(items)
        tiny['cases']+=1
        tiny['legal_pools']+=len(actual)
    assert tiny['cases']==len(cases)
    assert list(execute(cases[:1],1))[0][1][-1]==[2,1]
    assert covers(n,2,[3,12],0)[0] is None
    samples=list(plants(rng,local))
    full=Counter()
    for (case,h),(q,stats,pools,ticks) in zip(samples,execute([v for v,h in samples],local=local)):
        book=case[-1]
        assert q==[1]*len(book)
        assert covers(82,len(book),[mask(p) for p in book if len(p)>1],CAP)[0]
        full.update(h)
        full['books']+=1
        full['pools']+=len(book)
    assert full['books']==72
    return dict(tiny=tiny,plants=full)

def inputs():
    info,_,packets=eyes.inputs()
    assert info==json.loads((c.OUT/'named.json').read_text())['inputs']
    assert len(packets)==12 and all(row['support']==82 for row in info.values())
    return packets

def real(local=0):
    assert json.loads((OUT/('relax_ctl.json' if local else 'controls.json')).read_text())['plants']['books']==72
    packets=inputs()
    cases=[(82,s,m,packets[c.name(d,r)],56,[]) for d,r,s,m in menu()]
    results={}
    for item,(q,stats,pools,ticks) in zip(menu(),execute(cases,local=local)):
        left=CAP-sum(v[1] for v in stats)
        decisions=[]
        done=stats[-1][0]-(len(stats[-1])==2)
        for lim in (6,56):
            for a in c.WIDTHS:
                upper=min(lim,83-a)
                if done<upper:decisions.append([a,upper,None,None,0]);continue
                answer=covers(82,a,[p for p in pools if bits(p)<=upper],left)
                left-=answer[-1]
                decisions.append([a,upper,*answer])
        results[tag(*item)]=dict(detail=stats,decisions=decisions,spent=CAP-left)
        print(tag(*item),done,len(pools),CAP-left,ticks,flush=True)
    assert len(results)==36
    return dict(sizes=['m','charged','removed','splits','within','between','collisions','volume',
                       'solver_us','check_us','legal'],decisions=['A','max_size','possible','union','nodes'],cells=results)

if __name__=='__main__':
    t=time.monotonic()
    action=sys.argv[1]
    data={'controls':control,'eyes':real,'relax_ctl':lambda:control(1),'relax':lambda:real(1)}[action]()
    data.update(seconds=time.monotonic()-t,child_cpu=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+
                resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime,cpu=time.process_time())
    print({k:v for k,v in data.items() if k!='cells'})
    save(action,data)
