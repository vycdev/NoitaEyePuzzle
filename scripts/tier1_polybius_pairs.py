"""A53: bounded fixed Latin Polybius-pair screen; no historical cipher exclusion.

python scripts/tier1_polybius_pairs.py --nulls 199 --seed 2026101053
Only the explicitly named S07 model and H16 stream FunctionDefs are executed.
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


ROOT = Path(__file__).resolve().parents[1]
MAIN = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = ROOT / 'results/tier1_polybius_pairs_20261010'
ALPHABET = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'
CORPORA = [('English Kalevala', 'data/reference_texts/kalevala_english_pg5186.txt'),
           ('Finnish Kalevala', 'data/reference_texts/kalevala_finnish_pg7000.txt')]
LOCAL_INPUTS = [
    ('root_idea_ledger', MAIN / 'notes/IDEAS.md'),
    ('root_research_map', MAIN / 'data/research-map.json'),
    ('historical_fractionation_report', MAIN / 'results/historical_fractionation_rule_v1/report.json'),
    ('derived_messages', ROOT / 'data/derived/messages.json'),
    ('stream_definition', MAIN / 'scripts/tier1_music.py'),
    ('language_definition', MAIN / 'scripts/tier1_themes.py'),
] + [(name, ROOT / path) for name, path in CORPORA]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    text = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': sha(text.encode('utf-8'))}


def guarded_function(path, name):
    """Read one allowlisted module; compile exactly one pure top-level FunctionDef."""
    source = path.read_text('utf-8-sig')
    tree = ast.parse(source, filename=str(path))
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(selected) != 1:
        raise ValueError(f'Expected one {name} definition in {path}')
    function = selected[0]
    if function.decorator_list:
        raise ValueError('No decorated helper execution allowed')
    forbidden = (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)
    if any(isinstance(n, forbidden) for n in ast.walk(function)):
        raise ValueError('Unexpected helper dependencies')
    isolated = ast.Module(body=[function], type_ignores=[])
    namespace = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata}
    exec(compile(isolated, str(path), 'exec'), namespace)
    return namespace[name], {
        'path': str(path.resolve()), 'function': name,
        'normalized_function_source_sha256': sha(ast.get_source_segment(source, function)
                                                  .replace('\r\n', '\n').replace('\r', '\n')
                                                  .encode('utf-8')),
        'execution_scope': 'This FunctionDef only; no imports, other definitions or main execution.',
    }


def menu():
    candidates = []
    for frame, reverse, phase, swapped, rotation, reflected in itertools.product(
            ('canonical_digits', 'physical_rows'), (False, True), (0, 1),
            (False, True), range(4), (False, True)):
        sign = -1 if reflected else 1
        remap = [0] + [1 + (rotation + sign * (d - 1)) % 4 for d in range(1, 5)]
        book = []
        for a in range(5):
            for b in range(5):
                row, column = (remap[b], remap[a]) if swapped else (remap[a], remap[b])
                book.append(ALPHABET[5 * row + column])
        candidates.append({
            'index': len(candidates), 'frame': frame,
            'read_direction': 'reverse_each_frame' if reverse else 'forward_each_frame',
            'pair_phase': phase, 'row_column_swapped': swapped,
            'D4_rotation_quarter_turns': rotation, 'D4_reflection': reflected,
            'orientation_remap': remap, 'pair_book_row_major': ''.join(book),
        })
    assert len(candidates) == 128
    return candidates


def pair_tokens(digits, phase, reverse):
    """Pair IDs 0..24; each incomplete segment is exactly one None token."""
    sequence = list(reversed(digits)) if reverse else digits
    tokens, diagnostic = [], Counter()
    start = 0
    if phase and sequence:
        tokens.append(None)
        diagnostic['unknown_prefix_segments'] += 1
        diagnostic['incomplete_cells'] += 1
        start = 1
    stop = start + ((len(sequence) - start) // 2) * 2
    for j in range(start, stop, 2):
        tokens.append(5 * sequence[j] + sequence[j + 1])
        diagnostic['complete_pairs'] += 1
    if stop < len(sequence):
        tokens.append(None)
        diagnostic['unknown_tail_segments'] += 1
        diagnostic['incomplete_cells'] += len(sequence) - stop
    diagnostic['output_tokens'] = len(tokens)
    diagnostic['input_cells'] = len(sequence)
    if tokens and len(tokens) == 1:
        diagnostic['singleton_frame_floor_units'] = 1
    assert 2 * diagnostic['complete_pairs'] + diagnostic['incomplete_cells'] == len(sequence)
    return tokens, diagnostic


def framed_cells(messages, permutation, stream_function):
    frames = {'canonical_digits': [], 'physical_rows': []}
    for name, message in messages.items():
        result = stream_function({name: message}, permutation)
        for kind, strings in result.items():
            for j, text in enumerate(strings):
                if text:
                    frames[kind].append((name, j, [int(c) for c in text]))
    return frames


def paired_frames(frames, phase, reverse):
    edges = Counter()
    combined = Counter()
    by_message = {}
    output = []
    for name, ordinal, digits in frames:
        tokens, diagnostic = pair_tokens(digits, phase, reverse)
        combined.update(diagnostic)
        by_message.setdefault(name, Counter()).update(diagnostic)
        if len(tokens) == 1:
            # A singleton cannot evade the denominator merely by lacking a bigram.
            edges[(None, None)] += 1
        else:
            edges.update(zip(tokens, tokens[1:]))
        output.append((name, ordinal, tokens))
    combined['score_units'] = sum(edges.values())
    return edges, combined, by_message, output


def score_best(messages, permutation, stream_function, candidates, models, details=False):
    frames = framed_cells(messages, permutation, stream_function)
    cache = {}
    for kind, values in frames.items():
        for phase, reverse in itertools.product((0, 1), (False, True)):
            cache[(kind, phase, reverse)] = paired_frames(values, phase, reverse)
    winner = None
    all_scores = []
    for candidate in candidates:
        reverse = candidate['read_direction'] == 'reverse_each_frame'
        key = candidate['frame'], candidate['pair_phase'], reverse
        edges, diagnostic, by_message, output = cache[key]
        book = candidate['pair_book_row_major']
        distinct_letters = {book[token] for _, _, tokens in output
                            for token in tokens if token is not None}
        eligible = (diagnostic['score_units'] > 0 and len(distinct_letters) >= 2 and
                    all(by_message.get(name, {}).get('complete_pairs', 0) >= 2
                        for name in messages))
        for language, (scores, floor) in enumerate(models):
            score = (sum(count * (floor if a is None or b is None
                                  else scores.get((book[a], book[b]), floor))
                         for (a, b), count in edges.items()) / diagnostic['score_units']
                     if eligible else None)
            if details:
                all_scores.append({'candidate': candidate['index'], 'language': language,
                                   'eligible': eligible, 'score': score})
            if score is not None and (winner is None or score > winner['score']):
                winner = {'score': score, 'candidate_index': candidate['index'],
                          'language_index': language}
    if winner is None:
        raise ValueError('No candidate has meaningful complete pairs; do not invent a screen.')
    if details:
        selected = candidates[winner['candidate_index']]
        key = (selected['frame'], selected['pair_phase'],
               selected['read_direction'] == 'reverse_each_frame')
        edges, diagnostic, by_message, output = cache[key]
        book = selected['pair_book_row_major']
        winner['mapping'] = selected
        winner['language'] = CORPORA[winner['language_index']][0]
        winner['diagnostic'] = dict(diagnostic)
        winner['message_diagnostic'] = {name: dict(values) for name, values in by_message.items()}
        winner['unknown_neighbor_score_units'] = sum(n for (a, b), n in edges.items()
                                                     if a is None or b is None)
        winner['unknown_fraction'] = (diagnostic['unknown_prefix_segments'] +
                                      diagnostic['unknown_tail_segments']) / diagnostic['output_tokens']
        winner['samples'] = [{'message': name, 'frame_ordinal': j,
                              'text': ''.join('?' if t is None else book[t] for t in tokens)[:90],
                              'output_tokens': len(tokens)} for name, j, tokens in output[:12]]
        winner['menu_scores'] = all_scores
        winner['frame_counts'] = {name: len(values) for name, values in frames.items()}
    return winner


def implementation_checks():
    assert len(ALPHABET) == 25 and len(set(ALPHABET)) == 25 and 'J' not in ALPHABET
    assert [ALPHABET[i:i + 5] for i in range(0, 25, 5)] == ['ABCDE', 'FGHIK', 'LMNOP', 'QRSTU', 'VWXYZ']
    assert ALPHABET[0] == 'A' and ALPHABET[4] == 'E' and ALPHABET[20] == 'V' and ALPHABET[24] == 'Z'
    cases = [([], 0, [], 0, 0), ([0], 0, [None], 0, 1),
             ([0], 1, [None], 1, 0), ([0, 4], 0, [4], 0, 0),
             ([0, 4], 1, [None, None], 1, 1),
             ([0, 4, 4], 1, [None, 24], 1, 0)]
    for digits, phase, expected, prefixes, tails in cases:
        tokens, diagnostic = pair_tokens(digits, phase, False)
        assert tokens == expected
        assert diagnostic['unknown_prefix_segments'] == prefixes
        assert diagnostic['unknown_tail_segments'] == tails
    assert pair_tokens([0, 4], 0, True)[0] == [20]
    edges, diagnostic, _, _ = paired_frames([('x', 0, [0, 4]), ('x', 1, [0])], 0, False)
    assert edges == {(None, None): 2} and diagnostic['score_units'] == 2
    candidates = menu()
    assert all(c['orientation_remap'][0] == 0 and
               sorted(c['orientation_remap']) == list(range(5)) for c in candidates)
    assert all(sorted(c['pair_book_row_major']) == sorted(ALPHABET) for c in candidates)
    return {'static_grid_bijection': True, 'D4_centre_fixed_bijections': 8,
            'known_grid_coordinates': {'00': 'A', '04': 'E', '40': 'V', '44': 'Z'},
            'empty_singleton_phase_prefix_tail_cases': len(cases),
            'reverse_pair_order_checked': True, 'singleton_floor_and_no_frame_join_checked': True}


def validate_packet(packet):
    messages = packet['messages']
    totals = Counter()
    for name, message in messages.items():
        assigned = set()
        for j, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83
            digits = [value // 25, value // 5 % 5, value % 5]
            assert list(trigram['digits']) == digits
            assert len(trigram['coordinates']) == 3
            for (row, col), digit in zip(trigram['coordinates'], digits):
                assert int(message['rows'][row][col]) == digit
                assert (row, col) not in assigned
                assigned.add((row, col))
            if j >= 16:
                totals['body_labels'] += 1
        assert len(assigned) == sum(len(row) for row in message['rows'])
        assert list(message['values']) == [t['value'] for t in message['trigrams']]
        totals['labels'] += len(message['trigrams'])
        totals['physical_cells'] += len(assigned)
    totals['messages'] = len(messages)
    totals['body_cells'] = totals['body_labels'] * 3
    return dict(totals)


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101053)
    args = parser.parse_args()
    assert args.nulls == 199, 'Declared bounded screen uses exactly 199 nulls'
    started = time.monotonic()
    if any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json')):
        raise FileExistsError('Preserve prior receipts; this screen does not overwrite them')
    checks = implementation_checks()
    local_receipts = {name: receipt(path) for name, path in LOCAL_INPUTS}
    stream_function, stream_receipt = guarded_function(MAIN / 'scripts/tier1_music.py', 'streams')
    language_function, language_receipt = guarded_function(MAIN / 'scripts/tier1_themes.py', 'model')
    # No historical encoder/control execution: only this named report's JSON is read.
    historical = json.loads((MAIN / 'results/historical_fractionation_rule_v1/report.json').read_text('utf-8-sig'))
    candidates = menu()
    input_record = {
        'tier': 1, 'idea': 'A53', 'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'exact_local_input_allowlist': local_receipts,
        'guarded_helpers': [stream_receipt, language_receipt],
        'source_grid': {'alphabet': ALPHABET, 'rows': [ALPHABET[i:i + 5] for i in range(0, 25, 5)],
                        'indices': 'zero-based glyph coordinates 0..4', 'I_J_rule': 'I represents the merged I/J cell; output I only.',
                        'provenance': 'Literal alphabet fixed by task as an experimental conventional Latin adaptation; no claim Polybius authored Latin.',
                        'primary_Latin_table_verification': 'Not performed; the explicitly allowed experimental-adaptation alternative is used.'},
        'historical_context': {
            'report': str(MAIN / 'results/historical_fractionation_rule_v1/report.json'),
            'primary_link_in_named_receipt': 'https://www.nsa.gov/Portals/75/documents/news-features/declassified-documents/friedman-documents/publications/FOLDER_268/41784789082381.pdf',
            'fresh_primary_pdf_read': False,
            'scope': 'Named report describes historical ADFGX digraph substitution followed by keyed columnar transposition and a proposed strict unpadded Eye variant. No historical key or transposition is used here.',
            'nonduplicate': 'The mapped strict-unpadded length exclusion does not settle an exploratory fixed square with penalized incomplete segments.',
            'report_top_level_fields': sorted(historical),
        },
        'menu': {
            'pair_readings': len(candidates), 'language_models': 2, 'scored_menu_columns': 2 * len(candidates),
            'factorization': '8 centre-fixed compass D4 remaps x 2 row/column orders x 2 phases x 2 within-frame directions x 2 body16 framings',
            'D4_definition': 'd0 stays0; for d1..4, 1+(rotation+sign*(d-1)) mod4, rotation0..3 and sign+/-1.',
            'physical_framing': 'Root music.streams removes first16 canonical trigrams by their physical coordinates; each contiguous surviving row fragment is separate.',
            'canonical_framing': 'Each message body after first16 canonical trigrams is separate; three leading-zero base5 digits per label.',
            'reverse': 'Reverse cells within each fixed frame; do not merge frames or move the header mask.',
            'phase': 'One shared phase0/1 across all messages/frames. Phase1 consumes first cell as one UNKNOWN prefix token.',
            'tails': 'Each odd unmatched tail is one UNKNOWN token; incomplete cells never padded or silently dropped.',
            'eligibility': 'At least two complete pairs in every original message, at least two distinct output letters globally, and positive score denominator.',
            'aliases': 'Some D4/order/reverse readings may be algebraic aliases. All declared columns are kept identically in actual and null maxima.',
        },
        'score': {
            'definition': 'Unchanged S07 joint add-one corpus bigram log probabilities. Mean over within-frame adjacent token pairs; any UNKNOWN endpoint uses the corpus floor.',
            'singleton': 'Every nonempty one-token frame contributes one floor-score unit even if its token is a valid letter. Empty frames contribute no unit.',
            'boundaries': 'No cross-frame or cross-message bigram; no inserted spaces, J fitting, dictionary, keyed alphabet or transposition.',
            'primary_statistic': 'Maximum mean joint-bigram score across the full reading and two-corpus menu.',
            'SIGNAL_rule': 'Add-one one-sided matched-null p <=0.01. A valid-letter density alone is never a signal.',
        },
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'One uniform permutation of canonical labels0..82, same across all nine messages; reconstruct each relabeled value as three base5 cells at the original coordinates. Re-run the identical entire menu.',
                 'preserves': ['message lengths and label equality', 'shared header equality before identical H16 removal', 'no adjacent label repeats', 'original ragged row coordinate geometry and removed-cell gaps'],
                 'does_not_preserve': 'Original marginal eye-direction counts; relabel reconstruction deliberately tests structure beyond the ordinary canonical label assignment.'},
        'implementation_checks_before_actual_evaluation': checks,
        'implementation_note': 'An initial invocation stopped at the historical JSON UTF-8 BOM before candidate evaluation or receipt creation; utf-8-sig parsing was corrected without changing the menu or scorer.',
        'regenerate': f'python scripts/tier1_polybius_pairs.py --nulls {args.nulls} --seed {args.seed}',
        'dependencies': 'Python standard library only; exact named helper FunctionDefs.',
        'generated_manifest': [],
        'limits': ['All-nine already exposed data; no blind holdout, recovery, review or cipher-family exclusion.',
                   'The literal Latin adaptation is an experimental square rather than a developer-specified Noita rule.',
                   'UNKNOWN partial readings are penalized but never called complete decoders.',
                   'Historical source context is inherited from one allowlisted receipt, not independently audited here.',
                   'No historical synthetic controls, encoder, source execution or other result payload was read.'],
        'script': receipt(Path(__file__)),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', input_record)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    coverage = validate_packet(packet)
    messages = packet['messages']
    models = [language_function(ROOT / path) for _, path in CORPORA]
    actual = score_best(messages, list(range(83)), stream_function, candidates, models, details=True)
    rng = random.Random(args.seed)
    null_results = []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        null_results.append(score_best(messages, permutation, stream_function, candidates, models))
        if (trial + 1) % 20 == 0:
            print(f'null {trial + 1}/{args.nulls}', flush=True)
    values = [n['score'] for n in null_results]
    exceedances = sum(n >= actual['score'] for n in values)
    p_value = (exceedances + 1) / (args.nulls + 1)
    status = 'SIGNAL' if p_value <= .01 else 'NOTHING'
    result = {
        'tier': 1, 'idea': 'A53', 'result': status,
        'best_score': actual['score'], 'exceedances': exceedances,
        'nulls': args.nulls, 'p_add_one': p_value,
        'null_mean': sum(values) / len(values), 'null_min': min(values), 'null_max': max(values),
        'seed': args.seed, 'candidate_count': len(candidates), 'language_models': len(models),
        'full_tested_menu_columns': len(candidates) * len(models),
        'coverage': coverage, 'actual': actual, 'null_menu_maxima': null_results,
        'square': input_record['source_grid'], 'menu': input_record['menu'],
        'score': input_record['score'], 'null_definition': input_record['null'],
        'duplicate_scope': input_record['historical_context'],
        'implementation_checks': checks,
        'limits': input_record['limits'], 'generated_manifest': [],
        'regenerate': input_record['regenerate'], 'dependencies': input_record['dependencies'],
        'source_script': input_record['script'],
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()),
        'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({key: result[key] for key in ('idea', 'result', 'best_score', 'exceedances',
                                                 'nulls', 'p_add_one', 'elapsed_seconds')},
                     ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
