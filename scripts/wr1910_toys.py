"""Compare all symbolic W4 puzzle keys to an independent finite replay oracle."""
from random import Random

from jm1896_toys import encode, exhaustive, legal_moves, make_packet
from wr1784_rule import bans, row_legal
from wr1910_solver import solve

SEED = 19100001


def compare(packet, menus, widened, expected):
    for sweeps in (0, 8):
        found = set()
        result = solve(packet, menus, widened, sweeps=sweeps, collect=found)
        assert found == expected, (sweeps, len(found), len(expected), packet)
        assert result["status"] == "PROVED_KEYLESS"
    return result["sat_calls"]


def checks():
    rng = Random(SEED)
    totals = dict(toys=0, set_comparisons=0, oracle_keys=0, keyless=0, multiple=0,
                  corrupted=0, sparse=0, pinned_move=0, zero_supplied_uses=0)
    for trial in range(48):
        n = 4 + (trial % 2)
        identity = list(range(n))
        sites = sorted(rng.sample(identity, 3))
        reset = rng.sample(identity, n)
        all_moves = legal_moves(n)
        rows = [identity, *rng.sample(all_moves, 2)]
        text = [[rng.randrange(3) for _ in range(k)] for k in (3, 5, 8)]
        crib = [[x if rng.random() < .6 and (trial % 5 != 0 or x != 2) else None
                 for x in body] for body in text]
        names = list(enumerate(reset)) if trial % 4 else [[0, reset[0]]]
        fixed = [[1, rows[1]]] if trial % 3 == 0 else []
        packet = make_packet(sites, reset, text, rows, crib, names, fixed)
        if trial % 2:
            packet["ciphertext"][-1][-1] = (packet["ciphertext"][-1][-1] + 1) % n
        widened = (0, 1, 2) if trial % 4 == 1 else (1, 2) if trial % 4 != 2 else (2,)
        menus = [[row] for row in rows]
        domains = [all_moves if x and x in widened else row for x, row in enumerate(menus)]
        expected = exhaustive(packet, domains)
        if trial % 2 == 0:
            assert (tuple(reset), tuple(map(tuple, rows))) in expected
        compare(packet, menus, widened, expected)
        totals["toys"] += 1
        totals["set_comparisons"] += 2
        totals["oracle_keys"] += len(expected)
        totals["keyless"] += not expected
        totals["multiple"] += len(expected) > 1
        totals["corrupted"] += trial % 2
        totals["pinned_move"] += bool(fixed)
        totals["zero_supplied_uses"] += all(2 not in body for body in crib)
        totals["sparse"] += any(x is not None and None in body[:i]
                               for body in crib for i, x in enumerate(body))
    assert totals["keyless"] and totals["multiple"] and totals["zero_supplied_uses"]

    n, sites = 5, [0, 1, 3]
    identity = list(range(n))
    all_moves = legal_moves(n)
    reset = rng.sample(identity, n)
    for draw in range(100):
        rows = [identity, *rng.sample(all_moves, 2)]
        text = [[rng.randrange(3) for _ in range(k)] for k in (25, 26, 29)]
        packet = make_packet(sites, reset, text, rows, text, list(enumerate(reset)), [])
        observed = bans(packet["crib"], packet["ciphertext"], 3)
        allowed = [[row for row in all_moves if row_legal(row, x, sites, n, observed[x])
                    and row != rows[x]] for x in (1, 2)]
        if not all(allowed):
            continue
        bad = [identity, *(rng.choice(pool) for pool in allowed)]
        all_keys = exhaustive(packet, [[identity], all_moves, all_moves])
        if all_keys != {(tuple(reset), tuple(map(tuple, rows)))}:
            continue
        menu = [[row] for row in bad]
        for x in (1, 2):
            restricted = [all_moves if x == i else pool for i, pool in enumerate(menu)]
            assert not exhaustive(packet, restricted)
            compare(packet, menu, (x,), set())
        compare(packet, menu, (1, 2), all_keys)
        return totals | dict(coupled_draw=draw, coupled_joint_keys=1, coupled_single_keys=[0, 0],
                             coupled_comparisons=6)
    raise AssertionError("No two-row coupled witness generated")


def singleton():
    """Run only after the freeze, with two native rows pinned inside the circuit."""
    rng = Random(SEED + 1)
    n, a = 83, 27
    sites = [n * x // a for x in range(a)]
    identity = list(range(n))
    reset = rng.sample(identity, n)
    rows = [identity]
    for _ in range(a - 1):
        support = rng.sample(identity, 4)
        row = identity.copy()
        for d, s in zip(support, support[1:] + support[:1], strict=True):
            row[d] = s
        rows.append(row)
    lengths = [97, 98, 117, 99, 140, 114, 118, 115, 129]
    text = [[rng.randrange(a) for _ in range(k)] for k in lengths]
    crib = [[x if i < len(body) - 2 or i == len(body) - 1 else None
             for i, x in enumerate(body)] for body in text]
    packet = make_packet(sites, reset, text, rows, crib, [], [[1, rows[1]], [2, rows[2]]])
    menus = [[row] for row in rows]
    result = solve(packet, menus, (1, 2))
    assert result.pop("key") == dict(q=reset, T=rows, plaintext=text)
    assert encode(text, reset, rows, sites) == packet["ciphertext"]
    return dict(letters=sum(lengths), messages=len(lengths), search=result)
