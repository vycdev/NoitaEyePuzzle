"""Independent exhaustive oracle for the inherited W4 toy packets."""
from itertools import permutations, product
from math import factorial
from random import Random

from fm1577_common import awake, encrypt
from fr1587_free import TOY_SEED
from lf1591_worker import make_solver
from pr1597_projection import Prefix, lift, projection
from pysat.solvers import Cadical300
from rc1596_loop import Checker
from rf1594_domains import anchor_letter
from sc1409_sat import SEED


def cases():
    rng = Random(TOY_SEED)
    for n in (5, 6, 7):
        readers = list(permutations(range(n), 2))
        moves = [row for row in permutations(range(n)) if sum(i != x for i, x in enumerate(row)) <= 4]
        q = rng.sample(range(n), n)
        rows = [list(range(n)), list(rng.choice(moves))]
        text = [[rng.randrange(2) for _ in range(2*n+2)] for _ in range(4)]
        packet = dict(n=n, a=2, names=[], moves=[], crib=text, sites=None, lm="-", source_model="-",
                      ciphertext=encrypt(text, q, rows, rng.choice(readers)))
        yield "plant", packet, [moves, moves]
        if n == 5:
            a, b = next((i, j) for i in range(len(text)) for j in range(i) if text[i][0] == text[j][0])
            cipher = [body[:] for body in packet["ciphertext"]]
            assert cipher[a][0] == cipher[b][0]
            cipher[a][0] = (cipher[a][0]+1) % n
            yield "conflict", packet | {"ciphertext": cipher}, [moves, moves]
    identity = list(range(5))
    text = [[0, 1], [0], [1]]
    yield "known-identity-rows", dict(packet, n=5, moves=list(enumerate([identity]*2)), crib=text,
                                     ciphertext=encrypt(text, identity, [identity]*2, [0, 4])), [[identity]]*2


def oracle(packet, moves):
    """Enumerate physical moves and readers. Fill any unused reset slots freely."""
    n, a = packet["n"], packet["a"]
    pairs = list(zip(packet["crib"], packet["ciphertext"], strict=True))
    depth = max(len(body) for body, _ in pairs)
    observations = [tuple((i, body[k], line[k]) for i, (body, line) in enumerate(pairs) if k < len(body))
                    for k in range(depth)]
    routes = [tuple(tuple((src+1) % n for src in row) for row in group) for group in moves]
    row_pairs = list(product(*routes))
    lengths, full_key_count = {}, 0
    identity = tuple(range(n))
    for readers in permutations(range(n), a):
        deepest = 0
        for rows in row_pairs:
            decks = [identity] * len(pairs)
            by_slot, by_glyph = [-1]*n, [-1]*n
            for k, layer in enumerate(observations):
                consistent = True
                for i, letter, glyph in layer:
                    deck = decks[i]
                    slot = deck[readers[letter]]
                    if by_slot[slot] not in (-1, glyph) or by_glyph[glyph] not in (-1, slot):
                        consistent = False
                        break
                    by_slot[slot], by_glyph[glyph] = glyph, slot
                    decks[i] = tuple(deck[src] for src in rows[letter])
                if not consistent:
                    break
                deepest = max(deepest, k+1)
            else:
                full_key_count += factorial(by_slot.count(-1))
        lengths[readers] = deepest
    return lengths, full_key_count, len(row_pairs)*len(lengths)


def check_toys(deadline):
    results = []
    for label, packet, moves in cases():
        start = awake()
        paths, keys, combinations = oracle(packet, moves)
        anchor, n = anchor_letter(packet), packet["n"]
        depth = max(map(len, packet["crib"]))
        curve = []
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            engine = Prefix(solver, packet)
            for k in range(1, depth+1):
                letters = engine.extend()
                result = projection(engine, letters, deadline, 100_000)
                maps = set(lift(engine, letters, result["core_letters"], result["factored_letters"],
                                result["core_maps"]))
                expected = {bytes(sites[x] for x in letters) for sites, reached in paths.items()
                            if reached >= k and sites[anchor] == 0}
                assert result["exact"] and maps == expected, (n, label, k, result["core_status"])
                curve.append(dict(k=k, letters=letters, map_count=len(maps),
                                  extension_multiplier=result["extension_multiplier"]))
        full_sets = {sites for sites, reached in paths.items() if reached == depth}
        certified = set()
        with make_solver("space-efficient") as solver:
            check = Checker(solver, packet)
            for sites in sorted(maps):
                choices = list(zip(letters, sites, strict=True))
                found, _ = check.query(choices, deadline, 1_000_000, lambda: None)
                assert found is True
                readers = [dict(choices)[x] for x in range(packet["a"])]
                certified.add(tuple(check.certificate(readers)["readers"]))
            if not maps:
                found, _ = check.query([], deadline, 1_000_000, lambda: None)
                assert found is False
        expanded = {tuple((site+shift) % n for site in sites) for sites in certified for shift in range(n)}
        assert expanded == full_sets and n*len(certified) == len(full_sets)
        results.append(dict(cards=n, kind=label, anchor=anchor, rows_and_readers=combinations,
                            full_keys=keys, curve=curve, certified_maps=sorted(certified),
                            expanded_map_count=len(expanded), awake_seconds=awake()-start))
    assert [row["full_keys"] for row in results[:4]] == [50, 0, 72, 105]
    return dict(status="PASS", seed=TOY_SEED, trials=results)
