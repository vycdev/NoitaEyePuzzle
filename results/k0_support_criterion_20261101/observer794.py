"""Independent physical card observer; written from the owner's composition prose.

No constructor imports. A site permutation lists the OLD site read by each NEW
site. First lay out the base shuffle, then exchange cards at tape sites in order.
"""
print('794_OBSERVER_ENTRY', flush=True)
import faulthandler
faulthandler.enable()

def observe(S, tape):
    n = len(S)
    assert sorted(S) == list(range(n))
    deck = list(range(n))
    deck = [deck[old] for old in S]
    for x, y in tape:
        assert 0 <= x < n and 0 <= y < n
        deck[x], deck[y] = deck[y], deck[x]
    # Independently locate each numbered card, rather than invert by a formula.
    locations = [deck.index(card) for card in range(n)]
    return dict(action=deck, inverse=locations)

def accepts(S, read, letter, tape):
    o = observe(S, tape)
    # This is only the prose read-preimage obstruction until constructor review.
    return all(o['action'][p] != read[letter] for p in read)

def reachable(n, pairs, steps=8):
    """Independent breadth layers, physically swapping cards, retaining witnesses."""
    layer = {tuple(range(n)): []}
    counts = [1]
    for _ in range(steps):
        nxt = {}
        for deck, tape in layer.items():
            for x, y in pairs:
                q = list(deck)
                q[x], q[y] = q[y], q[x]
                nxt.setdefault(tuple(q), tape + [[x, y]])
        layer = nxt
        counts.append(len(layer))
    return layer, counts
