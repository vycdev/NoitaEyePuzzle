"""Rerun the smallest whole-window certificate as a fixed test."""
from subsets import *

def compare(wire,decks,cell,mask,rule,strict=True,implied=True):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    E=retained(frame,mask)
    bar=d.bar(wire,decks[stop],frame) if strict else 83
    pairs={(i,k) for i,k in (d.transitive(E) if implied else E)
           if (i-k)%2==0 and i%160+frame>=33}
    ranges=spans(pairs)
    h=max(map(len,g))
    data=pack(g,ranges,cell,bar)
    b=bins2(stop,h,rule)
    res,codes=solve(data,b,rule[-1],2,budget=30)
    for code in codes:
        tr,_=calendar(decode(code,rule[-1]),b)
        z=d.undo(wire,cell,tr)
        assert not strict or not c.failures(z,bar)
        assert holes.ok(z,ranges,set())
        if not implied or d.check_slots(z,E,2):
            return res,True,code
    assert not codes
    return res,False,None

def controls_only():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    smallest=read('windows0')['decision']['minimum_sets']
    assert smallest==read('windows1')['decision']['minimum_sets']==[[3,7,15]]
    mask=sum(1<<j for j in smallest[0])
    packets=[]
    for tag,wire,decks in list(controls(rows))[:8]:
        elapsed=time.process_time()
        tested=0
        winner=None
        for cell,rule in it.product(d.CELLS,sorted(RULES,key=lambda r:-r[-1])):
            stats,found,code=compare(wire,decks,cell,mask,rule)
            tested+=1
            if found:
                winner=dict(cell=cell,rule=name(rule))
                break
            assert time.process_time()-t<65
        packets.append(dict(tag=tag,tested=tested,winner=winner,cpu=time.process_time()-elapsed))
        print(packets[-1],flush=True)
        save('core_controls',dict(packets=packets,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':controls_only()
