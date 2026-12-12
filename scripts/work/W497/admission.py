"""Finite support by seed. The source stream is shared across keys per language."""
import time
from collections import Counter
from draws import *

ALL = set(range(83))


def period(u,v):
    a,b = v,(u+v)%82
    steps = 1
    while (a,b)!=(u,v):
        a,b = b,(a+b)%82
        steps += 1
        assert steps<=6724
    return steps


def reachable(s,width):
    # For rank r, the only possible labels are r and r+1.
    seen = {66}
    lo,hi = 66,66
    for z in s:
        active = {(z+x)%82 for x in range(width)}
        now = {r for r in active if r<hi} | {r+1 for r in active if r>=lo}
        lo,hi = min(now),max(now)
        seen |= now
    return seen


def reference(s,width):
    now = {66}
    seen = now.copy()
    for z in s:
        now = {audit.CHART[p][(x+z)%82] for p in now for x in range(width)}
        seen |= now
    return seen


def classify(books,lang,width):
    start = time.process_time()
    starts = samples.Starts(books[lang],DEVELOPMENT[0])
    stream = list(proposals(starts,['W497','coverage',lang]))
    head = stream[0]['plain'][0][0]
    unresolved,impossible,artificial = [],{},{}
    periods,admission = Counter(),Counter()
    first = []
    for i in range(6724):
        u,v = divmod(i,82)
        key = [u,v,head]
        periods[period(u,v)] += 1
        for j,sample in enumerate(stream,1):
            w = emit(sample['plain'],key)
            if samples.full(w):
                assert audit.forward(sample['plain'],key)==w
                admission[j] += 1
                first.append(j)
                break
        else:
            first.append(0)
            s = running.clock(u,v)
            reachable_set = reachable(s,width)
            assert reachable_set == reference(audit.shift(key),width)
            if ALL-reachable_set:
                impossible[i] = sorted(ALL-reachable_set)
            else:
                rng = rng_for('W497','artificial',lang,i)
                for attempt in range(256):
                    needed = ALL-{66}
                    text = []
                    for n in LENGTHS:
                        p = 66
                        b = [head]
                        for z in s[:n-1]:
                            xs = [x for x in range(width) if audit.CHART[p][(x+z)%82] in needed]
                            x = rng.choice(xs or range(width))
                            p = audit.CHART[p][(x+z)%82]
                            needed.discard(p)
                            b.append(x)
                        text.append(b)
                    if not needed:
                        packet_shape(emit(text,key))
                        assert audit.forward(text,key)==emit(text,key)
                        artificial[i] = attempt+1
                        break
                else:
                    unresolved.append(i)
    print(lang,head,periods,admission,impossible,artificial,unresolved,flush=True)
    return dict(periods=periods,head=head,admission=admission,first=first,impossible=impossible,
                artificial=artificial,unknown=unresolved,cpu=time.process_time()-start)


if __name__=='__main__':
    books = samples.load_books()
    write(OUT/'admission.json',{l:classify(books,l,n) for l,n in [('EN',26),('FI',29)]})
