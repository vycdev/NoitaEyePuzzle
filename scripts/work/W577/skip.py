"""Enumerate repeated-position projections with arbitrary inserted signs."""
from itertools import combinations
from collections import defaultdict
from time import perf_counter
from scan import WORDS,PANELS,MODES,tokens
from replay import raw,spelling,pairset


def eligible(t):
    return [i for i,c in enumerate(t) if t.count(c)>1]


def blocks(t,x):
    # Subtract token clock. Assigned offsets have to be nondecreasing.
    slots = eligible(t)
    groups = defaultdict(list)
    for i in slots:
        groups[t[i]].append(i)
    choices = []
    for pos in groups.values():
        sub = []
        for c in sorted(set(x)):
            for idx in combinations([j for j,v in enumerate(x) if v==c],len(pos)):
                slack = [j-i for i,j in zip(pos,idx)]
                if 0<=slack[0] and slack[-1]<=len(x)-len(t) and slack==sorted(slack):
                    sub.append(list(zip(pos,slack)))
        choices.append(sub)
    choices.sort(key=len)
    def visit(k,amended):
        if k==len(choices):
            yield tuple(i+v for i,v in amended)
            return
        for items in choices[k]:
            merged = sorted(amended+items)
            if all(a<=b for (_,a),(_,b) in zip(merged,merged[1:])):
                yield from visit(k+1,merged)
    if len(x)>=len(t):
        yield from visit(0,[])


def forward(t,x):
    # Different recursion, scanning a single occurrence at a time.
    pairs = pairset(t)
    slots = sorted({i for pair in pairs for i in pair})
    selection = []
    def visit(k,lo):
        if k==len(slots):
            yield tuple(selection)
            return
        i = slots[k]
        earlier = [a for a in range(k) if t[slots[a]]==t[i]]
        after = [q for p,q in pairs if p==i]
        hi = len(x)-len(t)+i
        for j in range(lo,hi+1):
            if any(x[selection[a]]!=x[j] for a in earlier):
                continue
            if after and x[j+1:hi+1+after[-1]-i].count(x[j])<len(after):
                continue
            selection.append(j)
            yield from visit(k+1,j+slots[k+1]-i if k+1<len(slots) else j+1)
            selection.pop()
    if len(x)>=len(t):
        yield from visit(0,slots[0] if slots else 0)


def test(y):
    table = {}
    for m,s in MODES:
        t = tokens(WORDS,m,s)
        u = spelling(WORDS,m,s)
        for label,v in zip(PANELS,y):
            x = v[1:]
            a = sorted(blocks(t,x))
            b = sorted(forward(u,x))
            assert a==b
            p = eligible(t)
            c = [z for z in a if len(set(x[i] for i in z))==len(set(t[i] for i in p))]
            table[m,s,label] = (len(a),len(c))
    return table


if __name__=='__main__':
    start = perf_counter()
    print(test(raw()))
    print(perf_counter()-start)
