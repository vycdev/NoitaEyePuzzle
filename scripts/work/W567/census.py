"""Exact randomization reference, with an independent rectangle-union check."""
from functools import lru_cache
from itertools import permutations, product, groupby
import json
from time import monotonic

from screen import OUT, KEYS, MENU, load, draw

WORDS = [sorted(set(map(''.join,permutations(k)))) for k in KEYS]
A,B,C = map(len,WORDS)
SIZE = A*B*C
FULL = (1 << SIZE)-1


def path(w, order):
    # Rotate actual lists of printed slot IDs, no cursor or wrap counters.
    wheels = [[(j,r) for r in range(len(KEYS[j]))] for j in order]
    for prev,x in zip([66]+w,w):
        i = prev % 3
        ring = wheels[i]
        j,r = ring.pop(0)
        yield j,r,x
        ring.append((j,r))
        if ring[0][1] == 0:
            other = wheels[(i+1)%3]
            other.append(other.pop(0))


def direct(wires, words, allowed=range(30)):
    table = []
    for order,sign in MENU:
        row = []
        for w in wires:
            ok = ((x-sign*(ord(words[j][r])-65)) % 83 in allowed
                  for j,r,x in path(w, order))
            row.append(max((sum(g) for k,g in groupby(ok) if k),default=0))
        table.append(row)
    return table


def count(mask):
    return bin(mask).count("1")


@lru_cache(None)
def membership(j,r,x,sign,allowed):
    # One bit per triple. Build the first block then tile by geometric series.
    stride = (B*C,C,1)[j]
    block = (1 << stride)-1
    m = sum(block << (stride*i) for i,key in enumerate(WORDS[j])
            if (x-sign*(ord(key[r])-65)) % 83 in allowed)
    return m*(FULL//((1 << (stride*len(WORDS[j])))-1))


def histogram(wires,allowed=range(30)):
    at_least = [FULL]
    for order,sign in MENU:
        for w in wires:
            runs = []
            for j,r,x in path(w,order):
                m = membership(j,r,x,sign,allowed)
                if not m:
                    runs = []
                    continue
                # runs[d-1] holds the triples passing d clocks ending here.
                nxt = [m]
                for old in runs:
                    v = old & m
                    if not v:
                        break
                    nxt.append(v)
                runs = nxt
                while len(at_least) <= len(runs):
                    at_least.append(0)
                for d in range(len(runs),0,-1):
                    if at_least[d] == FULL:
                        break
                    at_least[d] |= runs[d-1]
    assert all((u & v) == v for u,v in zip(at_least,at_least[1:]))
    return at_least


def rectangles(wires,d,allowed=range(30)):
    # Reconstruct the exposures independently using absolute turn counts.
    # Work in forward cipher images of the allowed plaintext set.
    feasible = {(c,s): {(p+s*(ord(c)-65))%83 for p in allowed}
                for c in set(''.join(KEYS)) for s in (-1,1)}
    hits = set()
    windows = valid = 0
    for order,sign in MENU:
        for w in wires:
            turns = [0]*3
            constraints = []
            for t,x in enumerate(w):
                i = w[t-1]%3 if t else 0
                j = order[i]
                constraints.append((j,turns[j]%len(KEYS[j]),x))
                turns[j] += 1
                if turns[j]%len(KEYS[j]) == 0:
                    turns[order[(i+1)%3]] += 1
            for t in range(len(w)-d+1):
                windows += 1
                window = constraints[t:t+d]
                if any(all(v not in feasible[c,sign] for c in KEYS[k]) for k,_,v in window):
                    continue
                axes = []
                for k,words in enumerate(WORDS):
                    tests = [(r,v) for idx,r,v in window if idx == k]
                    axis = [a for a,word in enumerate(words)
                            if all(v in feasible[word[r],sign] for r,v in tests)]
                    if not axis:
                        break
                    axes.append(axis)
                if len(axes) == 3:
                    valid += 1
                    hits.update(product(*axes))
    return hits,windows,valid


def main():
    start = monotonic()
    _,_,wires = load()
    base = json.loads((OUT/"screen.json").read_text())
    assert direct(wires,KEYS) == base["scores"]
    d = base["maximum"]
    masks = histogram(wires)
    counts = list(map(count,masks))+[0]
    hist = [a-b for a,b in zip(counts,counts[1:])]
    assert sum(hist) == SIZE
    hits,n,v = rectangles(wires,d)
    assert len(hits) == counts[d]
    packed = masks[d].to_bytes(SIZE//8,"little")
    for a,b,c in hits:
        i = (a*B+b)*C+c
        assert packed[i//8] & (1 << (i%8))
    for arm in ("N1","keys"):
        for i,expected in enumerate(base[arm]["maxima"]):
            w,words = draw(arm,i,wires)
            assert max(map(max,direct(w,words))) == expected
            if arm == "keys":
                a,b,c = [axis.index(k) for axis,k in zip(WORDS,words)]
                idx = (a*B+b)*C+c
                assert sum((mask >> idx)&1 for mask in masks)-1 == expected
    result = dict(histogram_by_length=hist,total=SIZE,threshold=d,
                  hits=len(hits),tail=len(hits)/SIZE,windows=n,nonempty=v,
                  replayed_maxima=398)
    print(result,monotonic()-start)
    (OUT/"census.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    main()
