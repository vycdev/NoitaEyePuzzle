"""Necessary conditions for every global bijective wire numbering."""
from collections import defaultdict, Counter
from trial import A, MENU, LENGTHS, books, eyes, save, replay
import time


def ticks(packet):
    groups = defaultdict(list)
    for row in packet:
        for t,glyph in enumerate(row):
            groups[glyph].append(t)
    return groups


def arc(seq,width):
    arr = sorted(seq)
    n = len(arr)
    circle = arr+[v+83 for v in arr]
    reach = max(circle[i+1]-circle[i] for i in range(n))
    k = covered = 0
    for i in range(n):
        while k<i+n and circle[k]-circle[i]<width:
            k += 1
        covered = max(covered,k-i)
    needed = 84-reach
    return n-covered,needed


def verify(seq,widths):
    # Evaluate all translations with multiplicity, discarding the translation.
    losses = [len(seq)]*len(widths)
    needed = 83
    for b in range(83):
        shifted = [(v+b)%83 for v in seq]
        needed = min(needed,max(shifted)+1)
        for i,width in enumerate(widths):
            losses[i] = min(losses[i],sum(v>=width for v in shifted))
    assert [(loss,needed) for loss in losses]==[arc(seq,w) for w in widths]
    return losses+[needed]


def main():
    start = time.perf_counter()
    widths = [54,49,55]
    for w in widths:
        assert verify(list(range(w+1)),[w])==[1,w+1]
    for lang,texts in books():
        for m in MENU:
            sample = [replay.forward(m,[A.index(c) for c in s[:n-1]]) for s,n in zip(texts,LENGTHS)]
            w = 30+ord(max(m[0]))-ord(min(m[0]))
            for group in ticks(sample).values():
                assert arc([v%83 for v in group],w)[0]==0
    raw = [row[2:] for row in eyes()[0]]
    groups = ticks(raw)
    count = sorted(map(len,groups.values()),reverse=True)
    by_slope = [[sum(count[w:]) for w in widths]+[len(count)]]
    for a in range(1,83):
        results = [verify([(a*t)%83 for t in group],widths) for group in groups.values()]
        total = [sum(v) for v in list(zip(*results))[:3]]+[max(v[3] for v in results)]
        by_slope.append(total)
    save('chart.json',by_slope)
    print(by_slope[:2],list(map(min,zip(*by_slope[1:]))),time.perf_counter()-start)


if __name__=='__main__':
    main()
