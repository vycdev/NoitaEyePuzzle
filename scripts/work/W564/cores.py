"""Pack independently verifiable F83 contradictions, without correcting any wire."""
import json
from time import perf_counter
from itertools import combinations
from private import conflict, constraints, t

S = range(30)


def support(k):
    return {k,k-4,k-33}


def footprint(core, wire):
    return set(core) if wire else set().union(*(support(k) for k in core))


def verify(c,a,b,core):
    # Table supports, reverse order. No bit sets.
    dom = {j:set(S) for k in core for j in support(k)}
    while True:
        old = sum(map(len,dom.values()))
        for k in reversed(core):
            i,j = k-4,k-33
            triples = [(x,y,(c[k]-a*x-b*y)%83) for x in dom[i] for y in dom[j]
                       if (c[k]-a*x-b*y)%83 in dom[k]]
            if not triples:
                return True
            dom[i],dom[j],dom[k] = map(set,zip(*triples))
        if sum(map(len,dom.values()))==old:
            return False


def pack_p(c,a,b,start):
    e = {q[0][0][0]:q for q in constraints(c,'PP',a,b) if q[0][-1][0]>=start}
    def fails(ks):
        return conflict([e[k] for k in ks],S,len(c))
    pairs = []
    for i,j in combinations(e,2):
        if j-i in (4,29,33) and fails([i,j]):
            pairs.append([i,j])
    result = []
    for wire in [True,False]:
        candidates = []
        for back in [False,True]:
            keys = sorted(e,reverse=back)
            packed = []
            while fails(keys):
                core = list(keys)
                for k in keys:
                    rest = [v for v in core if v!=k]
                    if fails(rest):
                        core = rest
                packed.append(sorted(core))
                used = footprint(core,wire)
                keys = [v for v in keys if footprint([v],wire).isdisjoint(used)]
            candidates.append(packed)
        best = max(candidates,key=len)
        seen = set()
        for core in best:
            assert verify(c,a,b,core)
            assert all(not fails([v for v in core if v!=k]) for k in core)
            used = footprint(core,wire)
            assert seen.isdisjoint(used)
            seen.update(used)
        result.append(best)
    if pairs:
        assert verify(c,a,b,pairs[0])
    return dict(pairs=len(pairs),first=pairs[:1],wire=result[0],plain=result[1])


def pack_c(c,a,b,start):
    bad = [i for i in range(max(start,33),len(c)) if (c[i]-a*c[i-4]-b*c[i-33])%83>=30]
    assert bad == [i for i,p in enumerate(t.transform(c,('C',a,b))) if i>=max(start,33) and p not in S]
    options = []
    for back in [False,True]:
        seen = set()
        packed = []
        for k in sorted(bad,reverse=back):
            if seen.isdisjoint(support(k)):
                seen.update(support(k))
                packed.append(k)
        assert len(set(v-j for v in packed for j in [0,4,33]))==3*len(packed)
        options.append(packed)
    return dict(wire=max(options,key=len),plain=bad)


def tally(kind,x):
    if kind=='C':
        return [max(len(x['wire']),(len(x['plain'])+2)//3),len(x['plain'])]
    return [len(x[k]) for k in ['wire','plain','first']]+[x['pairs']]


def check():
    total = detected = 0
    for i,rule in enumerate(t.M):
        kind,a,b = rule
        f = pack_c if kind=='C' else pack_p
        for txt in t.base558.verse():
            j = 0
            rd = t.rng('Errors',i)
            for n in t.base558.LENS:
                while True:
                    p = txt[j:j+n-1]
                    j += 1
                    assert len(p)==n-1
                    c = t.transform(p,rule,enc=True)
                    if t.base558.legal(c):
                        break
                j += n-2
                assert tally(kind,f(c,a,b,0))[0]==0
                for k in rd.sample(range(33,len(c)),8):
                    c = t.base558.damage(c,k)
                assert t.base558.legal(c)
                cost = tally(kind,f(c,a,b,0))[0]
                assert cost<=8
                total += 1
                detected += int(cost>0)
    return [total,detected]


def main():
    start = perf_counter()
    tests = check()
    print('tests',tests,flush=True)
    rows = t.base558.packet()[2]
    data = []
    for kind,a,b in t.M:
        f = pack_c if kind=='C' else pack_p
        result = [[f(c,a,b,k) for c in rows] for k in [0,66]]
        for k,d in enumerate(result):
            print(kind,a,b,k,list(map(sum,zip(*(tally(kind,x) for x in d)))),flush=True)
        data.append(result)
    seconds = perf_counter()-start
    print(seconds)
    (t.DEST/'cores.json').write_text(json.dumps(dict(metrics=data,tests=tests,seconds=seconds),separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
