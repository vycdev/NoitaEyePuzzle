"""Supplement independent-origin qualification with six known one-cell obstructions."""

import json
import random
from itertools import combinations, product

import chart_proofs as proof
import free_pins
import independent_origins as origins
import replay
import trial


def main():
    rng = random.Random(origins.PLANT_SEED)
    atlas = trial.read_atlas()
    layout = free_pins.physical_edges(atlas)
    pairs = tuple(edge for edge, group in layout.items() if group == 0)
    _, _, first_length, _, _ = atlas['P01']
    groups = free_pins.components(pairs)
    component_of = {cell: i for i, group in enumerate(groups) for cell in group}
    lengths = json.loads((trial.RESULT / 'receipt.json').read_text(encoding='utf-8'))['lengths']
    names = ('E1', 'W1', 'E2')
    checked = []
    for _ in range(6):
        phases = {name: rng.randrange(5) for name in names}
        starts = {name: rng.randrange(83) for name in names}
        charts = [rng.sample(range(83), 83) for _ in range(2)]
        slots = {cell: replay.pin(cell[1], 0, 'zero', phases[cell[0]]) for edge in pairs for cell in edge}
        i, j = next((i, j) for i, j in combinations(range(first_length), 2)
                    if tuple(slots[cell] for cell in pairs[i]) == tuple(slots[cell] for cell in pairs[j])
                    and component_of[pairs[i][0]] != component_of[pairs[j][0]])
        ranks = {name: [rng.randrange(83) for _ in range(lengths[name])] for name in names}
        component_ranks = [rng.randrange(83) for _ in groups]
        slot = rng.randrange(83)
        for k in (i, j):
            name, t = pairs[k][0]
            component_ranks[component_of[(name, t)]] = (slot - t - starts[name]) % 83
        for cell, group in component_of.items():
            name, t = cell
            ranks[name][t] = component_ranks[group]
        raw = {name: [0] + [charts[replay.pin(t, 0, 'zero', phases[name])][(rank + t + starts[name]) % 83]
                           for t, rank in enumerate(row)] for name, row in ranks.items()}
        clean = origins.reference_edges(pairs, raw, phases)
        assert proof.reference_kind(clean, True) is None
        assert clean[i].source == clean[j].source and clean[i].target == clean[j].target
        b, t = pairs[j][1]
        raw[b][t + 1] = (raw[b][t + 1] + 1) % 83
        damaged = origins.reference_edges(pairs, raw, phases)
        selected = {k: damaged[k] for k in (i, j)}
        witness = proof.certify(selected, True)
        assert witness and witness['kind'] == proof.reference_kind(selected, True) == 'tie'
        proof.verify(witness, selected, True)
        census = origins.census(pairs, raw, names, base=5, deadline=float('inf'))
        blocked = origins.replay_coverage(census, pairs, raw, names, base=5)
        direct_survivors = []
        for digits in product(range(5), repeat=3):
            edges = origins.reference_edges(pairs, raw, dict(zip(names, digits)))
            if proof.reference_kind(edges, True) is None:
                direct_survivors.append(origins.phase_index(digits, 5))
        assert census['survivors'] == direct_survivors
        phase = origins.phase_index([phases[name] for name in names], 5)
        assert phase not in direct_survivors
        checked.append({'blocked': blocked, 'known_phase_blocked': True,
                        'mutated_cell': (b, t), 'witness': witness})
    receipt = {'command': 'python3 -B scripts/work/W170/origin_corruption_controls.py',
               'seed': origins.PLANT_SEED, 'phases_per_control': 125, 'controls': checked}
    trial.write(trial.RESULT / 'origin_corruption_controls.json', receipt)
    print([x['blocked'] for x in checked])


if __name__ == '__main__':
    main()
