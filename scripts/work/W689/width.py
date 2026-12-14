"""Exact width diagnostics for the named menu, independently checked against trial masks."""
from collections import Counter
import json
from time import perf_counter
from ports import (KS,DECK,WINDOWS,OUT,physical,states,it,wires,write,masks)


def disjoint(rows):
    used=0
    selected=[]
    for j in sorted(range(len(rows)), key=lambda a:bin(rows[a]).count('1')):
        bits=rows[j]
        if bits and not bits&used:
            used|=bits
            selected.append(j)
    assert all(not rows[i]&rows[j] for i,j in it.combinations(selected,2))
    return selected


def main():
    before=perf_counter()
    _,lines=wires()
    groups={}
    for stop in (9,82):
        d,seed=DECK[stop]
        detail=json.loads((OUT/f'choices{stop}.json').read_text())
        for start,(h,keep),k in it.product([1,3],WINDOWS,KS):
            sets=[]
            name='/'.join(map(str,[stop,start,h,'survive' if keep else 'slice',k]))
            for m,line in enumerate(lines):
                rows=[]
                for j,s in enumerate(states(seed,len(line)-start),start):
                    img=physical(d,line[j-1],line[start:j],h,keep,k,s)
                    rows.append(sum(1<<r for r,label in enumerate(img) if label%83==line[j]))
                for size,scaled in it.product([27,30],[False,True]):
                    key=name+'/'+str(size)+'/'+('spread' if scaled else 'unit')
                    found=detail[key]['panels'][m]['choices']
                    # Inverse via bit-removal, independent of trial's projection.
                    bank={(r*83//size if scaled else r):r for r in range(size)}
                    for a,b in zip(rows,found):
                        while a:
                            r=(a&-a).bit_length()-1
                            if r in bank:
                                b^=1<<bank[r]
                            a&=a-1
                        assert not b
                sets.append(rows)
            packet=sum(sets,[])
            hits=disjoint(packet)
            groups[name]=dict(empty=packet.count(0),distinct=len(hits),
                              panels=[[v.count(0),len(disjoint(v))] for v in sets],
                              indices=hits)
    for k in KS:
        for keep in ('survive','slice'):
            values=[v for n,v in groups.items() if n.endswith(keep+'/'+str(k))]
            live=[v['distinct'] for v in values if not v['empty']]
            panel=[l for v in values for e,l in v['panels'] if e==0]
            print(k,keep,len(values),len(live),min(live,default=0),max(live,default=0),
                  len(panel),min(panel,default=0),max(panel,default=0))
    write('width.json',dict(groups=groups,elapsed_s=perf_counter()-before))


if __name__=='__main__':
    main()
