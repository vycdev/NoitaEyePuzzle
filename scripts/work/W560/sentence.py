"""Simultaneous unknown breaks and six independent forward starts."""
import itertools as it
import json
import math
from collections import Counter
from functools import lru_cache
from time import monotonic
from breaks import validate
from screen import OUT, data, WORDS, forms, spans, code
from free import bits


@lru_cache(None)
def domain(body,w):
    # bit i denotes start clock i (0 not used).
    candidates = 0
    by_letter = {c:{} for c in w}
    has = {}
    pattern = code(w)
    for i in range(1,len(body)-len(w)+1):
        segment = body[i:i+len(w)]
        if code(segment)!=pattern:
            continue
        candidates |= 1<<i
        for c,x in zip(w,segment):
            by_letter[c][x] = by_letter[c].get(x,0)|(1<<i)
            has[x] = has.get(x,0)|(1<<i)
    return candidates,by_letter,has


def count(b,ps,ws,fixed=None):
    domains = [domain(b[p],w) for p,w in zip(ps,ws)]
    masks = [r[0] for r in domains]
    if fixed:
        masks = [m&(1<<i) for m,i in zip(masks,fixed)]
    if not all(masks):
        return 0
    sizes = [len(set(w)) for w in ws]
    priorities = sorted(range(6),key=lambda j:-sizes[j])
    def descend(left,state):
        first = min(left,key=lambda j:bin(state[j]).count('1'))
        if len(left)==1:
            return bin(state[first]).count('1')
        rest = [j for j in left if j!=first]
        total = 0
        # Try the other blocks sharing most letter constraints first.
        common = set(ws[first])
        rest_by_overlap = sorted(rest,key=lambda j:-len(common.intersection(ws[j])))
        for i in bits(state[first]):
            xs = b[ps[first]][i:i+len(ws[first])]
            new = state.copy()
            for j in rest_by_overlap:
                _,where,used = domains[j]
                m = new[j]
                for c,x in zip(ws[first],xs):
                    if c in where:
                        m &= where[c].get(x,0)
                    else:
                        m &= ~used.get(x,0)
                    if not m:
                        break
                if not m:
                    break
                new[j] = m
            else:
                total += descend(rest,new)
        return total
    return descend(priorities,masks)


def control(b,ps,end,d,t,lengths,bad):
    idx = [0]+list(it.accumulate(lengths))
    ws = [t[i:j] for i,j in zip(idx,idx[1:])]
    starts = [len(b[p])-d-n if end else d+1 for p,n in zip(ps,lengths)]
    assert count(list(map(tuple,b)),ps,ws,starts)==int(not bad)


def run():
    start = monotonic()
    validate(control)
    domain.cache_clear()
    b = data()
    result = {}
    for words in forms(WORDS):
        t = ''.join(words)
        boundaries = set(it.accumulate(map(len,words[:-1])))
        cases = []
        for ps in spans():
            hits = {}
            totals = Counter()
            volume = 0
            for cut in it.combinations(range(1,len(t)),5):
                ws = [t[i:j] for i,j in zip((0,)+cut,cut+(len(t),))]
                volume += math.prod(len(b[p])-len(w) for p,w in zip(ps,ws))
                if 10 not in cut:
                    continue
                n = count(b,ps,ws)
                if n:
                    hits[' '.join(ws)] = n
                    totals[len(boundaries.intersection(cut))]+=n
            assert not totals[5]
            print(words[4],ps,len(hits),sum(totals.values()),round(monotonic()-start,2),flush=True)
            cases.append(dict(ps=ps,volume=volume,by_breaks=totals,counts=hits))
        result[words[4]] = cases
    result['elapsed'] = monotonic()-start
    (OUT/'sentence.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run()
