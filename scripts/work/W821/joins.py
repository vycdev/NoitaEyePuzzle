"""Generate short, provably history-dependent positive/negative pairs."""
from itertools import product
from time import process_time
from core import (IDS, ROUTES, old, prepare, rng, clock, base, digits, verify,
                  fmt, tapes, invoke, save)


def rules():
    for op,(x,y) in product('V+-',[('O','Z'),('A','O')]):
        for a,b in [(x,y),(y,x)]:
            yield a+op,b+op,3 if x=='O' else 5


def force(c,row,r):
    possible = set(range(30))
    vals = []
    while len(possible)>1:
        options = [c.Q[row][i] for i in c.C]
        r.shuffle(options)
        v = min(options, key=lambda v:sum(c.D[u][v]>=0 for u in possible))
        vals.append(v)
        possible = {u for u in possible if c.D[u][v]>=0}
        if len(vals)>4:
            return []
    assert possible=={row}
    return vals


def fill(pi):
    free = iter(sorted(set(range(30))-set(pi.values())))
    return [pi[x] if x in pi else next(free) for x in range(30)]


def create(c,good,bad,length):
    rr = rng('contrast',c.cid,good,bad)
    # Choose the earliest nonzero digit to remember. The two rules first
    # differ when g is used for the second or third time.
    lead = next(i for i,d in enumerate(c.tape[1:]) if d)
    t = lead+length
    support = [{row[y] for row in c.D[:-1]}-{ -1 } for y in range(82)]
    for attempt in range(1,50001):
        first = rr.randrange(31)
        # Print two different first glyphs in the same row.
        starts = rr.sample(range(30),2)
        paths, ys, states = [], [], []
        for i in (0,1):
            firstcard = list(c.B)
            firstcard.remove(c.first_prev())
            z = [firstcard[c.Q[first][c.C[starts[i]]]]
                 ]+rr.sample(list(c.B),t-1)
            if i==0:
                z[lead:t:2] = [z[lead]]*((length+1)//2)
            if len(set(z)) != t-(length//2 if i==0 else 0):
                break
            paths.append(z)
            ys.append([c.B.index(v)-int(c.B.index(g)<c.B.index(v))
                       for g,v in zip([c.first_prev()]+z,z)])
            a,b = [digits(c,z+[-1],rule) for rule in (good,bad)]
            assert a[:-1]==b[:-1] and (a[-1]!=b[-1])==(i==0)
            states.append((a,b))
        if len(ys)<2 or not support[ys[0][-1]].isdisjoint(support[ys[1][-1]]):
            continue
        # Construct a single shared partial order for all earlier transitions.
        pi = {}
        last = []
        for y,(a,b) in zip(ys,states):
            x = c.D[first][y[0]]
            for j in range(1,t):
                choices = [pi[x]] if x in pi else [u for u in range(30) if u not in pi.values()]
                viable = [u for u in choices if c.D[(u+a[j])%30][y[j]]>=0]
                if not viable:
                    break
                pi[x] = rr.choice(viable)
                x = c.D[(pi[x]+a[j])%30][y[j]]
            else:
                last.append(x)
        if len(last)<2 or any(x in pi for x in last):
            continue
        assert last[0]!=last[1]
        for u in rr.sample(range(30),30):
            rows = [(u+b[-1])%30 for a,b in states]
            wanted = [(row-a[-1])%30 for row,(a,b) in zip(rows,states)]
            assert wanted[0]!=wanted[1]
            if any(val in pi.values() for val in wanted+[u]):
                continue
            tails = [force(c,row,rr) for row in rows]
            if not all(tails):
                continue
            joined = fill({**pi, **dict(zip(last,wanted))})
            half = [fill({**pi,x:u}) for x in last]
            parts = [[[ *y,v] for v in group] for y,group in zip(ys,tails)]
            return first,joined,half,parts,dict(attempt=attempt,t=t,rows=rows,
                    support=[len(support[y[-1]]) for y in ys],panels=list(map(len,parts)),
                    good=[a[-1] for a,b in states],bad=[b[-1] for a,b in states])
    raise RuntimeError((c.cid,good,bad))


def main():
    start = clock()
    cpu = process_time()
    prepare()
    details = {}
    batch = []
    for cid in IDS:
        c = old.cell(cid)
        for good,bad,length in rules():
            key = f'{cid}_{good}_{bad}'
            first,joined,half,parts,details[key] = create(c,good,bad,length)
            for i,(ys,rule,pi) in enumerate([(parts[0]+parts[1],good,joined),
                                            (parts[0],bad,half[0]),(parts[1],bad,half[1]),
                                            (parts[0]+parts[1],bad,None)]):
                w = [old.sd.enc_sd(c.B,seq,c.frame,[base.C0[p],66,5][:c.frame])
                     for p,seq in enumerate(ys)]
                assert [old.L.trace(c,z) for z in w]==ys
                if pi is not None:
                    verify(c,w,ys,rule,[first]+pi)
                k,alt = tapes(c,w,rule)
                assert k==alt
                batch.append(((fmt(key+'_'+str(i),c,ys,k),.02,-1),c,w,ys,rule,i!=3))
    info = {}
    for route in ROUTES:
        records = invoke(route,[x[0] for x in batch])
        total = sum(rec['sec'] for rec,wit in records)
        assert total<=12
        for (rec,wit),(_,c,w,ys,rule,ok) in zip(records,batch):
            assert rec['status']==('YES' if ok else 'NO'),(route,rec)
            if wit:
                verify(c,w,ys,rule,wit)
        info[route] = dict(cpu=total,yes=sum(bool(wit) for rec,wit in records),
                           no=sum(not wit for rec,wit in records))
    save('joins',dict(cases=details,decisions=info,start=start,end=clock(),python=process_time()-cpu))
    print(len(details),info)


if __name__=='__main__':
    main()
