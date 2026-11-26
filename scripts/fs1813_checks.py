"""Compare exact supplied-prefix paths with a finite physical puzzle oracle."""
from itertools import product
from random import Random

from cg1426_pool import MeteredFormula
from fm1577_common import encrypt
from fs1795_reader import move
from fs1811_repair import CardPaths, conflicts, reset_groups
from fs1813_conflicts import connect_returns, hitting_set
from sc1409_replay_sat import TRUE
from sp1788_paths import observations
from wt1694_solver import solver_for


def check():
    rng = Random(1813001)
    compared, consistent = 0, 0
    n, alphabet = 7, 3
    rows = [list(range(n)), move(n, (0, 1, 1, 3)), move(n, (0, 4, 2, 6))]
    menus = [[0, 1], [2, 3], [4, 5]]
    for i in range(12):
        base = [0, 2, 4] if i % 2 else [1, 3, 5]
        reset = rng.sample(range(n), n)
        text = [[0, 1, 2] + rng.choices(range(alphabet), k=4) for _ in range(3)]
        cipher = encrypt(text, reset, rows, base)
        if i % 3 == 2:
            cipher[-1][-1] = (cipher[-1][-1] + 1) % n
        names = [] if i % 2 else [[1, reset[1]]]
        packet = dict(a=alphabet, n=n, ciphertext=cipher, crib=text,
                      names=names, moves=[[0, rows[0]]])
        sample = observations(packet)
        with solver_for('stock') as solver:
            paths = CardPaths(MeteredFormula(solver), packet, menus)
            connect_returns(paths, packet, sample)
            for sites, first, second in product(product(*menus), rows, rows):
                trial = [rows[0], first, second]
                groups = reset_groups(packet, sample, sites, trial)
                legal = all((sites[x] - sites[y]) % n not in {0, 1, n - 1}
                            for x in range(alphabet) for y in range(x))
                observed = {slot: glyph for glyph, slots in groups[0].items() for slot in slots}
                named = all((slot not in observed or observed[slot] == glyph)
                            and all(observed[j] != glyph for j in observed if j != slot)
                            for slot, glyph in names)
                expected = legal and named and not sum(map(conflicts, groups))
                pins = paths.pool.site_pins(sites)
                pins.extend(lit for x in (1, 2) for lit in paths.pool.row_pins(x, trial[x]))
                assert solver.solve(assumptions=[p for p in pins if p != TRUE]) == expected, (i, sites, trial)
                compared += 1
                consistent += int(expected)
    assert hitting_set([[1, 2], [2, 3]], []) == [2]
    assert sorted(hitting_set([[1, 2], [2, 3]], [[2]])) == [1, 3]
    return dict(tiny_packets=12, exact_pin_comparisons=compared, consistent=consistent,
                hitting_set_examples=2)
