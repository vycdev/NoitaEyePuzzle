import ctypes as ct
import itertools as it
import time, json
from test import OUT, inputs, frame, rng, PANELS, MODES
from replay import load

lib=ct.CDLL('generated/work_W580/cuts.so')
lib.cuts.argtypes=[ct.c_char_p,ct.c_int,ct.c_int,ct.c_char_p]
def gaps(x,k):
    buf=ct.create_string_buffer(len(x)+1)
    n=lib.cuts(x,len(x),k,buf)
    return list(buf.raw[:n])

def mtf(x,p,encode=False):
    if p==0: return x
    table=list(range(1,84))[::1 if p==1 else -1]
    result=[]
    for a in x:
        i=table.index(a) if encode else a-1
        v=table.pop(i)
        result.append(i+1 if encode else v)
        table.insert(0,v)
    return bytes(result)

def replay_mtf(ranks,p):
    # Recency ordering by timestamp, no move or pop.
    if p==0: return ranks
    stamp={i:-i if p==1 else i-84 for i in range(1,84)}
    result=[]
    for t,r in enumerate(ranks):
        a=sorted(stamp,key=stamp.get,reverse=True)[r-1]
        stamp[a]=t
        result.append(a)
    return bytes(result)

def independent(x,k):
    n=len(x)
    order=sorted(range(n),key=x.__getitem__)
    m=sum(a<2*k+1 for a in x)
    ans=[]
    for g in range(n+1):
        # Start at row zero and follow F->L without constructing L.
        j=0
        length=0
        while True:
            if j==m: j=g
            else:
                q=order[j-(j>m)]
                j=q+(q>=g)
            length+=1
            if j==0: break
        if length==n+1: ans.append(g)
    return ans

def bwt(source,k):
    marker=bytes([2*k+1])
    w=source+marker
    last=bytes(r[-1] for r in sorted(w[j:]+w[:j] for j in range(len(w))))
    return last.replace(marker,b''),last.index(marker)

def validate():
    for n in range(8):
        words=list(map(bytes,it.product((2,4,6),repeat=n)))
        for k in range(4):
            expected={x:[] for x in words}
            for w in words:
                x,g=bwt(w,k)
                expected[x].append(g)
            for x in words:
                assert gaps(x,k)==sorted(expected[x])==independent(x,k)
    for i in range(24):
        r=rng('extension',i)
        p=i%3
        k=r.randrange(84)
        drop,rev=divmod((i//3)%4,2)
        for n in [98,102,117,101,136,123,118,119,113]:
            x,g=bwt(bytes(2*r.randint(1,83) for _ in range(n-drop)),k)
            ranks=mtf(bytes(v//2 for v in x),p,True)
            sent=b'\x01'*drop+ranks[::-1 if rev else 1]
            y=frame(sent,(drop,rev,0))
            assert replay_mtf(y,p)==mtf(y,p)
            assert bytes(2*v for v in mtf(y,p))==x
            assert g in gaps(x,k)==independent(x,k)

def main():
    start=time.perf_counter()
    validate()
    bodies,raw,meta=inputs()
    alt,check=load()
    assert check==raw
    primary=json.loads((OUT/'eye.json').read_text())
    rows=[]
    for p,d,r in it.product(range(3),range(2),range(2)):
        cols=[]
        for b,a in zip(bodies,alt):
            y=frame(b,(d,r,0))
            decoded=mtf(y,p)
            assert mtf(decoded,p,True)==y
            z=bytes(meta['chart'].index(v)+1 for v in a[d:])[::-1 if r else 1]
            assert replay_mtf(z,p)==decoded
            cols.append(bytes(2*v for v in decoded))
        grid=[]
        for k in range(84):
            row=[gaps(x,k) for x in cols]
            assert row==[independent(x,k) for x in cols]
            if p==0 and k in (0,83):
                assert row==primary['gaps'][4*d+2*r+int(k==83)]
            grid.append(row)
        counts=[[sum(map(bool,row)),sum(v in g for v,g in zip(raw,row))] for row in grid]
        flexible=[sorted(set(it.chain(*t))) for t in zip(*grid)]
        best=list(map(max,zip(*counts)))
        summ=dict(pipeline=p,drop=d,reverse=r,maxima=best,
                  best_cuts=[[k for k,c in enumerate(counts) if c[j]==best[j]] for j in range(2)],
                  impossible=[a for a,g in zip(PANELS,flexible) if not g],
                  raw_possible=[a for a,g,v in zip(PANELS,flexible,raw) if v in g])
        print(p,d,r,best,summ['impossible'],summ['raw_possible'])
        rows.append(dict(**summ,grid=grid))
    report=dict(seconds=time.perf_counter()-start,rows=rows)
    (OUT/'cuts.json').write_text(json.dumps(report,separators=(',',':')))
    print(report['seconds'])

if __name__=='__main__': main()
