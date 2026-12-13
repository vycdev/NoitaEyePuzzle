"""Count partial-table tuples before and after common-jump restrictions."""
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from circle import eyes, jump, names, out, partitions, positions
from shared import closure


def count(tapes,keep,deadline):
    ids = {x:i for i,x in enumerate(sorted(keep))}
    fresh = itertools.count(len(ids))
    masked = [[ids[a] if a in ids else next(fresh) for a in t] for t in tapes]
    ns = list(map(len,tapes))
    q = len(keep)
    choices = [(i,d) for i,n in enumerate(ns) for d in range(1,n) if math.gcd(n,d)==1]
    packet = {(i,d):(masked[i],jump(ns[i],d)) for i,d in choices}
    edges = {(i,d):[(2*a+1,2*b) for a,b in zip(masked[i],masked[i][d:]+masked[i][:d])
                    if max(a,b)<q] for i,d in choices}
    symbols = [set(t)&set(range(q)) for t in masked]

    def valid(path):
        if time.perf_counter()>deadline:
            raise TimeoutError
        graph = itertools.chain.from_iterable(edges[v] for v in path)
        classes = closure(range(2*q),graph)
        legal = len(set(zip(classes[::2],classes[1::2])))==q
        labels = positions([packet[v] for v in path])[0]
        m = len(set.union(*(symbols[i] for i,d in path)))
        assert legal==(len(set(zip(labels[:2*m:2],labels[1:2*m:2])))==m)
        return legal

    vertices = [v for v in choices if valid([v])]
    after = defaultdict(set)
    totals = defaultdict(lambda:[0,0])
    tested = Counter()

    def extend(path,domain,sync):
        for v in sorted(domain):
            i,d = v
            if len(path)==1 and path[0][0]==i:
                continue
            full = path+[v]
            tested[len(full)] += 1
            if len(path)>0 and not valid(full):
                continue
            if len(path)==1:
                after[path[0]].add(v)
            together = sync and all((d-e)%math.gcd(ns[i],ns[j])==0 for j,e in path)
            key = tuple(k for k,_ in full)
            totals[key][0] += 1
            totals[key][1] += int(together)
            if len(path)>=1:
                extend(full,domain&after[v],together)

    # Build edges from right to left so every vertex's later neighbors are
    # already known when a compatible edge is extended to a larger clique.
    later = set()
    for v in reversed(vertices):
        totals[(v[0],)][0] += 1
        totals[(v[0],)][1] += 1
        extend([v],later,True)
        later.add(v)
    return dict(totals),tested


def tiny(deadline):
    cases = 0
    for a,b in itertools.product(partitions(3),partitions(4)):
        tapes = [a,b,(0,1,1)]
        keep = {0,1}
        counts,_ = count(tapes,keep,deadline)
        for k in range(1,4):
            for subset in itertools.combinations(range(3),k):
                total = sync = 0
                for jumps in itertools.product(*([d for d in range(1,len(tapes[i]))
                                                  if math.gcd(d,len(tapes[i]))==1] for i in subset)):
                    dummy = itertools.count(2)
                    labels = positions([([x if x<2 else next(dummy) for x in tapes[i]],
                                         jump(len(tapes[i]),d)) for i,d in zip(subset,jumps)])[0]
                    if any(1 in tapes[i] for i in subset) and labels[:2]==labels[2:4]:
                        continue
                    total += 1
                    sync += any(all(d%len(tapes[i])==v for i,v in zip(subset,jumps)) for d in range(12))
                assert [total,sync]==counts.get(subset,[0,0])
                cases += 1
    return cases


if __name__=='__main__':
    start = time.perf_counter()
    deadline = start+600
    tests = tiny(deadline)
    print(tests,flush=True)
    t = eyes()
    keep = {v for v in range(83) if sum(v in row for row in t)>=8}
    counts,tested = count(t,keep,deadline)
    report = dict(tiny=tests,tested=tested,tuples={' '.join(names[i] for i in subset):counts[subset]
                                                  for subset in sorted(counts)})
    (out/'cliques.json').write_text(json.dumps(report)+'\n')
    print(tested,len(counts),time.perf_counter()-start)
