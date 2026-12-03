"""Test the 60 Cessation phase laws with arbitrary unnamed chart pairs."""

import random
import time
from collections import Counter
from itertools import combinations, permutations, product

import chart_proofs as proof
import free_pins
import replay
import trial

MODULUS = 83
CONTROL_SEED = 20261603170
PHASES = tuple(product(('zero', 'frame'), range(30)))


def local_edges(rows):
    layout = free_pins.physical_edges(rows)
    ids = {pair: j for j, pair in enumerate(layout)}
    by_scope = {
        id_: [ids[((a, ta + k), (b, tb + k))] for k in range(count)]
        for id_, ((a, ta), (b, tb), count, _, _) in rows.items()
    }
    by_scope.update({f'group{i+1}': [ids[pair] for pair, group in layout.items() if group == i]
                     for i in range(2)})
    by_scope['pooled'] = list(ids.values())
    return tuple(ids), by_scope


def build_edges(pairs, bodies, frames, phase_law):
    origin, phase = phase_law
    edges = {}
    for j, (a, b) in enumerate(pairs):
        cells = []
        for name, t in (a, b):
            base = (frames[name] % 30) if origin == 'frame' else 0
            bit = trial.PINS[(t + base + phase) % 30]
            cells.append((bit, bodies[name][t]))
        edges[j] = proof.Edge(a, b, *cells)
    return edges


def rebuild_edges(pairs, raw, phase_law):
    """Rebuild endpoints from raw-index coordinates and the separate pin routine."""
    origin, phase = phase_law
    rebuilt = {}
    for j, (a, b) in enumerate(pairs):
        left_name, left_t = a
        right_name, right_t = b
        left, right = raw[left_name], raw[right_name]
        pin_a = replay.pin(left_t, left[0], origin, phase)
        pin_b = replay.pin(right_t, right[0], origin, phase)
        rebuilt[j] = proof.Edge(a, b, (pin_a, left[left_t + 1]), (pin_b, right[right_t + 1]))
    return rebuilt


def checked_result(edges, independent, free_offsets, modulus=MODULUS):
    witness = proof.certify(edges, free_offsets, modulus)
    grade = witness['kind'] if witness else None
    assert grade == proof.reference_kind(independent, free_offsets, modulus)
    if witness:
        proof.verify(witness, independent, free_offsets, modulus)
    return witness


def greedy_pack(edges, independent, free_offsets, first, cell_disjoint):
    active = edges.copy()
    witness = first
    packed = []
    claimed_cells, claimed_edges = set(), set()
    while witness:
        proof.verify(witness, independent, free_offsets)
        support = {j for j, _ in witness['terms']}
        cells = {cell for j in support for cell in (independent[j].left, independent[j].right)}
        assert not (claimed_cells & cells if cell_disjoint else claimed_edges & support)
        claimed_cells.update(cells)
        claimed_edges.update(support)
        packed.append(witness)
        if cell_disjoint:
            active = {j: edge for j, edge in active.items() if edge.left not in cells and edge.right not in cells}
        else:
            for j in support:
                del active[j]
        witness = proof.certify(active, free_offsets)
    return packed


def brute_feasible(edges, free_offsets, modulus):
    names = sorted({cell[0] for edge in edges.values() for cell in (edge.left, edge.right)})
    by_name = {name: i for i, name in enumerate(names)}
    rows = [(edge.source, edge.target, by_name[edge.left[0]], by_name[edge.right[0]], edge.delta)
            for edge in edges.values()]
    charts = tuple(permutations(range(modulus)))
    offsets = [(0,) + h for h in product(range(modulus), repeat=len(names) - 1)] if free_offsets else [(0,) * len(names)]
    for chart0, chart1 in product(charts, repeat=2):
        chart = (chart0, chart1)
        deltas = [chart[pb][y] - chart[pa][x] - delta for (pa, x), (pb, y), _, _, delta in rows]
        for offset in offsets:
            if all((d - offset[b] + offset[a]) % modulus == 0 for d, (_, _, a, b, _) in zip(deltas, rows)):
                return True
    return False


def hand_controls():
    contradiction = {0: proof.Edge(('A', 1), ('A', 2), (0, 0), (0, 0))}
    tie = {0: proof.Edge(('A', 1), ('B', 2), (0, 0), (1, 4)),
           1: proof.Edge(('A', 3), ('B', 4), (0, 0), (1, 7))}
    rescue = {0: proof.Edge(('A', 1), ('B', 2), (0, 0), (0, 0))}
    result = []
    for title, edges, expected in (
        ('one-edge cycle', contradiction, ('inconsistent', 'inconsistent')),
        ('two-edge tie', tie, ('tie', 'tie')),
        ('offset rescue', rescue, ('inconsistent', None)),
    ):
        witnesses = [checked_result(edges, edges, arm) for arm in (False, True)]
        assert tuple(witness['kind'] if witness else None for witness in witnesses) == expected
        result.append({'case': title, 'witnesses': witnesses})
    return result


def tiny_controls(rng):
    cells = tuple(product('ABC', range(4)))
    candidate_edges = list(combinations(cells, 2))
    results = []
    for modulus, free_offsets, planted in product((3, 5), (False, True), (False, True)):
        for _ in range(8):
            bits = {cell: rng.randrange(2) for cell in cells}
            offsets = {name: (rng.randrange(modulus) if free_offsets else 0) for name in 'ABC'}
            if planted:
                charts = [rng.sample(range(modulus), modulus) for _ in range(2)]
                ranks = {cell: rng.randrange(modulus) for cell in cells}
                glyphs = {cell: charts[bits[cell]][(ranks[cell] + cell[1] + offsets[cell[0]]) % modulus]
                          for cell in cells}
                candidates = [pair for pair in candidate_edges if ranks[pair[0]] == ranks[pair[1]]]
            else:
                glyphs = {cell: rng.randrange(modulus) for cell in cells}
                candidates = candidate_edges
            pairs = rng.sample(candidates, min(len(candidates), rng.randrange(3, 11)))
            edges = {i: proof.Edge(a, b, (bits[a], glyphs[a]), (bits[b], glyphs[b]))
                     for i, (a, b) in enumerate(pairs)}
            witness = checked_result(edges, edges, free_offsets, modulus)
            feasible = brute_feasible(edges, free_offsets, modulus)
            assert not (feasible and witness)
            assert not planted or feasible
            results.append({'size': modulus, 'free_offsets': free_offsets, 'planted': planted,
                            'edges': len(edges), 'exactly_feasible': feasible,
                            'certified_conflict': witness['kind'] if witness else None})
    return results


def full_controls(rng, pairs, lengths, frames, groups):
    results = []
    for origin in ('zero', 'frame'):
        for i in range(8):
            free_offsets = i >= 4
            phase = (7 * i) % 30
            phase_law = (origin, phase)
            step = 1 + (13 * i) % 82
            ranks = {name: [rng.randrange(83) for _ in range(length)] for name, length in lengths.items()}
            for component in groups:
                rank = rng.randrange(83)
                for name, t in component:
                    ranks[name][t] = rank
            charts = [rng.sample(range(83), 83) for _ in range(2)]
            offsets = {name: (rng.randrange(83) if free_offsets else 0) for name in lengths}
            packet = {
                name: [charts[replay.pin(t, frames[name], origin, phase)][(rank + step*t + offsets[name]) % 83]
                       for t, rank in enumerate(row)]
                for name, row in ranks.items()
            }
            staged_raw = {name: [frames[name]] + row for name, row in packet.items()}
            edges = build_edges(pairs, packet, frames, phase_law)
            independent = rebuild_edges(pairs, staged_raw, phase_law)
            assert edges == independent
            assert checked_result(edges, independent, free_offsets) is None
            results.append({'origin': origin, 'phase': phase, 'step': step, 'free_offsets': free_offsets})
    return results


def phase_census(raw, bodies, frames, pairs, scopes):
    outcomes = []
    for phase_law in PHASES:
        edges = build_edges(pairs, bodies, frames, phase_law)
        independent = rebuild_edges(pairs, raw, phase_law)
        assert edges == independent
        for free_offsets in (False, True):
            by_scope = {}
            for scope, ids in scopes.items():
                selection = {j: edges[j] for j in ids}
                check = {j: independent[j] for j in ids}
                by_scope[scope] = checked_result(selection, check, free_offsets)
            pooled = by_scope['pooled']
            packs = {
                'edge_disjoint': greedy_pack(edges, independent, free_offsets, pooled, False),
                'cell_disjoint': greedy_pack(edges, independent, free_offsets, pooled, True),
            }
            outcomes.append({'phase_law': phase_law, 'free_offsets': free_offsets, 'scopes': by_scope, **packs})
    return outcomes


def main():
    started = time.perf_counter()
    rng = random.Random(CONTROL_SEED)
    hand = hand_controls()
    tiny = tiny_controls(rng)
    rows = trial.read_atlas()
    pairs, scopes = local_edges(rows)
    groups = free_pins.components(pairs)
    csv_raw = trial.read_csv()
    frames = {name: body[0] for name, body in csv_raw.items()}
    bodies = {name: body[1:] for name, body in csv_raw.items()}
    lengths = {name: len(row) for name, row in bodies.items()}
    controls = full_controls(rng, pairs, lengths, frames, groups)
    raw = replay.physical_streams(trial.JSON, trial.NAMES, trial.triangles)
    assert raw == csv_raw
    results = phase_census(raw, bodies, frames, pairs, scopes)
    work_summary = []
    for free in (False, True):
        arm = [row for row in results if row['free_offsets'] == free]
        work_summary.append({
            'free_offsets': free,
            'pooled_survivors': sum(row['scopes']['pooled'] is None for row in arm),
            'scopes_rejected': {scope: sum(row['scopes'][scope] is not None for row in arm) for scope in scopes},
            'pooled_kind': dict(Counter(row['scopes']['pooled']['kind'] if row['scopes']['pooled'] else 'survives'
                                        for row in arm)),
            'edge_disjoint_min_max': [min(len(row['edge_disjoint']) for row in arm),
                                      max(len(row['edge_disjoint']) for row in arm)],
            'cell_disjoint_min_max': [min(len(row['cell_disjoint']) for row in arm),
                                      max(len(row['cell_disjoint']) for row in arm)],
        })
    detail = trial.write(trial.GENERATED / 'arbitrary_chart_proofs.json', {'edges': pairs, 'results': results})
    receipt = {'command': 'python3 -B scripts/work/W170/chart_copies.py', 'control_seed': CONTROL_SEED,
               'hand_controls': hand, 'tiny_controls': tiny, 'full_controls': controls,
               'arms': work_summary, 'proofs': detail, 'elapsed_seconds': time.perf_counter() - started}
    trial.write(trial.RESULT / 'chart_copies.json', receipt)
    print({'arms': work_summary, 'elapsed_seconds': receipt['elapsed_seconds']})


if __name__ == '__main__':
    main()
