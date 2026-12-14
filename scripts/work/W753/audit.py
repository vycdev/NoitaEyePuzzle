"""Independent check of the short rejection proof and its rectangular minimum."""
from functools import lru_cache
import json
import time

import cover
import frames as F
import floor


def validate(rows,cert):
    pos=[tuple(offsets) for offsets,_ in cert]
    assert pos[0]==(0,)*len(rows)
    reached={0}
    for i,(start,branches) in enumerate(cert):
        assert len(branches)==82 and i in reached
        for marker,edge in enumerate(branches):
            support=set()
            target=[]
            for row,t in zip(rows,start):
                while t<len(row):
                    ch=row[t]
                    t+=1
                    if ch==marker:
                        break
                    support.add(ch)
                target.append(t)
            assert target!=start
            if len(support)>=37:
                assert edge==37
            else:
                assert edge<0 and tuple(target)==pos[-edge-1]
                reached.add(-edge-1)
    assert len(pos)==len(reached)


if __name__=="__main__":
    start=time.process_time()
    packets=floor.packets()
    items=json.loads((F.OUT/"certificate.json").read_bytes())
    pair=cover.Pair()

    @lru_cache(None)
    def legal(name,m,h):
        rows=[row[:h] if m>>i&1 else b"" for i,row in enumerate(packets[name])]
        verdict=pair.decide(rows)
        assert verdict>=0
        return bool(verdict)

    m=items["mask"]
    for name in packets:
        rows=[r[:items["h"]] for i,r in enumerate(packets[name]) if m>>i&1]
        validate(rows,items["proofs"][name])
        assert not legal(name,m,items["h"])
    # Disprove every better rectangle by finding one passing packet at
    # the largest horizon that would improve the objective or its tie.
    for candidate in range(1,512):
        k=candidate.bit_count()
        tie=(k,candidate)<(m.bit_count(),m)
        limit=(items["area"]-int(not tie))//k
        assert any(legal(name,candidate,limit) for name in packets)
    for erased,(h,(subset,witness)) in items["retained"].items():
        size=9-int(erased)
        for mask in range(1,512):
            if mask.bit_count()==size:
                assert all(not legal(name,mask,h) for name in packets)
        assert subset.bit_count()==size and legal(witness,subset,h-1)
    pair.close()
    states=sum(len(row) for row in items["proofs"].values())
    answer=dict(states=states,edges=states*82,subsets=511,calls=pair.calls,nodes=pair.nodes,
                cpu=pair.times,python_cpu=time.process_time()-start)
    print(answer)
    F.save("audit.json",answer)
