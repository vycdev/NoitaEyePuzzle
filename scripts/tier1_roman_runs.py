"""A61 Tier1: strict experimental Roman IVXL closed runs to A1Z26.

python scripts/tier1_roman_runs.py --nulls 199 --seed-common 202610106101 --seed-mask 202610106102
No authored Noita/Roman hint claim, additive fallback, space inference or fitting.
"""
import argparse
import ast
from collections import Counter, defaultdict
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
OUT = WORK / 'results/tier1_roman_runs_20261010'
FRAMINGS = ('canonical_digits', 'physical_rows')
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ROOT_INPUTS = ('notes/IDEAS.md', 'data/research-map.json',
               'scripts/tier1_music.py', 'scripts/tier1_themes.py',
               'scripts/tier1_vowel_features.py', 'results/tier1_themes_20261010/RESULT.json')
FLOOR_TOKEN = ('FLOOR_SINGLETON', ())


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
    source_segment = ast.get_source_segment(source, selected[0]).replace('\r\n', '\n').replace('\r', '\n')
    return namespace[name], {'path': str(path.resolve()), 'function': name,
                             'normalized_function_source_sha256': sha(source_segment.encode('utf-8')),
                             'scope': 'Exactly this pure FunctionDef; no module imports/main or other experiment execution.'}


def roman_spelling(number):
    assert 1 <= number <= 89
    text = ''
    for value, symbols in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while number >= value:
            text += symbols
            number -= value
    assert number == 0
    return text


def roman_chart():
    chart = {roman_spelling(n): n for n in range(1, 90)}
    assert len(chart) == 89 and all(set(s) <= set('IVXL') for s in chart)
    return chart


def raw_tokens(sequence, reverse=False):
    """Strictly closed between two centres; every open/empty fragment retained."""
    seq = sequence[::-1] if reverse else sequence
    text = ''.join(map(str, seq))
    assert set(text) <= set('01234')
    centres = text.count('0')
    tokens, diagnostic = [], Counter(input_cells=len(seq), centre_cells=centres)
    if not text:
        tokens.append(('UNKNOWN_EMPTY_FRAME', ()))
    elif not centres:
        tokens.append(('UNKNOWN_BOTH_OPEN', tuple(seq)))
        diagnostic['both_open_arrow_cells'] += len(seq)
    else:
        pieces = text.split('0')
        if pieces[0]:
            run = tuple(int(c) for c in pieces[0])
            tokens.append(('UNKNOWN_OPEN_PREFIX', run))
            diagnostic['open_prefix_arrow_cells'] += len(run)
        for piece in pieces[1:-1]:
            run = tuple(int(c) for c in piece)
            tokens.append(('CLOSED', run))
            diagnostic['closed_tokens'] += 1
            diagnostic['closed_arrow_cells'] += len(run)
            diagnostic['empty_closed_tokens'] += not run
        if pieces[-1]:
            run = tuple(int(c) for c in pieces[-1])
            tokens.append(('UNKNOWN_OPEN_TAIL', run))
            diagnostic['open_tail_arrow_cells'] += len(run)
        if not tokens:
            tokens.append(('UNKNOWN_BOUNDARY_ONLY', ()))
    diagnostic['output_slots'] = len(tokens)
    diagnostic['open_or_frame_UNKNOWN_slots'] = sum(kind != 'CLOSED' for kind, _ in tokens)
    assert sum(len(run) for _, run in tokens) + centres == len(seq)
    return tokens, diagnostic


def interpret(token, assignment, chart):
    kind, run = token
    if kind != 'CLOSED':
        return None, kind, None
    if not run:
        return None, 'UNKNOWN_EMPTY_CLOSED', None
    spelling = ''.join(assignment[d - 1] for d in run)
    number = chart.get(spelling)
    if number is None:
        return None, 'UNKNOWN_INVALID_ROMAN', None
    if not 1 <= number <= 26:
        return None, 'UNKNOWN_OUTSIDE_A1Z26', number
    return chr(64 + number), 'LETTER', number


def frame_statistics(frames, reverse, retain=False):
    edges, frequencies, diagnostic = Counter(), Counter(), Counter()
    by_message, decoded = {}, []
    for name, ordinal, seq in frames:
        tokens, counts = raw_tokens(seq, reverse)
        diagnostic.update(counts)
        by_message.setdefault(name, Counter()).update(counts)
        frequencies.update(tokens)
        if len(tokens) == 1:
            edges[(FLOOR_TOKEN, FLOOR_TOKEN)] += 1
            diagnostic['singleton_frame_floor_units'] += 1
        else:
            edges.update(zip(tokens, tokens[1:]))
        if retain:
            decoded.append((name, ordinal, tokens))
    diagnostic['score_units'] = sum(edges.values())
    return edges, frequencies, diagnostic, by_message, decoded


def framed_messages(messages, permutation, streams):
    out = {f: [] for f in FRAMINGS}
    for name, message in messages.items():
        framed = streams({name: message}, permutation)
        for kind in FRAMINGS:
            assert sum(map(len, framed[kind])) == 3 * (len(message['values']) - 16)
            out[kind].extend((name, ordinal, tuple(int(c) for c in text))
                             for ordinal, text in enumerate(framed[kind]))
    return out


def centre_pattern(framed):
    return {f: [(name, ordinal, tuple(d == 0 for d in seq)) for name, ordinal, seq in frames]
            for f, frames in framed.items()}


def decoded_details(decoded, assignment, chart):
    totals, per_message, previews = Counter(), {}, []
    numeral_counts = Counter()
    for name, ordinal, tokens in decoded:
        counts, text = per_message.setdefault(name, Counter()), []
        for token in tokens:
            character, state, number = interpret(token, assignment, chart)
            counts[state] += 1
            totals[state] += 1
            if number is not None:
                numeral_counts[number] += 1
            text.append(character if character is not None else '?')
        counts['slots'] += len(tokens)
        if len(previews) < 12:
            previews.append({'message': name, 'frame': ordinal, 'first90_slots': ''.join(text[:90]),
                             'slots': len(tokens)})
    return {'totals': dict(totals), 'per_message': {n: dict(c) for n, c in per_message.items()},
            'valid_Roman_number_counts': dict(sorted(numeral_counts.items())), 'previews': previews,
            'complete_decoder': sum(c for n, c in totals.items() if n != 'LETTER') == 0}


def evaluate(framed, models, names, chart, assignments, retain=False):
    best, eligible = None, 0
    for kind, reverse in itertools.product(FRAMINGS, (False, True)):
        edges, frequencies, diagnostic, by_message, decoded = frame_statistics(framed[kind], reverse, retain)
        complete_enough = (diagnostic['score_units'] > 0 and
                           all(by_message.get(name, {}).get('closed_tokens', 0) >= 2 for name in names))
        for assignment in assignments:
            values = {token: interpret(token, assignment, chart)[0] for token in frequencies}
            distinct = {c for c in values.values() if c is not None}
            if not complete_enough or len(distinct) < 2:
                continue
            eligible += 1
            values[FLOOR_TOKEN] = None
            for language, (scores, floor) in models.items():
                score = math.fsum(count * scores.get((values[a], values[b]), floor)
                                  for (a, b), count in edges.items()) / diagnostic['score_units']
                if best is None or score > best['score']:
                    best = {'score': score, 'setting': {'framing': kind,
                            'direction': 'reverse_each_frame' if reverse else 'forward_each_frame',
                            'arrow_to_Roman': {str(d): assignment[d - 1] for d in range(1, 5)},
                            'corpus': language}}
                    if retain:
                        best['diagnostic'] = dict(diagnostic)
                        best['message_diagnostic'] = {n: dict(v) for n, v in by_message.items()}
                        best['decoded'] = decoded_details(decoded, assignment, chart)
                        best['distinct_valid_letters'] = len(distinct)
                        best['floor_score_units'] = sum(count for (a, b), count in edges.items()
                                                        if values[a] is None or values[b] is None)
    if best is None:
        # An all-ineligible control has no valid observation; use the best model
        # floor as its penalized maximum. Actual ineligibility is UNCLEAR.
        best = {'score': max(floor for _, floor in models.values()), 'setting': None}
    best['eligible_readings'] = eligible
    best['scored_columns'] = 2 * eligible
    if retain:
        best['frame_counts'] = {f: len(v) for f, v in framed.items()}
    return best


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    for message in packet['messages'].values():
        seen = set()
        for j, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83 and trigram['index'] == j and message['values'][j] == value
            digits = [value // 25, value // 5 % 5, value % 5]
            assert trigram['digits'] == digits and len(trigram['coordinates']) == 3
            for (row, column), digit in zip(trigram['coordinates'], digits):
                assert message['rows'][row][column] == digit and (row, column) not in seen
                seen.add((row, column))
        assert len(seen) == sum(len(row) for row in message['rows'])
        assert not any(a == b for a, b in zip(message['values'], message['values'][1:]))
    assert len(packet['messages']) == 9


def implementation_checks(chart, mask_helpers):
    positives = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'IX': 9, 'X': 10,
                 'XIV': 14, 'XXVI': 26, 'XXVII': 27, 'XL': 40, 'XLIX': 49,
                 'L': 50, 'LXXXVIII': 88, 'LXXXIX': 89}
    negatives = ['', 'IIII', 'VIIII', 'IIX', 'VX', 'VV', 'IL', 'IC', 'XLXL', 'LXXXX', 'XC', 'IVI', 'M', '0']
    assert all(chart.get(s) == n for s, n in positives.items())
    assert all(s not in chart for s in negatives)
    assignment = tuple('IVXL')
    assert interpret(('CLOSED', (1, 2)), assignment, chart) == ('D', 'LETTER', 4)
    assert interpret(('CLOSED', (3, 3, 2, 1)), assignment, chart) == ('Z', 'LETTER', 26)
    assert interpret(('CLOSED', (3, 4)), assignment, chart) == (None, 'UNKNOWN_OUTSIDE_A1Z26', 40)
    assert interpret(('CLOSED', ()), assignment, chart)[1] == 'UNKNOWN_EMPTY_CLOSED'
    cases = [((0, 1, 2, 0, 3, 0), ['CLOSED', 'CLOSED']),
             ((1, 0, 1, 0, 2), ['UNKNOWN_OPEN_PREFIX', 'CLOSED', 'UNKNOWN_OPEN_TAIL']),
             ((1, 2), ['UNKNOWN_BOTH_OPEN']), ((0, 1, 2), ['UNKNOWN_OPEN_TAIL']),
             ((0, 0), ['CLOSED']), ((0,), ['UNKNOWN_BOUNDARY_ONLY']),
             ((), ['UNKNOWN_EMPTY_FRAME'])]
    for sequence, kinds in cases:
        tokens, diagnostic = raw_tokens(sequence)
        assert [kind for kind, _ in tokens] == kinds
        assert diagnostic['input_cells'] == len(sequence)
    tokens, _ = raw_tokens((0, 1, 2, 0, 3, 0))
    assert [interpret(t, assignment, chart)[0] for t in tokens] == ['D', 'J']
    reversed_tokens, _ = raw_tokens((0, 1, 2, 0, 3, 0), True)
    assert [interpret(t, assignment, chart)[0] for t in reversed_tokens] == ['J', 'F']
    edges, _, stats, _, _ = frame_statistics([('x', 0, (0, 1, 0)), ('x', 1, (0,))], False, True)
    assert edges == {(FLOOR_TOKEN, FLOOR_TOKEN): 2} and stats['singleton_frame_floor_units'] == 2
    groups = mask_helpers['centre_groups']()
    assert sorted(n for labels in groups.values() for n in labels) == list(range(83))
    rng = random.Random(202610106100)
    for _ in range(12):
        permutation = mask_helpers['mask_permutation'](rng, groups)
        assert sorted(permutation) == list(range(83))
        assert all(mask_helpers['zero_mask'](a) == mask_helpers['zero_mask'](b)
                   for a, b in enumerate(permutation))
    return {'positive_Roman_fixtures': positives, 'negative_Roman_fixtures': negatives,
            'strict1_to89_chart_bijection': True, 'A1Z26_range_and_empty_checks': True,
            'open_closed_zero_empty_frame_cases': len(cases), 'reverse_grammar_check': True,
            'singleton_floor_no_frame_join_check': True,
            '12_synthetic_centre_mask_bijections_checked_before_actual': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed-common', type=int, default=202610106101)
    parser.add_argument('--seed-mask', type=int, default=202610106102)
    args = parser.parse_args()
    assert args.nulls == 199
    assert not any((OUT / n).exists() for n in ('SOURCE_RULES.json', 'INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    chart, assignments = roman_chart(), list(itertools.permutations('IVXL'))
    assert len(assignments) == 24
    namespace = {'Counter': Counter, 'defaultdict': defaultdict, 'math': math, 'unicodedata': unicodedata}
    helper_receipts, mask_helpers = [], {}
    for name in ('zero_mask', 'centre_groups', 'mask_permutation'):
        function, desc = guarded_function(ROOT / 'scripts/tier1_vowel_features.py', name, namespace)
        mask_helpers[name] = function
        helper_receipts.append(desc)
    streams, desc = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams', namespace)
    helper_receipts.append(desc)
    model, desc = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model', namespace)
    helper_receipts.append(desc)
    checks = implementation_checks(chart, mask_helpers)
    source = {
        'idea': 'A61', 'provenance': 'Supplied fixed experimental canonical Roman normalization; no primary historical spelling-table verification or authored Noita hint claim.',
        'grammar': 'Exactly the canonical greedy spellings1..89 over L,XL,X,IX,V,IV,I in that ordered value list. Closed string must equal one chart spelling; never additive fallback.',
        'range': [1, 89], 'source_alphabet': 'IVXL',
        'excluded_symbols': 'C,D,M and any non-IVXL symbol',
        'chart': [{'integer': n, 'canonical': roman_spelling(n),
                   'A1Z26_letter': chr(64 + n) if n <= 26 else None} for n in range(1, 90)],
        'nonletter_rule': '0/empty, invalid spellings and parsed integers27..89 remain UNKNOWN; no inferred zero/27 space.',
        'source_fixtures_before_actual_evaluation': checks,
        'table_scope': 'Conventional restricted grammar as an experimental normalization, not a historical-family exclusion.',
    }
    source_bytes = json.dumps(source, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
    local_inputs = {name: receipt(ROOT / name) for name in ROOT_INPUTS}
    old = json.loads((ROOT / 'results/tier1_themes_20261010/RESULT.json').read_text('utf-8-sig'))
    packet_path = WORK / 'data/derived/messages.json'
    local_inputs['data/derived/messages.json'] = receipt(packet_path)
    for name, path in CORPORA.items():
        local_inputs[path] = receipt(WORK / path)
    groups = mask_helpers['centre_groups']()
    menu = {
        'arrow_assignments': 'All24 bijections of actual1up2right3down4left to I,V,X,L; centre0 is a delimiter.',
        'framings': list(FRAMINGS), 'directions': ['forward_each_frame', 'reverse_each_frame'],
        'mapping_readings': 96, 'corpus_models': 2, 'maximum_scored_columns': 192,
        'header': 'Suppress first16 canonical trigrams via music.streams before framing/reversal; exact physical gaps retained.',
        'closed_run_rule': 'Only between consecutive centre0 cells within one fixed frame; every empty/short/invalid closed run retained.',
        'open_rule': 'Nonempty initial prefix/final tail are UNKNOWN; a no-centre nonempty frame is one both-open UNKNOWN, not a closed number.',
        'frame_edge_cases': 'A boundary-only single-centre or empty source frame yields one UNKNOWN singleton. Empty prefix/tail adds no extra token. No frame joining.',
        'raw_cell_accounting': 'All arrow cells lie in exactly one closed/open token; all centre cells recorded separately. No deletion, padding, fitted boundaries or offsets.',
        'numeral_rule': 'Exact SOURCE_RULES chart1..89; integers1..26 only become A..Z. >26, empty and invalid closed strings UNKNOWN.',
        'eligibility': 'At least2 closed token slots per original message pooled across its frames, >=2 distinct valid letters globally, positive score denominator.',
        'score': 'Unchanged S07 joint add-one bigram log model; mean within-frame neighboring output tokens, UNKNOWN neighbors floor; singleton frame contributes one floor unit even for a valid token.',
        'all_ineligible_control': 'If a control has no eligible reading, its menu maximum is the best corpus floor. All-ineligible actual input is UNCLEAR.',
        'primary': 'Same entire96-reading/two-corpus maximum for actual and each control law; conservative p=max(p_common,p_exact_zero_mask). SIGNAL only both add-one p<=.01.',
        'interpretation': 'Language screen only; no validity-only significance gate, word-space inference, plaintext claim or game-authored mapping.',
    }
    record = {
        'tier': 1, 'idea': 'A61', 'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'exact_local_input_allowlist': local_inputs, 'guarded_helpers': helper_receipts,
        'source_rules_semantic_sha256': sha(source_bytes), 'source': source,
        'duplicate_scope': {'S07_named_receipt_attestation': 'Root notes/IDEAS.md explicitly links results/tier1_themes_20261010/RESULT.json.',
                            'S07_result': old['result'], 'S07_p': old['p_add_one'], 'S07_codebooks': old['candidate_count'],
                            'new_rule': 'S07 summed scalar Horus weights or applied literal label offsets. A61 instead requires ordered strict Roman syntax in centre-delimited closed runs.'},
        'menu': menu,
        'null_laws': {
            'common_labels': 'Uniform permutation of0..82 shared across all nine messages; reconstruct3-digit base5 cells at original physical coordinates then identical H16 frames and full menu.',
            'centre_mask_labels': 'Partition0..82 by exact three-digit zero mask; independent uniform shuffle within every class, one common bijection for all messages. Every original centre position/run length is fixed; full menu recomputed.',
            'shared_preservation': ['all lengths and label equalities', 'shared header equality before identical suppression',
                                    'no adjacent repeated labels', 'ragged geometry and header gaps'],
        },
        'centre_mask_partition': [{'zero_digit_mask': list(mask), 'labels': labels} for mask, labels in groups.items()],
        'seeds': {'common_labels': args.seed_common, 'centre_mask_labels': args.seed_mask},
        'nulls_per_law': args.nulls, 'implementation_checks_before_actual_evaluation': checks,
        'limits': ['All-nine previously exposed input; no blind holdout, recovery, independent review or cipher-family exclusion.',
                   'Eye/I Roman pun, arrow assignment, centre boundaries and A1Z26 are experimental assumptions, not independently authored Noita hints.',
                   'Restricted strict canonical grammar is supplied as a fixed normalization; no primary historical table attribution is invented.',
                   'Valid short runs or accidental words do not promote the screen; both full-menu controls must pass.',
                   'No primary source/game execution, word fitting, alternate additive notation or space inference.',
                   'Only ledger/map and their attested exact S07 receipt were used for duplicate scope; vowel helper was used only for zero-mask null definitions.'],
        'source_script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library, exact guarded music.streams/themes.model and vowel-feature zero-mask functions.',
        'regenerate': f'python scripts/tier1_roman_runs.py --nulls {args.nulls} --seed-common {args.seed_common} --seed-mask {args.seed_mask}',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'SOURCE_RULES.json', source)
    write_json(OUT / 'INPUTS.json', record)
    packet = json.loads(packet_path.read_text('utf-8-sig'))
    verify_packet(packet)
    messages = packet['messages']
    models = {name: model(WORK / path) for name, path in CORPORA.items()}
    actual_frames = framed_messages(messages, list(range(83)), streams)
    actual_pattern = centre_pattern(actual_frames)
    actual = evaluate(actual_frames, models, tuple(messages), chart, assignments, retain=True)
    controls, null_results = {}, {}
    for law, seed in (('common_labels', args.seed_common), ('centre_mask_labels', args.seed_mask)):
        rng, maxima = random.Random(seed), []
        for trial in range(args.nulls):
            if law == 'common_labels':
                permutation = list(range(83))
                rng.shuffle(permutation)
            else:
                permutation = mask_helpers['mask_permutation'](rng, groups)
            framed = framed_messages(messages, permutation, streams)
            if law == 'centre_mask_labels':
                assert centre_pattern(framed) == actual_pattern
            maxima.append(evaluate(framed, models, tuple(messages), chart, assignments))
            if (trial + 1) % 50 == 0:
                print(f'{law} null {trial + 1}/{args.nulls}', flush=True)
        values = [r['score'] for r in maxima]
        exceed = sum(value >= actual['score'] for value in values)
        controls[law] = {'nulls': args.nulls, 'seed': seed, 'exceedances': exceed,
                         'p_add_one': (exceed + 1) / (args.nulls + 1),
                         'mean': sum(values) / len(values), 'min': min(values), 'max': max(values),
                         'all_ineligible_controls': sum(r['eligible_readings'] == 0 for r in maxima)}
        null_results[law] = maxima
    conservative = max(n['p_add_one'] for n in controls.values())
    result = {
        'tier': 1, 'idea': 'A61', 'result': 'UNCLEAR' if not actual['eligible_readings'] else
                                             'SIGNAL' if conservative <= .01 else 'NOTHING',
        'best_score': actual['score'], 'controls': controls, 'conservative_p_max': conservative,
        'tested_readings': 96, 'corpus_models': 2, 'maximum_scored_columns': 192,
        'actual': actual, 'null_menu_maxima': null_results, 'menu': menu,
        'coverage': {'messages': len(messages), 'body16_cells': sum(len(s) for _, _, s in actual_frames['canonical_digits']),
                     'canonical_body_frames': len(actual_frames['canonical_digits']),
                     'physical_body_fragments': len(actual_frames['physical_rows'])},
        'null_laws': record['null_laws'], 'centre_mask_partition_sizes': [len(g) for g in groups.values()],
        'duplicate_scope': record['duplicate_scope'], 'source_rules_semantic_sha256': sha(source_bytes),
        'source_rules_receipt_sha256': sha((OUT / 'SOURCE_RULES.json').read_bytes()),
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': record['source_script'],
        'source_fixtures': checks, 'limits': record['limits'], 'generated_manifest': [],
        'dependencies': record['dependencies'], 'regenerate': record['regenerate'],
        'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('idea', 'result', 'best_score', 'controls',
                                            'conservative_p_max', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
