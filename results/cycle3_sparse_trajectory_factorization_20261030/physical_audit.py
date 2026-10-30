"""Independent physical oracle: destination gather and face scatter, no encoder imports."""
import itertools


def legal_actions(n, readers, letter):
    out = []
    for support in itertools.chain([()], itertools.combinations(range(n), 3)):
        for direction in range(2 if support else 1):
            t = list(range(n))
            if support:
                x, y, z = support
                if direction:
                    y, z = z, y
                t[x], t[y], t[z] = y, z, x
            if all((t[r] + 1) % n != readers[letter] for r in readers):
                out.append(t)
    return out


def replay(packet, key, observed=True):
    n = packet['n']; readers = packet['reads']
    assert type(n) is int and n >= 3
    assert readers == list(range(0, 2 * len(readers), 2)) and readers[-1] < n
    assert packet['shuffle'] == list(range(1, n)) + [0]
    assert len(key['deck']) == n and sorted(key['deck']) == list(range(n))
    assert len(key['actions']) == len(readers)
    checks = 0
    for a, t in enumerate(key['actions']):
        assert len(t) == n and sorted(t) == list(range(n))
        moved = {i for i in range(n) if t[i] != i}
        assert len(moved) in (0, 3)
        assert all(t[t[t[x]]] == x for x in range(n))
        for r in readers:
            assert (t[r] + 1) % n != readers[a]
            checks += 1
    result = []; states = []; final_states = []; ticks = 0
    if observed:
        assert len(packet['words']) == len(packet['cipher'])
    for b, word in enumerate(packet['words']):
        deck = list(key['deck'])
        location = [key['deck'].index(face) for face in range(n)]
        body = []; trajectory = []
        if observed:
            assert len(word) == len(packet['cipher'][b])
        for tick, a in enumerate(word):
            assert type(a) is int and 0 <= a < len(readers)
            trajectory.append(tuple(location))
            face = deck[readers[a]]
            assert location[face] == readers[a]
            body.append(face)
            if observed:
                assert face == packet['cipher'][b][tick]
                assert [i for i, r in enumerate(readers) if deck[r] == face] == [a]
            # Gather destination deck directly from the specified pull equation.
            t = key['actions'][a]
            deck = [deck[(t[p] + 1) % n] for p in range(n)]
            # Scatter every old face by independently solving T(p)=oldsite-1.
            next_location = []
            for oldsite in location:
                target = (oldsite - 1) % n
                candidates = [p for p, source in enumerate(t) if source == target]
                assert len(candidates) == 1
                next_location.append(candidates[0])
            location = next_location
            assert all(deck[site] == face for face, site in enumerate(location))
            ticks += 1
        result.append(body); states.append(trajectory); final_states.append(location)
    return {'valid': True, 'ticks': ticks, 'ejection_checks': checks,
            'residuals': 0, 'decode_mismatches': 0}, states, result, final_states


def audit(packet, key):
    try:
        return replay(packet, key)[0]
    except (AssertionError, KeyError, TypeError, ValueError, IndexError):
        return {'valid': False}
