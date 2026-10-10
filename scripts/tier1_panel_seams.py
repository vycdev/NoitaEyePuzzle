"""A83 Tier1: two literal panel layouts, new seam edges and vector covariance.

python scripts/tier1_panel_seams.py --nulls 199 --seed 202610100083
No source-authored adjacency is claimed. All holes and missing panels are unknown.
"""
import argparse
import ast
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import time

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_panel_seams_20261010'
INPUT_NAMES = ('AGENTS.md', 'notes/IDEAS.md', 'data/research-map.json',
               'data/derived/messages.json', 'scripts/tier1_mirrored_sheets.py',
               'results/tier1_mirrored_sheets_20261010/INPUTS.json',
               'results/tier1_mirrored_sheets_20261010/RESULT.json')
VECTORS = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))
LAYOUTS = (('W/E', ('west', 'east')), ('E/W', ('east', 'west')))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    normalized = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': sha(normalized)}


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def guarded_helpers():
    path = ROOT / 'scripts/tier1_mirrored_sheets.py'
    source = path.read_text('utf-8-sig')
    names = ('digits', 'reconstruct', 'verify_values')
    selected = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert sorted(n.name for n in selected) == sorted(names)
    assert all(not n.decorator_list for n in selected)
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for f in selected for n in ast.walk(f))
    namespace = {}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    info = {'path': str(path.resolve()), 'functions': {
        n.name: sha(ast.get_source_segment(source, n).replace('\r\n', '\n').replace('\r', '\n').encode('utf-8'))
        for n in selected}, 'scope': 'Only three pure FunctionDefs; no module imports/main or source/game execution.'}
    return namespace, info


def panel_geometry(messages, columns, header_trigrams=16, box_width=39):
    """Read only row lengths and trigram coordinates, not actual glyph values."""
    geometry, blocked = {}, {}
    for name, message in messages.items():
        lengths = tuple(map(len, message['rows']))
        assert lengths and all(0 <= length <= box_width for length in lengths)
        seen, mask = set(), set()
        for ordinal, trigram in enumerate(message['trigrams']):
            assert len(trigram['coordinates']) == 3
            for r, c in trigram['coordinates']:
                assert 0 <= r < len(lengths) and 0 <= c < lengths[r] and (r, c) not in seen
                seen.add((r, c))
                if ordinal < header_trigrams:
                    mask.add((r, c))
        assert len(seen) == sum(lengths)
        geometry[name] = lengths
        blocked[name] = mask
    assert set(messages) == {f'{side}{i}' for i in range(1, 5) for side in ('east', 'west')} | {'east5'}
    grid, placements, y_offset = {}, {}, 0
    for slot in range(1, 6):
        present = [f'{side}{slot}' for side in columns if f'{side}{slot}' in messages]
        height = max(len(geometry[name]) for name in present)
        for column, side in enumerate(columns):
            name = f'{side}{slot}'
            origin_x2 = 2 * box_width * column
            if name not in messages:
                placements[name] = {'available': False, 'slot': slot, 'column': column,
                                    'origin_x2_y': [origin_x2, y_offset], 'box_height': height,
                                    'known_body_cells': 0}
                continue
            lengths = geometry[name]
            count = 0
            for r, length in enumerate(lengths):
                for c in range(length):
                    if (r, c) in blocked[name]:
                        continue
                    xy = (origin_x2 + 2 * c + r % 2, y_offset + r)
                    assert xy not in grid
                    grid[xy] = (name, r, c, column, slot)
                    count += 1
            placements[name] = {'available': True, 'slot': slot, 'column': column,
                                'origin_x2_y': [origin_x2, y_offset], 'box_height': height,
                                'actual_height': len(lengths), 'physical_row_lengths': list(lengths),
                                'masked_header_cells': len(blocked[name]), 'known_body_cells': count}
        y_offset += height
    return grid, placements


def seam_templates(columns):
    seams = {}
    for slot in range(1, 6):
        label = f'H{slot}'
        pair = f'{columns[0]}{slot}->{columns[1]}{slot}'
        seams[label] = {'kind': 'horizontal', 'pair_rows': [slot], 'contacts': 0,
                        'message_pair_contacts': {pair: 0}}
    for slot in range(1, 5):
        label = f'V{slot}-{slot + 1}'
        pairs = {f'{a}{slot}->{b}{slot + 1}': 0 for a in columns for b in columns}
        seams[label] = {'kind': 'vertical', 'pair_rows': [slot, slot + 1], 'contacts': 0,
                        'message_pair_contacts': pairs}
    return seams


def seam_edges(grid, columns):
    edges, seen, seams = [], set(), seam_templates(columns)
    for xy, u in sorted(grid.items(), key=lambda item: (item[0][1], item[0][0])):
        x2, y = xy
        candidates = (((x2 + 2, y), 'horizontal'), ((x2 - 1, y + 1), 'vertical'), ((x2 + 1, y + 1), 'vertical'))
        for next_xy, kind in candidates:
            if next_xy not in grid:
                continue
            v = grid[next_xy]
            if u[0] == v[0]:
                continue
            if kind == 'horizontal':
                if u[3] == v[3]:
                    continue
                assert u[4] == v[4]
                seam = f'H{u[4]}'
            else:
                if u[4] == v[4]:
                    continue
                assert v[4] == u[4] + 1
                seam = f'V{u[4]}-{v[4]}'
            key = frozenset((xy, next_xy))
            assert key not in seen
            seen.add(key)
            edges.append((u[:3], v[:3], seam))
            seams[seam]['contacts'] += 1
            seams[seam]['message_pair_contacts'][u[0] + '->' + v[0]] += 1
    incidence = Counter(name for u, v, _ in edges for name, _, _ in (u, v))
    description = {'contacts': len(edges), 'seams': seams,
                   'message_incident_contacts': {f'{side}{i}': incidence[f'{side}{i}'] for i in range(1, 6) for side in columns},
                   'unique_unordered_edges': len(seen),
                   'edge_ownership_sha256': sha(json.dumps(edges, separators=(',', ':')).encode('utf-8'))}
    assert sum(s['contacts'] for s in seams.values()) == len(edges)
    assert sum(incidence.values()) == 2 * len(edges)
    return edges, description


def covariance(pairs):
    n, dot, ux, uy, vx, vy = 0, 0, 0, 0, 0, 0
    for a, b in pairs:
        n += 1
        dot += a[0] * b[0] + a[1] * b[1]
        ux += a[0]; uy += a[1]; vx += b[0]; vy += b[1]
    if not n:
        return None, {'contacts': 0, 'raw_mean_dot': None, 'covariance': None, 'empty_domain': True}
    score = Fraction(n * dot - ux * vx - uy * vy, n * n)
    return score, {'contacts': n, 'dot_sum': dot, 'u_vector_sum': [ux, uy], 'v_vector_sum': [vx, vy],
                   'raw_mean_dot': dot / n, 'mean_u': [ux / n, uy / n], 'mean_v': [vx / n, vy / n],
                   'mean_u_dot_mean_v': (ux * vx + uy * vy) / (n * n),
                   'covariance': float(score), 'exact_fraction': [score.numerator, score.denominator],
                   'empty_domain': False}


def score_layout(messages, edges, details=False):
    pairs = [(VECTORS[messages[u[0]]['rows'][u[1]][u[2]]], VECTORS[messages[v[0]]['rows'][v[1]][v[2]]]) for u, v, _ in edges]
    score, result = covariance(pairs)
    if details:
        result['per_seam'] = {seam: covariance(pair for pair, edge in zip(pairs, edges) if edge[2] == seam)[1]
                              for seam in [f'H{i}' for i in range(1, 6)] + [f'V{i}-{i + 1}' for i in range(1, 5)]}
    return score, result


def evaluate(messages, plans, details=False):
    scores, results = {}, {}
    for name, edges in plans.items():
        scores[name], results[name] = score_layout(messages, edges, details)
    if any(score is None for score in scores.values()):
        return None, {'layouts': results, 'maximum_covariance': None, 'empty_layout': True}
    maximum = max(scores.values())
    return maximum, {'layouts': results, 'maximum_covariance': float(maximum),
                     'exact_fraction': [maximum.numerator, maximum.denominator],
                     'maximizing_layouts': [name for name, value in scores.items() if value == maximum], 'empty_layout': False}


def synthetic_message(rows, digits):
    coords = [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
    assert len(coords) % 3 == 0
    trigrams, values = [], []
    for j in range(0, len(coords), 3):
        group = coords[j:j + 3]
        ds = [rows[r][c] for r, c in group]
        value = ds[0] * 25 + ds[1] * 5 + ds[2]
        trigrams.append({'coordinates': group, 'digits': ds, 'value': value, 'index': j // 3})
        values.append(value)
    return {'rows': rows, 'values': values, 'trigrams': trigrams}


def fixture_checks(helpers):
    digits, reconstruct = helpers['digits'], helpers['reconstruct']
    names = [f'{side}{i}' for i in range(1, 5) for side in ('east', 'west')] + ['east5']
    messages = {name: synthetic_message([[0, 1, 2], [3, 4, 0]], digits) for name in names}
    layout_counts = {}
    for label, columns in LAYOUTS:
        grid, placements = panel_geometry(messages, columns, 0, 3)
        edges, description = seam_edges(grid, columns)
        assert placements['west5']['available'] is False and all(ref[0] != 'west5' for ref in grid.values())
        assert all(description['seams'][f'H{i}']['contacts'] == 2 for i in range(1, 5))
        assert description['seams']['H5']['contacts'] == 0
        assert all(description['seams'][f'V{i}-{i + 1}']['contacts'] == 11 for i in range(1, 4))
        assert description['seams']['V4-5']['contacts'] == (6 if label == 'W/E' else 5)
        oracle = set()
        points = list(grid.items())
        for k, (a, u) in enumerate(points):
            for b, v in points[k + 1:]:
                if u[0] == v[0]:
                    continue
                horizontal = a[1] == b[1] and abs(a[0] - b[0]) == 2 and u[3] != v[3]
                vertical = abs(a[1] - b[1]) == 1 and abs(a[0] - b[0]) == 1 and u[4] != v[4]
                if horizontal or vertical:
                    oracle.add(frozenset((u[:3], v[:3])))
        assert oracle == {frozenset((u, v)) for u, v, _ in edges}
        assert len(oracle) == len(edges)
        layout_counts[label] = len(edges)
        masked, _ = panel_geometry(messages, columns, 1, 3)
        masked_edges, masked_info = seam_edges(masked, columns)
        assert all(ref[1] == 1 for ref in masked.values())
        assert len(masked_edges) == 4 and all(s['contacts'] == 0 for s in masked_info['seams'].values() if s['kind'] == 'vertical')
        ragged = {**messages, 'west2': synthetic_message([[0, 1], [2]], digits)}
        ragged_grid, _ = panel_geometry(ragged, columns, 0, 3)
        ragged_edges, _ = seam_edges(ragged_grid, columns)
        assert len(ragged_edges) < len(edges) and len(ragged_grid) == len(grid) - 3
        assert all(u[0] != v[0] for u, v, _ in ragged_edges)
    assert covariance([])[0] is None
    assert covariance([(VECTORS[1], VECTORS[1]), (VECTORS[3], VECTORS[3])])[0] == 1
    assert covariance([(VECTORS[1], VECTORS[3]), (VECTORS[3], VECTORS[1])])[0] == -1
    assert covariance([(VECTORS[1], VECTORS[1]), (VECTORS[1], VECTORS[2]), (VECTORS[1], VECTORS[4])])[0] == 0
    assert covariance([(VECTORS[1], VECTORS[1]), (VECTORS[1], VECTORS[2]), (VECTORS[2], VECTORS[2])])[0] == Fraction(2, 9)
    assert VECTORS[0] == (0, 0)
    null_messages = {}
    for k, name in enumerate(names):
        labels = [1, 2, 3 + k, 20 + k, 40 + k, 60 + k]
        flat = [d for value in labels for d in digits(value)]
        null_messages[name] = synthetic_message([flat[:9], flat[9:]], digits)
    rng = random.Random(83001)
    base_plans = {label: seam_edges(panel_geometry(null_messages, columns, 1, 39)[0], columns)[0] for label, columns in LAYOUTS}
    for _ in range(20):
        permutation = list(range(83)); rng.shuffle(permutation)
        control = reconstruct(null_messages, permutation)
        for name in names:
            assert [len(row) for row in control[name]['rows']] == [9, 9]
            assert control[name]['values'][:2] == [permutation[1], permutation[2]]
            assert all(a != b for a, b in zip(control[name]['values'], control[name]['values'][1:]))
            for t, value in zip(control[name]['trigrams'], control[name]['values']):
                assert tuple(control[name]['rows'][r][c] for r, c in t['coordinates']) == digits(value)
        for label, columns in LAYOUTS:
            assert seam_edges(panel_geometry(control, columns, 1, 39)[0], columns)[0] == base_plans[label]
    return {'synthetic_two_layout_contacts': layout_counts, 'header_masked_contacts_each_layout': 4,
            'independent_all_coordinate_pairs_seam_oracle': True, 'ragged_and_absent_W5_no_padding': True,
            'seam_only_unique_edges_and_orientation': True, 'covariance_oracles': ['+1', '-1', 'constant_endpoint0', '+2/9', 'emptyUNKNOWN'],
            'common83_permutation_synthetic_all9_cases': 20, 'performed_before_Eye_values': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=202610100083)
    args = parser.parse_args()
    assert args.nulls == 199 and args.seed == 202610100083
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    helpers, helper_info = guarded_helpers()
    checks = fixture_checks(helpers)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    messages = packet['messages']
    plans, descriptions = {}, {}
    for label, columns in LAYOUTS:
        grid, placements = panel_geometry(messages, columns)
        plans[label], domain = seam_edges(grid, columns)
        descriptions[label] = {**domain, 'placements': placements, 'known_body_cells': len(grid)}
    print(json.dumps({'fixtures': checks, 'geometry_contacts': {label: len(edges) for label, edges in plans.items()},
                      'geometry_seam_counts': {label: {key: s['contacts'] for key, s in d['seams'].items()} for label, d in descriptions.items()}}), flush=True)
    protocol = {
        'layouts': [{'name': label, 'columns_left_to_right': list(columns)} for label, columns in LAYOUTS],
        'body_header_trigrams_removed': 16, 'box_width_raw_cells': 39, 'x2_column_offsets': [0, 78],
        'panel_rows': 'Pairs1..4 in original order, height=max(actualEheight,actualWheight); cumulative y offsets. Slot5 height=actualE5height; W5 absent.',
        'coordinates': 'x2=column_offset+2*c+(local_raw_row%2), y=cumulative_pair_height+local_raw_row; preserve native panel stagger. No staggering reset fitting.',
        'masks': 'First16 canonical trigram ownership coordinates removed on each actual panel. Ragged cells, masks, short-panel height padding and W5 never enter the known grid.',
        'horizontal': 'Exact known neighbors dy=0,dx2=+2 across columns, left->right.',
        'vertical': 'Exact known neighbors dy=+1,abs(dx2)=1 across successive pair rows, above->below; diagonal cross-column corner contacts count if both actual cells exist.',
        'edge_rules': 'Exclude every within-panel contact, no leap across gaps, no duplicate unordered edges. All nine declared seams including zero-contact ones are reported.',
        'vectors_centre_up_right_down_left': [list(v) for v in VECTORS],
        'primary': 'For each layout pool its seam edges: mean(vu dot vv)-mean(vu) dot mean(vv). Select maximum across exactly two layouts. Centre contributes zero vector, stays in denominator.',
        'exact_arithmetic': 'Fraction((N*sumdot-sumux*sumvx-sumuy*sumvy),N*N); exact >= ties are exceedances.',
        'empty': 'Any empty layout makes the screen UNCLEAR with zero nulls; empty layouts never receive a zero score.',
        'null': '199 uniform83-label bijections shared across all nine messages; reconstruct original trigrams at exact physical coordinates; same two-layout full-menu maximum.',
        'decision': 'p=(1+nullmaximum>=actualmaximum)/(1+199); SIGNAL iff p<=.01, otherwise NOTHING. Descriptive raw dots/per-seam covariances never change the decision.',
        'post_evaluation_extensions': 'None; no rotations,gaze swaps,offsets,extra arrangements or scorers.',
    }
    inputs = {'tier': 1, 'idea': 'A83', 'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'generated')],
              'exact_input_allowlist': {name: receipt(ROOT / name) for name in INPUT_NAMES}, 'guarded_helpers': helper_info,
              'duplicate_scope': 'Exact root IDEAS/map and A82 receipts checked. A82 tests coordinate/gaze reflection within four pairs; A83 tests only new adjacency between panels in two literal layouts.',
              'protocol': protocol, 'geometry_before_values': descriptions, 'implementation_fixtures': checks,
              'source_script': receipt(Path(__file__)), 'nulls': args.nulls, 'seed': args.seed,
              'limits': ['Adjacency is an experimental convention, not an authored Noita instruction or complete image grammar.',
                         'All-nine data already exposed; no hidden holdout, family exclusion, decoder, freeze or independent review.',
                         'Covariance centres endpoints separately after pooling; raw dot and seam subdivisions are descriptive only.',
                         'Only the two prescribed layouts were tested. Missing W5 and every mask/pad remain unknown.',
                         'A84 has separate ownership and was not accessed; no other follow-up screen run.'],
              'dependencies': 'Python standard library; three guarded A82 FunctionDefs only.',
              'regenerate': f'python scripts/tier1_panel_seams.py --nulls {args.nulls} --seed {args.seed} (fresh owned output directory)'}
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', inputs)
    helpers['verify_values'](packet)
    assert helpers['reconstruct'](messages, list(range(83))) == messages
    observed, actual = evaluate(messages, plans, True)
    nulls, manifest, summary = [], [], None
    if observed is not None:
        rng = random.Random(args.seed)
        for trial in range(args.nulls):
            permutation = list(range(83)); rng.shuffle(permutation)
            control = helpers['reconstruct'](messages, permutation)
            value, detail = evaluate(control, plans, True)
            assert value is not None
            assert all(detail['layouts'][label]['contacts'] == actual['layouts'][label]['contacts'] for label in plans)
            detail['trial'] = trial; detail['exceeds_actual_exact'] = value >= observed
            nulls.append(detail)
        exceed = sum(t['exceeds_actual_exact'] for t in nulls)
        p = (exceed + 1) / (args.nulls + 1)
        summary = {'trials': args.nulls, 'exceedances': exceed, 'p_add_one': p,
                   'maximum_covariance_null_mean': sum(t['maximum_covariance'] for t in nulls) / args.nulls,
                   'null_min': min(t['maximum_covariance'] for t in nulls), 'null_max': max(t['maximum_covariance'] for t in nulls),
                   'layout_covariance_null_means': {label: sum(t['layouts'][label]['covariance'] for t in nulls) / args.nulls for label in plans}}
        generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
        path = generated / 'null_trials.json'
        write_json(path, {'seed': args.seed, 'protocol': 'Same two-layout maximum; per-seam arrays descriptive only.', 'trials': nulls})
        data = path.read_bytes()
        manifest = [{'path': str(path.relative_to(OUT)), 'bytes': len(data), 'sha256': sha(data)}]
    else:
        p = None
    result = {'tier': 1, 'idea': 'A83', 'result': 'UNCLEAR' if p is None else 'SIGNAL' if p <= .01 else 'NOTHING',
              'maximum_covariance': actual['maximum_covariance'], 'primary_p_add_one': p, 'actual': actual,
              'null_summary': summary, 'geometry': descriptions, 'nulls': args.nulls if summary else 0, 'seed': args.seed,
              'implementation_fixtures': checks, 'protocol': protocol, 'limits': inputs['limits'],
              'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': inputs['source_script'],
              'generated_manifest': manifest, 'dependencies': inputs['dependencies'], 'regenerate': inputs['regenerate'],
              'elapsed_seconds': time.monotonic() - started}
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({key: result[key] for key in ('idea', 'result', 'maximum_covariance', 'primary_p_add_one', 'elapsed_seconds')}), flush=True)
    print(json.dumps({'null_summary': summary}), flush=True)


if __name__ == '__main__':
    main()
