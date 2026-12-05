"""Score the disclosed donor pairs and independently replay all decisions."""

from itertools import product
from math import fsum

from method import ALPHABET, LENGTHS, WIDTH
from audit import basis_projection, literal_scores
from common import TOL
from ranking import training
from replay import naming_menu
from score import tables_for
from scoring import full_scores, project

CONDITIONS = ('main', 'unrelated', 'shuffled')
ORDERS = ('full', 'pairwise')
MENUS = ('intact', 'representative')


def held_cells(starts):
    return tuple(i for i in range(sum(LENGTHS)) if all(not start <= i < start + WIDTH for start in starts))


def donor_grids(packet, model, projector, independent=False):
    vectors = list(map(bytes.fromhex, packet['vectors']))
    charts = naming_menu(packet)[1] if independent else tables_for(packet)[1]
    starts = packet['starts']
    assert len(set(vectors)) == len(vectors) and len(charts) == 120
    assert len(starts) in (1, 2)
    cells = tuple(tuple(v[at:at + WIDTH] for at in starts) for v in vectors)
    kinds = {}
    for tag in CONDITIONS:
        crop_scores = {}
        pooled_scores = {}
        grids = {order: [] for order in ORDERS}
        for vector_crops in cells:
            evidence = []
            for i, crop in enumerate(vector_crops):
                if tag == 'unrelated':
                    crop = bytes.fromhex(packet['unrelated'][i][crop.hex()])
                elif tag == 'shuffled':
                    perm = packet['shuffles'][i]
                    if independent:
                        crop = bytes(crop[j] for j in perm)
                    else:
                        crop = bytes(map(crop.__getitem__, perm))
                if crop not in crop_scores:
                    crop_scores[crop] = (literal_scores(crop, charts, model) if independent
                                         else full_scores(crop, charts, model))
                evidence.append(crop)
            signature = tuple(evidence)
            if signature not in pooled_scores:
                rows = (crop_scores[crop] for crop in evidence)
                full = [fsum(values) / len(starts) for values in zip(*rows)]
                pairwise = basis_projection(full, projector) if independent else project(full, projector)
                pooled_scores[signature] = {'full': full, 'pairwise': pairwise}
            for order, grid in grids.items():
                grid.append(pooled_scores[signature][order])
        kinds[tag] = grids
    return vectors, charts, kinds


def winner_forecast(grid, indices, vectors, charts, held, independent=False):
    if independent:
        rows = [(-value, v, n) for v in indices for n, value in enumerate(grid[v])]
        negative, _, _ = min(rows)
        best = -negative
        winners = sorted([v, n] for val, v, n in rows if val - negative <= TOL)
        seen = [{charts[n][vectors[v][i]] for v, n in winners} for i in held]
        consensus = bytes(next(iter(s)) if len(s) == 1 else 255 for s in seen)
    else:
        best = max(max(grid[v]) for v in indices)
        winners = [[v, n] for v in sorted(indices) for n, value in enumerate(grid[v]) if best - value <= TOL]
        v0, n0 = winners[0]
        reference = vectors[v0].translate(charts[n0])
        consensus = bytearray(reference[i] for i in held)
        for v, n in winners[1:]:
            row = vectors[v].translate(charts[n])
            for j, i in enumerate(held):
                if consensus[j] != row[i]:
                    consensus[j] = 255
    return dict(best=best, winners=winners, consensus=consensus.hex())


def decision(packet, model, projector, independent=False, held=None):
    vectors, charts, grids = donor_grids(packet, model, projector, independent)
    if held is None:
        held = held_cells(packet['starts'])
    indices = {'intact': range(len(vectors)), 'representative': packet['representatives']}
    picks = {tag: {order: {menu: winner_forecast(grids[tag][order], indices[menu], vectors, charts,
                                                 held, independent)
                          for menu in MENUS} for order in ORDERS} for tag in CONDITIONS}
    return dict(grids=grids, picks=picks)


def audit_decision(packet, saved, model, projector, held=None):
    replay = decision(packet, model, projector, independent=True, held=held)
    comparisons = 0
    maximum = 0.0
    for tag, order in product(CONDITIONS, ORDERS):
        left, right = saved['grids'][tag][order], replay['grids'][tag][order]
        assert len(left) == len(right) == len(packet['vectors'])
        assert all(len(a) == len(b) == 120 for a, b in zip(left, right))
        maximum = max(maximum, max(abs(x - y) for a, b in zip(left, right) for x, y in zip(a, b)))
        comparisons += 120 * len(left)
        for menu in MENUS:
            a, b = saved['picks'][tag][order][menu], replay['picks'][tag][order][menu]
            assert a['winners'] == b['winners'] and a['consensus'] == b['consensus']
            assert abs(a['best'] - b['best']) < TOL
    assert maximum < TOL
    return dict(grid_comparisons=comparisons, maximum_score_error=maximum)


def grading(packet, answer, report, held=None):
    truth = bytes.fromhex(answer['truth'])
    vector = packet['vectors'].index(truth.hex()) if truth.hex() in packet['vectors'] else None
    _, charts = naming_menu(packet)
    chart, = (i for i, table in enumerate(charts)
              if all(table[s] == answer['ring']['lambda_'][s] for s in packet['sites']))
    gold = [vector, chart]
    if held is None:
        held = held_cells(packet['starts'])
    expected = bytes(answer['ring']['lambda_'][truth[i]] for i in held)
    result = {}
    for tag, order, menu in product(CONDITIONS, ORDERS, MENUS):
        arm = report['picks'][tag][order][menu]
        winners = arm['winners']
        calls = bytes.fromhex(arm['consensus'])
        assert len(calls) == len(expected)
        result.setdefault(tag, {}).setdefault(order, {})[menu] = dict(
            exact=int(winners == [gold]), truth_in_tie=int(gold in winners),
            vector=int(all(v == vector for v, _ in winners)), naming=int(all(n == chart for _, n in winners)),
            correct=sum(a == b for a, b in zip(calls, expected)), called=sum(a != 255 for a in calls),
            cells=len(held), winners=len(winners), winning_vector_indices=sorted({v for v, _ in winners}),
        )
    return result
