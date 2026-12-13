"""Count-only necessary conditions for five-phase charts. Never select a key."""
from collections import Counter
import itertools
import json
import time

from deal import (MENU, D, OUT, inputs, pile, route, emit, audit_books, SIZES,
                  decode, LENS)
from replay603 import from_csv

WIDTHS = (30,40,50,60)


def arc(row, width=30, modulus=83):
    """Minimum cells outside a cyclic width-window, by sorted sample."""
    a = sorted(row)
    a += [v+modulus for v in a]
    j = most = 0
    for i in range(len(row)):
        while j<len(a) and a[j]-a[i]<width:
            j+=1
        most = max(most,j-i)
    return len(row)-most


def histogram(row,width=30,modulus=83):
    freq = [0]*modulus
    for v in row:
        freq[v]+=1
    count = peak = sum(freq[:width])
    for i in range(modulus):
        count += freq[(i+width)%modulus]-freq[i]
        peak = max(peak,count)
    return len(row)-peak


def arbitrary(row,width=30):
    bins = Counter(row)
    lower = sum(sorted(bins.values(),reverse=True)[width:])
    # Count distinct occupied columns in each horizontal layer.
    assert lower==sum(max(0,sum(x>=j for x in bins.values())-width)
                      for j in range(1,max(bins.values(),default=0)+1))
    return lower


def split(row,path):
    groups = [[] for _ in range(5)]
    for x,i in zip(row,path):
        groups[i%5].append(x)
    return groups


def bound(groups,width=30):
    return [sum(f(g,width) for g in groups) for f in (arc,arbitrary)]


def controls():
    small = 0
    for n in range(1,7):
        for row in itertools.combinations_with_replacement(range(7),n):
            for w in range(1,8):
                outside = min(sum((x+a)%7>=w for x in row) for a in range(7))
                assert arc(row,w,7)==histogram(row,w,7)==outside
                assert arbitrary(row,w)==min(sum(x not in subset for x in row)
                    for subset in itertools.combinations(range(7),w))
                small+=1
    wires = 0
    for book in audit_books().values():
        for n in SIZES:
            p = list(book[1][:n])
            for setting in MENU:
                d,inv,s = setting
                path = route(n,d,inv)
                before = [p[i] for i in path]
                # Apply the same offsets in source time via a key-only wire.
                shifts = emit([0]*n,setting)
                for wire,clock in [(emit(p,setting),range(n)),
                                   ([(x+shifts[i])%83 for x,i in zip(before,path)],path)]:
                    g = split(wire,clock)
                    assert bound(g)==[0,0] and not any(map(histogram,g))
                    wires+=1
    return small,wires


def partition(path):
    ids = {}
    return bytes(ids.setdefault(i%5,len(ids)) for i in path)


def pre(row):
    n = len(row)
    partitions = {}
    sprite = []
    for order in itertools.permutations(range(5)):
        for depth in range(1,5):
            for inv in (False,True):
                path = route(n,depth,inv,order)
                alt = pile(list(range(n)),depth,inv,order)
                assert path==alt
                if depth==4:
                    assert route(n,5,inv,order)==path
                code = partition(path)
                if code not in partitions:
                    groups = split(row,code)
                    vals = bound(groups)
                    independent = [[row[i] for i,j in enumerate(alt) if j%5==h] for h in range(5)]
                    assert sorted(groups)==sorted(independent)
                    assert vals[0]==sum(map(histogram,independent))
                    partitions[code]=vals
                if order==D:
                    sprite.append(partitions[code])
    return dict(unique=len(partitions),sprite=sprite,
                outside=[min(x) for x in zip(*partitions.values())],
                ranges=[dict(Counter(x)) for x in zip(*partitions.values())])


def main():
    start = time.monotonic()
    report = dict(controls=controls(),widths=WIDTHS)
    rows = inputs()[2]
    assert from_csv()==rows
    counts = []
    for row in rows:
        totals = [sum(x<30 for x in decode(row,m)) for m in MENU]
        assert totals==totals[:2]*6
        counts.append(totals[:2])
    report['post_letters']=counts
    groups = [split(r,range(len(r))) for r in rows]
    groups.append([sum(items,[]) for items in zip(*groups)])
    post = []
    for g in groups:
        vals = [bound(g,w) for w in WIDTHS]
        assert [x[0] for x in vals]==[sum(histogram(c,w) for c in g) for w in WIDTHS]
        post.append(vals)
    report['post']=post
    report['pre']=[pre(row) for row in rows]
    report['seconds']=time.monotonic()-start
    (OUT/'bounds.json').write_text(json.dumps(report,indent=1)+'\n')
    print(report['controls'],report['seconds'])
    print(counts,list(map(sum,zip(*counts))))
    print(post)
    print([x['unique'] for x in report['pre']])
    print([x['outside'] for x in report['pre']])
    print([list(map(sum,zip(*vals))) for vals in zip(*(x['sprite'] for x in report['pre']))])


if __name__=='__main__':
    main()
