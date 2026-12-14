"""Human-scale contradictions before any earlier weight can be active."""
from collections import Counter
import json
from itertools import groupby, product
from time import perf_counter
from ports import (DECK, MOD, OUT, draw, BASE, pick, wires, write)


def main():
    before=perf_counter()
    _,panels=wires()
    groups={}
    maximum=0
    aliases=Counter()
    for stop in (9,82):
        detail=json.loads((OUT/f'choices{stop}.json').read_text())
        d,seed=DECK[stop]
        for start in (1,3):
            origins=[]
            s=seed
            for j in (start,start+1):
                s=(s*16807)%MOD
                slot=pick([BASE]*82,draw(s))
                assert slot==82*s//MOD
                rows=[]
                for panel in panels:
                    hole=d.index(panel[j-1])
                    dest=d.index(panel[j])
                    target=(dest-(dest>hole)-slot)%82
                    # Invert the deletion in origin coordinates.
                    r=target+(target>=hole)
                    rr=sorted([r,hole]) if (hole%82)==target else [r]
                    for turn in rr:
                        reduced=(d[turn:]+d[:turn]).replace(bytes([panel[j-1]]),b'')
                        assert reduced[slot]==panel[j]
                    rows.append(rr)
                origins.append(dict(j=j,state=s,slot=slot,rotations=rows))
            packets=Counter()
            failures=Counter()
            primary=Counter()
            for key,entry in detail.items():
                _,frame,span,window,k,size,style=key.split('/')
                if int(frame)!=start:
                    continue
                size=int(size)
                bank=[(x if style=='unit' else 83*x//size) for x in range(size)]
                assert entry['paths']==0 and entry['open_per_order']==0
                masks=[]
                for m,record in enumerate(entry['panels']):
                    cells=record['choices']
                    masks.append(tuple(cells))
                    assert record['paths']==0 and cells.index(0)+start==record['first']
                    assert not record['open_per_order'] and not record['reads']
                    assert dict(Counter(str(bin(v).count('1')) for v in cells))==record['counts']
                    failures[record['first']]+=1
                    primary[record['first']]+=window=='survive'
                    maximum=max(maximum,max((len(list(v)) for flag,v in groupby(cells,bool) if flag),default=0))
                    for t in (0,1):
                        assert cells[t]==sum(1<<x for x,v in enumerate(bank)
                                             if v in origins[t]['rotations'][m])
                aliases[tuple(masks)]+=1
                first=min(p['first'] for p in entry['panels'])
                packets[first]+=1
                assert first<=start+1
            groups[f'{stop}/{start}']=dict(early=origins,packets=packets,
                                             panels=failures,primary=primary)
            print(stop,start,origins,packets,failures,primary)
    print(maximum,len(aliases),Counter(aliases.values()))
    write('openings.json',dict(groups=groups,max_run=maximum,distinct_numeric_masks=len(aliases),
                               copies=Counter(aliases.values()),elapsed_s=perf_counter()-before))


if __name__=='__main__':
    main()
