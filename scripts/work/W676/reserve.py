"""A necessary reserve-draw count. No reconstruction of a draw sequence."""
from itertools import product, combinations
import json
from time import perf_counter
from random import Random
from programs import OUT, ROOT, draw_source, encode, NAMES
from replay import csv_rows


def online(rows, active):
    seen = set()
    last = [{} for _ in rows]
    required = set()
    counts = []
    for t in range(max(map(len,rows))):
        for row, history in zip(rows,last):
            if t < len(row):
                c = row[t]
                seen.add(c)
                if c in history:
                    required.add(history[c])
                history[c] = t
        counts.append((len(seen),len(required),max(map(len,last)),len(seen-active)))
    return counts


def backwards(rows, active):
    # For each possible job index track the first deadline across messages.
    n = max(map(len,rows))
    next_use = [n]*n
    initial = {}
    singles = [0]*n
    for row in rows:
        first = {}
        for j in reversed(range(len(row))):
            y = row[j]
            if y in first:
                next_use[j] = min(next_use[j],first[y])
            first[y] = j
            initial[y] = min(initial.get(y,n),j)
        for t in range(n):
            singles[t] = max(singles[t],len(set(row[:t+1])))
    hist = [0]*n
    cards = [0]*n
    pending = [0]*n
    for t in next_use:
        if t < n:
            hist[t] += 1
    for y,t in initial.items():
        cards[t] += 1
        pending[t] += int(y not in active)
    return [(sum(cards[:t+1]),sum(hist[:t+1]),singles[t],sum(pending[:t+1])) for t in range(n)]


def bounds(seq):
    return [u+b-t for t,(u,b,_,_) in enumerate(seq)]


def simulate(a,r,indices,actions):
    a,r = list(a),list(r)
    wire = []
    for j,x in zip(indices,actions):
        wire.append(a[x])
        a[x],r[j] = r[j],a[x]
    return tuple(wire)


def controls():
    checked = 0
    # All choices of two active identities, with canonical order absorbed
    # by enumerating every action. Same for the initial two reserve slots.
    for a in combinations(range(4),2):
        r = sorted(set(range(4))-set(a))
        words = list(product(range(2),repeat=4))
        for sched in words:
            choices = [simulate(a,r,sched,w) for w in words]
            for rows in product(choices,repeat=3):
                seq = online(rows,set(a))
                assert max(bounds(seq)) <= 2
                assert all(out+b<=t for t,(_,b,_,out) in enumerate(seq))
                checked += 1
    # Same initial cards, different first returned reserves.
    different = [simulate([0,1],[2,3],indices,[indices[0],indices[0]]) for indices in [(0,1),(1,0)]]
    assert max(bounds(online(different,{0,1})))>2
    r = Random(67603)
    full = 0
    for k in (1,2,27,30,41,74,82):
        for _ in range(32):
            d = list(range(83))
            r.shuffle(d)
            indices = [r.randrange(83-k) for _ in range(140)]
            rows,others = [],[]
            for m in range(9):
                actions = [r.randrange(k) for _ in range(r.randint(96,140))]
                rows.append(simulate(d[:k],d[k:],indices,actions))
                z = d[:]
                r.shuffle(z)
                others.append(simulate(z[:k],z[k:],indices,actions))
            seq = online(rows,set(d[:k]))
            assert seq == backwards(rows,set(d[:k]))
            assert max(bounds(seq)) <= k
            assert all(out+b<=t for t,(_,b,_,out) in enumerate(seq))
            seq2 = online(others,set())
            assert max(v+b-t for t,(_,b,v,_) in enumerate(seq2)) <= k
            full += 1
    # D and F are literal members of the schedule family on the relevant frame.
    for mode,start,k in [('D',1,27),('F',3,74)]:
        rows = [encode(mode,m,''.join(r.choices(' ABCDEFGHIJKLMNOPQRSTUVWXYZ',k=115)))[start:] for m in range(9)]
        assert max(bounds(online(rows,set())))<=k
    return dict(exhaustive=checked,full_common=full,full_different=full,
                literal=2,independent_counterexample=different)


def run():
    t0 = perf_counter()
    meta = controls()
    print(meta,flush=True)
    data = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names = [('east' if n[0]=='E' else 'west')+n[1] for n in NAMES]
    csv = csv_rows()
    bank = set(draw_source()[0][54:81])
    result = {}
    for start in [1,3]:
        cases = []
        groups = {}
        for size in range(1,10):
            group = []
            for chosen in combinations(range(9),size):
                rows = [data[names[i]]['values'][start:] for i in chosen]
                seq = online(rows,bank)
                assert seq == backwards([csv[i][start:] for i in chosen],bank)
                bs = bounds(seq)
                diff = [single+b-t for t,(_,b,single,_) in enumerate(seq)]
                bound = max(bs)
                when = bs.index(bound)
                b2 = max(diff)
                group.append((bound,b2))
                cases.append([sum(1<<m for m in chosen),bound,when,b2,diff.index(b2)])
                if size == 9:
                    nine = dict(bound=bound,earliest_t=when,counts=seq[when],
                                different=b2,different_t=diff.index(b2),
                                different_counts=seq[diff.index(b2)],
                                first_excess={k:next((t for t,z in enumerate(bs) if z>k),None)
                                              for k in (27,30,41,74)})
                    if start == 1:
                        e = next((t for t,(_,b,_,o) in enumerate(seq) if o+b>t),None)
                        nine['D'] = dict(first_t=e,counts=seq[e] if e is not None else None,
                                         outside=sorted(set(y for row in rows for y in row[:e+1])-bank) if e is not None else [])
            groups[size] = [[min(g),max(g)] for g in zip(*group)]
        result[start] = dict(nine=nine,groups=groups,
                             columns=['mask','bound','earliest_t','different','different_t'], subsets=cases)
        print(start,nine,groups)
    out = dict(controls=meta,profiles=result,seconds=perf_counter()-t0)
    print(out['seconds'])
    (OUT/'reserve.json').write_text(json.dumps(out,separators=(',',':'))+'\n')


if __name__ == '__main__':
    run()
