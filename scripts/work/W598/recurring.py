"""Restrict a shared or local spelling to high cross-panel support."""
from collections import Counter
import itertools
import json
import math
import time
from circle import code, crt, eyes, jump, names, out, partitions, positions
from shared import closure


def residue_count(dom):
    # Independent DP. Count only partial assignments compatible with the
    # remainder. Keys are residues mod the future-visible part of the lcm.
    period = 1
    counts = {0:1}
    for i,(n,values) in enumerate(dom):
        new = Counter()
        overlap = math.gcd(period,n)
        next_period = math.lcm(period,n)
        keep = math.gcd(next_period,math.lcm(*(m for m,_ in dom[i+1:])))
        for x,multiplicity in counts.items():
            for d in values:
                if (x-d)%overlap==0:
                    shift = ((d-x)//overlap*pow(period//overlap,-1,n//overlap))%(n//overlap)
                    new[(x+period*shift)%keep] += multiplicity
        counts = new
        period = next_period
    return sum(counts.values())


def decide(tapes,keep,deadline):
    ids = {x:i for i,x in enumerate(sorted(keep))}
    fresh = itertools.count(len(ids))
    masked = [[ids[a] if a in ids else next(fresh) for a in t] for t in tapes]
    ns = list(map(len,tapes))
    q = len(ids)
    def evidence(path):
        # Unbound occurrences have separate dummy signs. Ignore their collisions.
        packet = [(masked[i],jump(ns[i],d)) for i,d in path]
        m = len({v for t,_ in packet for v in t if v<q})
        seq = positions(packet)[0][:2*m]
        return len(set(zip(seq[::2],seq[1::2])))==m
    def legal(labels):
        return len(set(zip(labels[::2],labels[1::2])))==q

    edges,local = {},[]
    base = tuple(range(2*q))
    for i,t in enumerate(masked):
        ok = []
        n = len(t)
        for d in range(1,n):
            if math.gcd(d,n)!=1:
                continue
            row = [(2*a+1,2*b) for a,b in zip(t,t[d:]+t[:d]) if max(a,b)<q]
            valid = legal(closure(base,row) if q else base)
            assert valid==evidence([(i,d)])
            if valid:
                edges[i,d] = row
                ok.append(d)
        local.append((n,ok))
    H = math.lcm(*(math.gcd(a,b) for a,b in itertools.combinations(ns,2)))
    boxes = []
    for x in range(H):
        opts = {i:[d for d in rs if (x-d)%math.gcd(n,H)==0] for i,(n,rs) in enumerate(local)}
        if all(opts.values()):
            boxes.append(opts)
    total = sum(math.prod(map(len,opts.values())) for opts in boxes)
    assert total==residue_count(local)
    first = next(crt(local),None)
    assert (first is not None)==bool(total)
    if first is not None:
        assert all(evidence([(i,first%n)]) for i,n in enumerate(ns))
    stats = dict(types=q,sites=sum(a<q for t in masked for a in t),lengths=ns,
                 local=[len(row) for n,row in local],period=math.lcm(*ns),
                 local_count=total,local_first=first,nodes=0,shared_first=None)
    def visit(path,labels,opts):
        if not opts:
            assert evidence(path)
            return next(crt([(ns[i],[d]) for i,d in path]))
        i = min(opts,key=lambda k:(len(opts[k]),-len(edges[k,opts[k][0]])))
        tail = {k:v for k,v in opts.items() if k!=i}
        for d in opts[i]:
            stats['nodes'] += 1
            if time.perf_counter()>deadline:
                raise TimeoutError
            here = path+[(i,d)]
            extended = closure(labels,edges[i,d]) if q else base
            if not legal(extended):
                assert not evidence(here)
                continue
            solution = visit(here,extended,tail)
            if solution is not None:
                return solution
        return None
    try:
        for box in boxes:
            result = visit([],base,box)
            if result is not None:
                assert evidence([(i,result%n) for i,n in enumerate(ns)])
                stats['shared_first'] = result
                break
    except TimeoutError:
        stats['shared_first'] = 'UNKNOWN'
    return stats


def tiny():
    cases = 0
    for a,b in itertools.product(partitions(3),partitions(4)):
        for mask in range(1<<len(set(a+b))):
            keep = {x for x in a+b if mask>>x&1}
            result = decide([a,b],keep,math.inf)
            # Directly enumerate the seven anonymous letter sites.
            active = [i for i,x in enumerate(a+b) if x in keep]
            target = code((a+b)[i] for i in active)
            shared,local = [],[]
            for d in (1,5,7,11):
                route = [(i+d)%3 for i in range(3)]+[3+(i+d)%4 for i in range(4)]
                if any(code((x[i],x[route[i]]) for i in active)==target for x in partitions(7)):
                    shared.append(d)
                if all(any(code((x[i],x[(i+d)%len(t)]) for i,v in enumerate(t) if v in keep)
                           ==code(v for v in t if v in keep) for x in partitions(len(t))) for t in (a,b)):
                    local.append(d)
            assert result['local_count']==len(local)
            assert result['shared_first'] in (shared or [None])
            cases += 1
    return cases


if __name__=='__main__':
    start = time.perf_counter()
    report = dict(tiny=tiny())
    print(report,flush=True)
    full = eyes()
    for key,k in [(name,2) for name in names]+[('full',k) for k in range(2,10)]:
        tapes = [t for name,t in zip(names,full) if name!=key]
        support = Counter(a for t in tapes for a in set(t))
        keep = {a for a,c in support.items() if c>=k}
        row = decide(tapes,keep,start+750)
        report[f'{key}_{k}'] = row
        print(key,k,row,time.perf_counter()-start,flush=True)
        (out/'recurring.json').write_text(json.dumps(report)+'\n')
