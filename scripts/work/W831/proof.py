"""Exact check of every projected start set and conflict interval."""
from screen import *

@lru_cache(None)
def lib():
    p=C.c_char_p
    i=C.c_int
    lib=C.CDLL(str(TMP/'proof.dylib'))
    lib.rebuild.argtypes=[i,p,p,i,p,i,i,i,i,C.c_double,C.c_void_p]
    lib.certificate.argtypes=[p,C.c_void_p]
    lib.export_parts.argtypes=[C.c_void_p]
    return lib

def rebuild(wire,cell,bar):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    a=tracks.basis(frame)
    data=pack(g,a[2:3]+a[:2]+a[3:],cell,bar)
    out=(C.c_uint64*5)()
    assert lib().rebuild(*data,35,out)==0
    return dict(ways=out[0]+(out[1]<<64),n=out[2],lo=out[3],nodes=out[4])

def weighted(r):
    n=r['n']
    buf=(C.c_uint64*(4*n))()
    lib().export_parts(buf)
    for i in range(0,n*4,4):
        yield (buf[i]+(buf[i+1]<<64))<<r['lo'],buf[i+2]+(buf[i+3]<<64)

def cert(b,frame):
    buf=(C.c_uint64*163)()
    lib().certificate(b,buf)
    return dict(compatible=buf[0],shortest=None if buf[0] else [frame+buf[1],frame+buf[2]],
                first={i+frame:v for i,v in enumerate(buf[3:]) if v})

def replay():
    tic=time.process_time()
    start=time.monotonic()
    rows=preflight()
    old=read('eyes')['packets'][0]['cases']
    out=[]
    for cell,x in zip(d.CELLS,old):
        stop,frame,inv=cell
        g=c.body(rows,frame)
        h=max(map(len,g))
        bar=d.bar(rows,w.DECKS[stop],frame)
        r=rebuild(rows,cell,bar)
        assert r['ways']==x['ways']
        proj=project(rows,cell,bar,60)
        assert proj['ways']==x['ways'] and proj['projections']==r['n']
        rec=dict(cell=cell,**r)
        if r['n']:
            vals=dict(weighted(r))
            assert len(vals)==r['n'] and vals.keys()==set(masks(proj))
            pre,post,edges=tm.seam(g,bar,c.masks(stop,inv,h))
            assert pre[h]==post[0]==x['legal']
            tails=[sum(post[e] for e in opts if e>proj['last']) for opts in edges]
            shapes=Counter()
            summary=Counter()
            for v,weight in vals.items():
                a=(v&-v).bit_length()-1
                last=v.bit_length()-1
                assert pre[a]*tails[last]==weight>0
                sub=list(cuts((v<<frame)&((1<<97)-(1<<77))))
                lengths=''.join(str(j-i) for i,j in zip(sub,sub[1:]))
                shapes[lengths]+=weight
                summary[lengths]+=1
            assert summary==x['shape']['gap_patterns'] and sum(shapes.values())==r['ways']
            rec['weighted_gaps']=shapes
            rec['rules']={}
            for rule in RULES:
                val=cert(bins2(stop,h,rule),frame)
                assert val['compatible']==x['rules'][name(rule)]['projection']['interior']
                rec['rules'][name(rule)]=val
        print(cell,r['n'],time.process_time()-tic,flush=True)
        out.append(rec)
    save('proof',dict(cases=out,cpu=time.process_time()-tic,wall=time.monotonic()-start))

if __name__=='__main__':replay()
