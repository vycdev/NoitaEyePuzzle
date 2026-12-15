"""Simultaneous reverse counts for the exceptions and earlier selection check."""
from holes import *
from fractions import Fraction
import hashlib

@lru_cache(None)
def kernel():
    o=C.CDLL(str(TMP/'bits.dylib'))
    o.init.argtypes=[C.c_char_p,C.c_int,C.c_int]
    assert o.init(w.flat(w.SPANS),15,48)>0
    i=C.c_int
    p=C.c_char_p
    o.batch.argtypes=[i,p,p,i,p,i,i,i,i,i,i,p,i,i,C.c_double,C.c_void_p,C.c_void_p]
    return o.batch

def evaluate(g,spans,holes,stop,inv,blocked,alpha=83,maximum=16,also=(),budget=5):
    h=max(map(len,g))
    assert c.paths(h,maximum)<2**128
    k=len(holes)
    total=k+bool(also)
    ix={i:j for j,G in enumerate(holes) for i in G}
    even=[x for x in spans if (x[1]-x[3])%2==0]
    odd=[x for x in spans if (x[1]-x[3])%2]
    allspans=even+odd+list(also)
    # The XOR shortcut requires a distinct possible exception per column.
    for p,a,q,b,m in odd:
        assert len({ix[p*N+a+t] for t in range(m)})==m
        assert all(ix[p*N+a+t]==ix[q*N+b+t] for t in range(m))
    group=bytes(ix.get(p*N+a+t,255) for p,a,q,b,m in allspans for t in range(m))
    tr=C.create_string_buffer(total*h)
    out=(C.c_uint64*(2*total+3))()
    status=kernel()(len(g),bytes(map(len,g)),w.flat(g),len(allspans),w.flat(allspans),
                    alpha,stop,inv,maximum,blocked,k,group,len(even),len(spans),budget,tr,out)
    assert status==0
    counts=[out[2*i]+(out[2*i+1]<<64) for i in range(total)]
    return counts,{i:list(tr.raw[i*h:(i+1)*h]) for i,x in enumerate(counts) if x},out[-3:]

def menu(wire,decks,cell):
    stop,frame,inv=cell
    choices,reduced=locations(frame)
    original=c.links(frame)
    assert set(basis(frame))<=set(original)
    # All five mandatory runs also belong to the separate 15 maps.
    extra=[s for s in original if s not in reduced[:5]]
    return evaluate(c.body(wire,frame),reduced,choices,stop,inv,bar(wire,decks[stop],frame),also=extra)

def check(wire,decks,cell,trs):
    stats={}
    for pos,tr in trs.items():
        if pos<85:
            stats[pos]=verify(wire,decks,cell,tr,pos)
        else:
            stop,frame,inv=cell
            z=undo(wire,cell,tr)
            assert not c.failures(z,bar(wire,decks[stop],frame)) and ok(z,c.links(frame),set())
            d=c.replay(wire,decks,cell,tr,z)
            assert not d['failed']
            # This comparison is only W800's separate-map test.
            assert extend(z,frame) and check_slots(z,edges(frame),2)
            for route in ROUTES:
                m,ans=c.solve(route,c.body(wire,frame),c.links(frame),stop,inv,bar(wire,decks[stop],frame),fixed=tr)
                assert m['status']==1 and ans==tr
    return stats

def audit():
    # Keep the original three-way tiny check, including the reverse-mask counts.
    import holes
    old_run=holes.run_single
    def audit_run(method,g,spans,choices,stop,inv,b,alpha,maximum):
        m,trs=old_run(method,g,spans,choices,stop,inv,b,alpha,maximum)
        if method=='omit':
            counts,found,_=evaluate(g,spans,choices,stop,inv,b,alpha,maximum,also=spans)
            assert counts[:-1]==m['counts']
            v,_=c.solve('forward',g,spans,stop,inv,b,maximum,2,alpha,count=True)
            assert counts[-1]==v['ways']
            return m,{i:x for i,x in found.items() if i<len(choices)}
        return m,trs
    tic=time.process_time()
    holes.run_single=audit_run
    test=holes.tiny()
    holes.run_single=old_run
    print(test,flush=True)
    ref=json.loads((OUT/'single.json').read_text())['cases']
    prior={(d['tag'],tuple(d['cell'])):d for d in ref}
    data=[]
    prep=time.process_time()-tic
    rows=inputs()
    for tag,wire,decks in list(controls(rows))+[('eyes',rows,w.DECKS)]:
        t=time.process_time()
        cases=[]
        for cell in CELLS:
            counts,trs,stats=menu(wire,decks,cell)
            rec=prior.get((tag,cell))
            assert counts[:-1]==(rec['counts'] if rec else [0]*85)
            ck=check(wire,decks,cell,trs)
            cases.append(dict(counts=counts,stats=stats,witnesses=ck))
        data.append(dict(tag=tag,cases=cases,cpu=time.process_time()-t))
        print(tag,sum(sum(x['counts']) for x in cases),round(data[-1]['cpu'],3),flush=True)
        save('bits',dict(tiny=test,prep=prep,packets=data,cpu=time.process_time()-tic))

def calibration(n,first=0):
    rows=inputs()
    raw=json.loads((OUT/'bits.json').read_text())['packets'][-1]
    assert raw['tag']=='eyes'
    sizes=[c.paths(max(map(len,rows))-frame) for stop,frame,inv in CELLS]
    target=max(Fraction(max(x['counts'][:-1]),s) for x,s in zip(raw['cases'],sizes))
    kernel()
    data=[]
    start=time.monotonic()
    t=time.process_time()
    forward=0
    modes=Counter()
    for i in range(first,n):
        perm=rng('calibration',i).sample(range(83),83)
        wire=[[row[0]]+[perm[x] for x in row[1:]] for row in rows]
        totals=[]
        for cell in CELLS:
            stop,frame,inv=cell
            counts,trs,_=menu(wire,w.DECKS,cell)
            check(wire,w.DECKS,cell,trs)
            totals.append(counts)
            if i<16:
                a=time.process_time()
                g=c.body(wire,frame)
                b=bar(wire,w.DECKS[stop],frame)
                d,tr2=run_single('single',g,runs(frame,1),locations(frame)[0],stop,inv,b,budget=2)
                assert d['counts']==counts[:-1]
                f,oldtr=c.solve('forward',g,c.links(frame),stop,inv,b,count=True)
                assert f['ways']==counts[-1]
                if oldtr:tr2[85]=oldtr
                check(wire,w.DECKS,cell,tr2)
                forward+=time.process_time()-a
        score=max(Fraction(max(x[:-1]),s) for x,s in zip(totals,sizes))
        selected=any(x[-1] for x in totals)
        modes[str((selected,bool(score),score>=target))]+=1
        data.append([i,selected,str(score),hashlib.sha256(str(totals).encode()).hexdigest()])
        if i%16==15 or i==n-1:
            dt=time.process_time()-t-forward
            print(i,round(dt,3),round(forward,3),dict(modes),flush=True)
            save('pilot' if first==0 else 'calibration',dict(start=first,stop=i+1,cpu=dt,forward=forward,
                  elapsed=time.monotonic()-start,target=str(target),trials=data))
            if dt>float(sys.argv[4]):break

if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    else:calibration(int(sys.argv[2]),int(sys.argv[3]))
