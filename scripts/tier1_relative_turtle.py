"""A87 Tier1 relative turn-and-step paths, unchanged S03 geometry metrics.

python scripts/tier1_relative_turtle.py --nulls 199 --seed 202610100087
All-nine exposed input; fixed experimental command semantics, no source hint.
"""
import argparse
import ast
import hashlib
import html
import json
import math
from pathlib import Path
import random
import statistics
import struct
import time
import zlib

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_relative_turtle_20261010'
SOURCE = WORK / 'scripts/tier1_geometry.py'
INPUT_NAMES = ('AGENTS.md', 'notes/IDEAS.md', 'data/research-map.json',
               'data/derived/messages.json', 'results/tier1_geometry_20261010/INPUTS.json',
               'results/tier1_geometry_20261010/RESULT.json')
DIGITS = [(0, 0), (0, 1), (1, 0), (0, -1), (-1, 0)]
METRICS = ('endpoint_small', 'vertex_revisits', 'edge_repeats', 'bbox_small')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    normalized = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': sha(normalized)}


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write('\n')


def guarded_helpers():
    source = SOURCE.read_text('utf-8-sig')
    names = ('digits', 'reconstruct', 'path_stats', 'assess')
    selected = [n for n in ast.parse(source).body if
                (isinstance(n, ast.FunctionDef) and n.name in names) or (isinstance(n, ast.ClassDef) and n.name == 'Canvas')]
    assert sorted(n.name for n in selected) == sorted(names + ('Canvas',))
    assert all(not n.decorator_list for n in selected)
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for f in selected for n in ast.walk(f))
    namespace = {'DIGITS': DIGITS, 'math': math, 'statistics': statistics, 'struct': struct, 'zlib': zlib}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(SOURCE), 'exec'), namespace)
    info = {'path': str(SOURCE.resolve()), 'definitions': {
        n.name: sha(ast.get_source_segment(source, n).replace('\r\n', '\n').replace('\r', '\n').encode('utf-8'))
        for n in selected}, 'scope': 'Four pure FunctionDefs and stdlib Canvas ClassDef only; no module imports/main executed.'}
    return namespace, info


def configurations():
    return [{'offset': offset, 'chirality': chirality, 'frame': frame, 'reverse': reverse, 'pen_lift': pen}
            for offset in range(4) for chirality in (1, -1) for frame in ('full', 'body16')
            for reverse in (False, True) for pen in (False, True)]


def config_key(config):
    return f"o{config['offset']}.c{config['chirality']}.{config['frame']}.r{int(config['reverse'])}.p{int(config['pen_lift'])}"


def trace(sequence, offset, chirality, pen_lift, drawing=False):
    heading, x, y, moves, skipped, pending_lift = 0, 0, 0, 0, 0, False
    absolute = []
    strokes = [[(0, 0)]] if drawing else None
    for glyph in sequence:
        assert 0 <= glyph <= 4
        if glyph == 0:
            absolute.append(0)
            if pen_lift:
                pending_lift = True
            continue
        turn = (offset + chirality * (glyph - 1)) % 4
        heading = (heading + turn) % 4
        absolute.append(heading + 1)
        dx, dy = DIGITS[heading + 1]
        x += dx; y += dy; moves += 1
        if pending_lift:
            skipped += 1
            if drawing:
                strokes.append([(x, y)])
            pending_lift = False
        elif drawing:
            strokes[-1].append((x, y))
    result = {'absolute_digits': absolute, 'endpoint': [x, y], 'final_heading': heading,
              'unit_movements': moves, 'pen_lift_movements': skipped, 'pending_lift_at_tail': pending_lift}
    if drawing:
        result['strokes'] = strokes
    return result


def canonical_sequence(message, config, digits):
    values = message['values'][16:] if config['frame'] == 'body16' else message['values']
    sequence = [d for value in values for d in digits(value)]
    return sequence[::-1] if config['reverse'] else sequence


def menu_scores(corpus, configs, helpers):
    out = {}
    for config in configs:
        values = []
        for message in corpus:
            sequence = canonical_sequence(message, config, helpers['digits'])
            interpreted = trace(sequence, config['offset'], config['chirality'], config['pen_lift'])
            values.append(helpers['path_stats'](interpreted['absolute_digits'], config['pen_lift']))
        for metric in METRICS:
            out[config_key(config) + '.' + metric] = statistics.fmean(v[metric] for v in values)
    return out


def verify_packet(packet, digits):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    assert len(packet['messages']) == 9
    for message in packet['messages'].values():
        seen = set()
        for ordinal, trigram in enumerate(message['trigrams']):
            value = message['values'][ordinal]
            assert 0 <= value < 83 and trigram['value'] == value and trigram['index'] == ordinal
            assert trigram['digits'] == digits(value)
            assert len(trigram['coordinates']) == 3
            for (r, c), d in zip(trigram['coordinates'], digits(value)):
                assert (r, c) not in seen and message['rows'][r][c] == d
                seen.add((r, c))
        assert len(seen) == sum(map(len, message['rows']))
        assert all(a != b for a, b in zip(message['values'], message['values'][1:]))


def fixtures(helpers):
    assert trace([1, 1], 0, 1, False)['endpoint'] == [0, 2]
    square = trace([2, 2, 2, 2], 0, 1, False, True)
    assert square['strokes'] == [[(0, 0), (1, 0), (1, -1), (0, -1), (0, 0)]]
    assert square['absolute_digits'] == [2, 3, 4, 1] and square['unit_movements'] == 4
    assert trace([3, 3], 0, 1, False)['endpoint'] == [0, 0]
    assert trace([4, 2], 0, 1, False)['endpoint'] == [-1, 1]
    assert trace([2], 0, -1, False)['endpoint'] == [-1, 0]
    assert trace([1], 1, 1, False)['endpoint'] == [1, 0]
    assert trace([1, 2], 0, 1, False)['endpoint'] == [1, 1]
    assert trace([2, 1], 0, 1, False)['endpoint'] == [2, 0]
    lifted = trace([1, 0, 0, 2, 1], 0, 1, True, True)
    assert lifted['strokes'] == [[(0, 0), (0, 1)], [(1, 1), (2, 1)]]
    assert lifted['pen_lift_movements'] == 1 and lifted['unit_movements'] == 3 and lifted['final_heading'] == 1
    assert trace([0], 0, 1, True)['pending_lift_at_tail'] and trace([0], 0, 1, True)['endpoint'] == [0, 0]
    assert trace([2], 0, 1, False)['final_heading'] == 1
    assert trace([1], 0, 1, False)['endpoint'] == [0, 1]
    assert trace([1, 0, 2, 1], 0, 1, False, True)['strokes'] == [[(0, 0), (0, 1), (1, 1), (2, 1)]]
    expected = {'endpoint_small': 0, 'vertex_revisits': .25, 'edge_repeats': 0, 'bbox_small': -1}
    assert helpers['path_stats'](square['absolute_digits'], False) == expected
    assert helpers['path_stats']([1, 3], False)['edge_repeats'] == .5
    assert helpers['path_stats']([1, 3], False)['vertex_revisits'] == .5
    assert helpers['path_stats']([1, 0, 3], True)['vertex_revisits'] == 0
    assert helpers['path_stats']([1, 0, 3], True)['edge_repeats'] == .5
    for sequence in ([], [0], [0, 0]):
        assert helpers['path_stats'](sequence, False) == {'endpoint_small': 0, 'vertex_revisits': 0, 'edge_repeats': 0, 'bbox_small': -1}
    maps = [tuple((offset + chirality * (d - 1)) % 4 for d in range(1, 5)) for offset in range(4) for chirality in (1, -1)]
    assert len(set(maps)) == 8 and all(sorted(m) == [0, 1, 2, 3] for m in maps)
    configs = configurations()
    assert len(configs) == 64 and len({config_key(c) for c in configs}) == 64
    fake = []
    for k in range(9):
        values = list(range(16)) + [30 + k, 60 + k]
        flat = [d for value in values for d in helpers['digits'](value)]
        coords = [(r, c) for r, length in enumerate((18, 15, 21)) for c in range(length)]
        rows = [flat[:18], flat[18:33], flat[33:]]
        trigrams = [{'coordinates': coords[3 * j:3 * j + 3]} for j in range(len(values))]
        fake.append({'rows': rows, 'values': values, 'trigrams': trigrams})
    rng = random.Random(87001)
    for _ in range(20):
        p = list(range(83)); rng.shuffle(p)
        control = helpers['reconstruct'](fake, p)
        for original, changed in zip(fake, control):
            assert changed['values'][:16] == [p[v] for v in range(16)]
            assert all(a != b for a, b in zip(changed['values'], changed['values'][1:]))
            assert [len(r) for r in changed['rows']] == [18, 15, 21]
            assert len(canonical_sequence(changed, {'frame': 'body16', 'reverse': False}, helpers['digits'])) == 6
            for t, value in zip(changed['trigrams'], changed['values']):
                assert [changed['rows'][r][c] for r, c in t['coordinates']] == helpers['digits'](value)
    target, nulls = {'a': 0., 'b': 1.}, [{'a': 1., 'b': 0.}, {'a': -1., 'b': -1.}]
    result = helpers['assess'](target, nulls)
    assert result['menu_count'] == 2 and result['null_max_ge_count'] == 1 and result['menu_p'] == 2 / 3
    degenerate = helpers['assess']({'a': 1.}, [{'a': 1.}, {'a': 1.}])
    assert degenerate['best'] is None
    return {'known_straight_square_backturn_chirality_traces': True, 'reverse_before_interpretation': True,
            'heading_resets_up_per_message': True, 'centre_pen_lift_next_move_only_no_position_or_heading_change': True,
            'movement_counts_and_tail_lift': True, 'unchanged_S03_metrics_and_zero_denominator_fixtures': True,
            'eight_arrow_bijections': 8, 'readings': 64, 'metrics': 4, 'common83_all9_null_invariant_cases': 20,
            'symmetric_menu_standardization_and_constant_column_fixtures': True, 'performed_before_Eye_values': True}


def display_curves(corpus, config, helpers):
    curves = []
    for message in corpus:
        sequence = canonical_sequence(message, config, helpers['digits'])
        curve = trace(sequence, config['offset'], config['chirality'], config['pen_lift'], True)
        curve.pop('absolute_digits')
        curves.append(curve)
    return curves


def gallery_sections(actual, null, configs, best_metric, panel_names, helpers, generated):
    literal = {'offset': 0, 'chirality': 1, 'frame': 'body16', 'reverse': False, 'pen_lift': False}
    selected_key = best_metric.rsplit('.', 1)[0]
    selected = next(c for c in configs if config_key(c) == selected_key)
    sections, curves_receipt = [], {}
    for label, config in [('literal', literal), ('selected', selected)]:
        curves = {'eye': display_curves(actual, config, helpers), 'null': display_curves(null, config, helpers)}
        bounds = []
        for i in range(9):
            points = [p for kind in ('eye', 'null') for stroke in curves[kind][i]['strokes'] for p in stroke]
            bounds.append((min(p[0] for p in points), max(p[0] for p in points), min(p[1] for p in points), max(p[1] for p in points)))
        for kind in ('eye', 'null'):
            canvas = helpers['Canvas'](1050, 750)
            panels = []
            for i, (name, curve) in enumerate(zip(panel_names, curves[kind])):
                minx, maxx, miny, maxy = bounds[i]
                scale = min(320 / max(1, maxx - minx), 220 / max(1, maxy - miny))
                paths = [[(15 + (x - minx) * scale, 15 + (maxy - y) * scale) for x, y in path] for path in curve['strokes']]
                ox, oy = i % 3 * 350, i // 3 * 250
                canvas.rect(ox, oy, 350, 1, (210, 210, 210)); canvas.rect(ox, oy, 1, 250, (210, 210, 210))
                for path in paths:
                    for a, b in zip(path, path[1:]):
                        canvas.line(ox + round(a[0]), oy + round(a[1]), ox + round(b[0]), oy + round(b[1]))
                start = paths[0][0]; end = paths[-1][-1]
                canvas.rect(ox + round(start[0]) - 2, oy + round(start[1]) - 2, 5, 5, (50, 155, 75))
                canvas.rect(ox + round(end[0]) - 2, oy + round(end[1]) - 2, 5, 5, (210, 55, 65))
                svg = ''.join('<polyline fill="none" stroke="#194b78" stroke-width="1.2" points="' +
                              ' '.join(f'{x:.2f},{y:.2f}' for x, y in path) + '"/>' for path in paths)
                panels.append('<figure><figcaption>' + html.escape(name) + '</figcaption><svg viewBox="0 0 350 250">' + svg + '</svg></figure>')
            filename = f'{label}_{kind}.png'
            canvas.save(generated / filename)
            sections.append('<h2>' + html.escape(label + ' ' + kind + ' ' + config_key(config)) + '</h2><p><a href="' + filename + '">PNG contact sheet</a></p><div class="grid">' + ''.join(panels) + '</div>')
            curves_receipt[label + '_' + kind] = {'config': config, 'panel_names': panel_names, 'curves': curves[kind], 'paired_eye_null_bounds': bounds}
    content = ('<!doctype html><meta charset="utf-8"><title>A87 relative turn-and-step</title><style>body{font:14px sans-serif}.grid{display:grid;grid-template-columns:repeat(3,350px)}figure{margin:0}svg{width:350px;height:250px}</style>'
               '<h1>A87 relative turn-and-step</h1><p>Green start, red end. Null is predetermined first common-label permutation. Same bounds/scale per Eye/null panel. Literal=body16, forward, unmodified turns, centre stay. Selected is the objective full-menu winner; no image resemblance score.</p>' + ''.join(sections))
    (generated / 'gallery.html').write_text(content, encoding='utf-8', newline='\n')
    write_json(generated / 'curves.json', curves_receipt)
    return {'panel_order_row_major': panel_names, 'literal_config': literal, 'selected_config': selected,
            'selected_metric': best_metric, 'null_choice': 'First generated uniform common-label permutation, chosen before evaluation.',
            'bounds': 'Same per-panel bounds/unit scale jointly computed from actual+null drawings; visual presentation only.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=202610100087)
    args = parser.parse_args()
    assert args.nulls == 199 and args.seed == 202610100087
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    helpers, helper_info = guarded_helpers()
    checks = fixtures(helpers)
    configs = configurations()
    protocol = {
        'turn': '(offset+chirality*(glyph-1)) mod4 for arrows1..4; up0,right+90,down180,left-90 before symmetry. Centre never turns/moves.',
        'turn_maps': [{'offset': o, 'chirality': c, 'up_right_down_left_quarter_turns': [(o + c * (d - 1)) % 4 for d in range(1, 5)]} for o in range(4) for c in (1, -1)],
        'heading': 'Initial up; turn then exactly one unit movement on every arrow. Reset origin and heading for each original message.',
        'frames': ['full canonical trigram glyph sequence', 'canonical sequence after first16 trigram labels'],
        'direction': 'Forward/reverse sequence before relative interpretation; no per-message fitted direction.',
        'centre_policies': ['stay', 'leave position/heading, lift pen for next directional movement, resume after that move; repeated centres request one pending lift'],
        'metrics_exact_S03': {'endpoint_small': '-(x*x+y*y)/max(1,steps)', 'vertex_revisits': 'Revisited arrival vertices/max(1,steps); centre with pen policy resets within-stroke seen set.',
                            'edge_repeats': 'Repeated undirected movement edges/max(1,steps), global across all strokes, exactly as S03; invisible pen-lift movement edges still count.',
                            'bbox_small': '-(maxx-minx+1)*(maxy-miny+1)/max(1,steps), including origin and every movement point.'},
        'metric_limits': 'Metrics describe all turtle movement, not just visible ink. Pen lift changes seen-history/visual strokes; endpoint, global edge reuse and bbox retain all movements as S03.',
        'aggregation': 'Unweighted arithmetic mean of same path metric over nine original messages; no physical-row resets.',
        'readings': 64, 'metric_columns': 256, 'menu_configs': configs,
        'primary': 'Exact original S03 assess: centre/scale every column symmetrically over actual+199nulls, then each member maximum over full256-column menu; skip columns with pooledsd<1e-12.',
        'ties': 'Original S03 tolerance: nullmax>=actualmax-1e-12. Add-one empirical p, no Gaussian tails.',
        'null': '199 uniform83-label bijections, same permutation shared across all nine messages, reconstruct physical cells/labels, then same complete menu.',
        'empty_or_undefined': 'S03 denominator max(1,steps) defines no-movement cases, including bbox=-1. No truly undefined geometric metric was added/removed. If every column is constant, UNCLEAR and no graphical winner selection.',
        'decision': 'SIGNAL if whole-menu p<=.01, otherwise NOTHING; figures alone never change classification.'}
    inputs = {'tier': 1, 'idea': 'A87', 'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'generated')],
              'exact_root_input_allowlist': {name: receipt(ROOT / name) for name in INPUT_NAMES},
              'original_source': receipt(SOURCE), 'original_source_attestation': 'S03 INPUTS ownership scripts/tier1_geometry.py; original geometry-worktree absolute path is also named by its exact RESULT script receipt.',
              'guarded_helpers': helper_info, 'implementation_fixtures': checks, 'protocol': protocol, 'seed': args.seed,
              'duplicate_scope': 'Old turtle-path map node tests all120 separate forward/backward/quarter-turn-only/no-op command assignments for universal body closure. S03 tests absolute steps. A87 tests relative turn-and-move drawings against geometry nulls, not closure.',
              'source_script': receipt(Path(__file__)), 'dependencies': 'Python standard library; exact S03 guarded definitions only.',
              'limits': ['Experimental command/picture hypothesis, no developer source instruction, decoder or universal closure/family exclusion.',
                         'All-nine historically exposed, no hidden holdout or independent prediction/review.',
                         'Full-frame scores include known shared headers, preserved under common-label null; body16 remains a separate fixed menu option.',
                         'Scale is one unit per movement; no fitted origin/scale/rotation, appealing-image metric, language classifier or posterior extension.',
                         'No row-shuffle control added; requested primary is the complete common83-label null menu.',
                         'Pen-lift pictures omit next movement edge; unchanged S03 geometry metrics still measure all movements.'],
              'regenerate': f'python scripts/tier1_relative_turtle.py --nulls {args.nulls} --seed {args.seed} (fresh owned output directory)'}
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', inputs)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    verify_packet(packet, helpers['digits'])
    names = list(packet['messages'])
    original = list(packet['messages'].values())
    assert helpers['reconstruct'](original, list(range(83))) == original
    actual = menu_scores(original, configs, helpers)
    assert len(actual) == 256
    rng = random.Random(args.seed)
    null_scores, first_null = [], None
    for trial in range(args.nulls):
        mapping = list(range(83)); rng.shuffle(mapping)
        control = helpers['reconstruct'](original, mapping)
        if first_null is None:
            first_null = control
        null_scores.append(menu_scores(control, configs, helpers))
        if (trial + 1) % 25 == 0:
            print(json.dumps({'completed_nulls': trial + 1, 'total': args.nulls, 'elapsed_seconds': time.monotonic() - started}), flush=True)
    assessment = helpers['assess'](actual, null_scores)
    undefined = assessment['best'] is None
    result_status = 'UNCLEAR' if undefined else 'SIGNAL' if assessment['menu_p'] <= .01 else 'NOTHING'
    print(json.dumps({'idea': 'A87', 'result': result_status, 'menu_count': assessment['menu_count'],
                      'exceedances': assessment['null_max_ge_count'], 'p': assessment['menu_p'], 'best': assessment['best']}), flush=True)
    generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    write_json(generated / 'menu_scores.json', {'actual': actual, 'nulls': null_scores})
    gallery = gallery_sections(original, first_null, configs, assessment['best']['metric'], names, helpers, generated) if not undefined else None
    manifest = [{'path': str(path.relative_to(OUT)), 'bytes': path.stat().st_size, 'sha256': sha(path.read_bytes())}
                for path in sorted(generated.iterdir()) if path.is_file()]
    result = {'tier': 1, 'idea': 'A87', 'result': result_status, 'assessment': assessment,
              'readings': len(configs), 'metric_columns': len(actual), 'nulls': args.nulls, 'seed': args.seed,
              'scored_full_glyphs': sum(len(m['values']) * 3 for m in original),
              'scored_body_glyphs': sum(len(m['values'][16:]) * 3 for m in original),
              'protocol': protocol, 'actual_metrics': actual, 'gallery': gallery,
              'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': inputs['source_script'],
              'guarded_helpers': helper_info, 'implementation_fixtures': checks, 'limits': inputs['limits'],
              'generated_manifest': manifest, 'generated_total_bytes': sum(m['bytes'] for m in manifest),
              'dependencies': inputs['dependencies'], 'regenerate': inputs['regenerate'], 'elapsed_seconds': time.monotonic() - started}
    write_json(OUT / 'RESULT.json', result)


if __name__ == '__main__':
    main()
