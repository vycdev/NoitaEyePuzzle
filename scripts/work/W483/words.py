"""Ordered word embeddings with unrestricted gaps."""
from collections import defaultdict
from itertools import combinations_with_replacement
from math import comb
from time import monotonic
import json
from blocks import physical
from screen import A, B, MODES, OUT, inputs, pattern, tags, reference, rng

WORDS = 'HAHMO VOI SANOA THIS SEEMS DANGEROUS'.split()
assert ''.join(WORDS) == A+B
OFFSET = [sum(map(len,WORDS[:i])) for i in range(7)]


def extract(v, starts, first):
    return sum([v[s:s+len(w)] for w,s in zip(WORDS[first:],starts)],[])


def matches(v,mode,first,last):
    # Direct chart constraints, extending one word at a time.
    p = pattern(tags(A,mode)[OFFSET[first]:OFFSET[last]])
    def extend(k,lo,chart,starts):
        if k == last:
            yield starts
            return
        a,b = OFFSET[k]-OFFSET[first],OFFSET[k+1]-OFFSET[first]
        for s in range(lo,len(v)-(len(p)-a)+1):
            d = chart.copy()
            if all(d.setdefault(t,x)==x for t,x in zip(p[a:b],v[s:s+b-a])):
                yield from extend(k+1,s+b-a,d,starts+(s,))
    return set(extend(first,1,{},()))


def joined(v,mode,first,last):
    # A required pair spanning words gives a sparse binary relation on starts.
    rows = {k:set(range(1+OFFSET[k]-OFFSET[first],len(v)-OFFSET[last]+OFFSET[k]+1))
            for k in range(first,last)}
    loc = [(k,i) for k,w in enumerate(WORDS) for i in range(len(w))]
    pos = defaultdict(set)
    for i,x in enumerate(v):
        pos[x].add(i)
    links = defaultdict(list)
    for i,j in reference(A,mode):
        a,b = loc[i]
        c,d = loc[j]
        if a<first or c>=last:
            continue
        if a == c:
            rows[a] = {s for s in rows[a] if v[s+b]==v[s+d]}
        else:
            links[a,c].append((b,d))
    def solve(left):
        if not left:
            yield ()
            return
        k = min(left,key=lambda h:len(left[h]))
        for s in left[k]:
            rest = {}
            for h in left:
                if h == k:
                    continue
                choices = left[h]
                if h < k:
                    for b,d in links[h,k]:
                        choices = choices & {i-b for i in pos[v[s+d]]}
                    choices = {t for t in choices if t <= s-(OFFSET[k]-OFFSET[h])}
                else:
                    for b,d in links[k,h]:
                        choices = choices & {i-d for i in pos[v[s+b]]}
                    choices = {t for t in choices if t >= s+OFFSET[h]-OFFSET[k]}
                if not choices:
                    break
                rest[h] = choices
            else:
                for r in solve(rest):
                    yield ((k,s),)+r
    return {tuple(s for _,s in sorted(sol)) for sol in solve(rows)}


def checked(v,mode,first,last,brute=False):
    weak = matches(v,mode,first,last)
    assert weak == joined(v,mode,first,last)
    p = pattern(tags(A,mode)[OFFSET[first]:OFFSET[last]])
    exact = {s for s in weak if pattern(extract(v,s,first))==p}
    assert exact == {s for s in weak if len(set(extract(v,s,first)))==len(set(p))}
    if brute:
        direct = set()
        for gaps in combinations_with_replacement(range(len(v)-len(p)),last-first):
            starts = tuple(1+OFFSET[k+first]-OFFSET[first]+g for k,g in enumerate(gaps))
            w = extract(v,starts,first)
            if all(w[i]==w[j] for i,t in enumerate(p) for j in range(i) if p[j]==t):
                direct.add(starts)
        assert direct == weak
    return weak,exact


def check():
    for m in MODES:
        p = pattern(tags(A,m))
        for size in (36,119):
            starts = tuple(1+OFFSET[k]+(min(k,4) if size==36 else k*k+5) for k in range(6))
            v = rng(m,size).choices(range(31,83),k=size)
            v[0] = 66
            for k,s in enumerate(starts):
                v[s:s+len(WORDS[k])] = p[OFFSET[k]:OFFSET[k+1]]
            assert starts in checked(v,m,0,6,size==36)[1]
            v[starts[3]+1] = 82  # H occurs only once in the warning
            assert starts not in checked(v,m,0,6,size==36)[0]
    for case in range(8):
        v = rng('word',case).choices(range(2+case%3),k=35)
        for m in MODES:
            checked(v,m,0,6,True)


def main():
    start = monotonic()
    check()
    bodies,seams = physical()
    assert (bodies,seams) == inputs()
    res = {}
    for label,first,last in [('cue',0,3),('warning',3,6),('unit',0,6)]:
        summary = dict(menu=0)
        for n,v in bodies.items():
            r = last-first
            slack = len(v)-1-OFFSET[last]+OFFSET[first]
            summary['menu'] += comb(slack+r,r)
            assert comb(slack+r,r)==sum(comb(t+r-1,r-1) for t in range(slack+1))
            for m in MODES:
                weak,exact = checked(v,m,first,last)
                summary.setdefault(m,{})[n] = dict(weak=sorted(weak),exact=sorted(exact))
        res[label] = summary
        print(label,summary['menu'])
        for m in MODES:
            print(m,[(n,len(t['weak']),len(t['exact'])) for n,t in summary[m].items()])
    res['seconds'] = monotonic()-start
    print(res['seconds'])
    (OUT/'words.json').write_text(json.dumps(res)+'\n')


if __name__ == '__main__':
    main()
