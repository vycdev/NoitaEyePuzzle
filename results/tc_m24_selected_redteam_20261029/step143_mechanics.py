"""Spec-based physical mechanics only; NOT the historical seeded key factory.

Inputs deliberately include the reader sites and random generator.  This module
cannot reproduce the required base-key/read-bank prior or generate study cases.
"""

N = 83
M = 24
C = 0.015673386


def construct_actions(readers, favored_sites, rng):
    """Build class-constrained pull actions conditional on supplied readers.

    rng provides random(), randrange(n), and shuffle(list).  This is a
    distributional mechanics exercise, not a deterministic historical replay.
    """
    assert len(set(readers)) == len(readers)
    assert len(favored_sites) == 41 and len(set(favored_sites)) == 41
    assert set(readers) <= set(favored_sites)
    groups = [list(favored_sites), [p for p in range(N) if p not in favored_sites]]
    assert len(groups[1]) == 42 and all(0 <= p < N for p in readers)
    region = {p: j for j, group in enumerate(groups) for p in group}
    shuffle = list(range(N))
    for group in groups:
        images = group[:]
        rng.shuffle(images)
        for p, image in zip(group, images):
            shuffle[p] = image
    a, b = groups[0][:], groups[1][:]
    rng.shuffle(a)
    rng.shuffle(b)
    for x, y in zip(a, b):
        if rng.random() < C:
            shuffle[x], shuffle[y] = shuffle[y], shuffle[x]
    actions = []
    for own_reader in readers:
        for _ in range(10000):
            t = list(range(N))
            for _ in range(M):
                x = rng.randrange(N)
                same = region[x]
                other = 1 - same if rng.random() < C else same
                candidates = [y for y in groups[other] if y != x]
                y = candidates[rng.randrange(len(candidates))]
                t[x], t[y] = t[y], t[x]
            action = [shuffle[t[p]] for p in range(N)]
            if all(action[r] != own_reader for r in readers):
                actions.append(action)
                break
        else:
            raise RuntimeError('letter rejection cap reached')
    return actions


def encode(initial, readers, actions, letters):
    deck = list(initial)
    output = []
    for letter in letters:
        output.append(deck[readers[letter]])
        deck = [deck[p] for p in actions[letter]]
    return output


def scatter_decode(initial, readers, actions, ciphertext):
    deck = list(initial)
    out = []
    for value in ciphertext:
        choices = [i for i, r in enumerate(readers) if deck[r] == value]
        if len(choices) != 1:
            raise ValueError('ciphertext label has no unique readable site')
        letter = choices[0]
        out.append(letter)
        inverse = [None] * N
        for destination, source in enumerate(actions[letter]):
            inverse[source] = destination
        nxt = [None] * N
        for source, value in enumerate(deck):
            nxt[inverse[source]] = value
        deck = nxt
    return out
