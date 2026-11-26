"""Check the new path constraints against independent physical trajectories."""
from itertools import combinations
from random import Random

from cg1426_pool import MeteredFormula
from fm1577_common import encrypt
from fs1795_reader import move
from fs1811_bank import root_positions
from fs1811_repair import CardPaths, read_key, route_of
from sc1409_replay_sat import TRUE
from sp1788_paths import observations
from wt1694_solver import solver_for


def check():
    rng = Random(181107)
    sites = [0, 2, 4]
    rows = [list(range(7)), move(7, (0, 1, 1, 3)), move(7, (0, 4, 2, 6))]
    text = [[0, 1, 2] + rng.choices(range(3), k=8), [0, 1, 0] + rng.choices(range(3), k=8),
            [1, 0, 2] + rng.choices(range(3), k=8)]
    q = rng.sample(range(7), 7)
    ciphertext = encrypt(text, q, rows, sites)
    packet = dict(n=7, a=3, ciphertext=ciphertext, crib=text, names=[], moves=[[0, rows[0]]])
    supplied = dict(a=3, ciphertext=ciphertext, crib=text)
    modes = set()
    traces = root_positions(supplied, rows)
    sample = observations(supplied)
    routes = list(combinations(sample, 2))
    for left, right in routes:
        m, t, x, glyph = left
        k, u, y, other = right
        _, _, _, _, hops = route_of(supplied, left, right)
        card = (sites[x] + t) % 7
        for r, at, direction in hops:
            slot = (card - at) % 7
            target = rows[r].index(slot) if direction > 0 else rows[r][slot]
            card = (target + at) % 7
            modes.add(direction)
        assert (card == ((sites[y] + u) % 7)) == (glyph == other)
        assert (traces[m, t][sites[x]] == traces[k, u][sites[y]]) == (glyph == other)
    assert modes == {-1, 1}
    assert read_key(packet, dict(T=rows, sites=sites))['plaintext'] == text

    with solver_for('stock') as solver:
        formula = MeteredFormula(solver)
        paths = CardPaths(formula, packet, [list(range(7))] * 3)
        for left, right in routes:
            paths.add_pair(supplied, left, right)
        site_pins = paths.pool.site_pins(sites)
        pinned = site_pins + [lit for x, row in enumerate(rows) for lit in paths.pool.row_pins(x, row)]
        assert solver.solve(assumptions=[lit for lit in pinned if lit != TRUE])
        # On the same bank, the two fully identity move rows violate a path.
        wrong = site_pins + [lit for x in (1, 2) for lit in paths.pool.row_pins(x, rows[0])]
        assert not solver.solve(assumptions=wrong)
    return dict(signed_comparisons=len(routes), exact_constraints=len(paths.constraints),
                forward_and_reverse=True, pinned_true_sat=True, wrong_rows_unsat=True)


if __name__ == '__main__':
    print(check())
