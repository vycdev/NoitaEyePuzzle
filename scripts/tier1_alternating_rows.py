"""A70 Tier1: fixed alternating physical-row readings and literal base5 bytes.

python scripts/tier1_alternating_rows.py --nulls 199 --seed 2026101070
No fitted alphabet, padding or coding joins across masked header gaps.
"""
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time
import unicodedata

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_alternating_rows_20261010'
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ROOT_INPUTS = ('notes/IDEAS.md', 'data/research-map.json', 'data/derived/messages.json',
               *CORPORA.values(), 'scripts/tier1_music.py', 'scripts/tier1_themes.py',
               'scripts/tier1_voxel.py', 'scripts/tier1_game_codebooks.py',
               'scripts/tier1_space_filling.py', 'scripts/tier1_geometry.py')
ASCII_MODEL = tuple(chr(b).upper() if b == 32 or 65 <= b <= 90 or 97 <= b <= 122 else None
                    for b in range(256))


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


def guarded_function(path, name, namespace):
    source = path.read_text('utf-8-sig')
    selected = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(selected) == 1 and not selected[0].decorator_list
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                   for n in ast.walk(selected[0]))
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    segment = ast.get_source_segment(source, selected[0]).replace('\r\n', '\n').replace('\r', '\n')
    return namespace[name], {'path': str(path.resolve()), 'function': name,
                            'normalized_function_source_sha256': sha(segment.encode('utf-8')),
                            'scope': 'Only this FunctionDef; no module imports/main or other experiment execution.'}


def base5_digits(value):
    return [value // 25, value // 5 % 5, value % 5]


def reconstruct(messages, permutation):
    assert sorted(permutation) == list(range(83))
    out = {}
    for name, message in messages.items():
        rows = [list(row) for row in message['rows']]
        values = [permutation[v] for v in message['values']]
        for trigram, value in zip(message['trigrams'], values):
            for (r, c), digit in zip(trigram['coordinates'], base5_digits(value)):
                rows[r][c] = digit
        out[name] = {**message, 'rows': rows, 'values': values}
    return out


def alternating_coordinates(rows, blocked, bottom_first, first_right):
    """Row ends continue; a real masked cell breaks the coding segment."""
    rows_in_order = list(range(len(rows)))
    if bottom_first:
        rows_in_order.reverse()
    segments, current = [], []
    for ordinal, r in enumerate(rows_in_order):
        columns = list(range(len(rows[r])))
        if bool(ordinal % 2) != first_right:
            columns.reverse()
        for c in columns:
            if (r, c) in blocked:
                if current:
                    segments.append(tuple(current))
                    current = []
            else:
                current.append((r, c))
    if current:
        segments.append(tuple(current))
    return tuple(segments)


def plans_for(messages):
    plans, descriptions = {}, []
    for framing, bottom, right in itertools.product(('full', 'body16'), (False, True), (False, True)):
        key = (framing, bottom, right)
        plans[key] = {}
        for name, message in messages.items():
            rows = message['rows']
            blocked = {tuple(p) for t in message['trigrams'][:16] for p in t['coordinates']} if framing == 'body16' else set()
            segments = alternating_coordinates(rows, blocked, bottom, right)
            retained = [p for segment in segments for p in segment]
            expected = {(r, c) for r, row in enumerate(rows) for c in range(len(row))} - blocked
            assert len(retained) == len(expected) and set(retained) == expected
            plans[key][name] = segments
            descriptions.append({'framing': framing, 'bottom_row_first': bottom, 'first_row_right_to_left': right,
                                 'message': name, 'physical_row_lengths': list(map(len, rows)),
                                 'masked_header_cells': len(blocked), 'retained_cells': len(retained),
                                 'coding_segments': len(segments), 'segment_cell_lengths': list(map(len, segments)),
                                 'retained_cross_row_joins': sum(a[0] != b[0] for s in segments for a, b in zip(s, s[1:])),
                                 'coordinate_segments_sha256': sha(json.dumps(segments, separators=(',', ':')).encode('utf-8'))})
    return plans, descriptions


def decoded_segment(sequence, phase, origin):
    prefix = min(phase, len(sequence))
    stop = prefix + (len(sequence) - prefix) // 3 * 3
    values = [25 * sequence[j] + 5 * sequence[j + 1] + sequence[j + 2] + origin
              for j in range(prefix, stop, 3)]
    tail = len(sequence) - stop
    tokens = [ASCII_MODEL[v] for v in values]
    counts = Counter(input_cells=len(sequence), complete_groups=len(values),
                     unmatched_prefix_cells=prefix, unmatched_tail_cells=tail,
                     LETTER=sum(c is not None and c != ' ' for c in tokens), SPACE=tokens.count(' '),
                     UNKNOWN_BYTE=tokens.count(None), UNKNOWN_NON_ASCII_BYTE=sum(v >= 128 for v in values),
                     UNKNOWN_CONTROL_BYTE=sum(v < 32 or v == 127 for v in values),
                     UNKNOWN_ASCII_NON_TEXT_BYTE=sum(32 <= v < 127 and ASCII_MODEL[v] is None for v in values))
    assert counts['UNKNOWN_BYTE'] == counts['UNKNOWN_NON_ASCII_BYTE'] + counts['UNKNOWN_CONTROL_BYTE'] + counts['UNKNOWN_ASCII_NON_TEXT_BYTE']
    if prefix:
        tokens.insert(0, None)
        counts['UNKNOWN_CELL_PREFIX'] += 1
    if tail:
        tokens.append(None)
        counts['UNKNOWN_CELL_TAIL'] += 1
    if not tokens:
        tokens.append(None)
        counts['UNKNOWN_EMPTY_SEGMENT'] += 1
    counts['output_slots'] = len(tokens)
    assert 3 * len(values) + prefix + tail == len(sequence)
    return tokens, counts


def token_edges(tokens):
    assert tokens
    return Counter({(None, None): 1}) if len(tokens) == 1 else Counter(zip(tokens, tokens[1:]))


def evaluate(messages, plans, models, retain=False):
    winner, eligible = None, 0
    for (framing, bottom, right), message_plans in plans.items():
        streams = [(name, tuple(tuple(messages[name]['rows'][r][c] for r, c in segment) for segment in segments))
                   for name, segments in message_plans.items()]
        for phase, origin in itertools.product(range(3), (0, 32)):
            edges, diagnostic, by_message, distinct, samples = Counter(), Counter(), {}, set(), []
            for name, segments in streams:
                by_message[name] = Counter()
                for ordinal, sequence in enumerate(segments or ((),)):
                    tokens, counts = decoded_segment(sequence, phase, origin)
                    edges.update(token_edges(tokens))
                    counts['singleton_segment_floor_units'] += len(tokens) == 1
                    diagnostic.update(counts)
                    by_message[name].update(counts)
                    distinct.update(c for c in tokens if c is not None and c != ' ')
                    if retain:
                        samples.append({'message': name, 'coding_segment': ordinal, 'cells': len(sequence), 'slots': len(tokens),
                                        'first80_slots': ''.join(c if c is not None else '?' for c in tokens[:80])})
            denominator = sum(edges.values())
            if denominator <= 0 or len(distinct) < 2 or any(counts['LETTER'] < 2 for counts in by_message.values()):
                continue
            eligible += 1
            for language, (scores, floor) in models.items():
                value = math.fsum(count * scores.get(pair, floor) for pair, count in edges.items()) / denominator
                if winner is None or value > winner['score']:
                    winner = {'score': value, 'setting': {'framing': framing, 'physical_row_order': 'bottom_to_top' if bottom else 'top_to_bottom',
                                'first_row_direction': 'right_to_left' if right else 'left_to_right', 'alternate_subsequent_physical_rows': True,
                                'leading_trigram_phase_per_coding_segment': phase, 'ASCII_origin': origin, 'corpus': language}}
                    if retain:
                        winner.update(diagnostic=dict(diagnostic), message_diagnostic={n: dict(c) for n, c in by_message.items()},
                                      samples=samples, score_units=denominator,
                                      floor_score_units=sum(c for (a, b), c in edges.items() if a is None or b is None), distinct_letters=len(distinct))
    if winner is None:
        winner = {'score': max(floor for _, floor in models.values()), 'setting': None}
    winner['eligible_readings'] = eligible
    winner['eligible_scored_columns'] = 2 * eligible
    return winner


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    assert len(packet['messages']) == 9
    for message in packet['messages'].values():
        seen = set()
        for j, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83 and message['values'][j] == value and trigram['index'] == j
            digits = base5_digits(value)
            assert trigram['digits'] == digits and len(trigram['coordinates']) == 3
            for (row, col), digit in zip(trigram['coordinates'], digits):
                assert (row, col) not in seen and message['rows'][row][col] == digit
                seen.add((row, col))
        assert len(seen) == sum(map(len, message['rows']))
        assert not any(a == b for a, b in zip(message['values'], message['values'][1:]))


def implementation_checks(streams):
    # Independently place text digits into a known ragged three-row snake.
    text = 'ABC DEF'
    digits = [d for c in text for d in base5_digits(ord(c))]
    lengths = (7, 5, 9)
    rows, offset = [], 0
    for ordinal, length in enumerate(lengths):
        row = digits[offset:offset + length]
        rows.append(row[::-1] if ordinal % 2 else row)
        offset += length
    segments = alternating_coordinates(rows, set(), False, False)
    assert len(segments) == 1
    recovered = tuple(rows[r][c] for r, c in segments[0])
    assert list(recovered) == digits and decoded_segment(recovered, 0, 0)[0] == list(text)
    # Row reflection is an involution for actual ragged lengths, including empty rows.
    cases = 0
    for rows in ([[0, 1, 2], [3], [4, 0]], [[1], [], [2, 3, 4], [0, 1]], []):
        flipped = [row[::-1] if r % 2 else row[:] for r, row in enumerate(rows)]
        assert [row[::-1] if r % 2 else row[:] for r, row in enumerate(flipped)] == rows
        for bottom, right in itertools.product((False, True), (False, True)):
            path = alternating_coordinates(rows, set(), bottom, right)
            coords = [p for segment in path for p in segment]
            assert set(coords) == {(r, c) for r, row in enumerate(rows) for c in range(len(row))}
            assert len(coords) == sum(map(len, rows))
            # Writing and reading through the same coordinate plan is a roundtrip.
            marked = [[None] * len(row) for row in rows]
            for i, (r, c) in enumerate(coords):
                marked[r][c] = i
            assert [marked[r][c] for r, c in coords] == list(range(len(coords)))
            cases += 1
        if rows:
            forward = alternating_coordinates(rows, set(), False, False)[0]
            opposite = alternating_coordinates(rows, set(), True, bool(len(rows) % 2))[0]
            assert opposite == forward[::-1]
    # An interior or row-end masked cell is a boundary, never a zero/drop-and-join.
    rows = [[2, 3, 0, 1], [0, 4, 2]]
    segments = alternating_coordinates(rows, {(0, 3)}, False, False)
    assert segments == (((0, 0), (0, 1), (0, 2)), ((1, 2), (1, 1), (1, 0)))
    decoded = [decoded_segment(tuple(rows[r][c] for r, c in segment), 0, 0)[0] for segment in segments]
    assert decoded == [['A'], ['F']]
    edges = Counter()
    for tokens in decoded:
        edges.update(token_edges(tokens))
    assert edges == {(None, None): 2} and ('A', 'F') not in edges
    interior = alternating_coordinates(rows, {(0, 1)}, False, False)
    assert [len(segment) for segment in interior] == [1, 5]
    fixture_cases = 0
    for phase, origin, length in itertools.product(range(3), (0, 32), range(11)):
        sequence = tuple(i % 5 for i in range(length))
        tokens, counts = decoded_segment(sequence, phase, origin)
        prefix = min(phase, length)
        after = sequence[prefix:]
        expected = [int(''.join(map(str, after[j:j + 3])), 5) + origin for j in range(0, len(after) - 2, 3)]
        tail = len(after) % 3
        manual = ([None] if prefix else []) + [ASCII_MODEL[v] for v in expected] + ([None] if tail else [])
        assert tokens == (manual or [None])
        assert counts['complete_groups'] == len(expected)
        assert 3 * counts['complete_groups'] + counts['unmatched_prefix_cells'] + counts['unmatched_tail_cells'] == length
        fixture_cases += 1
    for value, origin in itertools.product(range(125), (0, 32)):
        tokens, counts = decoded_segment(base5_digits(value), 0, origin)
        assert tokens == [ASCII_MODEL[value + origin]] and counts['complete_groups'] == 1
    assert decoded_segment((0,), 0, 0)[0] == [None]
    assert token_edges(decoded_segment((), 0, 0)[0]) == {(None, None): 1}
    assert token_edges(['A', None, 'B']) == {('A', None): 1, (None, 'B'): 1}
    # Synthetic trigram coordinates span ragged rows; identical relabeling preserves plans.
    messages = {}
    for name, values in (('synthetic_a', list(range(20))),
                         ('synthetic_b', list(range(16)) + [20, 21, 20, 22])):
        flat = [d for v in values for d in base5_digits(v)]
        rows, start = [], 0
        for length in (11, 17, 32):
            rows.append(flat[start:start + length])
            start += length
        coords = [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
        trigrams = [{'value': v, 'coordinates': coords[3 * j:3 * j + 3]} for j, v in enumerate(values)]
        messages[name] = {'rows': rows, 'values': values, 'trigrams': trigrams}
    permutation = [(17 * i + 11) % 83 for i in range(83)]
    rebuilt = reconstruct(messages, permutation)
    plans, _ = plans_for(messages)
    rebuilt_plans, _ = plans_for(rebuilt)
    assert plans == rebuilt_plans and reconstruct(messages, list(range(83))) == messages
    assert rebuilt['synthetic_a']['values'][:16] == rebuilt['synthetic_b']['values'][:16]
    for name, message in messages.items():
        original, relabeled = message['values'], rebuilt[name]['values']
        assert not any(a == b for a, b in zip(relabeled, relabeled[1:]))
        assert all((original[i] == original[j]) == (relabeled[i] == relabeled[j]) for i in range(20) for j in range(20))
        canonical = streams({name: message}, permutation)['canonical_digits'][0]
        assert canonical == ''.join(str(d) for v in relabeled[16:] for d in base5_digits(v))
        for key, message_plans in rebuilt_plans.items():
            want = 3 * (len(original) - (16 if key[0] == 'body16' else 0))
            assert sum(map(len, message_plans[name])) == want
    return {'known_ASCII_ragged_grid_read': text, 'independent_row_reflection_involution_and_coordinate_roundtrips': cases,
            'opposite_row_direction_global_path_reversal': True,
            'masked_interior_and_row_end_gaps_split_without_A_F_language_join': True,
            'independent_base5_byte_phase_partial_cases': fixture_cases, 'all125_values_x2_ASCII_origins': True,
            'invalid_controls_partial_empty_singleton_UNKNOWN_and_context_breaks': True,
            'synthetic_shared_labels_headers_ragged_coordinate_reconstruction_and_fixed_H16_masks': True,
            'performed_before_Eye_evaluation': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101070)
    args = parser.parse_args()
    assert args.nulls == 199
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    namespace = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata}
    streams, stream_receipt = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams', namespace)
    model, model_receipt = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model', namespace)
    checks = implementation_checks(streams)
    inputs = {name: receipt(ROOT / name) for name in ROOT_INPUTS}
    menu = {
        'row_orders': ['top_to_bottom', 'bottom_to_top'], 'first_row_directions': ['left_to_right', 'right_to_left'],
        'frames': ['full', 'body16'], 'trigram_phases': [0, 1, 2], 'ASCII_origins': [0, 32],
        'readings': 48, 'corpus_models': 2, 'maximum_scored_columns': 96,
        'digits': 'Canonical0centre1up2right3down4left only. No fitted digit/orientation permutation.',
        'path': 'Alternate direction of every subsequent physical row in the selected top/bottom order, counting even fully masked/empty rows. Ordinary row ends continue the same message coding segment; real ragged row lengths, no padding.',
        'mask': 'Body16 removes exactly cells owned by the first16 canonical trigrams at their recorded physical coordinates; full keeps all cells. Mask ownership precedes any traversal.',
        'gap': 'Encountering a masked cell ends a nonempty coding segment; all consecutive masked cells remain unavailable. No coding/language join across any masked header hole. No artificial UNKNOWN for excluded header cells themselves.',
        'phase': 'Same global chosen phase0/1/2 applied anew to every retained coding segment, not fitted per segment or message.',
        'packing': 'Big-endian base5 triples25*a+5*b+c, literal ASCII origin0 or32 only. Uppercase A-Z/a-z and literal byte32 space modeled; controls/digits/punctuation/non-ASCII one UNKNOWN each.',
        'partials': 'One UNKNOWN per nonempty phase prefix and incomplete final triple, with exact cell counts. Never silently drop retained cells. Empty original message yields one UNKNOWN; singleton segment one floor score unit.',
        'eligibility': 'At least2 modeled letters in each original message pooled across fixed segments; at least2 distinct modeled letters globally; positive denominator. Spaces/UNKNOWN do not count.',
        'primary': 'Unchanged S07 within-segment joint-bigram mean using the two named Kalevala models; UNKNOWN endpoints floor, singleton one floor unit. Maximum across the entire48-reading/two-model menu.',
        'decision': '199 common83-label reconstructed controls, same physical plan/mask/complete menu; conservative null maxima>=observed; add-one p<=.01 SIGNAL. Actual all ineligible UNCLEAR; ineligible null gets best corpus floor.',
        'diagnostics': 'Letter/space/invalid coverage and cell counts only for the primary-selected winner; no secondary significance test.',
        'post_evaluation_extensions': 'None: no byte origin, phase, digit fitting, row shift/reordering, padding/gap joining or scorer tuning added after values.',
    }
    record = {
        'tier': 1, 'idea': 'A70', 'hypothesis': 'Literal alternating physical row directions expose base5 ASCII text beyond common-label reconstructed controls.',
        'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'generated')],
        'exact_input_allowlist': inputs, 'guarded_helpers': [stream_receipt, model_receipt],
        'duplicate_scope': {'check': 'Exact root IDEAS/map searched before testing; no snake/boustrophedon/serpentine/alternating-row map test found.',
                            'A27_script_definition_only': 'Hilbert/Morton and globalD4 row-major, phase0/body16, skip all unavailable coordinates into a single stream; no alternating row traversal. No A27 results accessed or experiment executed.',
                            'S05_script_definition_only': 'Raster digit/bit/width agreement and physical grid adjacency, not literal alternating-row byte language. No S05 results accessed or experiment executed.',
                            'helper_scope': 'Allowed voxel/game_codebooks definitions consulted/hashed only. No WAK payload/game code or their modules executed. themes.model runs guarded; music.streams used only in synthetic fixture.'},
        'menu': menu,
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'Uniform permutation of labels0..82 shared by all nine messages; expand each relabeled value to exactly three canonical base5 digits at original trigram coordinates; same full/body16 ownership masks and all48 readings/two models.',
                 'preserves': ['all message/ragged row lengths', 'all label equality/no adjacent repeated labels',
                               'known shared header equality before identical masking', 'all coordinate ownership/masked gaps/segment plans'],
                 'does_not_preserve': 'Original numeric rank order or marginal eye-orientation counts.'},
        'implementation_fixtures': checks,
        'limits': ['All-nine exposed inputs; no hidden holdout, independent prediction/review, recovery or cipher-family exclusion.',
                   'Alternating physical rows are a fixed experimental reading convention, not a primary authored Noita rule.',
                   'The primary tests this finite alternating-row menu against label controls; it does not assert superiority to an independently paired row-major baseline.',
                   'Full-header cases are in the corrected menu and common-label controls preserve shared headers; repeated starts are not a fresh lead.',
                   'ASCII-only values and fixed letter/space score leave arbitrary encodings/other languages unresolved; Finnish corpus here scores the unaccented A-Z subset.',
                   'One UNKNOWN per nonempty partial segment is the supplied fixed penalty convention; all unmatched cell counts remain explicit.',
                   'Masked cells split code/language segments and normal ragged row ends continue; no zero padding or skipped-hole collapse.'],
        'source_script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library; exact guarded root themes.model plus music.streams synthetic fixture only.',
        'regenerate': f'python scripts/tier1_alternating_rows.py --nulls {args.nulls} --seed {args.seed}',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', record)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    verify_packet(packet)
    messages = packet['messages']
    models = {name: model(ROOT / path) for name, path in CORPORA.items()}
    plans, descriptions = plans_for(messages)
    assert reconstruct(messages, list(range(83))) == messages
    actual = evaluate(messages, plans, models, retain=True)
    rng, null_results = random.Random(args.seed), []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        null_results.append(evaluate(reconstruct(messages, permutation), plans, models))
        if (trial + 1) % 20 == 0:
            print(f'null {trial + 1}/{args.nulls}', flush=True)
    values = [v['score'] for v in null_results]
    exceed = sum(v >= actual['score'] for v in values)
    p_value = (exceed + 1) / (args.nulls + 1)
    result = {
        'tier': 1, 'idea': 'A70', 'result': 'UNCLEAR' if not actual['eligible_readings'] else 'SIGNAL' if p_value <= .01 else 'NOTHING',
        'best_score': actual['score'], 'exceedances': exceed, 'nulls': args.nulls, 'p_add_one': p_value,
        'seed': args.seed, 'null_mean': sum(values) / len(values), 'null_min': min(values), 'null_max': max(values),
        'all_ineligible_nulls': sum(v['eligible_readings'] == 0 for v in null_results),
        'actual': actual, 'null_menu_maxima': null_results, 'menu': menu, 'coordinate_plans': descriptions,
        'coverage': {'original_messages': len(messages), 'full_cells': sum(sum(map(len, m['rows'])) for m in messages.values()),
                     'body16_cells': sum(3 * (len(m['values']) - 16) for m in messages.values()), 'physical_rows': sum(len(m['rows']) for m in messages.values())},
        'null_definition': record['null'], 'duplicate_scope': record['duplicate_scope'],
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': record['source_script'],
        'implementation_fixtures': checks, 'limits': record['limits'], 'generated_manifest': [],
        'dependencies': record['dependencies'], 'regenerate': record['regenerate'], 'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('idea', 'result', 'best_score', 'exceedances', 'nulls',
                                            'p_add_one', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
