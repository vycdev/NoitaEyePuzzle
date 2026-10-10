"""A57 Tier1: literal five-bit Bacon-like groups with retained invalid/partial slots.

python scripts/tier1_bacon.py --nulls 199 --seed 2026101057
No key fitting, special-centre deletion, variable runs, old validity-only retry,
game execution, imported experiments, holdout claim or cipher-family exclusion.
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
OUT = WORK / 'results/tier1_bacon_20261010'
FRAMINGS = ('canonical_digits', 'physical_rows')
MASKS = tuple(range(1, 31))
ALPHABETS = {
    'supplied_24_IJ_UV_merged': 'ABCDEFGHIKLMNOPQRSTUWXYZ',
    'conventional_26': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
}
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ROOT_INPUTS = ('notes/IDEAS.md', 'data/research-map.json',
               'scripts/tier1_binary_runs.py', 'scripts/tier1_music.py',
               'scripts/tier1_themes.py')
EXACT_PRIOR_RECEIPT = 'results/tier1_binary_runs_20261010/RESULT.json'
NSA_URL = ('https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/'
           'friedman-documents/lectures-speeches/FOLDER_175/41758839079798.pdf')
BACON_SCAN_URL = 'https://proyectoscio.ucv.es/wp-content/uploads/2015/06/Bacon-Works1.pdf'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalized_sha(data):
    return sha(data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8'))


def receipt(path):
    data = path.read_bytes()
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': normalized_sha(data)}


def write_json(path, data):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def guarded_function(path, name):
    source = path.read_text('utf-8-sig')
    tree = ast.parse(source, filename=str(path))
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    assert len(selected) == 1 and not selected[0].decorator_list
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                   for node in ast.walk(selected[0]))
    namespace = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata,
                 'FRAMINGS': FRAMINGS}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    return namespace[name], {
        'path': str(path.resolve()), 'function': name,
        'normalized_function_source_sha256': normalized_sha(
            ast.get_source_segment(source, selected[0]).encode('utf-8')),
        'execution_scope': 'Only this pure top-level FunctionDef, no module imports/main/experiments.',
    }


def source_table():
    indexed_order = 'ABCDEFGHIKLMNOPQRSTVWXYZ'
    indexed_transcription = '\n'.join(
        f'{letter} {format(code, "05b").replace("0", "a").replace("1", "b")}'
        for code, letter in enumerate(indexed_order)) + '\n'
    return {
        'retrieval_date_UTC': '2026-10-10',
        'official_archive': {
            'url': NSA_URL,
            'title': 'NSA Technical Journal / William F. Friedman, Introduction to Cryptology lecture',
            'access': 'Web PDF text extraction; PDF page138 (zero-based), printed40; page140 contains the facsimile Fig25 with poorly recovered OCR.',
            'supports': 'Five binary marks give32 combinations;24 letters because I/J and U/V were used interchangeably. The official archive reproduces Gilbert Wats translation pages.',
            'exact_24_table_visual_inspection': False,
            'original_pdf_downloaded_or_hashed': False,
        },
        'primary_work_scan_candidate': {
            'url': BACON_SCAN_URL, 'host': 'Universidad Catolica de Valencia project site',
            'title': 'The Works of Francis Bacon, Latin De Augmentis text',
            'access': 'Search index exposes Exemplum Alphabeti Biliterarii and all24 entries; attempted web open failed because40350773-byte PDF exceeds its content limit. No full download.',
            'indexed_order': indexed_order,
            'indexed_transcription': indexed_transcription,
            'indexed_transcription_sha256': sha(indexed_transcription.encode('utf-8')),
            'transcription_limit': 'Hash identifies this selected normalized transcription, not source PDF bytes. Full scan/table context was not independently inspected.',
        },
        'experimental_tables': {
            'supplied_24_IJ_UV_merged': {
                'alphabet': ALPHABETS['supplied_24_IJ_UV_merged'],
                'representatives': 'Output I for I/J and U for U/V; fixed before actual evaluation.',
                'provenance_limit': 'The indexed primary table has V at value19; the task-supplied U representative is an explicit fixed experimental normalization, not a verbatim historical transcription.',
                'entries': [{'value': v, 'bits_MSB_first': format(v, '05b'),
                             'letter': ALPHABETS['supplied_24_IJ_UV_merged'][v] if v < 24 else None,
                             'state': 'LETTER' if v < 24 else 'INVALID_UNUSED'} for v in range(32)],
            },
            'conventional_26': {
                'alphabet': ALPHABETS['conventional_26'],
                'provenance': 'Supplied conventional modern experimental A-Z table; no historical Bacon authorship claim.',
                'entries': [{'value': v, 'bits_MSB_first': format(v, '05b'),
                             'letter': ALPHABETS['conventional_26'][v] if v < 26 else None,
                             'state': 'LETTER' if v < 26 else 'INVALID_UNUSED'} for v in range(32)],
            },
        },
        'excluded_after_source_fix': ['No alternative V output run', 'No bit reversal within a block',
                                      'No nonalphabetic code expansion', 'No table fitting'],
    }


def group_tokens(sequence, mask, phase, reverse):
    """MSB-first literal five bits; -1 retains each incomplete group segment."""
    seq = sequence[::-1] if reverse else sequence
    bits = [(mask >> digit) & 1 for digit in seq]
    tokens, diagnostic = [], Counter()
    prefix = min(phase, len(bits))
    if prefix:
        tokens.append(-1)
        diagnostic['UNKNOWN_prefix_groups'] += 1
        diagnostic['unmatched_prefix_cells'] += prefix
    stop = prefix + (len(bits) - prefix) // 5 * 5
    for j in range(prefix, stop, 5):
        value = 0
        for bit in bits[j:j + 5]:
            value = 2 * value + bit
        tokens.append(value)
        diagnostic['complete_groups'] += 1
    tail = len(bits) - stop
    if tail:
        tokens.append(-1)
        diagnostic['UNKNOWN_tail_groups'] += 1
        diagnostic['unmatched_tail_cells'] += tail
    diagnostic['input_cells'] = len(bits)
    diagnostic['output_slots'] = len(tokens)
    diagnostic['UNKNOWN_slots'] = diagnostic['UNKNOWN_prefix_groups'] + diagnostic['UNKNOWN_tail_groups']
    assert (5 * diagnostic['complete_groups'] + diagnostic['unmatched_prefix_cells'] +
            diagnostic['unmatched_tail_cells']) == len(bits)
    return tokens, diagnostic


def frame_statistics(frames, mask, phase, reverse, retain):
    edges, frequencies, diagnostic = Counter(), Counter(), Counter()
    by_message, decoded = {}, []
    for name, ordinal, seq in frames:
        tokens, counts = group_tokens(seq, mask, phase, reverse)
        diagnostic.update(counts)
        by_message.setdefault(name, Counter()).update(counts)
        frequencies.update(tokens)
        if len(tokens) == 1:
            edges[(-1, -1)] += 1
            diagnostic['singleton_frame_floor_units'] += 1
        else:
            edges.update(zip(tokens, tokens[1:]))
        if retain:
            decoded.append((name, ordinal, tokens))
    diagnostic['score_units'] = sum(edges.values())
    return edges, frequencies, diagnostic, by_message, decoded


def candidate_setting(mask, framing, reverse, phase, alphabet, corpus):
    return {'one_mask': mask, 'one_orientations': [d for d in range(5) if (mask >> d) & 1],
            'zero_orientations': [d for d in range(5) if not (mask >> d) & 1],
            'framing': framing, 'direction': 'reverse_each_frame' if reverse else 'forward_each_frame',
            'phase': phase, 'alphabet': alphabet, 'corpus': corpus, 'bit_order': 'MSB_first'}


def decode_details(decoded, alphabet):
    totals, per_message, previews = Counter(), {}, []
    for name, ordinal, tokens in decoded:
        counts = per_message.setdefault(name, Counter())
        text = []
        for token in tokens:
            if token < 0:
                state, symbol = 'UNKNOWN', '?'
            elif token >= len(alphabet):
                state, symbol = 'INVALID_UNUSED', f'<{token}>'
            else:
                state, symbol = 'LETTER', alphabet[token]
            counts[state] += 1
            totals[state] += 1
            text.append(symbol)
        counts['slots'] += len(tokens)
        if len(previews) < 12:
            previews.append({'message': name, 'frame': ordinal, 'first80_slots': ''.join(text[:80]),
                             'slots': len(tokens)})
    return {'totals': dict(totals), 'per_message': {name: dict(v) for name, v in per_message.items()},
            'previews': previews,
            'complete_decoder': totals['UNKNOWN'] == totals['INVALID_UNUSED'] == 0}


def evaluate(framed, models, message_names, retain=False):
    best, by_alphabet = None, {}
    eligible_readings = 0
    for framing, reverse, phase, mask in itertools.product(FRAMINGS, (False, True), range(5), MASKS):
        edges, frequencies, diagnostic, by_message, decoded = frame_statistics(
            framed[framing], mask, phase, reverse, retain)
        complete_enough = (diagnostic['score_units'] > 0 and
                           all(by_message.get(name, {}).get('complete_groups', 0) >= 2 for name in message_names))
        for alphabet_name, alphabet in ALPHABETS.items():
            char = {code: alphabet[code] if 0 <= code < len(alphabet) else None for code in frequencies}
            distinct = {c for c in char.values() if c is not None}
            if not complete_enough or len(distinct) < 2:
                continue
            eligible_readings += 1
            # The singleton pseudo-edge exists even if -1 is absent from output frequencies.
            char[-1] = None
            for corpus, (scores, floor) in models.items():
                value = math.fsum(count * scores.get((char[a], char[b]), floor)
                                  for (a, b), count in edges.items()) / diagnostic['score_units']
                entry = {'score': value, 'setting': candidate_setting(mask, framing, reverse, phase,
                                                                     alphabet_name, corpus)}
                if alphabet_name not in by_alphabet or value > by_alphabet[alphabet_name]['score']:
                    by_alphabet[alphabet_name] = entry
                if best is None or value > best['score']:
                    best = dict(entry)
                    if retain:
                        best['diagnostic'] = dict(diagnostic)
                        best['message_diagnostic'] = {name: dict(d) for name, d in by_message.items()}
                        best['decoded'] = decode_details(decoded, alphabet)
                        best['floor_score_units'] = sum(n for (a, b), n in edges.items()
                                                       if char[a] is None or char[b] is None)
                        best['distinct_valid_letters'] = len(distinct)
    if best is None:
        raise ValueError('No meaningful complete groups; no substitute menu is allowed.')
    best['eligible_readings'] = eligible_readings
    best['scored_columns'] = 2 * eligible_readings
    if retain:
        best['per_alphabet_menu_maxima'] = by_alphabet
        best['frame_counts'] = {f: len(v) for f, v in framed.items()}
    return best


def implementation_checks():
    assert len(ALPHABETS['supplied_24_IJ_UV_merged']) == 24
    assert 'J' not in ALPHABETS['supplied_24_IJ_UV_merged'] and 'V' not in ALPHABETS['supplied_24_IJ_UV_merged']
    assert len(ALPHABETS['conventional_26']) == 26
    assert ALPHABETS['supplied_24_IJ_UV_merged'][8] == 'I'
    assert ALPHABETS['supplied_24_IJ_UV_merged'][19] == 'U'
    assert ALPHABETS['supplied_24_IJ_UV_merged'][23] == 'Z'
    for value in range(32):
        digits = tuple(int(c) for c in format(value, '05b'))
        tokens, diagnostic = group_tokens(digits, 2, 0, False)
        assert tokens == [value] and diagnostic['complete_groups'] == 1
        assert group_tokens(digits, 29, 0, False)[0] == [31 - value]
    cases = [((), 4, []), ((0,), 0, [-1]), ((0,), 4, [-1]),
             ((0, 1, 0, 1, 1), 0, [11]), ((0, 1, 0, 1, 1), 1, [-1, -1]),
             ((0, 1, 0, 1, 1, 0), 1, [-1, 22])]
    for digits, phase, expected in cases:
        assert group_tokens(digits, 2, phase, False)[0] == expected
    assert group_tokens((0, 1, 0, 1, 1), 2, 0, True)[0] == [26]
    edges, _, diagnostic, _, _ = frame_statistics(
        [('x', 0, (0, 0, 0, 0, 0)), ('x', 1, (0,))], 2, 0, False, True)
    assert edges == {(-1, -1): 2} and diagnostic['singleton_frame_floor_units'] == 2
    assert len(MASKS) == 30 and all(31 - mask in MASKS for mask in MASKS)
    assert 30 * 5 * 2 * 2 * 2 == 1200
    return {'all32_MSB_values_and_complements_checked': True,
            'prefix_tail_empty_singleton_cases_checked': len(cases),
            'reverse_cells_checked': True, 'singletons_floor_and_no_frame_join_checked': True,
            '30_nonconstant_classifiers_including_complements': True,
            'both_literal_alphabet_lengths_and_I_U_Z_positions_checked': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101057)
    args = parser.parse_args()
    assert args.nulls == 199
    started = time.monotonic()
    assert not any((OUT / n).exists() for n in ('SOURCE_TABLE.json', 'INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    checks = implementation_checks()
    local_inputs = {path: receipt(ROOT / path) for path in ROOT_INPUTS}
    prior_path = ROOT / EXACT_PRIOR_RECEIPT
    if prior_path.exists():
        local_inputs[EXACT_PRIOR_RECEIPT] = receipt(prior_path)
        prior = json.loads(prior_path.read_text('utf-8-sig'))
        prior_scope = prior['menu']
    else:
        prior_scope = 'Exact named A24 receipt is absent; no fallback result was accessed.'
    stream, stream_receipt = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams')
    model, model_receipt = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model')
    verify, verify_receipt = guarded_function(ROOT / 'scripts/tier1_binary_runs.py', 'verify_packet')
    frames, frames_receipt = guarded_function(ROOT / 'scripts/tier1_binary_runs.py', 'framed_messages')
    packet_path = WORK / 'data/derived/messages.json'
    local_inputs['data/derived/messages.json'] = receipt(packet_path)
    for name, path in CORPORA.items():
        local_inputs[path] = receipt(WORK / path)
    source = source_table()
    menu = {
        'one_masks': list(MASKS), 'classifier': '(mask >> orientation) &1; canonical orientations0center1up2right3down4left',
        'classifier_complements': 'All30 nonconstant classifiers; complements kept because letters change. No variable runs.',
        'phases': list(range(5)), 'phase_scope': 'One shared phase per candidate across all frames/messages.',
        'directions': ['forward_each_frame', 'reverse_each_frame'],
        'framings': list(FRAMINGS), 'alphabets': ALPHABETS, 'bit_order': 'MSB_first',
        'mapping_readings': 1200, 'corpus_models': 2, 'maximum_scored_columns': 2400,
        'header_rule': 'Remove first16 canonical trigrams via music.streams, before framing/reversal; no centre removal.',
        'canonical': 'Nine whole body streams of leading-zero trigram base5 digits; no cross-message pairing.',
        'physical': 'Each contiguous surviving physical-row fragment separate; removed header cells are gaps, never zero padding.',
        'incomplete_rule': 'Every nonempty phase-prefix segment and remaining incomplete tail block yields one UNKNOWN output slot; all unmatched cells counted. No prefix/tail deletion or resynchronization.',
        'unused_codes': 'All complete values24..31 in24 table or26..31 in26 table remain INVALID_UNUSED slots; never dropped.',
        'eligibility': 'At least2 complete five-bit groups in every original message, at least2 distinct valid letters globally, positive score denominator.',
        'score': 'Unchanged S07 joint add-one bigram log score, averaged over within-frame adjacent output slots; INVALID/UNKNOWN neighbors use corpus floor. Each nonempty singleton frame contributes one floor unit even if its single token is valid.',
        'boundary': 'No cross-frame/cross-message edges and no inserted spaces; candidate output never collapsed.',
        'primary': 'Whole tested menu maximum including both corpus choices; SIGNAL only if matched-null add-one p<=.01.',
        'validity': 'Valid-code density is descriptive only; not the old all-block range-membership screen and not a significance statistic.',
        'post_evaluation_extensions': 'None: no V-representative run, bit reversal, third alphabet, tuned classifier/scorer or fitted per-message phase.',
    }
    record = {
        'tier': 1, 'idea': 'A57', 'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'exact_input_allowlist': local_inputs,
        'guarded_helpers': [stream_receipt, model_receipt, verify_receipt, frames_receipt],
        'prior_A24_receipt_present': prior_path.exists(), 'prior_A24_scope': prior_scope,
        'old_Bacon_map_scope': {
            'named_nodes': ['bacon-orientation', 'bacon-common-framing', 'bacon-independent-framings'],
            'old_test': '30 classifiers, fixed historical24 table, canonical digits; strict complete-block code membership. Common direction/phase intersection fails; independent body phases allow one syntax-only survivor. Partial ends ignored.',
            'new_observation': 'Penalized language content over all-nine H16 canonical/physical frames and supplied24/26 tables, calibrated to common-label full-menu null.',
            'not_repeated': 'No invalid-code-range intersection or body-specific framing selection is used or claimed as new.',
        },
        'source_table': source, 'menu': menu,
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'One uniform permutation of canonical labels0..82, same across all nine messages; expand relabeled values as three base5 digits and reconstruct original physical cells, then same H16 mask/framing/scoring menu.',
                 'preserves': ['all message lengths and label equalities', 'shared header label equalities before identical suppression',
                               'no adjacent label repeats', 'ragged physical geometry and masked gaps'],
                 'does_not_preserve': 'Original eye-direction marginal counts; the null tests the canonical assignment beyond generic label geometry.'},
        'implementation_checks_before_actual_evaluation': checks,
        'limits': ['All-nine reused, exposed data; no fresh holdout, recovery, independent review or exclusion.',
                   'The carrier-to-bit classifier is hypothetical, not an independently authored Noita rule.',
                   'U is the supplied fixed representative of U/V; exact scanned primary table was not freshly visually inspected.',
                   'Conventional26 alphabet is an experimental modern table without historical Bacon attribution.',
                   'Incomplete groups and unused codes are penalized; readable fragments or high validity alone cannot establish a solution.',
                   'Only exact named old map scope/A24 receipt and guarded definitions were read; no old Bacon result payloads or synthetic truth were opened.'],
        'script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library; exact guarded helper FunctionDefs only.',
        'regenerate': f'python scripts/tier1_bacon.py --nulls {args.nulls} --seed {args.seed}',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'SOURCE_TABLE.json', source)
    write_json(OUT / 'INPUTS.json', record)
    packet = json.loads(packet_path.read_text('utf-8-sig'))
    verify(packet)
    messages = packet['messages']
    models = {name: model(WORK / path) for name, path in CORPORA.items()}
    actual_frames = frames(messages, list(range(83)), stream)
    actual = evaluate(actual_frames, models, tuple(messages), retain=True)
    rng, null_results = random.Random(args.seed), []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        null_frames = frames(messages, permutation, stream)
        null_results.append(evaluate(null_frames, models, tuple(messages)))
        if (trial + 1) % 20 == 0:
            print(f'null {trial + 1}/{args.nulls}', flush=True)
    values = [r['score'] for r in null_results]
    exceedances = sum(n >= actual['score'] for n in values)
    p_value = (1 + exceedances) / (1 + args.nulls)
    result = {
        'tier': 1, 'idea': 'A57', 'result': 'SIGNAL' if p_value <= .01 else 'NOTHING',
        'best_score': actual['score'], 'exceedances': exceedances, 'nulls': args.nulls,
        'p_add_one': p_value, 'null_mean': sum(values) / len(values),
        'null_min': min(values), 'null_max': max(values), 'seed': args.seed,
        'tested_readings': 1200, 'corpus_models': 2, 'maximum_scored_columns': 2400,
        'actual': actual, 'null_menu_maxima': null_results,
        'coverage': {'messages': len(messages),
                     'body16_cells': sum(len(s) for _, _, s in actual_frames['canonical_digits']),
                     'canonical_body_frames': len(actual_frames['canonical_digits']),
                     'physical_body_fragments': len(actual_frames['physical_rows'])},
        'menu': menu, 'null_definition': record['null'],
        'duplicate_scope': record['old_Bacon_map_scope'],
        'source_table_path': str(OUT / 'SOURCE_TABLE.json'),
        'source_table_sha256': sha((OUT / 'SOURCE_TABLE.json').read_bytes()),
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()),
        'source_script': record['script'], 'implementation_checks': checks,
        'limits': record['limits'], 'dependencies': record['dependencies'],
        'regenerate': record['regenerate'], 'generated_manifest': [],
        'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('idea', 'result', 'best_score', 'exceedances', 'nulls',
                                            'p_add_one', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
