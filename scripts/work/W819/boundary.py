"""Check which local length-bound cases extend to the simultaneous equality test."""
from joint import *
from intersect import scanned

def joint_at(rows,start,w,choices):
    context=prepare(rows,start)
    a=decision(context,choices,0,w)
    assert a==decision(context,choices,1,w)
    return a

def controls():
    k=0
    for lang,law in C.CELLS:
        for i in range(8):
            w,first,pad=(36,50,10) if i%2 else (39,1,0)
            start=(1,3)[i//2%2]
            s=K.STOPS[i%3]
            d=K.DECKS[s]
            r,tx,_,size=from_key(lang,law,i,'W819-final')
            order=r.sample(range(9),8)
            opts=[]
            for p,q in zip(order[::2],order[1::2]):
                while True:
                    a,b=(r.randrange(50,L[u]-w+2) for u in (p,q))
                    if a!=b:break
                z=r.randrange(pad,w-pad)
                x=tx[p][a-1:a+w-1]
                x[z]=(x[z]+r.randrange(1,size))%size
                tx[q][b-1:b+w-1]=x
                opts.append([p,a,q,b,z+1] if p<q else [q,b,p,a,z+1])
            while True:
                key=V.make_key(law,size,r)
                if all(d[key['slots'][x[start-1]]]!=K.s.first_prev(d,start) for x in tx):break
            internal=[V.encode(law,key,x[start-1:],d.copy(),d,None)[0] for x in tx]
            typ=i%4
            delay=r.randrange(4096)
            g=K.print_cards(d,start,internal,82,list(K.mask_rows(s,delay,82,typ,N)))
            raw=decode(b''.join(bytes(t[:start]+v) for t,v in zip(I.E,g)),[s,start,82,typ],delay)
            rows=bodies(raw)
            assert all(t[start-1:]==bytes(v) for t,v in zip(rows,internal))
            assert joint_at(rows,start,w,opts)
            admitted=checked(rows,w,pad,max(first,start))
            assert all((*v,1) in admitted for v in opts)
            k+=1
    return k

def certify(rows,mode,delay,first,pad,w,mask,deadline):
    assert mask==apply(rows,first,w,pad,1)[0]
    opts=checked(rows,w,pad,first)
    pools=defaultdict(list)
    for p,a,q,b,z,nc in opts:
        if nc:pools[p,q].append([p,a,q,b,z])
    assert mask==sum(1<<PAIRS.index(e) for e in pools)
    match=[m for m in ALL if all(e in pools for e in m)]
    assert len(match)==report(opts,1)['complete']>0
    n=0
    for pairs in match:
        for selected in product(*(pools[e] for e in pairs)):
            if time.perf_counter()>deadline:raise TimeoutError()
            n+=1
            if joint_at(rows,mode[1],w,selected):
                witness(rows,w,pad,first,[(p,a,q,b,z-1) for p,a,q,b,z in selected])
                h=scanned(rows,mode[1])
                actual=set()
                for v in selected:
                    p,a,q,b,z=v
                    cells={(p,a+k,q,b+k) for k in range(w)}
                    k=max([0]+[len(I.expand([r[:5]])&cells) for r in h])
                    assert k==max([0]+[min(a+w,r[1]+r[4])-max(a,r[1]) for r in h if diag(v)==diag(r)])
                    if k>=20:actual.add(diag(v))
                return dict(mode=mode,delay=delay,tries=n,choices=selected,
                            hits=h,coincidences=len(actual),matchings=len(match))
    return dict(mode=mode,delay=delay,tries=n,choices=None,matchings=len(match))

if __name__=='__main__':
    t=time.perf_counter()
    meta={'controls':controls(),'settings':0,'39':[],'36':[],'groups':0}
    print('controls',meta['controls'],flush=True)
    wire=b''.join(map(bytes,I.E))
    for group in json.loads((OUT/'relax.json').read_text())['groups']:
        mode=group['mode']
        stop,start,width,kind=mode
        for delay in ([4095] if stop==83 else range(4096)):
            if delay%32==0 and time.perf_counter()-t>600:raise TimeoutError()
            rows=bodies(decode(wire,mode,delay))
            meta['settings']+=1
            for w,first,pad in ((39,start,0),(36,50,10)):
                mask,n,choices=apply(rows,first,w,pad,0)
                if n==4:
                    rec=certify(rows,mode,delay,first,pad,w,mask,t+600)
                    meta[str(w)].append(rec)
                    print(w,mode,delay,rec['tries'],bool(rec['choices']),flush=True)
        meta['seconds']=time.perf_counter()-t
        meta['groups']+=1
        save('boundary.json',meta)
        print(meta['groups'],meta['settings'],meta['seconds'],flush=True)
    assert meta['settings']==65544
