"""Finite support certificates, with a circular order statistics cross-check."""
from trial import A, LENGTHS, MENU, WORDS, books, eyes, save, replay
from itertools import groupby
from collections import Counter
import time


def fixed(packet,word,sign):
    key = [sign*(ord(c)-64) for c in word]
    support = {(x+k)%83 for k in key for x in range(30)}
    assert support=={i%83 for i in range(min(key),max(key)+30)}
    rows = []
    for y in packet:
        bad = [i for i,c in enumerate(y) if (c-i)%83 not in support]
        limits = [-1]+bad+[len(y)]
        best = max(b-a-1 for a,b in zip(limits,limits[1:]))
        permitted = [any((c-t-k)%83<30 for k in key) for t,c in enumerate(y)]
        assert bad==[t for t,f in enumerate(permitted) if not f]
        assert best==max([0]+[len(list(g)) for f,g in groupby(permitted) if f])
        rows.append([len(bad),best,bad])
    return rows


def bound(panels,width):
    results = []
    for a in range(83):
        counts = Counter((c-a*t)%83 for y in panels for t,c in enumerate(y))
        misses = [sum(counts[(b+j)%83] for j in range(width,83)) for b in range(83)]
        blank = max(len(list(g)) for f,g in groupby([counts[j%83]==0 for j in range(166)]) if f) if len(counts)<83 else 0
        # Independently walk the tick and sort all observations with multiplicity.
        values = []
        for y in panels:
            shift = 0
            for c in y:
                values.append((c+shift)%83)
                shift -= a
        values.sort()
        n = len(values)
        circ = values+[v+83 for v in values]
        j = peak = 0
        for i in range(n):
            while circ[j]-circ[i]<width:
                j += 1
            peak = max(peak,j-i)
        gap = max(circ[i+1]-circ[i]-1 for i in range(n))
        assert gap==blank and min(misses)==n-peak
        results.append([min(misses),max(30,83-blank-(width-30))])
    return list(map(min,zip(*results)))


def main():
    start = time.perf_counter()
    for lang,texts in books():
        for setting in MENU:
            sample = [replay.forward(setting,[A.index(c) for c in s[:n-1]]) for n,s in zip(LENGTHS,texts)]
            assert all(not bad for _,_,bad in fixed(sample,setting[0],setting[2]))
    packet = eyes()[2]
    all_rows = {}
    for word in WORDS+(A[:26],):
        width = 30+ord(max(word))-ord(min(word))
        literal = [fixed(packet,word,s) for s in (1,-1)]
        relaxed = [bound([y],width) for y in packet]+[bound(packet,width)]
        print(word,width,relaxed)
        for rows in literal:
            print(sum(r[0] for r in rows),max(r[1] for r in rows),[r[:2] for r in rows])
        all_rows[word] = dict(width=width,literal=literal,affine=relaxed)
    save('envelope.json',all_rows)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
