"""Both openings at the same length. Boundary by exact monotone decisions."""
import sys
import time
from collections import Counter
from functools import lru_cache

from inputs806 import (eyes, packets, slots, source, save)
from compare import native, cpu
from ordered import decide
from ordinal_index import joins, validate
from practice import exercise
from screen import indexed_pairs, index_filter, LIMIT

FAST = "--owner-only" not in sys.argv


def boundary(wires,g,s,sizes,load,law,exhaust=True):
    checked = 0
    data = {}
    def test(n,full):
        nonlocal checked
        sides = tuple(w[:n] for w in wires)
        hits = load(n,law)
        def pairs_for(r):
            if law == 'free' or not FAST:
                return indexed_pairs(sides,hits,r)
            return joins(sides,hits,g,s,sizes,law,r)
        pairs = pairs_for(0)
        survived = weight = tested = eligible = 0
        rejects = Counter()
        for a,b in pairs:
            if checked == LIMIT:
                raise TimeoutError('joins')
            checked += 1
            tested += 1
            eligible += hits[0][a]*hits[1][b]
            events = ((sides[0],a),(sides[1],b))
            why = decide(sizes,events,g,s,law,0)
            assert (decide(sizes,events,g,s,law,1)=='ok') == (why=='ok')
            if why == 'ok':
                survived += 1
                weight += hits[0][a]*hits[1][b]
                if not full:
                    return True
            else:
                rejects[why] += 1
        # Independently verify join coverage with inverted lists.
        other = pairs_for(1)
        if tested:
            assert sum(1 for _ in other) == tested
        else:
            assert next(other,None) is None
        data[n] = dict(length=n,individual=[[len(h),sum(h.values())] for h in hits],
                       tested=tested,weight=eligible,failures=rejects,distinct=survived,joint=weight)
        return bool(survived)

    # Start near the known short threshold, step down/up to avoid
    # constructing many long prefix indices. At positives defer full counts.
    n = 20 if law=='free' else 14
    if test(n,False):
        while n < 64 and test(n+1,False):
            n += 1
    else:
        n -= 1
        while n and not test(n,False):
            n -= 1
    assert n==64 or data[n+1]['distinct']==0
    if n and exhaust:
        assert test(n,True)
    return dict(maximum=n,checked=checked,last=data.get(n),next=data.get(n+1))


def main():
    before,wall = time.process_time(),time.monotonic()
    data,starts,sizes,info = source()
    _,cases = exercise(data,starts,sizes)
    checks = validate(cases,sizes)
    for events,g,s,law,k in cases:
        if k not in (0,1,6):
            continue
        def supplied(n,mode):
            return [{t[:n]:1} for _,t in events]
        out = boundary(tuple(w for w,_ in events),g,s,sizes,supplied,law)
        assert (out['maximum']==64) == (k!=6)
    rows,decks,_ = eyes()
    output = []
    receipts = {}
    for frame in (1,3):
        natural = slots(rows,list(range(83)),frame)[0]
        @lru_cache(None)
        def eligible(n):
            group = Counter(data[i:i+n] for i in starts)
            result = []
            for w in natural:
                hits,_ = index_filter(w[:n],group,sizes,0)
                assert hits == index_filter(w[:n],group,sizes,1)[0]
                result.append(hits)
            return result
        w0,g0 = slots(rows,list(range(83)),frame)
        rec = boundary(w0,g0,0,sizes,lambda n,m:eligible(n),'free')
        receipts[frame] = rec
        print('free',frame,rec,flush=True)
        for packet,rr,dd in packets(rows,decks):
            for d,(B,s) in dd.items():
                wires,g = slots(rr,B,frame)
                @lru_cache(None)
                def individual(n):
                    hits = [[],[]]
                    for w,free in zip(wires,eligible(n)):
                        bits = native(sizes,[w[:n]+bytes([g%256])],list(free),s) if free else b''
                        for i in range(2):
                            hits[i].append({t:free[t] for t,v in zip(free,bits) if v & (1<<i)})
                    return hits
                row = dict(packet=packet,deck=d,frame=frame)
                for i,law in enumerate(('pause','always')):
                    row[law] = boundary(wires,g,s,sizes,lambda n,m: individual(n)[i],law)
                output.append(row)
                individual.cache_clear()
                if packet == 'eyes':
                    print(row,flush=True)
                spent = time.process_time()-before
                if FAST:
                    save('boundary.json',dict(checks=checks,free=receipts,cells=output,native_cpu=cpu,cpu=spent,
                                              wall=time.monotonic()-wall))
                print(frame,packet,d,row['pause']['maximum'],row['always']['maximum'],round(spent,2),flush=True)
                if spent>1490:
                    raise TimeoutError('CPU')
        eligible.cache_clear()
    save('boundary.json' if FAST else 'owner.json',dict(checks=checks,free=receipts,cells=output,native_cpu=cpu,cpu=time.process_time()-before,
                               wall=time.monotonic()-wall))


if __name__ == '__main__':
    main()
