"""Additional space-only filter and name-by-name replay."""
from base import *
sp=C.CDLL(str(TMP/'space.dylib'))
sp.spaces.argtypes=[ptr,vp,ip,ip,ptr,ptr,ptr,ptr,ip,ip,ip,vp,vp,C.c_double]
sp.spaces.restype=ip

def filter_only(book,offsets,a,wire,m,deadline):
    stats=(C.c_uint64*2)()
    out=C.create_string_buffer(len(offsets))
    if sp.spaces(book,offsets,len(offsets),a,wire,m.b,m.s,m.q,*m.steps,m.steps[1]-m.steps[0],
                 out,stats,deadline-time.process_time()):
        raise TimeoutError
    return [i for i,v in enumerate(out.raw) if v],stats[0]

def plain(m,t,w,a,deadline):
    # No sorting or prefix sharing. Apply each gather by tuple indexing.
    moves=m.moves()
    table=[0]*a
    occupied=set()
    seen=0
    def step(h,deck):
        nonlocal seen
        seen+=1
        if not (seen&16383) and time.process_time()>=deadline:
            raise TimeoutError
        if h==len(t):
            yield bytes(table)
            return
        x=t[h]
        r=deck.index(w[h])
        binding=table[x]
        if binding:
            if (binding-1)//2!=r:
                return
            opts=[(binding-1)%2]
        elif r in occupied:
            return
        else:
            opts=[0] if x==a-1 else [0,1]
            occupied.add(r)
        for k in opts:
            table[x]=1+2*r+k
            move=moves[2 if x==a-1 else k]
            yield from step(h+1,tuple(deck[j] for j in move))
        table[x]=binding
        if not binding:
            occupied.remove(r)
    yield from step(0,tuple(m.b))

def positives():
    from practice import draw
    tests=0
    for a,(book,starts,_) in books().items():
        rand=rng(('full',a))
        for i,m in enumerate(menu()[0]*2):
            offsets=rand.sample(starts[1000:],2)
            key=draw(m,a,rand,i<12)
            for off in offsets:
                t=book[off:off+64]
                w=encode(m,t,key)
                end=time.process_time()+10
                assert filter_only(book,(ip*1)(off),a,w,m,end)[0]==[0]
                assert bytes(h if j in t else 0 for j,h in enumerate(key)) in set(plain(m,t,w,a,end))
                tests+=1
    return tests

def run():
    data=dict(tests=positives(),packets={})
    screens=json.loads((OUT/'screen.json').read_text())
    rows,_=old.common.messages()
    rem=[580.,1750.]
    for tag,rr,head in packets(rows):
        clock=int(tag in ('matched','full'))
        start=time.process_time()
        end=start+rem[clock]
        totals=Counter()
        for a,(book,starts,_) in books().items():
            subset=starts if tag=='full' else starts[:1000]
            offsets=(ip*len(subset))(*subset)
            ix=Index(book,subset,a,0)
            for m in menu()[0]:
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{a}/{m.name}/c{f}'
                    ref=screens[tag]['cells'][name][0]
                    for side,i in enumerate((0,6)):
                        w=rr[i][f:f+64]
                        hits,nodes=filter_only(book,offsets,a,w,m,end)
                        totals['starts']+=len(subset)
                        totals['nodes']+=nodes
                        totals['filter']+=len(hits)
                        for j in hits:
                            off=subset[j]
                            assert not list(plain(m,book[off:off+64],w,a,end))
                        if tag!='full':
                            continue
                        k,cnt,_,_=ref[side]
                        best,bindings,_=ix.local(m,w,k,end-time.process_time())
                        assert max(best)==k
                        peak=bindings[k]
                        assert cnt==len({j for j,_ in peak})
                        count=legal=0
                        for j in sorted({i for i,_ in peak}):
                            off=subset[j]
                            t=book[off:off+k]
                            keys=sorted(plain(m,t,w,a,end))
                            assert keys==[key for i,key in peak if i==j]
                            count+=len(keys)
                            for key in keys:
                                assert scatter(m,t,key)==w[:k]
                                assert safe(m,key,0)==safe(m,key,1)
                                legal+=safe(m,key,0)
                        if k>=(20 if side else 24):
                            data[name+'/'+str(side)]=[cnt,count,legal]
                        totals['peak_starts']+=cnt
                        totals['peak_bindings']+=count
                        totals['peak_safe']+=legal
                        assert time.process_time()<end
        dt=time.process_time()-start
        rem[clock]-=dt
        print(tag,totals,dt,flush=True)
        data['packets'][tag]=dict(cpu=dt,counts=totals)
    save('space',data)

if __name__=='__main__':
    run()
