"""Compact witness set for the all-draw exclusion."""
from sweep import *

def candidates():
    a=read('windows0')['decision']
    assert a==read('windows1')['decision']
    result=[]
    for (x,_,u),(y,_,v) in it.product(*signatures()):
        mask=min((m|n for m in u for n in v),key=lambda k:(len(idxs(k)),k))
        if any(s&mask==s for s in a['minimal']):
            result.append((len(idxs(mask)),mask))
    assert len(result)==a['classes']-a['passing_classes']==61
    return sorted(result)

def local(wire,mask,route,budget=360):
    t=time.process_time()
    k,_=kernel()
    out=C.create_string_buffer(160)
    tries=0
    # Prefer q=6. Each native call examines exactly twelve streams.
    order=sorted(range(len(ALL)),key=lambda i:-ALL[i][2])
    for stop,frame,inv in d.CELLS:
        E=retained(frame,mask)
        P={(i,k) for i,k in d.transitive(E) if not (i-k)%2 and i%160+frame>=33}
        assert P=={(i,k) for i,k in d.j.close(d.j.components(E)) if not (i-k)%2 and i%160+frame>=33}
        ranges=spans(P)
        low=min(i%160 for e in P for i in e)
        high=max(i%160 for e in P for i in e)
        g=c.body(wire,frame)
        bs=allbins(stop,route)
        for offset in range(0,len(order),12):
            if time.process_time()-t>budget:raise RuntimeError('time limit')
            menu=order[offset:offset+12]
            j=k.choose_local(route,bytes(map(len,g)),w.flat(g),stop,inv,
                             b''.join(bs[i] for i in menu),len(ranges),w.flat(ranges),out)
            if j<0:
                tries+=12
                continue
            tries+=j+1
            cover=out.raw[low:high+1]
            starts=sorted(set(cover))
            table={}
            rule=ALL[menu[j]]
            b=bins2(stop,160,rule)
            for s,e in zip(starts,starts[1:]):
                assert 2<=e-s<=16 and table.setdefault(b[s],e-s)==e-s
            assert 0<=low-starts[0]<=15
            assert high-starts[-1]<table.setdefault(b[starts[-1]],16)
            assert bytes(s for s in starts for _ in range(table[b[s]]))[low-starts[0]:high+1-starts[0]]==cover
            tr=list(range(max(map(len,g))))
            tr[low:high+1]=cover
            z=d.undo(wire,(stop,frame,inv),tr)
            assert holes.ok(z,ranges,set()) and d.check_slots(z,E,2)
            return dict(tries=tries,passed=True,cpu=time.process_time()-t)
    assert tries==5904
    return dict(tries=tries,passed=False,cpu=time.process_time()-t)

def run():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    trials=[]
    for size,mask in candidates():
        a=local(rows,mask,1)
        trials.append(dict(windows=idxs(mask),**a))
        print(size,idxs(mask),a,flush=True)
        if not a['passed']:break
        assert time.process_time()-t<420
    assert not trials[-1]['passed']
    tick=time.process_time()
    comparisons=[]
    for tag,wire,decks in list(controls(rows))[:8]:
        if time.process_time()-tick>22:break
        r=local(wire,mask,1)
        comparisons.append(dict(tag=tag,**r))
        print(tag,r,flush=True)
    ct=time.process_time()-tick
    assert ct<35
    result=dict(trials=trials,comparisons=comparisons,minimum=size,windows=idxs(mask),
                control_cpu=ct,initial=time.process_time()-t)
    save('minimum',result)
    b=local(rows,mask,0,750)
    assert not b['passed']
    print('independent',b,flush=True)
    save('minimum',dict(**result,independent=b,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run()
