"""Follow-up D. All signs within a panel share the same reading direction."""
from functools import lru_cache
from screen import (OUT, load, graphs, project, certificate, subset, control, pair_witness,
                    clean, itertools, time, json)


def reversed_rows(rows, mask):
    return [r[::-1] if (1<<j)&mask else r for j,r in enumerate(rows)]


def reset(rows, edges):
    return [e for e in edges if len({r[0] for r in project(rows,*e) if r})<=1]


def continuous(rows, edges):
    return [e for e in edges if pair_witness([sum(rows,[])],*e) is None]


def schedules(streams, flips):
    # For each simultaneous matching, append any panel whose first retained
    # sign differs from the last already read, independently for each pair.
    @lru_cache(None)
    def visit(placed, last):
        if placed == 511:
            return ()
        for j in range(9):
            if placed & (1<<j):
                continue
            for sign in ([1,-1] if flips else [1]):
                after = list(last)
                for k, seq in enumerate(streams):
                    r = seq[j][::sign]
                    if r:
                        if last[k] == r[0]:
                            break
                        after[k] = r[-1]
                else:
                    suffix = visit(placed|(1<<j),tuple(after))
                    if suffix is not None:
                        return ((j,sign),)+suffix
        return None
    return visit(0,(-1,)*len(streams))


def independent(streams, flips):
    # A sign's required index is determined by total prefix parity once
    # the starting phases are fixed. Keep all feasible starts as a bit set.
    starts = list(itertools.product([0,1],repeat=len(streams)))
    allowed = [[sum(1<<j for j,s in enumerate(starts) if s[k]==bit)
                for bit in (0,1)] for k in range(len(streams))]
    names = [min(sum(seq,[])) for seq in streams]
    odd = [sum(1<<j for j,r in enumerate(seq) if len(r)%2) for seq in streams]
    possible = [0]*512
    possible[0] = (1<<len(starts))-1
    for mask in range(511):
        if not possible[mask]:
            continue
        for j in range(9):
            if mask & (1<<j):
                continue
            for pos in ([0,-1] if flips else [0]):
                bits = possible[mask]
                for k, seq in enumerate(streams):
                    if seq[j]:
                        parity = bin(odd[k]&mask).count('1')%2
                        bits &= allowed[k][parity ^ (seq[j][pos]!=names[k])]
                        if not bits:
                            break
                possible[mask|(1<<j)] |= bits
    return bool(possible[-1])


def optimize(rows, candidates, flips):
    trials = 0
    for k in range(subset(candidates),-1,-1):
        for edges in itertools.combinations(candidates,k):
            if len(set(sum(edges,())))<2*k:
                continue
            trials += 1
            streams = [project(rows,*e) for e in edges]
            path = schedules(streams,flips)
            assert (path is not None) == independent(streams,flips)
            if path is not None:
                assert sorted(j for j,s in path)==list(range(9))
                order = [rows[j][::s] for j,s in path]
                assert continuous(order,edges)==list(edges)
                return dict(tested=trials,size=k,path=path,pairs=edges)


def main():
    start = time.monotonic()
    bodies,labels = load()
    rows = [r[24:] for r in bodies]
    edges = graphs(rows,labels)['strict']
    summary = {}
    flat = sum(rows,[])
    candidates = [(a,b) for a,b in edges if abs(flat.count(a)-flat.count(b))<=1]
    summary['balance'] = certificate(candidates)
    assert subset(candidates)==summary['balance']['size']
    for name, fn in [('reset',reset),('continuous',continuous)]:
        best = -1
        for mask in range(512):
            seq = reversed_rows(rows,mask)
            good = fn(seq,edges)
            if name=='reset':
                alt = [e for e in edges if any(all(r==[e[(j+phase)%2] for j in range(len(r))]
                                                     for r in project(seq,*e)) for phase in (0,1))]
            else:
                alt = [e for e in edges if clean(sum(project(seq,*e),[]))]
            assert good==alt
            c = certificate(good)
            assert subset(good)==c['size']
            if mask==0:
                summary[name] = c
            if c['size']>best:
                best = c['size']
                summary[name+'_flips'] = dict(c,mask=mask)
    for flips in (False,True):
        summary['any_order_'+str(flips)] = optimize(rows,candidates,flips)
    for i in range(24):
        pairs, packets, _ = control(bodies,labels,i)
        for fn in (reset,continuous):
            plants = [r[24:] for r in packets[0]]
            for e in pairs:
                phase = 0
                for r in plants:
                    if fn==reset:
                        phase = i%2
                    for j,x in enumerate(r):
                        if x in e:
                            r[j] = e[phase]
                            phase ^= 1
            assert all(clean(r) for r in plants)
            assert set(pairs)<=set(fn(plants,graphs(plants,labels)['strict']))
    summary['seconds'] = time.monotonic()-start
    print(summary)
    (OUT/'phase.json').write_text(json.dumps(summary)+'\n')


if __name__ == '__main__':
    main()
