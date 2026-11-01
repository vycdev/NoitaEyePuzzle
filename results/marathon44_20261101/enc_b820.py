"""Independent physical reconstruction: branch counts and cyclic raw orbits."""
from math import factorial


def pf_encode(ranks, n, arm):
    cursor = 0
    result = []
    for value in ranks:
        if arm == 'PF':
            # Count whole prefix branches rather than divide by factorials.
            first = 1
            block = factorial(n-1)
            while value >= block:
                value -= block
                first += 1
            todo = list(range(first+1, n)) + list(range(first))
            selected = [first]
            while todo:
                branch = factorial(len(todo)-1)
                at = 0
                while value >= branch:
                    value -= branch
                    at += 1
                chosen = todo[at]
                todo = todo[:at]+todo[at+1:]
                selected.append(chosen)
            emitted = [(v+cursor) % n for v in selected]
        else:
            emitted = []
            position = cursor
            for exponent in reversed(range(n)):
                scale = (n-1)**exponent
                digit = value // scale
                value -= digit*scale
                # Explicit ordered cyclic next-label list.
                options = list(range(position+1, n)) + list(range(position))
                position = options[digit]
                emitted.append(position)
        result += emitted
        cursor = result[-1]
    return result


def pf_decode(out, n, arm, k):
    if len(out) % n != 0:
        raise ValueError('length')
    answer, entering = [], 0
    for offset in range(0, len(out), n):
        body = out[offset:offset+n]
        if not all(0 <= v < n for v in body):
            raise ValueError('range')
        if arm == 'PF':
            relative = [(v+n-entering) % n for v in body]
            if sorted(relative) != list(range(n)) or relative[0] not in range(1, n):
                raise ValueError('not a legal tour')
            order = list(range(relative[0]+1, n)) + list(range(relative[0]))
            # Count smaller suffix candidates via each symbol's base-order index.
            indices = [order.index(v) for v in relative[1:]]
            value = (relative[0]-1)*factorial(n-1)
            for i, index in enumerate(indices):
                inversions = sum(j < index for j in indices[i+1:])
                value += inversions*factorial(n-2-i)
        else:
            value = 0
            p = entering
            for i, label in enumerate(body):
                allowed = list(range(p+1, n))+list(range(p))
                if label not in allowed:
                    raise ValueError('stationary step')
                value += allowed.index(label)*(n-1)**(n-i-1)
                p = label
        if value not in range(1 << k):
            raise ValueError('out of source domain')
        answer.append(value)
        entering = body[-1]
    return answer


def tc_maps(p, n, arm):
    tables, time_tables = [], []
    for step in range(1, p):
        if arm == 'F':
            orbit = [(j*step) % p for j in range(p)]
            visible_indices = [j for j, v in enumerate(orbit) if v in range(n)]
            table, durations = [None]*n, [None]*n
            for j, at in enumerate(visible_indices):
                following = visible_indices[(j+1) % n]
                table[orbit[at]] = orbit[following]
                durations[orbit[at]] = (following-at) % p
        else:
            amount = ((step-1) % (n-1))+1
            circle = list(range(n))
            table = circle[amount:]+circle[:amount]
            durations = [1]*n
        tables.append(table)
        time_tables.append(durations)
    return tables, time_tables


def tc_encode(word, maps):
    history = [0]
    for letter in word:
        history += [maps[letter-1][history[-1]]]
    return history[1:]


def tc_decode(out, maps, p):
    transitions = [{maps[0][x]: 1, maps[p-2][x]: p-1} for x in range(len(maps[0]))]
    if any(len(t) != 2 for t in transitions):
        raise ValueError('local binary collision')
    decoded, last = [], 0
    for current in out:
        decoded.append(transitions[last][current])
        last = current
    return decoded


def commutator(a, b):
    left = [b[v] for v in a]
    right = [a[v] for v in b]
    number, first = 0, None
    for i, (v, w) in enumerate(zip(left, right)):
        if v != w:
            number += 1
            if first is None:
                first = [i, v, w]
    return {'different': number, 'first': first}
