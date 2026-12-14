"""Look up any letter-contiguous excerpt with freely optional single spaces."""
from collections import Counter, defaultdict
from itertools import product
import random
import time

import inputs as inp
from match import Trie, Buckets, compatible, independent, CAP
from checks import emit


def indices(text, n):
    # Index every start, even those near EOF. 254 is not a character.
    padded = text + bytes([254])*(n-1)
    return Trie(padded, n), Buckets(padded, n)


def force(index, ct, deck, b, names, safe):
    space = b.n-1
    best = 0
    hits = {}
    def f(node, used, path, bound, pos, count):
        nonlocal best
        t = len(path)
        best = max(best,t)
        if t == len(ct):
            hits[path] = (bound, count)
            return
        edges = index.children(node,used)
        if not path or path[-1] != space:
            edges = edges+[(space,node,count)]
        for a, child, size in edges:
            if a == 254:
                continue
            r = names[a]
            if t:
                p = names[path[-1]]
                k = (b.IQ[pos[ct[t]]]-r)%b.m
                if k not in b.cuts or (safe and k not in b.allowed[p]) or bound.get(p,k)!=k:
                    continue
                new = bound.copy()
                new[p] = k
                d = pos.translate(b.inv[k])
            else:
                if deck[r] != ct[0]:
                    continue
                new, d = bound, pos
            f(child, used+(a!=space), path+bytes([a]), new, d, size)
    f(index.root,0,b'',{},inp.screen.inverse(deck),len(index.words))
    return hits,best


def direct(index, ct, deck, b, names, safe):
    # Physical replay. Project away whitespace in the proposed excerpt
    # and carry the full list of supporting offsets in chronological order.
    todo = [(deck, b'', index.root, {})]
    best = 0
    hits = {}
    while todo:
        d,path,starts,bound = todo.pop()
        t = len(path)
        best = max(best,t)
        if t==len(ct):
            hits[path] = ({p:b.Q.index(q[0]) for p,q in bound.items()},len(starts))
            continue
        p = names[path[-1]] if path else None
        options = [None] if p is None else b.acts
        for j,q in enumerate(options):
            if q is None:
                after = deck
            else:
                if j not in b.direct[safe][p] or bound.get(p,q)!=q:
                    continue
                after = q.translate(d.ljust(256,b'\0'))
            r = after.index(ct[t])
            if r not in names:
                continue
            a = names.index(r)
            if a == b.n-1:
                if path and path[-1] == a:
                    continue
                available = starts
            else:
                depth = t-path.count(b.n-1)
                available = next((sub for c,sub,_ in index.children(starts,depth) if c==a),None)
                if available is None:
                    continue
            new = bound.copy()
            if q is not None:
                new[p] = q
            todo.append((after,path+bytes([a]),available,new))
    return hits,best


def verify(ix, ct, deck, b, names, safe):
    got = force(ix[0],ct,deck,b,names,safe)
    assert got == direct(ix[1],ct,deck,b,names,safe)
    return got


def tiny():
    text = bytes([0,1,1,0,1,0])
    n = 4
    ix = indices(text,n)
    deck = bytes([4,1,3,2,0])
    read = bytes([1,4,0])
    Q = bytes([4,0,3,1,2])
    b = inp.Bank(read,Q,[Q[i:]+Q[:i] for i in range(5)])
    words = Counter()
    for i in range(len(text)):
        for end in range(i+1,min(i+n,len(text))+1):
            for mask in product([0,1],repeat=end-i+1):
                w = bytes([2])*mask[0]
                for c,k in zip(text[i:end],mask[1:]):
                    w += bytes([c])+bytes([2])*k
                if len(w)==n:
                    words[w] += 1
    total = 0
    for safe in (0,1):
        possible = defaultdict(dict)
        for f in product(*(b.direct[safe][p] for p in read)):
            key = dict(zip(read,f))
            for w,size in words.items():
                ct = emit(deck,read,b,w,key)
                possible[ct][w] = size
        for y in product(range(5),repeat=n):
            ct = bytes(y)
            hits,_ = verify(ix,ct,deck,b,read,safe)
            assert {w:z[1] for w,z in hits.items()} == possible[ct]
            total += 1
    return total


def join(lists):
    count = weighted = tries = 0
    for (x,a),(y,c) in product(*[h.values() for h in lists]):
        if tries == CAP:
            return dict(cap=True,checks=tries)
        tries += 1
        assert compatible(x,y)==independent(x,y)
        if compatible(x,y):
            count += 1
            weighted += a*c
    return dict(cap=False,checks=tries,pairs=count,weighted=weighted)


def main():
    start = time.perf_counter()
    tests = Counter(tiny=tiny())
    tables,_ = inp.banks()
    books = {n: inp.source(n)[0] for n in inp.BOOKS}
    letters = {n:t.replace(bytes([n-1]),b'') for n,t in books.items()}
    ix = {n:indices(t,24) for n,t in letters.items()}
    rng = random.Random(696)
    for n in inp.BOOKS:
        for i,b in enumerate(b for b in tables.values() if b.n==n):
            names = inp.namings(n,b.read)[i%4]
            safe = i%2
            key = {p:rng.choice(b.direct[safe][p]) for p in names}
            for mode in ('plain','respaced'):
                h = []
                for length in (24,20):
                    if mode=='plain':
                        w = books[n][50000+i:50000+i+length]
                    else:
                        # Including both boundary spaces and the last letter in the book.
                        gap = bytes([n-1])
                        w = gap+gap.join(bytes([v]) for v in letters[n][-(length//2):])
                        w = w[:2]+w[3:]+gap
                        assert len(w)==length and w[0]==w[-1]==n-1
                    ct = emit(inp.D,names,b,w,key)
                    hits,depth = verify(ix[n],ct,inp.D,b,names,safe)
                    assert depth==length and w in hits
                    h.append(hits)
                assert join(h)['pairs']>0
                tests[mode] += 1
    ct,_ = inp.panels()
    rows,_ = inp.selected(tables)
    stats = []
    maxima = [0,0]
    for row in rows:
        b = tables[row['tag']]
        for j,names in enumerate(inp.namings(b.n,b.read)):
            lists = []
            record = []
            for side,(wire,length) in enumerate(zip(ct,[24,20])):
                hits,depth = verify(ix[b.n],wire[:length],inp.D,b,names,row['safe'])
                maxima[side] = max(maxima[side],depth)
                record.append([depth,len(hits),sum(y for x,y in hits.values())])
                lists.append(hits)
            stats.append([row['idx'],j,record,join(lists)])
    result = dict(controls=tests,letters={n:len(t) for n,t in letters.items()},
                  maxima=maxima,rows=stats,total_s=time.perf_counter()-start)
    inp.save('spacing.json',result)
    print(tests,maxima,result['total_s'])


if __name__ == '__main__':
    main()
