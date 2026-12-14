"""Reproduce the two-clock contradiction with only the fixed tail."""
from pinned import *


def witness():
    cases=[]
    for route in 'ab':
        text=next(corpus(route))[2]
        wires=(p.w.load_messages() if route=='a' else p.w.load_trigrams())[:3]
        masks=set()
        def record(*m):
            masks.add(m)
            return True
        counts,_,_=inspect(route,text,wires,1,30,record)
        assert counts[-1]==10 and len(masks)==1
        relation,=masks
        assert all(relation[0]&(1<<k) for k in (8,9))
        details=[]
        for i in (25,28):
            x,y,a,b=[row[j] for j in (i,i-1) for row in wires[:2]]
            assert x in PINS and all(z not in PINS for z in [a,b,y])
            # Remove a head entry: enumerate the physical shortened row.
            fixed=['head']*73+list(TAIL)
            ranks=[j for j,z in enumerate(fixed) if z=='head']
            needed={(j,fixed.index(x)) for j in ranks}
            allowed=(inequality if route=='a' else direct_slots)(*shape((x,y,a,b)))
            assert allowed==(False,sum(1<<INDEX[pair] for pair in needed))
            if details:
                assert prior.isdisjoint(needed)
            prior=needed
            details.append([i,x,y,a,b,fixed.index(x),min(ranks),max(ranks)])
        cases.append(dict(ordered=counts[-1],equal_blocks=[[k for k in range(30) if v>>k&1] for v in relation],
                          fields='c E1 W1 previous_E1 previous_W1 E1_slot W1_low W1_high',clocks=details))
    assert cases[0]==cases[1]
    save('witness',cases[0])
    print(cases[0])


if __name__=='__main__':
    witness()
