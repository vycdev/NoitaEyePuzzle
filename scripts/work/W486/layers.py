"""Simultaneous necessary support bounds. Only aggregate deletion counts."""
from functools import lru_cache
from itertools import product,groupby
import json
from time import monotonic

import trial as t
import audit


def arc(seq, width):
    vals = sorted(seq)
    extended = vals + [83+x for x in vals]
    hi = 0
    best = 0
    for lo,x in enumerate(vals):
        while extended[hi]-x < width:
            hi += 1
        best = max(best,hi-lo)
    return len(vals)-best


def masks(seq,width):
    # Mask of permissible translations per cell. Thresholds indicate
    # translations supported by at least the indicated number of cells.
    keep = [(1<<83)-1]
    for x in seq:
        v = (((1<<width)-1)<<((x-width+1)%83))
        v = (v | (v>>83)) & keep[0]
        keep.append(0)
        for i in range(len(keep)-1,0,-1):
            keep[i] |= keep[i-1]&v
    return sum(k==0 for k in keep)


def common(rows, width, fb, reverse=False):
    # Same row length, every next pick free, all panels choose same side.
    n = len(rows[0])
    cols = list(zip(*rows))
    assert len(cols)==n and all(len(r)==n for r in rows)

    def cost(i, prev):
        if fb and prev is None:
            return 0
        v = cols[i] if not fb else [(x-y)%83 for x,y in zip(cols[i],cols[prev])]
        return (masks if reverse else arc)(v,width)

    if reverse:
        @lru_cache(None)
        def f(left,right,last):
            if left>right:
                return 0
            return min(cost(left,last)+f(left+1,right,left),
                       cost(right,last)+f(left,right-1,right))
        return f(0,n-1,None)
    states = {(0,None):0}
    for j in range(n):
        after = {}
        for (l,prev),v in states.items():
            r = n-j+l-1
            for key in [(l+1,l),(l,r)]:
                after[key] = min(after.get(key,9999),v+cost(key[1],prev))
        states = after
    return min(states.values())


def layers(rows, width, fb):
    m = len(rows)
    states = list(product((0,1), repeat=m))
    totals = [0]*len(states)
    last = []
    trace = []
    for layer in range(min(map(len,rows))//2):
        ends = [(row[layer],row[-1-layer]) for row in rows]
        first = [tuple(pair[b] for pair,b in zip(ends,s)) for s in states]
        second = first[::-1]
        new = []
        for x,y in zip(first,second):
            tail = arc([(b-a)%83 for a,b in zip(x,y)] if fb else y,width)
            if fb and layer:
                best = 9999
                for prev,value in zip(last,totals):
                    if value < best:
                        best = min(best,value+arc([(b-a)%83 for a,b in zip(prev,x)],width))
            else:
                best = min(totals)+(0 if fb else arc(x,width))
            new.append(best+tail)
        totals = new
        last = second
        trace.append(min(new))
    return trace


def bits_cost(options, width, variables):
    # Truth table over all orientation vectors, one bit per assignment.
    # A translated interval with maximal coverage can start at an observation.
    n = 1<<variables
    full = (1<<n)-1
    best = [0]*(len(options)+1)
    for start in set().union(*(row.keys() for row in options)):
        keep = [full]
        for row in options:
            allowed = sum(mask for x,mask in row.items() if (x-start)%83 < width)
            keep.append(0)
            for i in range(len(keep)-1,0,-1):
                keep[i] |= keep[i-1]&allowed
        for i,k in enumerate(keep):
            best[i] |= k
    # Partition by exact violation count.
    return [v ^ u for v,u in zip(best[::-1],[0]+best[:0:-1])]


@lru_cache(None)
def variable(i, size):
    block = 1<<i
    return ((1<<(1<<size))-1)//((1<<block)+1) << block


def bit_replay(rows,width,fb):
    # Encode orientations by bit number (low m = current, high m = previous).
    m = len(rows)
    count = 1<<m
    full = (1<<count)-1
    trace = []
    totals = {0:full}
    for j in range(min(map(len,rows))//2):
        linked = fb and j>0
        size = 2*m if linked else m
        mask = (1<<(1<<size))-1
        a,b = [],[]
        for i,row in enumerate(rows):
            x,y = {},{}
            for side in range(2):
                v,w = (row[j],row[-1-j]) if not side else (row[-1-j],row[j])
                take = variable(i,m) ^ (0 if side else full)
                z = (w-v)%83 if fb else w
                y[z] = y.get(z,0)|take
                if linked:
                    current = variable(i,size) ^ (0 if side else mask)
                    for h,last in enumerate([row[-j],row[j-1]]):
                        prev = variable(i+m,size) ^ (0 if h else mask)
                        z = (v-last)%83
                        x[z] = x.get(z,0)|(prev&current)
                elif not fb:
                    x[v] = x.get(v,0)|take
            a.append(x)
            b.append(y)
        costs = bits_cost(a,width,size) if linked or not fb else [full]
        tail = bits_cost(b,width,m)
        possible = {}
        if linked:
            for d,vs in totals.items():
                prev = sum(full<<(i*count) for i in range(count) if (vs>>i)&1)
                for k,edges in enumerate(costs):
                    hit = prev&edges
                    if hit:
                        shift = count*count//2
                        while shift >= count:
                            hit |= hit>>shift
                            shift //= 2
                        possible[d+k] = possible.get(d+k,0)|(hit&full)
        else:
            possible = {min(totals)+k:v for k,v in enumerate(costs)}
        totals = {}
        seen = 0
        for d in sorted(possible):
            take = possible[d]&~seen
            seen |= take
            for k,vs in enumerate(tail):
                if take&vs:
                    totals[d+k] = totals.get(d+k,0)|(take&vs)
        assert seen==full and sum(totals.values())==full
        trace.append(min(totals))
    return trace


def rowsets(packet):
    for j in range(max(map(len,packet))):
        yield [p[j] for p in packet if len(p)>j]


def main():
    before = monotonic()
    base,_ = audit.read()
    shapes = [list(map(len,p)) for p in base]
    results = {}
    plants = 0
    for width in [30,45]:
        assert arc([0,28,56],width) == masks([0,28,56],width) == 1
        assert arc([82,0,width-2],width) == masks([82,0,width-2],width) == 0
        for fb in [False,True]:
            bad = [[0,0],[0,28],[0,56]] if fb else [[0,0],[28,28],[56,56]]
            if fb:
                # Independent directions can flip every difference. Force a
                # conflict via two-pick rows with differences 0 and ±40 (width 30).
                bad = [[0,0],[0,40]]
            check = layers(bad,width,fb)
            assert check == bit_replay(bad,width,fb)
            if not fb or width==30:
                assert check[0]>0
            for side,plant in product('LR',list(t.plants())[:2]):
                packet = []
                offset = 0
                for lengths in shapes:
                    enc = t.encode(plant[offset:offset+sum(lengths)],lengths,(side,False,fb))
                    offset += len(enc)
                    rows = []
                    for n in lengths:
                        rows.append(enc[:n])
                        del enc[:n]
                    packet.append(rows)
                for rows in rowsets(packet):
                    assert bit_replay(rows,width,fb)[-1]==0
                    for _,g in groupby(sorted(rows,key=len),len):
                        assert common(list(g),width,fb)==0
                plants += 1
            records = []
            for rows in rowsets(base):
                trace = layers(rows,width,fb)
                assert trace == bit_replay(rows,width,fb)
                fixed = []
                for n,g in groupby(sorted(rows,key=len),len):
                    group = list(g)
                    value = common(group,width,fb)
                    assert value == common(group,width,fb,True)
                    fixed.append([n,len(group),value])
                records.append(dict(trace=trace,common=fixed,panels=len(rows)))
            print(width,fb,[r['trace'][-1] for r in records],
                  [sum(x[-1] for x in r['common']) for r in records],flush=True)
            results[f'{width}-{fb}'] = records
    results.update(seconds=monotonic()-before,plants=plants)
    print(results['seconds'])
    (t.OUT/'layers.json').write_text(json.dumps(results,indent=1)+'\n')


if __name__ == '__main__':
    main()
