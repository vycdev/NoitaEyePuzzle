"""Compare released-prefix semantics with exhaustive finite W4 puzzles."""

from itertools import permutations, product
from random import Random
from time import process_time

from pysat.solvers import Cadical195

from cd1917_intake import audit, encode
from ft1578_runtime import awake, pin
from jm1896_solver import filtered
from pf1937_common import begin, checkpoint, initialize
from pf1937_release import ROUTE_ENGINE, ReleaseCircuit, known_routes, prefix_search, propagate


def direct(packet, q, rows):
    """Independent read and physical state update for a finite key."""
    symbols = {site: x for x, site in enumerate(packet["sites"])}
    for glyphs, known in zip(packet["ciphertext"], packet["crib"], strict=True):
        deck = tuple(q)
        for glyph, crib in zip(glyphs, known, strict=True):
            letter = symbols.get(deck.index(glyph))
            if letter is None or crib is not None and crib != letter:
                return False
            rotated = (*deck[1:], deck[0])
            deck = tuple(rotated[src] for src in rows[letter])
    return True


def signature(q, rows):
    return tuple(q), tuple(map(tuple, rows))


def brute(packet, menus, release, legal_rows):
    n = packet["n"]
    names = dict(packet["names"])
    resets = (q for q in permutations(range(n)) if all(q[p] == g for p, g in names.items()))
    choices = [legal_rows if x in release else menu for x, menu in enumerate(menus)]
    entries = [tuple(map(tuple, row)) for row in choices]
    return {signature(q, rows) for q in resets for rows in product(*entries) if direct(packet, q, rows)}


def enumeration(packet, menus, released, end):
    with Cadical195() as sat:
        model = ReleaseCircuit(sat, packet, menus, released)
        for m, message in enumerate(packet["crib"]):
            model.extend(m, len(message))
        keys = set()
        while awake() < end and sat.solve(assumptions=list(model.observations)):
            q, rows = model.candidate()
            key = signature(q, rows)
            assert key not in keys and direct(packet, q, rows)
            keys.add(key)
            alternative_reset = [literal for slot, choices in enumerate(model.reset_selectors)
                                 for glyph, literal in choices if glyph != q[slot]]
            alternative_rows = [model.different(x, row) for x, row in enumerate(rows)]
            model.add(alternative_reset + alternative_rows)
        assert awake() < end
        return keys


def run():
    end = begin("TOYS")
    clock = process_time()
    rnd = Random(19370024)
    records = []
    steered = 0
    for trial in range(24):
        n = 4 if trial < 12 else 5
        a = 3
        eye = list(range(n))
        legal = [list(p) for p in permutations(eye) if sum(x != y for x, y in enumerate(p)) <= 4]
        q = rnd.sample(eye, n)
        sites = rnd.sample(eye, a)
        moves = [eye, rnd.choice(legal), rnd.choice(legal)]
        plain = [[1, 2, 0, *rnd.choices(range(a), k=8)],
                 [2, 1, 0, *rnd.choices(range(a), k=8)],
                 [0, 1, 2, *rnd.choices(range(a), k=6)]]
        cipher = encode(sites, q, moves, plain)
        crib = [[x if t not in (2, 5, 8) else None for t, x in enumerate(row)] for row in plain]
        names = [[i, q[i]] for i in range(1 if n == 4 else n)]
        packet = dict(n=n, a=a, sites=sites, names=names, moves=[[0, eye]], crib=crib, ciphertext=cipher)
        audit(packet, dict(q=q, T=moves, plaintext=plain))
        wrong = [x for x in legal if x != moves[1]]
        menu = [[eye], [moves[1]] if trial % 3 == 0 else rnd.sample(wrong, 3),
                [moves[2], *rnd.sample([x for x in legal if x != moves[2]], 2)]]
        tested = []
        scopes = (set(), {1}, {1, 2})
        for released in scopes:
            local = filtered(packet, menu)
            if any(not options and x not in released for x, options in enumerate(local)):
                assert not brute(packet, menu, released, legal)
                tested.append(dict(released=sorted(released), keys=0, excluded_by_known_arc=True))
                continue
            expected = brute(packet, menu, released, legal)
            actual = enumeration(packet, local, released, end)
            assert actual == expected, (trial, released, len(actual), len(expected))
            narrowed, supported_reset, _ = propagate(packet, local, released, lambda: None)
            if narrowed is None:
                assert not expected, (trial, released, "bad propagation refutation")
            else:
                for reset, rows in expected:
                    assert all(supported_reset[g] & (1 << p) for p, g in enumerate(reset))
                    assert all(x in released or list(row) in narrowed[x] for x, row in enumerate(rows))
            routes = known_routes(packet, local, released, end)
            assert not routes["keyless"] or not expected
            tested.append(dict(released=sorted(released), keys=len(actual), route_keyless=routes["keyless"]))
        if trial % 3 != 0:
            candidate, events, _, _ = prefix_search(packet, menu, 5, end)
            if candidate and any(event.get("release") == 1 for event in events):
                steered += 1
                audit(packet, candidate[-1])
        records.append(dict(trial=trial, cards=n, scopes=tested,
                            withheld=sum(x is None for row in crib for x in row),
                            planted_row_missing=moves[1] not in menu[1]))
    assert steered >= 4
    checkpoint("TOYS", "PASS", decks=len(records), menu_release_witnesses=steered,
               semantic_scopes=sum(len(row["scopes"]) for row in records),
               total_legal_keys=sum(scope["keys"] for row in records for scope in row["scopes"]),
               cpu_seconds=process_time() - clock, cases=records, binary=pin(ROUTE_ENGINE))


if __name__ == "__main__":
    initialize()
    run()
