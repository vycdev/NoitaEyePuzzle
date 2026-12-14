"""Vary the number of buckets with the size of the candidate pool."""
from table import *

def control():
    rng=Random(747)
    tiny=[]
    stats=Counter()
    for i in range(160):
        n=6
        m=i%5+2
        mode=i//5%2
        s=rng.randrange(1,c.P)
        rows=[[rng.randrange(n) for _ in range(i%14)] for _ in range(i%4+1)]
        if i%3==0:
            z=rng.sample(range(n),n)
            book=[z[:m]]+[[x] for x in z[m:]]
            rows=positive(rng,book,[[rng.randrange(len(book)) for j in range(16)] for k in range(4)],m,s,mode)
        expected={mask(u) for u in itertools.combinations(range(n),m) if brute(rows,s,mode,m,u)}
        tiny.append((task(n,s,mode,m,rows,m,m),expected))
    for (spec,expected),line in zip(tiny,batch([s for s,e in tiny])):
        assert sorted(expected)==sorted(map(int,line[4:]))
        stats['tiny']+=1
        stats['tiny_yes']+=len(expected)
        stats['tiny_no']+=int(line[3])-len(expected)
    # Each planted pool gets m buckets. Exercise both pair filters
    # and every prefix on its membership path, suppress search at 0 nodes.
    tasks=[]
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for m in range(2,84-a):
            d,r,s,k=list(menu())[(m-2)%36]
            order=rng.sample(range(82),82)
            book=[order[:m]]+[order[m+j::a-1] for j in range(a-1)]
            init=[rng.choice(g) for g in book]
            tab=[[dict(zip(g,rng.sample(g,len(g)))) for _ in g] for g in book]
            rows=[]
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                curs=init[:]
                row=[]
                for x,state in zip(text[off:off+n],c.tape(c.step(s),n)):
                    j=alphabet.index(x)
                    b=c.ordinal(state,len(book[j]),k)
                    curs[j]=tab[j][b][curs[j]]
                    row.append(curs[j])
                rows.append(row)
            for size in set(map(len,book)):
                pools=[u for u in book if len(u)==size]
                if size>1:
                    tasks.append(task(82,s,k,size,rows,size,size,pools,cap=0))
                    stats['paths']+=len(pools)
            stats['books']+=1
            stats['events']+=sum(map(len,rows))
    assert all(v[:2]==['CAP','0'] for v in batch(tasks))
    return stats

def run():
    t=time.monotonic()
    out=dict(controls=control(),cells={},union={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    pooled={k:set() for k in data}
    missing={k:[] for k in data}
    refs=json.loads((OUT/'table.json').read_text())['cells']
    total=0
    for m in range(2,57):
        lo,hi=(2,56) if str(m) in refs else (m,m)
        specs=[task(82,s,k,m,data[c.name(d,r)],lo,hi) for d,r,s,k in menu()]
        checks={}
        for item,v in zip(menu(),batch(specs)):
            key=tag(*item)
            tr=c.name(*item[:2])
            if v[0]=='CAP':
                checks[key]=[int(v[1]),int(v[2]),None,None]
                missing[tr].append(m)
                total+=int(v[2])
                continue
            nodes,us,chk,volume,*pools=map(int,v)
            assert volume==sum(math.comb(82,j) for j in range(lo,hi+1))
            if lo!=hi:
                ref=refs[str(m)][key]
                assert nodes==ref['branches'] and len(pools)==sum(ref['legal'].values())
            eligible={u for u in pools if bits(u)==m}
            pooled[tr].update(eligible)
            checks[key]=[nodes,us,chk,len(eligible)]
            total+=us+chk
        out['cells'][m]=checks
        out.update(seconds=time.monotonic()-t,charged_us=total)
        save('size',out)
        print(m,sum(v[0] for v in checks.values()),sum(v[3] or 0 for v in checks.values()),
              sum(v[3] is None for v in checks.values()),round(total/1e6,3),flush=True)
        if total>1700e6:
            for tr in missing:missing[tr].extend(range(m+1,57))
            break
    for tr in data:
        stats=[]
        for a in c.WIDTHS:
            if min(missing[tr],default=57)<=83-a:
                stats.append(None)
            else:
                stats.append(covers(82,a,[u for u in pooled[tr] if bits(u)<=83-a],CAP))
        out['union'][tr]=dict(cover=stats,missing=sorted(set(missing[tr])),legal=Counter(map(bits,pooled[tr])))
    out['seconds']=time.monotonic()-t
    save('size',out)
    print(out['union'])

if __name__=='__main__':run()
