"""Variable prefix/suffix per word. Only marker identities are constrained."""
from metadata import *
SWITCH=c.CDLL(str(BULK/'switch.dylib'))
SWITCH.switching.restype=None


def solve(lengths,y,mod):
    n=sum(lengths)+len(lengths)-len(y)+1
    result=c.create_string_buffer(n)
    SWITCH.switching(lengths,len(lengths),y,len(y),mod,result)
    return result.raw


def spell(sizes,posts):
    return b''.join(bytes(k)+bytes([128+k]) if post else bytes([128+k])+bytes(k)
                    for k,post in zip(sizes,posts))


def brute():
    total=0
    for sizes in product((1,2),repeat=3):
        streams=[spell(sizes,posts) for posts in product((0,1),repeat=3)]
        for m in range(1,6):
            for row in product(range(3),repeat=m):
                y=bytes(row)
                for mod in (127,5):
                    raw=solve(bytes(sizes),y,mod)
                    for s,v in enumerate(raw):
                        assert bool(v)==any(flags(x[s:s+m],y,mod,range(m))==15 for x in streams)
                        total+=1
    return total


def plants():
    rescued=[]
    for i in range(24):
        r=rng('switch',i)
        sizes=bytes(r.randint(1,12) for _ in range(28))
        posts=r.choices([0,1],k=28)
        x=spell(sizes,posts)
        m=WIDTHS[i%9]
        s=r.randint(0,len(x)-m)
        mod=5 if i%2 else 127
        crop=x[s:s+m]
        y=bytes(60+(v-128)%mod if v else r.randrange(60) for v in crop)
        a=next(j for j,v in enumerate(crop) if v)
        b=next(j for j,v in enumerate(crop) if not v)
        corrupt=y[:b]+y[a:a+1]+y[b+1:]
        assert flags(crop,y,mod,range(m))==15 and flags(crop,corrupt,mod,range(m))==0
        assert solve(sizes,y,mod)[s]==1
        if solve(sizes,corrupt,mod)[s]:rescued.append(i)
    return rescued


if __name__=='__main__':
    t=perf_counter()
    small=brute()
    rescues=plants()
    print('tiny',small,'rescues',rescues,flush=True)
    data={}
    packet,_=eyes()
    for lang in LANGS:
        runos=[bytes(map(len,r)) for r in book(lang)]
        for mod in (127,5):
            rows=[]
            for y in packet:
                hits=[]
                n=0
                for run,lengths in enumerate(runos,1):
                    raw=solve(lengths,y,mod)
                    n+=len(raw)
                    hits.extend([run,s] for s,v in enumerate(raw) if v)
                rows.append(dict(starts=n,count=len(hits),examples=hits[:20]))
            data[lang+('-exact' if mod==127 else '-mod5')]=rows
            print(lang,mod,[a['count'] for a in rows],perf_counter()-t,flush=True)
    dump('switch.json',dict(tiny=small,rescues=rescues,results=data,seconds=perf_counter()-t))
