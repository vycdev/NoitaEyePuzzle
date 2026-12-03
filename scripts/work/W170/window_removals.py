"""Check whether deleting any one registered window erases a phase obstruction."""

import argparse
import json
import time

import chart_proofs as proof
import independent_origins as origins
import replay
import trial

CPU_CAP = 900


def retained_edge_indices(registrations, excluded):
    return set().union(*(ids for row, ids in registrations.items() if row != excluded))


def registration_control():
    pairs = ((('A', 0), ('B', 0)), (('A', 1), ('B', 4)))
    raw = {'A': [0, 3, 3], 'B': [0, 7, 0, 0, 0, 7]}
    edges = origins.reference_edges(pairs, raw, {'A': 0, 'B': 0})
    rows = {'clean': {0}, 'corrupt': {1}}
    kept = retained_edge_indices(rows, 'corrupt')
    single = {i: edge for i, edge in edges.items() if i in kept}
    assert proof.certify(single, free_offsets=True) is None
    assert proof.reference_kind(single, free_offsets=True) is None
    rows['second_registration'] = {1}
    kept = retained_edge_indices(rows, 'corrupt')
    overlapping = {i: edge for i, edge in edges.items() if i in kept}
    conflict = proof.certify(overlapping, free_offsets=True)
    assert conflict and proof.reference_kind(overlapping, free_offsets=True) == 'inconsistent'
    proof.verify(conflict, overlapping, free_offsets=True)
    return {'rescued_when_only_registration_is_removed': True,
            'conflict_when_second_registration_remains': conflict}


def registrations_for_group(group_pairs, atlas):
    index = {pair: j for j, pair in enumerate(group_pairs)}
    result = {}
    for id_, ((a, ta), (b, tb), count, _, _) in atlas.items():
        edges = [((a, ta+k), (b, tb+k)) for k in range(count)]
        if edges[0] in index:
            result[id_] = {index[pair] for pair in edges}
    assert set().union(*result.values()) == set(index.values())
    return result


def inspect_scope(raw, physical, group, block_catalogue, active, deadline):
    base, pairs, names = 30, group['edges'], group['names']
    remaining = [(1 << base) - 1] * base ** (len(names) - 1)
    reused, union_rows = [], []
    for j, (block, allowed) in enumerate(block_catalogue):
        if time.process_time() >= deadline:
            raise TimeoutError('Parent certificate reuse reached its CPU deadline')
        if not all(i in active for i, _ in block['certificate']['terms']):
            continue
        size = origins.cover_block(remaining, allowed, base)
        if size:
            union_rows.append({**block, 'newly_covered': size})
            reused.append({'parent_block_index': j, 'newly_covered': size})
    result = origins.census(pairs, raw, names, base, deadline, remaining=remaining, active=active,
                            first_survivor=True)
    new = result['blocks']
    replay_result = {**result, 'blocks': union_rows + new}
    blocked = origins.replay_coverage(replay_result, pairs, physical, names, base, active=active, deadline=deadline)
    if result['survivors']:
        grade = 'relaxed_survivor'
    elif result['unprocessed']:
        grade = 'capped'
    else:
        grade = 'all_certified'
    return ({'grade': grade, 'blocked': blocked, 'unprocessed': result['unprocessed'],
             'reused_blocks': len(reused), 'new_blocks': len(new)},
            {'reused': reused, 'new': new, 'surviving_phase_indices': result['survivors']})


def main(cpu_cap):
    started = time.perf_counter()
    control = registration_control()
    receipt_path = trial.RESULT / 'independent_origins.json'
    parent = json.loads(receipt_path.read_text(encoding='utf-8'))
    path = trial.ROOT / parent['proofs']['path']
    assert trial.file_pin(path) == parent['proofs']
    parent_detail = json.loads(path.read_text(encoding='utf-8'))
    atlas = trial.read_atlas()
    raw = trial.read_csv()
    physical = replay.physical_streams(trial.JSON, trial.NAMES, trial.triangles)
    assert raw == physical
    deadline = time.process_time() + cpu_cap
    summaries, details = [], []
    for group, coverage in zip(parent_detail, parent['groups']):
        if coverage['capped'] or coverage['surviving'] or coverage['unprocessed']:
            continue
        names = tuple(group['names'])
        pairs = tuple(tuple(tuple(cell) for cell in pair) for pair in group['edges'])
        group = {**group, 'names': names, 'edges': pairs}
        registrations = registrations_for_group(pairs, atlas)
        pins = origins.pin_tables(raw, pairs, 30)
        block_catalogue = []
        for block in group['blocks']:
            if time.process_time() >= deadline:
                break
            digits = block['phase_vector']
            allowed = origins.block_domains(pairs, pins, names, digits, block['certificate'], 30)
            block_catalogue.append((block, allowed))
        for id_ in registrations:
            if time.process_time() >= deadline:
                summaries.append({'group': names, 'removed': id_, 'grade': 'capped'})
                continue
            active = retained_edge_indices(registrations, id_)
            try:
                grade, evidence = inspect_scope(raw, physical, group, block_catalogue, active, deadline)
            except TimeoutError:
                grade = {'grade': 'capped'}
                evidence = {}
            summary = {'group': names, 'removed': id_, 'retained_edges': len(active), **grade}
            summaries.append(summary)
            details.append({'summary': summary, 'evidence': evidence})
            print(summary, flush=True)
    manifest = trial.write(trial.GENERATED / 'window_removal_proofs.json', details)
    trial.write(trial.RESULT / 'window_removals.json', {
        'command': f'python3 -B scripts/work/W170/window_removals.py --cpu-cap {cpu_cap}', 'control': control,
        'parent_proofs': parent['proofs'], 'cpu_cap': cpu_cap, 'scopes': summaries,
        'proofs': manifest, 'elapsed_seconds': time.perf_counter() - started,
    })


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu-cap', type=int, default=CPU_CAP)
    args = parser.parse_args()
    if not 0 < args.cpu_cap <= CPU_CAP:
        parser.error(f'--cpu-cap must be between 1 and {CPU_CAP}')
    main(args.cpu_cap)
