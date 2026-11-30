"""Compare complete two-mover witness sets with independent toy enumeration."""

from itertools import permutations, product
from random import Random

from cm1959_model import Contradiction
from cx2108_model import CribJoin, crib_tree, prepare, replay, support, verify_key


def signature(w):
    return tuple(w["deck"]), tuple(w["sites"]), tuple(map(tuple, w["moves"])), w["movers"][1]


def legal_rows(rows, sites, mover):
    return [row for row in rows if all((row[d] + 1) % len(row) != sites[mover] for d in sites)]


def brute(packet):
    # Enumerate independent permutations of all moved cards, reader sites,
    # extra labels, and every reset deck left after exact crib card observations.
    n, count = packet["n"], packet["reader_count"]
    cards = tuple(range(n))
    space = count - 1
    bounds = [packet["space_width"], packet["extra_width"]]
    rows = [[row for row in permutations(cards) if lo <= support(row) <= hi] for lo, hi in bounds]
    found = set()
    for numbered in permutations(range(1, n), count - 1):
        sites = (*numbered, 0)
        if any((p + 1) % n in sites for p in sites):
            continue
        for extra in range(space):
            if "extra_site" in packet and sites[extra] != packet["extra_site"]:
                continue
            extras = rows[1] if "extra_row" not in packet else [tuple(packet["extra_row"])]
            for space_row, extra_row in product(legal_rows(rows[0], sites, space),
                                                legal_rows(extras, sites, extra)):
                move = {space: space_row, extra: extra_row}
                forced = {}
                used = set()
                possible = True
                for prefix, cipher in zip(packet["prefixes"], packet["ciphertext"], strict=True):
                    index = list(cards)
                    for a, g in zip(prefix, cipher[:len(prefix)], strict=True):
                        p = index[sites[a]]
                        if (p in forced and forced[p] != g) or (p not in forced and g in used):
                            possible = False
                            break
                        forced[p] = g
                        used.add(g)
                        perm = move.get(a, cards)
                        index = [index[(s + 1) % n] for s in perm]
                    if not possible:
                        break
                if not possible:
                    continue
                for remainder in permutations(set(cards) - used):
                    pool = iter(remainder)
                    deck = [forced[p] if p in forced else next(pool) for p in cards]
                    readout = []
                    for cipher in packet["ciphertext"]:
                        state = deck[:]
                        body = []
                        for g in cipher:
                            p = state.index(g)
                            if p not in sites:
                                break
                            a = sites.index(p)
                            body.append(a)
                            state = [state[(s + 1) % n] for s in move.get(a, cards)]
                        else:
                            readout.append(body)
                    if len(readout) == len(packet["ciphertext"]):
                        found.add((tuple(deck), sites, (space_row, extra_row), extra))
    return found


def sat(packet, symmetry=False):
    result = set()
    try:
        tree = crib_tree(packet)
    except Contradiction:
        return result
    from cx2108_model import roles

    actual_roles = (roles(packet["reader_count"], tree[3]) if symmetry else
                    range(packet["reader_count"] - 1))
    horizon = max(map(len, packet["ciphertext"]))
    for extra in actual_roles:
        try:
            isolated = prepare(packet, tree, extra)
            join = CribJoin(packet, tree, extra, isolated, max(map(len, packet["prefixes"])), symmetry)
        except Contradiction:
            continue
        try:
            join.extend(horizon)
            while witness := join.next_key(lambda: None):
                verify_key(packet, witness, horizon)
                code = signature(witness)
                assert code not in result
                result.add(code)
                join.block(witness)
        finally:
            join.solver.delete()
    return result


def canonical(code, packet):
    deck, sites, moves, extra = code
    count = packet["reader_count"]
    seen = {a for prefix in packet["prefixes"] for a in prefix}
    unseen = [a for a in range(count - 1) if a not in seen]
    renamed = dict(enumerate(sites))
    if extra in unseen:
        old = extra
        extra = unseen[0]
        renamed[extra] = sites[old]
        ordinary = ((a for a in unseen if a != extra), sorted(sites[a] for a in unseen if a != old))
    else:
        ordinary = (unseen, sorted(sites[a] for a in unseen))
    renamed.update(zip(*ordinary, strict=True))
    return deck, tuple(renamed[a] for a in range(count)), moves, extra


def check():
    rng = Random(2108)
    results = []
    for index in range(12):
        n, count = 6 + int(index % 4 == 0), 3
        sites = [2, 4, 0]
        if index % 2:
            sites[0], sites[1] = sites[1], sites[0]
        extra = index % 2
        space = count - 1
        legal = [row for row in permutations(range(n)) if support(row) == 2]
        moves = [list(rng.choice(legal_rows(legal, sites, mover))) for mover in (space, extra)]
        key = dict(deck=rng.sample(range(n), n), sites=sites, moves=moves, movers=[space, extra])
        seen = [a for a in range(count) if a != (extra if index % 3 == 0 else count)]
        start = rng.choices(seen, k=2 + index % 3)
        if index == 9:
            start = [space] * 3
        plain = [start + rng.choices(range(count), k=5) for _ in range(2)]
        for p, a in enumerate(plain[0]):
            if p < len(start):
                continue
            if index % 2 and a == plain[1][p]:
                plain[1][p] = (a + 1) % count
                break
        cipher = replay(key, plain)
        packet = dict(n=n, reader_count=count, space_width=[2, 2 + index % 2],
                      extra_width=[2, 2], ciphertext=cipher, prefixes=[start[:], start[:]])
        expected = brute(packet)
        observed = sat(packet)
        assert signature(key) in expected and observed == expected, (index, len(expected), len(observed))
        reduced = sat(packet, symmetry=True)
        assert reduced == {canonical(code, packet) for code in expected}, index
        supplied = packet | dict(extra_site=sites[extra], extra_row=moves[1])
        known = brute(supplied)
        assert signature(key) in known and sat(supplied) == known
        altered = packet | dict(prefixes=[start, [((start[0] + 1) % count), *start[1:]]])
        assert brute(altered) == sat(altered) == set()
        results.append(dict(toy=index + 1, n=n, full_keys=len(expected),
                            canonical_keys=len(reduced), supplied_keys=len(known), conflicting_keys=0))
    return results
