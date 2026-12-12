"""Compare all retained-space masks using two different coordinates."""
from gaps import *

ALT=c.CDLL(str(BULK/'alternation.dylib'))
MATCH=struct.Struct('=5Q')


def both(x,y):
    ptr=c.c_void_p()
    def run(rev):
        n=ALT.alternate(x,len(x),y,len(y),rev,c.byref(ptr))
        return sorted(MATCH.iter_unpack(c.string_at(ptr,n*MATCH.size)))
    paths=run(0)
    assert paths==run(1)
    return paths


def tiny_alt():
    rng=Random(seed('alternating',0))
    total=hits=0
    for case in range(600):
        x=bytes((i%2==case%2) and rng.random()<.85 for i in range(16))
        y=bytes(rng.randrange(4) for _ in range(rng.randint(6,14)))
        if case%4==0:
            x=bytes(i%2==case//4%2 for i in range(16))
            y=bytes([0,2,1,3]*2)
        expected=[]
        for a,b,_,_,alt,*bits in search(x,y,7):
            total+=1
            keep=[x[i] for i in range(a,b) if not bits[0]>>(i-a)&1]
            if alt and sum(keep)>=4:
                expected.append((a,b,sum(v<<i for i,v in enumerate(keep)),0,0))
        assert sorted(expected)==both(x,y)
        hits+=len(expected)
    assert hits>0
    return total,hits


def full(runos,y):
    h=Counter()
    best={}
    digest=sha256()
    for r,x in enumerate(runos,1):
        for a,b,u,v,z in both(x,y):
            bits=u+(v<<64)+(z<<128)
            m=format(bits,'0%db'%len(y))[::-1]
            spaces=m.count('1')
            removed=b-a-len(y)
            longest=max(map(len,m.split('1')))
            assert spaces>=4 and removed>=0 and len(m)==len(y)
            assert x[a:b].count(0)==len(y)-spaces
            h[removed,spaces,longest]+=1
            digest.update(MATCH.pack(a,b,u,v,z)+bytes([r]))
            for k,score in (('deleted',removed),('negative_spaces',-spaces),('longest',longest)):
                if k not in best or best[k][0]>score:
                    mask=bytes(int(i) for i in m)
                    assert explicit(y,mask)==(True,True)
                    # Compare retained boundaries by number of preceding letters.
                    available={x[a:i].count(0) for i in range(a,b) if x[i]}
                    assert all(mask[:i].count(0) in available for i,s in enumerate(mask) if s)
                    assert bool(x[a])==bool(mask[0]) and bool(x[b-1])==bool(mask[-1])
                    best[k]=[score,r,a,b,[i for i,s in enumerate(mask) if s]]
    return dict(count=sum(h.values()),best=best,histogram=[[*k,v] for k,v in sorted(h.items())],
                sha256=digest.hexdigest())


def main():
    t=perf_counter()
    data=dict(tiny=tiny_alt())
    print(data,flush=True)
    _,packet,_=eyes()
    for lang in BOOKS:
        runos=encoded(lang)
        data[lang]={}
        for p,y in zip(PANELS,packet):
            row=full(runos,y)
            print(lang,p,row['count'],[v[0] for v in row['best'].values()],round(perf_counter()-t,3),flush=True)
            data[lang][p]=row
    data['seconds']=perf_counter()-t
    dump('alternation.json',data)


if __name__=='__main__': main()
