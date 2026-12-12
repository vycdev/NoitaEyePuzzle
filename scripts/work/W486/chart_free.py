"""Chart-independent contradictions, using no ranks for ciphertext."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from random import Random
from time import monotonic

import trial as t
import audit

WORDS = sorted(set(permutations(audit.K)))
assert len(WORDS) == 10080
OK = {k:{(p+k)%83 for p in range(30)}-{0} for k in set(audit.K)}
NEG = {k:{-v%83 for v in m} for k,m in OK.items()}


def groups(packet, routes):
    edges = defaultdict(lambda: [[],[]])
    for c,path in zip(packet,routes):
        for j,(i,h) in enumerate(path):
            if h:
                a,b = c[path[j-1][0]], c[i]
                if a != b:
                    edges[min(a,b),max(a,b)][a>b].append(h%8)
    return [(x,y) for x,y in edges.values() if x and y]


def greedy(a,b):
    # Smallest left has the most possible partners. Discard impossible rights.
    right = sorted(b)
    count = 0
    for v in sorted(a):
        while right and v+right[-1]>=25:
            right.pop()
        if not right:
            break
        right.pop()
        count += 1
    return count


def cover(a,b):
    # If the least retained left is x, delete all smaller lefts and
    # every right incompatible with x. Also allow deleting all lefts.
    best = len(a)
    for x in set(a):
        cost = sum(i<x for i in a)+sum(OK[x].isdisjoint(NEG[j]) for j in b)
        best = min(best,cost)
    return best


def test(groups, word):
    total = 0
    for left,right in groups:
        a = [word[i] for i in left]
        b = [word[i] for i in right]
        cost = greedy(a,b)
        assert cost == cover(a,b)
        total += cost
    return total


def capacity(packet, size):
    counts = sorted(Counter(sum(packet,[])).values())
    return sum(counts[:-size])


def replay_edges(base, arm):
    # Direct physical index to chronological time (no deque).
    result = defaultdict(lambda: [[],[]])
    for panel in base:
        seq = []
        for row in panel:
            seq.extend(audit.order(row,arm))
            if arm & 2:
                for j,(a,b) in enumerate(zip(seq,seq[1:]),1):
                    result[tuple(sorted([a,b]))][b<a].append(j%8)
                seq = []
        for j,(a,b) in enumerate(zip(seq,seq[1:]),1):
            result[tuple(sorted([a,b]))][b<a].append(j%8)
    return [(a,b) for a,b in result.values() if a and b]


def main():
    before = monotonic()
    _,_,packet,shapes,physical = t.inputs()
    base,_ = audit.read()
    assert len(set(sum(packet,[]))) == 83
    rng = Random(int(sha256(b'W486|rename|1').hexdigest(),16))
    checks = Counter()
    result = {}
    for x,y in product(OK,repeat=2):
        assert greedy([x],[y]) == cover([x],[y]) == int(x+y<25)
        checks['rank_pairs'] += 1
    assert greedy([12],[12]) == 1 and greedy([12],[13]) == 0
    assert (12+29+13+29)%83 == 0
    for n in [49,64]:
        assert capacity([list(range(n))], n) == 0
        assert capacity([list(range(n+1))]*3,n) == 3
    for arm,s in enumerate(t.MENU):
        routes = [list(t.schedule(p,s)) for p in physical]
        rename = list(range(83))
        rng.shuffle(rename)
        renamed = [[rename[v] for v in c] for c in packet]
        for plant in list(t.plants())[:2]:
            offset = 0
            synth = []
            for shape in shapes:
                c = t.encode(plant[offset:offset+sum(shape)],shape,s)
                offset += len(c)
                synth.append([rename[x] for x in c])
            if s[2]:
                assert test(groups(synth,routes),t.KEY) == 0
            else:
                assert capacity(synth,49) == capacity(synth,64) == 0
            checks['plants'] += 1
        if not s[2]:
            for n in [49,64]:
                assert capacity(packet,n) == capacity(renamed,n)
            continue
        g = groups(packet,routes)
        assert sorted(g) == sorted(replay_edges(base,arm))
        value = test(g,t.KEY)
        assert value == test(groups(renamed,routes),t.KEY)
        phase_pairs = {tuple(sorted(pair)) for a,b in g for pair in product(a,b)}
        costs = Counter()
        for word in WORDS:
            lower = test(g,word)
            assert bool(lower) == any(word[x]+word[y]<25 for x,y in phase_pairs)
            costs[lower] += 1
        result[arm] = dict(pairs=len(g),phase_pairs=sorted(phase_pairs),literal=value,
                           histogram=costs,survive=costs[0])
        print(arm,len(g),len(phase_pairs),value,min(costs),max(costs),costs[0])
    result.update(seconds=monotonic()-before,checks=checks,
                  no_feedback={n:capacity(packet,n) for n in [49,64]})
    print(checks,result['seconds'], result['no_feedback'])
    (t.OUT/'chart_free.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    main()
