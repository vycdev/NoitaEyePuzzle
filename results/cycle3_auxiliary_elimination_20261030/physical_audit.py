"""Independent physical checker. Does not import the encoding/generator."""
import itertools


def legal_actions(n, readers, letter):
    out = []
    for support in [()] + list(itertools.combinations(range(n), 3)):
        for reverse in range(2 if support else 1):
            cyc = support if not reverse else tuple(reversed(support))
            pull = list(range(n))
            for j, site in enumerate(cyc):
                pull[site] = cyc[(j + 1) % 3]
            if all((pull[r] + 1) % n != readers[letter] for r in readers):
                out.append(pull)
    return out


def replay(packet, key):
    n = packet['n']; readers = packet['reads']
    assert type(n) is int and n >= 3
    assert readers == [2*a for a in range(len(readers))] and max(readers) < n
    assert packet['shuffle'] == list(range(1, n)) + [0]
    assert len(packet['words']) == len(packet['cipher'])
    assert sorted(key['deck']) == list(range(n)) and len(key['deck']) == n
    assert len(key['actions']) == len(readers)
    rebuilt = []; checks = 0
    for a, action in enumerate(key['actions']):
        assert len(action) == n and sorted(action) == list(range(n))
        moved = [i for i in range(n) if action[i] != i]
        assert len(moved) in (0, 3)
        full = list(range(n))
        if moved:
            x = min(moved); y = action[x]; z = action[y]
            assert {x, y, z} == set(moved) and action[z] == x
            full[x], full[y], full[z] = y, z, x
        assert full == action
        for r in readers:
            assert (full[r] + 1) % n != readers[a]
            checks += 1
        rebuilt.append(full)
    ticks = 0; trajectory = []
    for word, ciphertext in zip(packet['words'], packet['cipher']):
        assert len(word) == len(ciphertext)
        # Face -> physical site. Build the new face locations by visiting each
        # destination and finding the face at its source, without inverse tables.
        locations = {face: site for site, face in enumerate(key['deck'])}
        deck = key['deck'][:]
        states = []
        for a, face in zip(word, ciphertext):
            assert 0 <= a < len(readers) and 0 <= face < n
            assert locations[face] == readers[a]
            decoded = [letter for letter, r in enumerate(readers) if deck[r] == face]
            assert decoded == [a] and deck[readers[a]] == face
            states.append(tuple(locations[c] for c in range(n)))
            pull = [(rebuilt[a][site] + 1) % n for site in range(n)]
            source_faces = {site: c for c, site in locations.items()}
            locations = {source_faces[source]: dest for dest, source in enumerate(pull)}
            deck = [deck[source] for source in pull]
            assert all(deck[site] == c for c, site in locations.items())
            ticks += 1
        trajectory.append(states)
    return {'valid': True, 'ticks': ticks, 'ejection_checks': checks,
            'residuals': 0, 'decode_mismatches': 0}, trajectory


def audit(packet, key):
    try:
        return replay(packet, key)[0]
    except (AssertionError, KeyError, ValueError, TypeError, IndexError):
        return {'valid': False}
