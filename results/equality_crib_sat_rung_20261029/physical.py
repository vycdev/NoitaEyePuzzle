"""Independent card-position scatter replay; imports no encoder or CNF code."""


def replay(packet, key):
    n = packet['n']
    bank = packet['reads']
    alphabet = len(bank)
    assert sorted(key['deck']) == list(range(n))
    assert packet['shuffle'] == [(i + 1) % n for i in range(n)]
    assert len(key['actions']) == alphabet
    inverses = []
    for a, action in enumerate(key['actions']):
        assert sorted(action) == list(range(n))
        moved = [i for i in range(n) if action[i] != i]
        assert not moved or (len(moved) == 3 and
                             action[action[action[moved[0]]]] == moved[0])
        assert all((action[r] + 1) % n != bank[a] for r in bank)
        inverse = [None] * n
        for i, j in enumerate(action):
            inverse[j] = i
        inverses.append(inverse)
    fallback = min(set(range(n)) - set(bank))
    emissions = []
    guard_count = 0
    ticks = 0
    for word, ciphertext in zip(packet['words'], packet['cipher'], strict=True):
        assert len(word) == len(ciphertext)
        positions = [None] * n
        for site, card in enumerate(key['deck']):
            positions[card] = site
        history = []
        previous = None
        row = []
        for a, c in zip(word, ciphertext, strict=True):
            z = a if packet['mode'] == 'K0' else (sum(history) - a) % alphabet
            requested = bank[z]
            guarded = previous is not None and positions[previous] == requested
            actual = fallback if guarded else requested
            assert positions[c] == actual
            # Check a unique plaintext inverse without using the known letter.
            candidates = []
            for x in range(alphabet):
                z2 = x if packet['mode'] == 'K0' else (sum(history) - x) % alphabet
                r = bank[z2]
                site = fallback if previous is not None and positions[previous] == r else r
                if positions[c] == site:
                    candidates.append(x)
            assert candidates == [a]
            row.append(positions.index(actual))
            # old -> new is inverse action after the inverse supplied shuffle.
            positions = [inverses[a][(site - 1) % n] for site in positions]
            previous = c
            history.append(a)
            history = history[-3:]
            guard_count += int(guarded)
            ticks += 1
        emissions.append(row)
    assert emissions == packet['cipher']
    return {'ticks': ticks, 'guard_activations': guard_count,
            'emission_residuals': 0, 'decode_residuals': 0}
