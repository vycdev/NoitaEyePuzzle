"""Check the L1249 port against exhaustive deck replay on small puzzles."""

from itertools import permutations
from random import Random

from jl1906_solver import legal_domains, solve
from jm1896_toys import encode, exhaustive, make_packet


def legal_moves(n):
    # Independent cycle-type oracle for permutations, including two swaps.
    moves = []
    for row in permutations(range(n)):
        visited, lengths = set(), []
        for site in range(n):
            count = 0
            while site not in visited:
                visited.add(site)
                site = row[site]
                count += 1
            if count > 1:
                lengths.append(count)
        if lengths in ([], [3], [2, 2]):
            moves.append(list(row))
    return moves


def checked(packet, domains, expected, sweeps):
    result = solve(packet, domains, sweeps=sweeps)
    if not expected:
        assert result["status"] == "PROVED_KEYLESS", result
    else:
        assert result["status"] == "LEGAL_KEY", result
        key = result["key"]
        assert (tuple(key["q"]), tuple(map(tuple, key["T"]))) in expected
        assert encode(key["plaintext"], key["q"], key["T"], packet["sites"]) == packet["ciphertext"]
    return result


def checks():
    rng = Random(19060001)
    n, sites = 6, [0, 2, 4]
    identity = list(range(n))
    moves = legal_moves(n)
    q = rng.sample(identity, n)
    triangle = [1, 2, 0, 3, 4, 5]
    double = [1, 0, 3, 2, 4, 5]
    rows = [identity, triangle, double]
    text = [[rng.randrange(3) for _ in range(k)] for k in (29, 31, 37)]
    crib = [[x if i < 12 or rng.random() < .4 else None for i, x in enumerate(body)] for body in text]
    packet = make_packet(sites, q, text, rows, crib, [[0, q[0]]], [[0, identity]])
    allowed = legal_domains(packet, [[identity], moves, moves])
    wrong = [identity, *(rng.choice([row for row in options if row != true])
                         for options, true in zip(allowed[1:], rows[1:], strict=True))]
    menus = [[identity], *[[bad, good] for bad, good in zip(wrong[1:], rows[1:], strict=True)]]
    planted = {(tuple(q), tuple(map(tuple, rows)))}
    assert exhaustive(packet, menus) == planted
    single = []
    for x in (1, 2):
        hold = [[row] for row in wrong]
        hold[x] = menus[x]
        assert not exhaustive(packet, hold)
        single.append(checked(packet, hold, set(), 0)["status"])
    singleton = checked(packet, [[row] for row in rows], planted, 0)
    assert singleton["key"]["plaintext"] == text
    joint = [checked(packet, menus, planted, sweeps) for sweeps in (0, 8)]

    # A lone swap and a four-cycle are valid W4 moves but outside L1249.
    odd_moves = [[1, 0, 2, 3, 4, 5], [1, 2, 3, 0, 4, 5]]
    empty = {**packet, "moves": [], "crib": [], "ciphertext": []}
    validation = legal_domains(empty, [[identity], moves + odd_moves, moves + odd_moves])
    assert validation == [[identity], moves, moves]
    tiny = dict(cases=0, keyless=0, multiple=0, sat_checks=0, lazy_extensions=0)
    n, sites = 5, [0, 2]
    identity, moves = list(range(n)), legal_moves(n)
    for trial in range(40):
        q = rng.sample(identity, n)
        choices = rng.sample(moves, 3)
        rows = [identity, rng.choice(choices)]
        text = [[rng.randrange(2) for _ in range(k)] for k in (3, 5, 7)]
        crib = [[x if rng.random() < .45 else None for x in body] for body in text]
        packet = make_packet(sites, q, text, rows, crib, [[0, q[0]]] if trial % 2 else [], [[0, identity]])
        if trial % 2:
            packet["ciphertext"][2][-1] = (packet["ciphertext"][2][-1] + 1) % n
        menus = [[identity], choices]
        expected = exhaustive(packet, menus)
        tiny["cases"] += 1
        tiny["keyless"] += not expected
        tiny["multiple"] += len(expected) > 1
        for sweeps in (0, 8):
            result = checked(packet, menus, expected, sweeps)
            tiny["sat_checks"] += 1
            tiny["lazy_extensions"] += result["sat_calls"] > 1
    assert tiny["keyless"] and tiny["lazy_extensions"]
    return dict(singleton_letters=sum(map(len, singleton["key"]["plaintext"])),
                coupled_rows=[1, 2], coupled_key_count=1, isolated_statuses=single,
                coupled_sat_calls=[result["sat_calls"] for result in joint],
                rejected_non_l1249_moves=len(odd_moves), tiny=tiny)
