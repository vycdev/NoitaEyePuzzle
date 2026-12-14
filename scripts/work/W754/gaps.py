"""Follow-up 8. Branch at every normalized word boundary."""
from inputs import *

def tiny(w,a,z,d):
    # Enumerate binary gap choices, stopping on each possible final
    # position. Compare direct table tests with X(0) fixed to zero.
    def paths(pos,u):
        if len(u)==len(z):
            yield u
        elif pos<len(w):
            if w[pos]==a-1:yield from paths(pos+1,u)
            yield from paths(pos+1,u+w[pos:pos+1])
    num=consistent=possible=0
    for v in paths(0,b''):
        num+=1
        ctx=bytes([a]*d)+v
        good=ok=False
        for x in range(82):
            req={}
            for t,c in enumerate(v):
                h=(z[t]-x*c)%82
                if req.setdefault(ctx[t],h)!=h:break
            else:
                good=True
                if x:
                    ok=True
                    break
        consistent+=good
        possible+=ok
    return (num,consistent,possible)

def controls(src):
    rng=random.Random(754)
    records=[]
    expected=[]
    for d in range(1,5):
        for j in range(96):
            w=b''.join(bytes([0])*rng.randint(1,3)+bytes([1]) for _ in range(7))[:-1]
            z=bytes(rng.choices(range(82),k=8))
            if j%2:
                u=bytes(c for c in w if not c or rng.choice((True,False)))
                if len(u)<8:u=w
                z=model(u[:8],[0,j%3],[81,0,81],d)
            expected.append(tiny(w,2,z,d))
            records.append(bookbuf((2,w,[0]))+line([8,d])+line(z+bytes(72)))
    for a,text,off in src:
        for d in range(1,5):
            for _ in range(24):
                i=rng.choice(off[:-100])
                w=text[i:i+160]
                gaps=iter([False,True]+rng.choices([True,False],k=len(w)))
                u=bytes(c for c in w if c!=a-1 or next(gaps))[:80]
                assert len(u)==80 and u!=w[:80] and a-1 in u
                x=rng.sample(range(82),a)
                h=rng.choices([0,2,41,81],k=a+1)
                z=model(u,x,h,d)
                records.append(bookbuf((a,w,[0]))+line([80,d])+line(z))
    buf=line([len(records)])+''.join(records)
    log,rc=run_native([G/'gaps','C'],buf)
    rows=log.splitlines()
    assert not rc and len(rows)==len(records)+1
    for i,ln in enumerate(rows[:-1]):
        j,n,consistent,full,longest=map(int,ln.split())
        assert i==j
        if i<len(expected):assert expected[i]==(n,consistent,full),(records[i],expected[i],ln)
        else:assert n>=consistent>=full>=1 and longest==80
    print(rows[-1],len(records))
    return dict(cases=len(records),tiny=len(expected),counts=np.sum(expected,axis=0).tolist(),
        input_sha256=sha(buf.encode()),output_sha256=sha(('\n'.join(rows[:-1])).encode()))

def main():
    book=books()
    ctrl=controls(book.values())
    tr=targets()
    buf=''.join(map(bookbuf,book.values()))
    for i,lang in enumerate(book):
        for d,(tag,(u,v)) in itertools.product(range(1,5),tr.items()):
            buf+=line([f'{lang}_{tag}_{d}',i,d])+line(u)+line(v)
    runs=[]
    for mode in 'AB':
        start=time.perf_counter()
        log,rc=run_native([G/'gaps',mode],buf)
        elapsed=time.perf_counter()-start
        rows=log.splitlines()
        print(mode,rows[:2],rows[-1])
        assert not rc and len(rows)==146
        counts={l.split()[0]:list(map(int,l.split()[1:-1])) for l in rows[2:]}
        paths=[int(l.split()[1]) for l in rows[:2]]
        runs.append((paths,counts,dict(wall_s=elapsed,cpu_s=float(rows[-1].split()[-1]))))
    assert runs[0][:2]==runs[1][:2]
    for lang in book:
        for p in (0,6):
            vals=np.array([v[p:p+5] for tag,v in counts.items() if tag.startswith(lang)])
            print(lang,p,vals.sum(axis=0),vals[:,2].max())
    assert all(v[4]*v[10]==v[12] for v in counts.values())
    save('gaps',dict(controls=ctrl,input_sha256=sha(buf.encode()),runs=[r[2] for r in runs],
        paths=paths,counts=counts,fields=['attempts','prefixes','longest','consistent','injective','hash']*2+
        ['joins','joint']))
if __name__=='__main__':main()
