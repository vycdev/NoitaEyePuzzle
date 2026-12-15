"""Exact schedule projection and checks of short timing rules."""
from holes import *
from count import seam
import rhythm

@lru_cache(None)
def lib(name="project"):
    o=C.CDLL(str(TMP/(name+'.dylib')))
    o.init.argtypes=[C.c_char_p,C.c_int,C.c_int]
    assert o.init(w.flat(w.SPANS),15,48)>0
    if name=="rotate":return o
    i=C.c_int
    p=C.c_char_p
    o.traces.argtypes=[i,p,p,i,p,i,i,i,i,p,C.c_double,C.c_void_p]
    o.export_marks.argtypes=[C.c_void_p]
    return o

def raw(g,spans,stop,inv,blocked,exception=(),n=83,budget=30,name="project"):
    holes=bytearray(len(g)*N)
    for i in exception:holes[i]=1
    out=(C.c_uint64*11)()
    tic=time.process_time()
    status=lib(name).traces(len(g),bytes(map(len,g)),w.flat(g),len(spans),w.flat(spans),n,stop,inv,
                        blocked,bytes(holes),budget,out)
    assert status==0,status
    data=dict(ways=out[0]+(out[1]<<64),projections=out[2],lo=out[7],first=out[8],last=out[9],
              nodes=out[10],cpu=time.process_time()-tic)
    for k,i in [('mandatory',3),('possible',5)]:
        data[k]=[j+out[7] for j in range(128) if (out[i]+(out[i+1]<<64))>>j&1]
    return data

def project(wire,decks,cell,exception=None,budget=30,name="project"):
    stop,frame,inv=cell
    choices,_=locations(frame)
    holes=choices[exception] if exception is not None else []
    return raw(c.body(wire,frame),runs(frame,1 if holes else 2),stop,inv,bar(wire,decks[stop],frame),holes,budget=budget,name=name)

def unpack(d):
    n=d['projections']
    assert n<500000
    arr=(C.c_uint64*(2*n))()
    lib().export_marks(arr)
    seen=set()
    for i in range(n):
        bits=arr[2*i]+(arr[2*i+1]<<64)
        starts=[j for j in range(d['lo'],d['last']+1) if bits>>(j-d['lo'])&1]
        assert starts[0]<=d['first'] and (len(starts)==1 or starts[1]>d['first'])
        seen.add(tuple(s for s,e in zip(starts,starts[1:]+[d['last']+1]) for _ in range(max(s,d['first']),e)))
    assert len(seen)==n
    return seen

def eye():
    rows=inputs()
    cell=(83,1,1)
    for pos in (22,53,None):
        d=project(rows,w.DECKS,cell,pos)
        print(pos,d,flush=True)
if __name__=='__main__':eye()
