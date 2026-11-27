"""Independent finite checks of the step 1896 joint menu search."""
from itertools import permutations, product
from random import Random

from jm1896_solver import filtered, solve


def encode(text, reset, rows, sites):
    """Straight emit, rotate, move replay for generating the practice cases."""
    result = []
    for body in text:
        deck, glyphs = reset.copy(), []
        for letter in body:
            glyphs.append(deck[sites[letter]])
            deck = [deck[(src + 1) % len(deck)] for src in rows[letter]]
        result.append(glyphs)
    return result


def exhaustive(packet, menus):
    """Check every row combination and every shared reset by direct replay."""
    n, sites = packet["n"], packet["sites"]
    keys = set()
    site_letters = {site: letter for letter, site in enumerate(sites)}
    for rows in product(*menus):
        if any(rows[x] != row for x, row in packet["moves"]):
            continue
        for q in permutations(range(n)):
            if any(q[s] != g for s, g in packet["names"]):
                continue
            valid = True
            for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
                deck = q
                for g, expected in zip(cipher, crib, strict=True):
                    x = site_letters.get(deck.index(g))
                    if x is None or expected is not None and x != expected:
                        valid = False
                        break
                    deck = [deck[(s + 1) % n] for s in rows[x]]
                if not valid:
                    break
            if valid:
                keys.add((q, tuple(map(tuple, rows))))
    return keys


def legal_moves(n):
    identity = tuple(range(n))
    return [list(row) for row in permutations(identity)
            if sum(x != value for x, value in enumerate(row)) <= 4]


def make_packet(sites, reset, text, rows, crib, names, moves):
    return dict(n=len(reset), a=len(sites), sites=sites, names=names, moves=moves,
                crib=crib, ciphertext=encode(text, reset, rows, sites))


def checked(packet, domains, expected, sweeps):
    run = solve(packet, domains, sweeps=sweeps)
    if not expected:
        assert run["status"] == "PROVED_KEYLESS", run
    else:
        assert run["status"] == "LEGAL_KEY", run
        q, rows, text = (run["key"][k] for k in ("q", "T", "plaintext"))
        assert (tuple(q), tuple(map(tuple, rows))) in expected
        assert encode(text, q, rows, packet["sites"]) == packet["ciphertext"]
    return run


def checks():
    rng = Random(18960001)
    n, sites = 8, [0, 2, 4, 6]
    identity = list(range(n))
    all_moves = legal_moves(n)
    rows = [identity, *rng.sample(all_moves[1:], 3)]
    q = rng.sample(identity, n)
    text = [[rng.randrange(len(sites)) for _ in range(length)] for length in (34, 39, 42)]
    crib = [[x if i < 18 or rng.random() < .45 else None for i, x in enumerate(body)] for body in text]
    packet = make_packet(sites, q, text, rows, crib, [[0, q[0]]], [[0, identity]])
    locally_allowed = filtered(packet, [[identity], *[all_moves[1:]] * 3])
    wrong = [identity, *(rng.choice([row for row in allowed if row != true])
                         for true, allowed in zip(rows[1:], locally_allowed[1:], strict=True))]
    menus = [[identity], *[[bad, good] for good, bad in zip(rows[1:], wrong[1:], strict=True)]]
    assert filtered(packet, menus) == menus
    expected = exhaustive(packet, menus)
    planted = (tuple(q), tuple(map(tuple, rows)))
    assert expected == {planted}
    isolated = []
    for letter in (1, 2, 3):
        single = [[row] if x != letter else menus[x] for x, row in enumerate(wrong)]
        assert exhaustive(packet, single) == set()
        isolated.append(checked(packet, single, set(), sweeps=0)["status"])
    singleton = checked(packet, [[row] for row in rows], expected, sweeps=0)
    assert singleton["key"]["plaintext"] == text
    joint = [checked(packet, menus, expected, sweeps=sweeps) for sweeps in (0, 8)]
    assert all(run["key"]["plaintext"] == text for run in joint)

    tiny_n, sites = 5, [0, 2]
    identity = list(range(tiny_n))
    candidates = legal_moves(tiny_n)
    oracle = dict(planted=0, wrong_packet=0, keyless=0, multiple=0, sat_checks=0, sparse=0,
                  lazy_extensions=0)
    for trial in range(40):
        q = rng.sample(identity, tiny_n)
        choices = rng.sample(candidates, 3)
        rows = [identity, rng.choice(choices)]
        text = [[rng.randrange(2) for _ in range(k)] for k in (3, 5, 7)]
        crib = [[x if rng.random() < .45 else None for x in body] for body in text]
        oracle["sparse"] += sum(x is not None and None in body[:i]
                                for body in crib for i, x in enumerate(body))
        packet = make_packet(sites, q, text, rows, crib, [[0, q[0]]] if trial % 2 else [],
                             [[1, rows[1]]] if trial % 3 == 0 else [[0, identity]])
        if trial % 2:
            packet["ciphertext"][2][-1] = (packet["ciphertext"][2][-1] + 1) % tiny_n
            oracle["wrong_packet"] += 1
        else:
            oracle["planted"] += 1
        menus = [[identity], choices]
        expected = exhaustive(packet, menus)
        oracle["keyless"] += not expected
        oracle["multiple"] += len(expected) > 1
        for sweeps in (0, 8):
            result = checked(packet, menus, expected, sweeps)
            oracle["sat_checks"] += 1
            oracle["lazy_extensions"] += result["sat_calls"] > 1
    assert oracle["keyless"] and oracle["lazy_extensions"] and oracle["sparse"]
    singleton_text = singleton["key"]["plaintext"]
    return dict(singleton=dict(lines=len(singleton_text), letters=sum(map(len, singleton_text)),
                               plaintext_match=True),
                coupled=dict(rows=[1, 2, 3], combinations=8, exhaustive_key_count=1,
                             all_row_options_locally_legal=True,
                             single_row_sat=isolated,
                             sat_calls=[run["sat_calls"] for run in joint],
                             propagated_sizes=[sweep["sizes"] for sweep in joint[-1]["propagation"]]),
                tiny=oracle)
