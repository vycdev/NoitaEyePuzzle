"""Apply the placement condition after every W783 mask, with no supplied copies."""
from geometry import *
import struct

J=ct.CDLL(str(TMP/'clock.dylib'))
J.init.argtypes=[ct.c_char_p,ct.c_int,ct.c_int]
J.scan.argtypes=[ct.c_int]*6+[ct.c_char_p]*3+[ct.c_void_p]*2
J.unprint.argtypes=[ct.c_int]*4+[ct.c_char_p]*3+[ct.c_void_p]
J.init(b'',0,48)
full_lens=bytes(n+1 for n in L)
sz=sum(full_lens)
buf1,buf2=ct.create_string_buffer(sz),ct.create_string_buffer(sz)
out=(ct.c_ushort*6)()

def decode(wire,mode,delay):
    stop,start,width,kind=mode
    order=bytes(K.DECKS[stop])
    rc=J.scan(*mode,delay,1,order,full_lens,wire,out,buf1)
    bad=J.unprint(stop+delay,start,width,kind,order,full_lens,wire,buf2)
    if rc<0:
        assert bad==-1
        return None
    assert rc==1 and bad==out[0] and buf1.raw==buf2.raw
    return None if bad else buf1.raw

def bodies(raw):
    a=0
    start=[]
    for n in full_lens:
        start.append(raw[a+1:a+n])
        a+=n
    return start

def qualify():
    direct_doubles=redraws=total=0
    for lang,law in C.CELLS:
        for i,mode in enumerate(K.FAMILIES):
            stop,start,width,kind=mode
            (tx,_,_),key,plants,_,_=C.sample(lang,law,i,'W819-broad')
            tx=[t[start-1:] for t in tx]
            d=K.DECKS[stop]
            bar=K.s.first_prev(d,start)
            r=rng('broad',lang,law,i)
            while any(d[key['slots'][t[0]]]==bar for t in tx):
                key=V.make_key(law,len(W.TEXT[lang][1]),r)
                redraws+=1
            internal=[V.encode(law,key,t,list(d),d,None)[0] for t in tx]
            assert not any(V.has_double(row) for row in internal)
            delay=(0,4095,r.randrange(1,4095))[(i+C.CELLS.index((lang,law)))%3]
            q=list(K.mask_rows(stop,delay,width,kind,N))
            g=K.print_cards(d,start,internal,width,q)
            if width==83:direct_doubles+=sum(map(V.has_double,g))
            wire=b''.join(bytes(row[:start]+body) for row,body in zip(I.E,g))
            raw=decode(wire,mode,delay)
            assert raw==b''.join(bytes(row[:start]+body) for row,body in zip(I.E,internal))
            o=checked(bodies(raw),44,10,50)
            assert all((p,a,q,b,j+1,1) in o for p,a,q,b,n,j in plants)
            total+=1
    return dict(packets=total,redraws=redraws,direct_double_panels=direct_doubles)

@lru_cache(None)
def pairing(edges):
    used={0}
    for p,q in edges:
        pair=(1<<p)|(1<<q)
        used.update([v|pair for v in used if not v&pair])
    return max(bin(v).count('1')//2 for v in used)

def features(opts):
    gen=tuple(sorted({(p,q) for p,a,q,b,j,nc in opts}))
    nc=tuple(sorted({(p,q) for p,a,q,b,j,nc in opts if nc}))
    a,b=pairing(gen),pairing(nc)
    if a>=3:
        assert report(opts)['disjoint']==a and report(opts,1)['disjoint']==b
    return (len(opts),sum(o[-1] for o in opts),a,b)

def group(mode,wire,deadline):
    stop,start,width,kind=mode
    dist=[Counter(),Counter()]
    pairs=[Counter(),Counter()]
    examples=[None,None]
    legal=0
    h=hashlib.sha256()
    # Stops 82/83 share all but one start, recognized by absolute index.
    count=1 if stop==83 else 4096
    for delay in ([4095] if stop==83 else range(count)):
        if delay%128==0 and time.perf_counter()>deadline: raise TimeoutError()
        raw=decode(wire,mode,delay)
        if raw is None:
            h.update(b'X')
            continue
        rows=bodies(raw)
        o=checked(rows,44,10,50)
        v=features(o)
        h.update(raw)
        h.update(struct.pack('<4I',*v))
        for j in range(2):
            k=v[j+2]
            if not dist[j] or k>max(dist[j]):examples[j]=[delay,report(o,j)]
            dist[j][k]+=1
            pairs[j][min(10,v[j])]+=1
        legal+=1
    return dict(mode=mode,total=count,legal=legal,disjoint=dist,placements_10plus=pairs,
                first_best=examples,sha256=h.hexdigest())

if __name__=='__main__':
    t=time.perf_counter()
    meta={'controls':qualify(),'groups':[]}
    print(meta,flush=True)
    wire=b''.join(map(bytes,I.E))
    order=sorted(K.FAMILIES,key=lambda m:(-m[2],m[1],m[0]==9,m[0],m[3]))
    for mode in order:
        try:rec=group(mode,wire,t+1200)
        except TimeoutError:break
        print(mode,rec['legal'],rec['disjoint'],time.perf_counter()-t,flush=True)
        meta['groups'].append(rec)
        meta['seconds']=time.perf_counter()-t
        save('broad.json',meta)
