"""Verify text-control obstructions by per-word E offsets, processing left to right."""
import json,itertools,time
from replay import read,out,panels,signs
from functools import lru_cache


@lru_cache(None)
def options(w,c):
    return [tuple(i in s for i in range(len(w))) for s in itertools.combinations(range(len(w)),w.count(c))]


def possible(words,x,c):
    # Simulate the binary letter/nonletter stream. Each occurrence of c
    # must agree with the first rank at the same run parity.
    seen = {}
    def visit(j,i,odd,even,unused,after):
        if j==len(words):
            return True
        w = words[j]
        for slots in ([seen[w]] if w in seen else options(w,c)):
            a,b,u,last = odd,even,unused,after
            for z,k in enumerate(slots):
                v = x[i+z]
                if not k:
                    if v==a or v==b:
                        break
                    u |= 1<<v
                else:
                    if u&(1<<v):
                        break
                    if last:
                        if v==a or (b is not None and b!=v):
                            break
                        b = v
                    else:
                        if v==b or (a is not None and a!=v):
                            break
                        a = v
                last = k and not last
            else:
                first = w not in seen
                seen[w] = slots
                if visit(j+1,i+len(w),a,b,u,last):
                    return True
                if first:
                    del seen[w]
        return False
    return visit(0,0,None,None,0,False)


def lines(key):
    order,s = key.split('-')
    d = dict(zip('ABCR',map(int,s[:3]+'0')))
    words = []
    for k in order:
        if words and s[-1]=='1':
            words.append('#')
        if k=='C':
            cut = len(words)
        words.extend(signs[k][d[k]].split())
    return words,cut


if __name__=='__main__':
    start = time.monotonic()
    tables = json.loads((out/'text_support.json').read_text())
    xs = read()
    for key,rows in tables.items():
        w,m = lines(key)
        n = len(''.join(w))
        for words,(counts,h) in zip((w[:m],w),rows):
            candidates = sorted(set(''.join(words)),key=lambda c:(counts.get(c,0),c!='E',c))
            remaining = [(p,i,x[i:i+n]) for p,x in zip(panels,xs) for i in range(1,len(x)-n+1)]
            for c in candidates:
                hits = [(p,i,x) for p,i,x in remaining if possible(words,x,c)]
                if len(remaining)==counts['starts']:
                    assert len(hits)==counts.get(c,0)
                remaining = hits
                if not remaining:
                    break
            assert not remaining and not h and not counts.get('individual')
    print('all necessary conditions replayed',time.monotonic()-start)
