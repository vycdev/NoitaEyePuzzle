"""Whole/truncated triple, individual omitted links, and bar removal."""
from trim import *

def forward():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    fn=C.CDLL(str(TMP/'gaps.dylib')).losses
    fn.argtypes=[C.c_int,C.c_char_p,C.c_char_p,C.c_char_p,C.c_int,C.c_char_p,C.c_double,C.c_void_p]
    a=(C.c_uint64*61)()
    counts=[]
    for cell in d.CELLS:
        stop,frame,inv=cell
        h=max(map(len,rows))-frame
        data=errors.materials(rows,w.DECKS,cell)[0]
        for rule in RULES:
            assert fn(h,*data,bins(stop,h,rule),rule[-1],w.flat(selected(frame)),30,a)==0
            counts.append(list(a))
    save('gaps_forward',dict(counts=counts,cpu=time.process_time()-t,wall=time.monotonic()-start))

@lru_cache(None)
def geometry(frame,remove):
    if remove<0:
        E=d.edges(frame)
    else:
        E=retained(frame,0)
        pairs=[e for j in TRIPLE for e in window_edges(frame)[j]]
        E.extend(e for j,e in enumerate(pairs) if j!=remove)
    implied=d.transitive(E)
    return E,spans({(i,k) for i,k in implied if not (i-k)%2 and i%160+frame>=33})

def exact(wire,decks,remove,ignore,route,detail=False):
    found={}
    counts=[]
    samples=Counter()
    for cell in d.CELLS:
        stop,frame,inv=cell
        g=c.body(wire,frame)
        h=max(map(len,g))
        bar=d.bar(wire,decks[stop],frame)
        E,ranges=geometry(frame,remove)
        data=pack(g,ranges,cell,83 if ignore else bar)
        for rule in RULES:
            b=(bins2 if route else bins)(stop,h,rule)
            rec,codes=solve(data,b,rule[-1],route)
            counts.append(rec['tables'])
            if codes:
                for code in codes:
                    tr,_=calendar(decode(code,rule[-1]),b)
                    z=d.undo(wire,cell,tr)
                    fail=c.failures(z,bar)
                    assert ignore or not fail
                    weight=15**decode(code,rule[-1]).count(0)
                    samples['none' if not fail else 'first' if not fail[0][1] else 'later']+=weight
                    if remove<0:
                        assert tracks.extend(z,frame)
                    if not detail and found:break
                    assert holes.ok(z,ranges,set())
                    assert d.check_slots(z,E,2)
                    review=c.replay(wire,decks,cell,tr,z,ranges=ranges)
                    assert not review['failed']
                    if remove<0:
                        groups,_=holes.locations(frame)
                        for i,coords in enumerate(groups):
                            if holes.ok(z,d.runs(frame,1),set(coords)):
                                assert d.check_slots(z,E,1,holes=set(coords))
                                samples['single'+str(i)]+=weight
                    found.setdefault('first',dict(cell=cell,rule=name(rule),bars=len(fail)))
                    if not detail:break
    return dict(counts=counts,total=sum(counts),samples=samples if detail else {},**found)

def run(arm):
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    out=[]
    if arm=='controls':
        for tag,wire,decks in list(controls(rows))[:8]:
            cases={}
            for remove in (-1,60,59):
                for ignore in (True,False):
                    if remove==-1 and not ignore:continue
                    rec=exact(wire,decks,remove,ignore,2)
                    cases[(str(remove)+'-'+str(int(ignore)))]=rec
            out.append(dict(tag=tag,cases=cases))
            print(tag,[v['total'] for v in cases.values()],round(time.process_time()-t,3),flush=True)
            assert time.process_time()-t<80
        save('gaps_controls',dict(packets=out,cpu=time.process_time()-t,wall=time.monotonic()-start))
    elif arm=='reverse':
        for i in range(61):
            rec=exact(rows,w.DECKS,i,False,2)
            out.append(rec)
            print(i,rec['total'],round(time.process_time()-t,3),flush=True)
        save('gaps_reverse',dict(cases=out,cpu=time.process_time()-t,wall=time.monotonic()-start))
    elif arm.startswith('nobar'):
        route=int(arm[-1])
        for i in (-1,60,59):
            rec=exact(rows,w.DECKS,i,True,route,i<0)
            out.append(rec)
            print(arm,i,rec['total'],round(time.process_time()-t,3),flush=True)
        save(arm,dict(cases=out,cpu=time.process_time()-t,wall=time.monotonic()-start))
    else:
        assert arm=='forward'
        forward()

if __name__=='__main__':run(sys.argv[1])
