"""Check whether different start conventions duplicate the reported examples."""
from boundary import I, K, N, OUT, bodies, decode, save
from collections import defaultdict
import json
import time


def examples():
    boundary = json.loads((OUT/'boundary.json').read_bytes())
    for w in (39, 36):
        for rec in boundary[str(w)]:
            if rec['choices']:
                yield w, rec['mode'], rec['delay'], rec['choices']
    for mode, delay, a, _ in json.loads((OUT/'compiled.json').read_bytes())['settings']:
        if a['triple_example']:
            yield 44, mode, delay, a['triple_example']


def replay(mode, delay):
    stop, start, width, kind = mode
    deck = K.DECKS[stop]
    masks = list(K.mask_rows(stop, delay, width, kind, N))
    printed = [g[start:] for g in I.E]
    x = K.undo(deck, start, printed, width, masks)
    assert K.print_cards(deck, start, x, width, masks) == printed
    wire = b''.join(map(bytes, I.E))
    rows = bodies(decode(wire, mode, delay))
    assert x == [list(t[start-1:]) for t in rows]
    return masks, x


def compare(stop, first, later):
    delay, m, x, cells = first
    other, q, y, cells2 = later
    assert delay+162 == other and m[2:] == q[:-2]
    deck = K.DECKS[stop]
    assert K.s.first_prev(deck, 3) == 5
    diffs = []
    for p, g in enumerate(I.E):
        assert g[2] == 5
        a, b = deck.index(x[p][1]), deck.index(5)
        last = None
        for c in range(3, len(g)):
            i, j = deck.index(g[c-1]), deck.index(g[c])
            assert i != j
            z = q[c-3].index(j - (i < j))
            u, v = z + (z >= a), z + (z >= b)
            assert (deck[u], deck[v]) == (x[p][c-1], y[p][c-3])
            if u != v:
                assert a != b and {u, v} == {z, z+1}
                assert c == 3 or last == z
                diffs.append((p, c))
            a, b, last = u, v, z
    return dict(delays=[delay, other], same_cells=cells == cells2, differences=diffs,
                first_common=[1+max([2]+[c for i,c in diffs if i==p]) for p in range(9)],
                affected=sorted(set(diffs) & (cells | cells2)))


def run():
    t = time.perf_counter()
    groups = defaultdict(dict)
    positions = defaultdict(set)
    refs = defaultdict(set)
    cardsets = defaultdict(set)
    counts = defaultdict(int)
    for w, mode, delay, triples in examples():
        stop, start, width, kind = mode
        m, x = replay(mode, delay)
        cells = {(i, c+k) for p,a,q,b,z in triples for i,c in [(p,a),(q,b)] for k in range(w)}
        counts[w] += 1
        positions[w].add(tuple(sorted(map(tuple, triples))))
        refs[w].add(frozenset(cells))
        cardsets[w].add(frozenset((p,c,x[p][c-start]) for p,c in cells))
        if kind < 2:
            groups[w, stop, kind, delay-81*(start-1)][start] = delay, m, x, cells
    pairs = []
    for (w, stop, kind, phase), pair in groups.items():
        if len(pair) == 2:
            pairs.append(dict(length=w, stop=stop, kind=kind, **compare(stop, pair[1], pair[3])))
    data = dict(settings=counts, placements={k:len(v) for k,v in positions.items()},
                cells={k:len(v) for k,v in refs.items()}, labelled={k:len(v) for k,v in cardsets.items()},
                pairs=pairs, seconds=time.perf_counter()-t)
    save('aliases.json', data)
    print(data)


if __name__ == '__main__':
    run()
