"""Intersect maximal matches and 44-place NC choices on the same shift."""
from joint import *
from collections import Counter
import itertools

def scanned(rows,start):
    cards=[t[start-1:] for t in rows]
    lens=list(map(len,cards))
    hits=sorted(X.scan(cards))
    ref=C.replay
    n=ref.seeds(b''.join(cards),(ct.c_int*9)(*lens),ref.buf,ref.CAP)
    assert hits==sorted(tuple(ref.buf[i:i+6]) for i in range(0,n*6,6))
    return [(p,a+start-1,q,b+start-1,k,r) for p,a,q,b,k,r in hits]

def intersect(hits,opts):
    keep=[]
    cells=[I.expand([h[:5]]) for h in hits]
    for v in opts:
        p,a,q,b,j=v
        block={(p,a+k,q,b+k) for k in range(44)}
        ok=any(diag(v)==diag(h) and min(a+44,h[1]+h[4])-max(a,h[1])>=20 for h in hits)
        assert ok==any(len(block&h)>=20 for h in cells)
        if ok:keep.append(v)
    return keep

def controls():
    dist=Counter()
    for i,mode in enumerate(K.FAMILIES):
        stop,start,width,kind=mode
        if width!=82:continue
        lang,law=C.CELLS[(i//4+i)%4]
        (tx,_,_),key,plants,_,_=C.sample(lang,law,i,'W819-intersect')
        tx=[t[start-1:] for t in tx]
        d=K.DECKS[stop]
        r=rng('intersect',i)
        while any(d[key['slots'][t[0]]]==K.s.first_prev(d,start) for t in tx):
            key=V.make_key(law,len(W.TEXT[lang][1]),r)
        z=[V.encode(law,key,t,list(d),d,None)[0] for t in tx]
        delay=r.randrange(4096)
        g=K.print_cards(d,start,z,width,list(K.mask_rows(stop,delay,width,kind,N)))
        wire=b''.join(bytes(t[:start]+v) for t,v in zip(I.E,g))
        raw=decode(wire,mode,delay)
        assert raw==b''.join(bytes(t[:start]+v) for t,v in zip(I.E,z))
        rows=bodies(raw)
        hits=scanned(rows,start)
        opts=[v[:5] for v in options(rows,44,0,start) if v[-1]]
        known=[(p,a,q,b,j+1) for p,a,q,b,n,j in plants]
        assert set(known)<=set(opts)
        keep=intersect(hits,opts)
        assert set(intersect(hits,known))==set(known)&set(keep)
        dist[len(set(known)&set(keep))]+=1
    return dist

if __name__=='__main__':
    t=time.perf_counter()
    meta=dict(controls=controls(),counts=[Counter(),Counter(),Counter()],best=[None]*3,
              nonempty=[],groups=0,triples=[0,0])
    data=json.loads((OUT/'candidates.json').read_text())
    known={(tuple(mode),delay):o for mode,delay,o in data['data']}
    wire=b''.join(map(bytes,I.E))
    for group in json.loads((OUT/'relax.json').read_text())['groups']:
        mode=group['mode']
        stop,start,width,kind=mode
        for delay in ([4095] if stop==83 else range(4096)):
            if delay%100==0 and time.perf_counter()-t>600:raise TimeoutError()
            rows=bodies(decode(wire,mode,delay))
            hits=scanned(rows,start)
            relevant=intersect(hits,known.get((tuple(mode),delay),[]))
            narrow=[v for v in relevant if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
            if relevant:meta['nonempty'].append([mode,delay,hits,relevant])
            for j,items in enumerate((hits,relevant,narrow)):
                total=len(set(map(diag,items)))
                meta['counts'][j][total]+=1
                if not meta['best'][j] or total>meta['best'][j][0]:
                    meta['best'][j]=[total,mode,delay,items]
                if j and total>=3 and groups(rows,start,items)['triple_example']:
                    meta['triples'][j-1]+=1
        meta['seconds']=time.perf_counter()-t
        meta['groups']+=1
        print(mode,meta['seconds'],meta['counts'],flush=True)
        save('intersection.json',meta)
