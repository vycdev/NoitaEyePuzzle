"""Check whole-row cuts against an independent literal puzzle walk."""

from itertools import permutations

import numpy as np
from ef1662_checks import literal_keys, shuffles
from fm1577_common import awake, replay
from fm1577_encoding import assumptions
from cg1426_pool import ProjectedModel
from pysat.solvers import Cadical300
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues
from sf1683_checks import packet_for
from tr1687_rank import scores, top_domains
from tr1687_sat import prepare, witness


def projected(packet, ranked, ladder, m, stop):
    found = {}
    with Cadical300() as solver:
        pool, gates, _ = prepare(solver, packet, ranked, ladder)
        if pool.names is None:
            return found
        values = ProjectedModel(FixedValues(solver))
        while awake() < stop:
            if not solver.solve(assumptions=[gates[m]] if m in gates else []):
                return found
            key = witness(pool, values, packet)
            index = tuple(key['q']), tuple(map(tuple, key['T']))
            assert index not in found
            found[index] = tuple(map(tuple, key['plaintext']))
            pins = assumptions(pool, key['q'], key['T'])
            pool.formula.add(*(-lit for lit in pins if lit != TRUE))
    raise TimeoutError('Tiny top-m enumeration')


def check(stop):
    q, rows = [2, 0, 3, 1], [[1, 0, 2, 3], [1, 3, 0, 2]]
    text = [[0, 0, 1, 0, 1], [1, 1, 0, 1, 0]]
    known = packet_for(4, text, q, rows)
    assert replay(known, dict(q=q, T=rows, plaintext=text), 'W4') == 2
    q5, rows5 = [4, 2, 0, 1, 3], [[2, 1, 4, 3, 0], list(range(5))]
    hidden = packet_for(5, [[0, 1, 1], [1, 0, 1]], q5, rows5,
                        names=[[0, 4]], moves=[[0, rows5[0]]])
    hidden['crib'][0][-1] = None
    active_cases = [('unused_rows', packet_for(4, [[0], [1]], q, rows)),
                    ('transposition_and_four_cycle', known), ('pinned_hidden_tail', hidden)]
    active_cases.extend((label, packet) for label, packet, _ in shuffles())
    out, ranking_checks = {}, 0
    rng = np.random.default_rng(1687003)
    for name, packet in active_cases:
        assert awake() < stop
        n, a = packet['n'], packet['a']
        all_rows = [row for row in permutations(range(n))
                    if sum(i != j for i, j in enumerate(row)) <= 4]
        for test in range(4):
            weights = np.ones((n, n)) if test == 0 else rng.uniform(.01, 1, (n, n))
            mask = np.ones((n, n), dtype=bool) if test < 2 else rng.random((n, n)) > .2
            mask[np.arange(n), np.arange(n)] = True
            menu, score = scores(weights, mask)
            by_row = dict(zip(map(tuple, menu), score, strict=True))
            assert len(menu) == len(by_row) and set(by_row) == set(all_rows)
            log = np.log(weights)
            for row in all_rows:
                expected = (sum(log[i, old]-log[i, i] for i, old in enumerate(row))
                            if all(mask[i, old] for i, old in enumerate(row)) else -np.inf)
                assert np.isclose(by_row[row], expected, rtol=0, atol=2e-15)
                ranking_checks += 1
            domains = top_domains(weights[None], mask[None], len(menu), 99)
            best = sorted(range(len(score)), key=lambda i: (-score[i], i))
            assert domains['smoother'][0] == menu[[i for i in best if np.isfinite(score[i])]].tolist()
            assert {tuple(row) for row in domains['random'][0]} == {
                row for row, value in by_row.items() if np.isfinite(value)}
        unconstrained, count = literal_keys(packet)
        literal = {(q, moves): text for (q, moves), text in unconstrained.items()
                   if all(q[slot] == glyph for slot, glyph in packet['names'])
                   and all(moves[x] == tuple(row) for x, row in packet['moves'])}
        rankings = [[list(all_rows[i]) for i in rng.permutation(len(all_rows))] for _ in range(a)]
        if literal:
            planted = next(iter(literal))[1]
            for i, (row, ranking) in enumerate(zip(planted, rankings, strict=True)):
                ranking.remove(list(row))
                ranking.insert(i % 3, list(row))
        full = len(all_rows)
        ladder = (1, 2, 4, full)
        counts = {}
        for m in ladder:
            admitted = [set(map(tuple, row[:m])) for row in rankings]
            expected = {key: text for key, text in literal.items()
                        if all(row in valid for row, valid in zip(key[1], admitted, strict=True))}
            actual = projected(packet, rankings, ladder, m, stop)
            assert actual == expected, (name, m, len(actual), len(expected))
            counts[m] = len(actual)
        assert counts[full] == len(literal)
        out[name] = dict(literal_keys=count, menu_size=full, projected_keys=counts)
    return dict(status='PASS', cases=out, score_comparisons=ranking_checks,
                known_key_messages=2, known_key_letters=10, duplicate_keys=0)
