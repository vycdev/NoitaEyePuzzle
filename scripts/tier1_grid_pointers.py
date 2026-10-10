"""A41: literal eye arrows make a functional graph on the staggered grid."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import time

from tier1_voxel import upper_ranks

MESSAGE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'


def prepare(messages):
    prepared = []
    for name, message in messages.items():
        full = {(g['row'], g['col']): g for g in message['glyphs']}
        kept = []
        for trigram in message['trigrams'][16:]:
            for slot, rc in enumerate(trigram['coordinates']):
                g = full[tuple(rc)]
                kept.append((g['row'], g['col'], g['x2'], trigram['value'], slot))
        index = {(r, c): i for i, (r, c, _, _, _) in enumerate(kept)}
        by_row = {}
        for g in message['glyphs']:
            by_row.setdefault(g['row'], []).append(g)
        neighbors = []
        for tie in ['left', 'right']:
            table = []
            for r, c, x2, _, _ in kept:
                choices = {}
                for orientation, target_row in [(1, r-1), (3, r+1)]:
                    row = by_row.get(target_row, [])
                    # First choose a geometrical neighbour in the full grid.
                    # A deleted header target exits; never jump over missing cells.
                    if row:
                        nearest = min(abs(g['x2']-x2) for g in row)
                        candidates = [g for g in row if abs(g['x2']-x2) == nearest]
                        g = min(candidates, key=lambda a: a['x2']) if tie == 'left' else max(candidates, key=lambda a: a['x2'])
                        choices[orientation] = index.get((g['row'], g['col']), -1) if nearest <= 1 else -1
                    else:
                        choices[orientation] = -1
                choices[2] = index.get((r, c+1), -1)
                choices[4] = index.get((r, c-1), -1)
                table.append([None, choices[1], choices[2], choices[3], choices[4]])
            neighbors.append(table)
        prepared.append((name, kept, neighbors))
    return prepared


def functional_graph(next_nodes):
    """Return fate and number of distinct cells visited before stopping/repeating."""
    n = len(next_nodes)
    fates, lengths = [None]*n, [0]*n
    cycle_lengths = []
    for start in range(n):
        if fates[start] is not None:
            continue
        path, positions, current = [], {}, start
        while current >= 0 and fates[current] is None and current not in positions:
            positions[current] = len(path)
            path.append(current)
            current = next_nodes[current]
        if current in positions:
            cycle_start = positions[current]
            cycle = path[cycle_start:]
            cycle_size = len(cycle)
            cycle_lengths.append(cycle_size)
            for node in cycle:
                fates[node], lengths[node] = ('cycle', cycle_size), cycle_size
            path = path[:cycle_start]
            fate, length = ('cycle', cycle_size), cycle_size
        elif current >= 0:
            fate, length = fates[current], lengths[current]
        else:
            fate, length = ('centre' if current == -2 else 'exit', 0), 0
        for node in reversed(path):
            length += 1
            fates[node], lengths[node] = fate, length
    return fates, lengths, cycle_lengths


def score(prepared, relabel, details=False):
    best = {}
    for reflection in [False, True]:
        for rotation in range(4):
            direction_map = [0] + [1+(((-k if reflection else k)+rotation) % 4) for k in range(4)]
            for tie_index, tie in enumerate(['left', 'right']):
                totals = dict(centre_basins=0, nontrivial_cycle_basins=0, path_lengths=0, cells=0)
                bodies = []
                for name, kept, neighbors in prepared:
                    next_nodes = []
                    for j, (_, _, _, value, slot) in enumerate(kept):
                        v = relabel[value]
                        digit = [v//25, (v//5)%5, v%5][slot]
                        orientation = direction_map[digit]
                        next_nodes.append(-2 if orientation == 0 else neighbors[tie_index][j][orientation])
                    fates, lengths, cycles = functional_graph(next_nodes)
                    centres = sum(f[0] == 'centre' for f in fates)
                    nontrivial = sum(f[0] == 'cycle' and f[1] >= 3 for f in fates)
                    totals['centre_basins'] += centres
                    totals['nontrivial_cycle_basins'] += nontrivial
                    totals['path_lengths'] += sum(lengths)
                    totals['cells'] += len(kept)
                    if details:
                        bodies.append(dict(name=name, cells=len(kept), centre_basins=centres,
                                           nontrivial_cycle_basins=nontrivial, cycle_lengths=sorted(cycles),
                                           max_distinct_path=max(lengths), sum_distinct_path=sum(lengths)))
                values = {'centre_basin_fraction': totals['centre_basins']/totals['cells'],
                          'nontrivial_cycle_basin_fraction': totals['nontrivial_cycle_basins']/totals['cells'],
                          'mean_distinct_path_length': totals['path_lengths']/totals['cells']}
                for metric, value in values.items():
                    if metric not in best or value > best[metric]['value']:
                        best[metric] = dict(value=value, reflection=reflection, rotation_quarters=rotation,
                                            vertical_tie=tie, direction_map=direction_map, totals=totals)
                        if details:
                            best[metric]['bodies'] = bodies
    return best


def self_checks():
    f, lengths, cycles = functional_graph([1, 2, -2, 4, 3, -1])
    assert [a[0] for a in f] == ['centre']*3 + ['cycle']*2 + ['exit']
    assert lengths == [3, 2, 1, 2, 2, 1] and cycles == [2]
    f, lengths, cycles = functional_graph([1, 2, 1, 0])
    assert lengths == [3, 2, 2, 4] and cycles == [2]
    f, lengths, cycles = functional_graph([0])
    assert lengths == [1] and cycles == [1]
    return 'Three centre/exit/cycle fixtures passed; lengths include each start cell.'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=202610100041)
    args = ap.parse_args()
    start = time.monotonic()
    checks = self_checks()
    root = Path(__file__).resolve().parents[1]
    source = root/'data/derived/messages.json'
    data = source.read_bytes()
    assert hashlib.sha256(data).hexdigest() == MESSAGE_SHA
    prepared = prepare(json.loads(data)['messages'])
    assert sum(len(body[1]) for body in prepared) == 2676
    actual = score(prepared, list(range(83)), details=True)
    rows = [{name: record['value'] for name, record in actual.items()}]
    rng = random.Random(args.seed)
    for i in range(args.nulls):
        labels = list(range(83)); rng.shuffle(labels)
        rows.append({name: record['value'] for name, record in score(prepared, labels).items()})
    ranks = {name: upper_ranks(rows, name) for name in rows[0]}
    minimum = [min(col[i] for col in ranks.values()) for i in range(len(rows))]
    exceed = sum(r <= minimum[0] for r in minimum[1:])
    p = (1+exceed)/len(rows)
    output = root/'results/tier1_grid_pointers_20261010'
    output.mkdir(parents=True, exist_ok=True)
    generated = output/'generated'; generated.mkdir(exist_ok=True)
    bulk = generated/'NULL.json'
    bulk.write_text(json.dumps(rows, indent=2)+'\n', encoding='utf8', newline='\n')
    result = dict(idea='A41', tier=1, date='2026-10-10', status='SIGNAL' if p <= .01 else 'NOTHING',
                  hypothesis='Eye directions are pointers to neighboring cells, centre is a sink.',
                  expected='Unusually large centre basins, nontrivial cycles or long distinct paths.',
                  duplicate_check='Exact arrow-grid/pointer-maze/functional-graph terms absent from named IDEAS/map; turtle drawing and voxel walks do not link fixed cells.',
                  observed=actual, retained_cells=2676, menu='8 D4 direction symmetries x2 vertical nearest-neighbour tie policies x3 fixed graph metrics.',
                  framing='Actual row/col/x2 coordinates; first16 canonical trigrams deleted per message. No wrap, free starts or jumps over header cells.',
                  individual_tails={name: ranks[name][0]/len(rows) for name in ranks},
                  null=dict(trials=args.nulls, seed=args.seed, exceedances=exceed, add_one_p=p,
                            policy='One common uniform 0..82 label permutation; reconstruct all physical slots, preserving equality, no adjacent repeats, header trimming and geometry.',
                            menu_rule='Each metric maximized over16 settings; symmetric upper-tail ranks over observed+nulls, then calibrate the minimum rank across3 metrics.'),
                  implementation_checks=checks,
                  limits=['Vertical direction has a geometric nearest-neighbour tie because rows are staggered; both fixed policies enter the menu.',
                          'Centres are sinks, not self-loop cycles; leaving the full grid or entering a deleted header cell exits.',
                          'No authored instruction establishes pointer semantics, and this is not a path decoder or exclusion of spatial encodings.',
                          'All nine inputs were exposed; no held-out prediction or independent review.'],
                  elapsed_seconds=time.monotonic()-start,
                  generated=dict(path=str(bulk.relative_to(root)), bytes=bulk.stat().st_size, sha256=hashlib.sha256(bulk.read_bytes()).hexdigest()),
                  regenerate=f'python scripts/tier1_grid_pointers.py --nulls {args.nulls} --seed {args.seed}')
    (output/'RESULT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    manifest=dict(idea='A41', inputs=[dict(path='data/derived/messages.json', bytes=len(data), sha256=MESSAGE_SHA)],
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  owned_paths=['scripts/tier1_grid_pointers.py','results/tier1_grid_pointers_20261010/**'],
                  dependencies='Python3 standard library; tier1_voxel.upper_ranks definition only, guarded main not executed.',
                  generated=result['generated'], regenerate=result['regenerate'])
    (output/'INPUTS.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf8', newline='\n')
    print(json.dumps(dict(idea='A41', status=result['status'], observed=rows[0], individual_tails=result['individual_tails'], p=p, seconds=result['elapsed_seconds'])))


if __name__ == '__main__':
    main()
