"""What in the small local certificate survives choosing any draw?"""
from nulls831 import *

ALL=list(it.product(range(1,83),'RF',(4,5,6)))

@lru_cache(None)
def allbins(stop,route):
    if not route:return [bins2(stop,160,r) for r in ALL]
    x=pow(16807,stop,P)*234899046%P
    states=[[] for _ in range(83)]
    for t in range(160):
        for j in range(1,83):
            x=x*16807%P
            states[j].append(x)
    return [bytes(((q-(op=='R'))*v+(P//2 if op=='R' else 0))//P for v in states[j]) for j,op,q in ALL]

@lru_cache(None)
def area(frame,full):
    mask=(1<<18)-1 if full else SELECTED
    E=retained(frame,mask)
    edges={(i,k) for i,k in d.transitive(E) if not (i-k)%2 and i%160+frame>=33}
    ranges=d.runs(frame,2) if full else c.links(frame)
    if full:assert tuple(sorted(ranges))==spans(edges)
    else:
        ranges=[(p,a+1-frame,q,b+1-frame,n) for j,(p,a,q,b,n) in enumerate(w.TIES['trim_windows']) if mask>>j&1]
    labels=d.j.components(edges)
    coords=sorted(set(labels)|{i+1 for i in labels})
    ix={v:i for i,v in enumerate(coords)}
    mapping=(C.c_int*len(coords))(*(ix[labels[v]] if v in labels else -1 for v in coords))
    return ranges,coords,mapping,min(i%160 for i in labels),max(i%160 for i in labels)

def evaluate(wire,cell,full,route):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    k,a=kernel()
    fn=k.sweep
    i=C.c_int
    p=C.c_char_p
    fn.argtypes=[i,p,p,i,i,i,p,i,p,C.c_void_p]
    ranges,coords,mapping,lo,hi=area(frame,full)
    bs=allbins(stop,route)
    raw=C.create_string_buffer(160*len(ALL))
    count=fn(route,bytes(map(len,g)),w.flat(g),stop,inv,len(bs),b''.join(bs),len(ranges),w.flat(ranges),raw)
    buf=raw.raw
    wins=[]
    Q=c.masks(stop,inv,hi+1)
    V=c.masks(stop,1-inv,hi+1)
    for j,b in enumerate(bs):
        if not buf[160*j+lo]:continue
        starts=buf[160*j+lo:160*j+hi+1]
        marks=sorted(set(starts))
        assert lo-15<=marks[0]<=lo and all(u>lo for u in marks[1:])
        tab={}
        for u,v in zip(marks,marks[1:]):
            assert 2<=v-u<=16 and tab.setdefault(b[u],v-u)==v-u
        last=marks[-1]
        assert hi-last<tab.setdefault(b[last],16)
        assert bytes(s for s in marks for _ in range(tab[b[s]]))[lo-marks[0]:hi+1-marks[0]]==starts
        physical=[]
        for i,v in enumerate(coords):
            panel,t=divmod(v,d.N)
            if mapping[i]<0:
                physical.append(83)
                continue
            u=starts[t-lo]
            x=V[u][g[panel][t]]
            assert Q[u][x]==g[panel][t]
            physical.append(x)
        assert a(len(coords),mapping,bytes([83])*len(coords),bytes(physical))>0
        wins.append(j)
    assert len(wins)==count
    return wins

def anchored(wire,cell,wins,route,eyes):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    data=pack(g,d.runs(frame,2),cell,83)
    found={}
    for j in wins:
        rule=ALL[j]
        b=allbins(stop,route)[j][:max(map(len,g))]
        res,codes=solve(data,b,rule[-1],2 if route else 0)
        if codes:
            total=Counter()
            for code in (codes if eyes else codes[:1]):
                tr,_=calendar(decode(code,rule[-1]),b)
                z=d.undo(wire,cell,tr)
                assert not eyes or c.failures(z,d.bar(wire,w.DECKS[stop],frame))
                if not eyes:
                    assert tracks.extend(z,frame)
                    continue
                assert d.check_slots(z,d.edges(frame),2)
                groups,_=holes.locations(frame)
                for i,coords in enumerate(groups):
                    if holes.ok(z,d.runs(frame,1),set(coords)):
                        assert d.check_slots(z,d.edges(frame),1,holes=set(coords))
                        total[i]+=15**decode(code,rule[-1]).count(0)
            found[j]=dict(tables=res['tables'],exceptions=total if eyes else None)
    return found

def run(eyes):
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    packets=[]
    name0='sweep_'+('eyes' if eyes else 'controls')
    for tag,wire,decks in ([('eyes',rows,w.DECKS)] if eyes else list(controls(rows))[:8]):
        cases=[]
        for cell in d.CELLS:
            short=evaluate(wire,cell,False,1)
            full=evaluate(wire,cell,True,1)
            assert set(full)<=set(short)
            if eyes:
                assert allbins(cell[0],0)==allbins(cell[0],1)
                assert short==evaluate(wire,cell,False,0)
                assert full==evaluate(wire,cell,True,0)
            fixed=anchored(wire,cell,full,1,eyes)
            if eyes:assert fixed==anchored(wire,cell,full,0,eyes)
            cases.append(dict(cell=cell,short=short,full=full,anchored=fixed))
            if eyes:print(cell,len(short),len(full),len(fixed),round(time.process_time()-t,2),flush=True)
        print(tag,sum(len(x['short']) for x in cases),sum(len(x['full']) for x in cases),round(time.process_time()-t,2),flush=True)
        packets.append(dict(tag=tag,cases=cases))
        save(name0,dict(packets=packets,cpu=time.process_time()-t,wall=time.monotonic()-start))
        if not eyes and (time.process_time()-t)*(1+1/len(packets))>70:break

if __name__=='__main__':run(sys.argv[1]=='eyes')
