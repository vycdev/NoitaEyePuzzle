"""Finite all-map oracle, cross-panel controls and real-book plants."""
from collections import Counter, defaultdict
from itertools import product
import random

from inputs import Bank, D, lib, namings
from match import Trie, Buckets, tiers, scan, physical, compatible


def indices(text, sizes=(24, 20)):
    return [(Trie(text, n), Buckets(text, n)) for n in sizes]


def emit(d, names, b, text, mapping):
    return bytes(lib.encrypt(d, names, b.acts, text, mapping.__getitem__)[0])


def tiny():
    counts = Counter()
    d = bytes([3, 0, 2, 1])
    read = bytes([1, 2])
    text = bytes([0,0,0,1,0,1,1,1,0,0])  # every binary 3-window exactly once
    sizes = [3, 2]
    ix = indices(text, sizes)
    for Q in (bytes([1,2,3,0]), bytes([3,0,2,1])):
        for cuts in ([0,1,2,3], [0,2,3]):
            b = Bank(read, Q, [Q[k:]+Q[:k] for k in cuts])
            for safe in [0, 1]:
                dom = [b.direct[safe][p] for p in read]
                assert all(dom)
                truth = defaultdict(set)
                for actions in product(*dom):
                    f = dict(zip(read, actions))
                    counts['complete_toy_maps'] += 1
                    wires = [[emit(d, read, b, text[i:i+n], f) for i in range(len(text)-n+1)]
                             for n in sizes]
                    for i, a in enumerate(wires[0]):
                        for j, c in enumerate(wires[1]):
                            truth[a,c].add((i,j))
                local = []
                for (index, audit), n in zip(ix, sizes):
                    pool = {}
                    for y in product(range(4), repeat=n):
                        ct = bytes(y)
                        got, fail, _, _ = scan(index, ct, d, b, read, safe)
                        via, stop, _ = physical(audit, ct, d, b, read, safe)
                        assert got == via and fail == stop
                        pool[ct] = got
                    local.append(pool)
                for (a, u), (c, v) in product(*[row.items() for row in local]):
                    actual = {(i,j) for i in u for j in v if compatible(u[i], v[j])}
                    assert truth[a,c] == actual
                    counts['wire_pairs'] += 1
                    counts['offset_pairs'] += (len(text)-2)*(len(text)-1)
                    counts['surviving_pairs'] += len(actual)
                    counts['incompatible_pairs'] += len(u)*len(v)-len(actual)
                    counts['both_pass_but_fail_jointly'] += bool(u and v and not actual)
                    counts['same_offset'] += sum(i==j for i,j in actual)
                    if actual and not counts['cap']:
                        assert tiers(ix, (a,c), d, b, read, safe, cap=0, longer=())[3]
                        counts['cap'] += 1
    assert min(counts.values()) > 0
    return counts


def plants(banks, books, ix):
    rng = random.Random(696)
    counts = Counter()
    for z, b in enumerate(banks.values()):
        text = books[b.n]
        for j, names in enumerate(namings(b.n, b.read)):
            for safe in (0,1):
                dom = b.direct[safe]
                key = {p: rng.choice(dom[p]) for p in names}
                last = len(text)-48
                starts = [(0,last), (last,0), (last,last),
                          (rng.randrange(last+1), rng.randrange(last+1))][(z+j)%4]
                ct = [emit(D, names, b, text[i:i+48], key) for i in starts]
                result, pairs, _, cap = tiers(ix[b.n], ct, D, b, names, safe)
                assert not cap and min(pairs)>0
                for x, wire, i in zip(ix[b.n], ct, starts):
                    u = scan(x[0], wire, D, b, names, safe)[0][i]
                    assert set(u) == {names[c] for c in text[i:i+x[0].length-1]}
                    assert all(b.cuts[k] == b.acts[key[r]] for r,k in u.items())
                counts[f'plants_{b.n}_safe{safe}'] += 1
                counts['passing_pairs_48'] += pairs[2]
                counts['same_offset'] += starts[0] == starts[1]
                # Two otherwise valid local excerpts with irreconcilable first cuts.
                p = names[text[starts[0]]]
                choices = [k for k in dom[p] if k != key[p]]
                if choices:
                    block = text[starts[0]:starts[0]+48]
                    bad = dict(key)
                    bad[p] = rng.choice(choices)
                    alt = emit(D, names, b, block, bad)
                    local = [scan(Trie(block, n), y, D, b, names, safe)[0][0]
                             for n,y in zip((24,20), (ct[0], alt))]
                    assert not compatible(*local)
                    counts['cross_conflict'] += 1
                    just = [(Trie(block[:n], n), Buckets(block[:n], n)) for n in (24,20)]
                    res, hits, checks, cap = tiers(just, (ct[0],alt), D, b, names, safe)
                    assert not cap and checks == 1 and not any(hits)
                # Same supplied reader but a different action only at its recurrence.
                letter = text[starts[0]]
                word = bytes([letter])*3
                one = [q for q in dom[p] if q != key[p]]
                if one:
                    moves = iter([key[p],one[0],key[p]])
                    wire = bytes(lib.encrypt(D, names, b.acts, word, lambda _:next(moves))[0])
                    assert scan(Trie(word, 2), wire, D, b, names, safe)[0]
                    got, _, why, _ = scan(Trie(word, 3), wire, D, b, names, safe)
                    assert not got and why[-1] == 1
                    assert not physical(Buckets(word, 3), wire, D, b, names, safe)[0]
                    counts['revisit_conflict'] += 1
    return counts
