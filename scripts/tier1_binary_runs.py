"""A24 Tier1 binary alternating-run lengths as literal integers/nibble pairs.

Distinct from A20's centre-delimited base4 contents and A33's Fibonacci words.
Only guarded music framing/themes model definitions are executed; no experiments,
private inputs, game code, arbitrary modulo, fitted alphabet or recovery search.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import re
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_binary_runs.py'
OUTPUT = 'results/tier1_binary_runs_20261010'
SEED = 2026101024
NULLS = 199
MASKS = tuple(range(2, 31, 2))
FRAMINGS = ('physical_rows', 'canonical_digits')
DIRECTIONS = ('forward', 'reverse')
ROOT_FILES = (
    'notes/IDEAS.md', 'data/research-map.json',
    'scripts/tier1_music.py', 'scripts/tier1_themes.py',
    'scripts/tier1_run_integers.py', 'scripts/tier1_fibonacci.py',
    'results/tier1_run_integers_20261010/INPUTS.json',
    'results/tier1_run_integers_20261010/RESULT.json',
    'results/tier1_fibonacci_20261010/INPUTS.json',
    'results/tier1_fibonacci_20261010/RESULT.json',
)
CORPORA = {
    'english': 'data/reference_texts/kalevala_english_pg5186.txt',
    'finnish': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
INTERPRETATIONS = tuple(
    [('single_run', origin, offset, None) for origin in (0, -1) for offset in (0, 32, 64)]
    + [('nibble_pair', origin, offset, endian) for origin in (0, -1)
       for offset in (0, 32) for endian in ('big', 'little')]
)
MENU = {
    'one_masks': list(MASKS), 'classifier': 'bit(d) = (one_mask >> d) & 1',
    'classifier_aliases': 'All30 nonconstant classifiers modulo bit complement. Runs and positional pairs do not depend on bit polarity; representative masks set centre0 to bit0.',
    'framings': list(FRAMINGS), 'directions': list(DIRECTIONS),
    'headers': 'First16 canonical labels/48 corresponding cells per message suppressed before framing.',
    'physical': 'Exact music.streams physical row fragments, split at masked gaps; no cross-row or cross-gap joining.',
    'canonical': 'Each complete body in listed canonical trigram-digit order; leading zeros kept.',
    'run_rule': 'At the declared frame start count a run from1. A bit transition closes/emits its positive length and starts the next run. EOF does not terminate the final run: its measured suffix is UNKNOWN.',
    'single_run': {'origins': [0, -1], 'ASCII_offsets': [0, 32, 64],
                   'arithmetic': 'byte = closed_length + origin + offset, valid only0..255'},
    'nibble_pair': {'origins': [0, -1], 'ASCII_offsets': [0, 32], 'endian': ['big', 'little'],
                    'grouping': 'Consecutive runs from the first run; no phase shift, no bit0/bit1 sorting. Each adjusted length must be0..15. Big:16*a+b; little:16*b+a, then add ASCII offset.',
                    'incomplete': 'A pair containing the unclosed final run or an unmatched trailing run is one UNKNOWN token, never dropped.'},
    'overflow': 'Literal arithmetic only; out-of-byte or out-of-nibble range is INVALID. No clipping, modulo, resynchronization or alphabet substitution.',
    'interpretations_per_classifier_frame_direction': len(INTERPRETATIONS),
    'mapping_settings': len(MASKS) * len(FRAMINGS) * len(DIRECTIONS) * len(INTERPRETATIONS),
    'corpus_settings': 2,
    'primary': 'Maximum mean fixed themes.model joint-bigram log probability over all within-fragment adjacent emitted tokens and both corpora. INVALID/UNKNOWN/out-of-model events retain corpus floor and denominator.',
    'scorer': 'Unchanged NFC uppercase space+A-Z+ÅÄÖ, corpus spaces collapsed, add-one joint-bigram model. Candidate bytes uppercase only; output spaces are not collapsed.',
    'eligibility': 'At least2 tokens (including UNKNOWN) per message and at least1 scored within-fragment edge pooled across messages. Same rule for actual and nulls.',
    'printable_diagnostic': 'Maximum fraction of emitted token slots giving ASCII32..126 over the complete mapping menu. UNKNOWN/INVALID are not printable; full-menu null calibrated, never an independent SIGNAL gate.',
    'decision': 'SIGNAL only if primary language whole-menu p <=.01. Printable diagnostic is descriptive and does not choose/promote a metric.',
    'null': '199 common uniform permutations of labels0..82; reconstruct base5 digits at original physical coordinates, suppress same header cells, rerun every frame/classifier/interpretation/corpus.',
    'limits': 'An explicit finite run-length hypothesis, not a claimed standard RLE format or authored Noita encoding. No5-bit Bacon word validity, centre-delimited contents or Fibonacci terminator parse.',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def normalized_sha(b):
    return sha(b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8'))


def receipt(path, b):
    return {'path': str(path), 'bytes': len(b), 'sha256': sha(b),
            'normalized_utf8_lf_sha256': normalized_sha(b)}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def guarded_function(source, name, namespace):
    tree = ast.parse(source)
    definitions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(definitions) == 1
    exec(compile(ast.Module(body=definitions, type_ignores=[]), 'exact guarded ' + name, 'exec'), namespace)
    return namespace[name]


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    for message in packet['messages'].values():
        expected = {(r, c) for r, row in enumerate(message['rows']) for c in range(len(row))}
        seen = set()
        for j, t in enumerate(message['trigrams']):
            assert t['index'] == j and t['value'] == message['values'][j]
            v = t['value']; digits = [v // 25, v // 5 % 5, v % 5]
            assert t['digits'] == digits and [message['rows'][r][c] for r, c in t['coordinates']] == digits
            for r, c in t['coordinates']:
                assert (r, c) in expected and (r, c) not in seen
                seen.add((r, c))
        assert seen == expected
    assert len(packet['messages']) == 9


def framed_messages(messages, permutation, streams):
    out = {framing: [] for framing in FRAMINGS}
    for name, message in messages.items():
        framed = streams({name: message}, permutation)
        for framing in FRAMINGS:
            assert sum(map(len, framed[framing])) == (len(message['values']) - 16) * 3
            out[framing].extend((name, j, tuple(int(c) for c in seq)) for j, seq in enumerate(framed[framing]))
    return out


def closed_runs(seq, mask):
    if not seq:
        return [], 0
    previous, length, closed = (mask >> seq[0]) & 1, 1, []
    for d in seq[1:]:
        bit = (mask >> d) & 1
        if bit == previous:
            length += 1
        else:
            closed.append(length)
            previous, length = bit, 1
    return closed, length


def run_tokens(lengths, kind):
    # The final raw run is always unclosed. None marks its retained unknown.
    raw = [*lengths, None]
    if kind == 'single_run':
        return [(value,) if value is not None else None for value in raw]
    return [tuple(raw[j:j + 2]) if len(raw[j:j + 2]) == 2 and None not in raw[j:j + 2] else None
            for j in range(0, len(raw), 2)]


def byte_value(token, interpretation):
    kind, origin, offset, endian = interpretation
    if token is None:
        return None, 'UNKNOWN'
    if kind == 'single_run':
        value = token[0] + origin + offset
    else:
        a, b = (value + origin for value in token)
        if not 0 <= a <= 15 or not 0 <= b <= 15:
            return None, 'INVALID_NIBBLE'
        value = (16 * a + b if endian == 'big' else 16 * b + a) + offset
    return (value, 'BYTE') if 0 <= value <= 255 else (None, 'INVALID_BYTE')


def token_frame_statistics(frames, mask, direction, kind):
    frequencies, edges, per_message = Counter(), Counter(), Counter()
    decoded, tails = [], []
    for name, number, seq in frames:
        if direction == 'reverse':
            seq = seq[::-1]
        lengths, tail = closed_runs(seq, mask)
        tokens = run_tokens(lengths, kind)
        frequencies.update(tokens)
        edges.update(zip(tokens, tokens[1:]))
        per_message[name] += len(tokens)
        decoded.append((name, number, tokens))
        tails.append({'message': name, 'fragment': number, 'unclosed_run_bits': tail,
                      'closed_run_count': len(lengths), 'tokens': len(tokens)})
    denominator = sum(frequencies.values())
    pair_count = sum(edges.values())
    eligible = min(per_message.values()) >= 2 and pair_count > 0
    return frequencies, edges, denominator, pair_count, eligible, decoded, tails


def setting(mask, framing, direction, interpretation, corpus=None):
    kind, origin, offset, endian = interpretation
    return {'one_mask': mask, 'one_orientations': [d for d in range(5) if mask & 1 << d],
            'zero_orientations': [d for d in range(5) if not mask & 1 << d],
            'framing': framing, 'direction': direction, 'interpretation': kind,
            'origin': origin, 'ASCII_offset': offset, 'endian': endian, 'corpus': corpus}


def details(decoded, tails, interpretation):
    per_message = {}
    previews = []
    totals = Counter()
    for name, number, tokens in decoded:
        counts = per_message.setdefault(name, Counter())
        preview = []
        for token in tokens:
            value, state = byte_value(token, interpretation)
            counts['tokens'] += 1; counts[state] += 1; totals[state] += 1
            if value is not None:
                counts['printable'] += 32 <= value <= 126
                character = chr(value).upper()
                counts['letters'] += character in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
                counts['spaces'] += value == 32
                preview.append(chr(value) if 32 <= value <= 126 else f'<BYTE{value}>')
            else:
                preview.append('<' + state + '>')
        if len(previews) < 8:
            previews.append({'message': name, 'fragment': number, 'first64_tokens': preview[:64]})
    return {'per_message': {name: dict(counts) for name, counts in per_message.items()},
            'totals': dict(totals), 'unknown_final_run_fragments': len(tails),
            'unclosed_final_run_bits': sum(t['unclosed_run_bits'] for t in tails),
            'tail_diagnostics': tails, 'previews': previews,
            'all_nine_complete_literal_decodings': totals['UNKNOWN'] == totals['INVALID_NIBBLE'] == totals['INVALID_BYTE'] == 0}


def evaluate(framed, models, retain=False):
    best_language, best_printable = None, None
    candidates = 0
    for mask in MASKS:
        for framing in FRAMINGS:
            for direction in DIRECTIONS:
                by_kind = {kind: token_frame_statistics(framed[framing], mask, direction, kind)
                           for kind in ('single_run', 'nibble_pair')}
                for interpretation in INTERPRETATIONS:
                    frequencies, edges, denominator, pairs, eligible, decoded, tails = by_kind[interpretation[0]]
                    if not eligible:
                        continue
                    candidates += 1
                    decoded_values = {token: byte_value(token, interpretation)[0] for token in frequencies}
                    chars = {token: chr(value).upper() if value is not None else None for token, value in decoded_values.items()}
                    printable = sum(count for token, count in frequencies.items()
                                    if decoded_values[token] is not None and 32 <= decoded_values[token] <= 126)
                    if best_printable is None or printable * best_printable[1] > best_printable[0] * denominator:
                        best_printable = (printable, denominator, setting(mask, framing, direction, interpretation),
                                          details(decoded, tails, interpretation) if retain else None)
                    for corpus, (scores, floor) in models.items():
                        value = math.fsum(count * scores.get((chars[a], chars[b]), floor)
                                          for (a, b), count in edges.items()) / pairs
                        if best_language is None or value > best_language[0]:
                            best_language = (value, setting(mask, framing, direction, interpretation, corpus),
                                             details(decoded, tails, interpretation) if retain else None)
    assert best_language is not None and best_printable is not None
    result = {'language_max': best_language[0], 'printable_count': best_printable[0],
              'printable_denominator': best_printable[1], 'printable_fraction_max': best_printable[0] / best_printable[1],
              'eligible_mapping_cases': candidates, 'eligible_language_cases': candidates * len(models)}
    if retain:
        result.update(language_winner=best_language[1], language_details=best_language[2],
                      printable_winner=best_printable[2], printable_details=best_printable[3])
    return result


def definition_checks():
    sample = (0, 0, 1, 1, 1, 0, 1, 1)
    assert closed_runs(sample, 2) == ([2, 3, 1], 2)
    assert closed_runs(sample, 29) == ([2, 3, 1], 2)
    assert closed_runs((0,) * 300, 2) == ([], 300)
    assert run_tokens([2, 3, 1], 'single_run') == [(2,), (3,), (1,), None]
    assert run_tokens([2, 3, 1], 'nibble_pair') == [(2, 3), None]
    assert run_tokens([2, 3], 'nibble_pair') == [(2, 3), None]
    assert byte_value((2, 3), ('nibble_pair', 0, 0, 'big')) == (35, 'BYTE')
    assert byte_value((2, 3), ('nibble_pair', 0, 0, 'little')) == (50, 'BYTE')
    assert byte_value((16, 1), ('nibble_pair', 0, 0, 'big')) == (None, 'INVALID_NIBBLE')
    assert byte_value((16, 1), ('nibble_pair', -1, 0, 'big')) == (240, 'BYTE')
    assert byte_value((1000,), ('single_run', 0, 0, None)) == (None, 'INVALID_BYTE')
    assert byte_value(None, ('single_run', 0, 64, None)) == (None, 'UNKNOWN')
    assert len(MASKS) == 15 and len(INTERPRETATIONS) == 14 and MENU['mapping_settings'] == 840
    assert {min(m, 31 - m) for m in range(1, 31)} == {min(m, 31 - m) for m in MASKS}
    return {'known_run_lengths': True, 'complement_alias_identity': True,
            'unclosed_tail_retained': True, 'odd_pair_retained_unknown': True,
            'literal_nibble_endians': True, 'overflow_never_modulo': True,
            'complete_classifier_alias_coverage': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    start = time.time()
    files = {name: (args.root / name).read_bytes() for name in ROOT_FILES}
    helper_namespace = dict(Counter=Counter, math=math, unicodedata=unicodedata)
    streams = guarded_function(files['scripts/tier1_music.py'].decode('utf8'), 'streams', helper_namespace)
    model = guarded_function(files['scripts/tier1_themes.py'].decode('utf8'), 'model', helper_namespace)
    packet_path = WORK / 'data/derived/messages.json'
    packet_bytes = packet_path.read_bytes()
    packet = json.loads(packet_bytes)
    verify_packet(packet)
    checks = definition_checks()
    models, corpus_receipts = {}, {}
    for language, relative in CORPORA.items():
        path = WORK / relative
        b = path.read_bytes()
        corpus_receipts[language] = receipt(path, b)
        models[language] = model(path)
    identity = list(range(83))
    actual_frames = framed_messages(packet['messages'], identity, streams)
    assert sum(len(seq) for _, _, seq in actual_frames['physical_rows']) == 2676
    assert sum(len(seq) for _, _, seq in actual_frames['canonical_digits']) == 2676
    observed = evaluate(actual_frames, models, True)
    rng, null, permutations = random.Random(SEED), [], []
    for trial in range(NULLS):
        permutation = list(range(83)); rng.shuffle(permutation)
        permutations.append(permutation)
        null.append(evaluate(framed_messages(packet['messages'], permutation, streams), models))
        if (trial + 1) % 25 == 0:
            print('A24 nulls', trial + 1, flush=True)
    language_ge = sum(row['language_max'] >= observed['language_max'] - 1e-12 for row in null)
    printable_ge = sum(row['printable_count'] * observed['printable_denominator'] >= observed['printable_count'] * row['printable_denominator'] for row in null)
    language_p = (1 + language_ge) / (1 + NULLS)
    printable_p = (1 + printable_ge) / (1 + NULLS)
    status = 'SIGNAL' if language_p <= .01 else 'NOTHING'
    previous_run = json.loads(files['results/tier1_run_integers_20261010/RESULT.json'])
    previous_fibonacci = json.loads(files['results/tier1_fibonacci_20261010/RESULT.json'])
    corpus_meta = {language: {'alphabet_size': 30, 'floor': floor,
                             'joint_bigram_weights_sha256': sha(json.dumps([[a, b, value] for (a, b), value in sorted(scores.items())], separators=(',', ':'), ensure_ascii=False).encode('utf8'))}
                   for language, (scores, floor) in models.items()}
    ledger_lines = [line for line in files['notes/IDEAS.md'].decode('utf8').splitlines()
                    if re.search(r'\b(?:A04|A20|A24|A33)\b', line)]
    map_nodes = json.loads(files['data/research-map.json'])['nodes']
    relevant_nodes = [{k: node[k] for k in ('id', 'title', 'rule', 'limits') if k in node}
                      for node in map_nodes if re.search(r'run.?length|fibonacci|bacon', json.dumps(node), re.I)]
    result = {
        'screen': 'A24', 'tier': 1, 'date': '2026-10-10', 'status': status,
        'hypothesis': 'Alternating binary orientation-class run lengths encode literal byte integers or adjacent nibble pairs.',
        'menu': MENU, 'observed': observed,
        'primary': {'metric': 'whole-menu language maximum', 'actual': observed['language_max'],
                    'null_ge': language_ge, 'null_replicates': NULLS, 'p': language_p,
                    'null_mean': sum(r['language_max'] for r in null) / NULLS,
                    'null_min': min(r['language_max'] for r in null), 'null_max': max(r['language_max'] for r in null)},
        'printable_diagnostic': {'actual': observed['printable_fraction_max'], 'count': observed['printable_count'],
                                 'denominator': observed['printable_denominator'], 'null_ge': printable_ge,
                                 'null_replicates': NULLS, 'p': printable_p,
                                 'selection_rule': 'Not a SIGNAL gate; language was the sole predeclared qualifying metric.',
                                 'null_mean': sum(r['printable_fraction_max'] for r in null) / NULLS},
        'framing_metadata': {framing: {'frames': len(frames), 'body_cells': sum(len(seq) for _, _, seq in frames),
                                       'frames_per_message': dict(Counter(name for name, _, _ in frames))}
                             for framing, frames in actual_frames.items()},
        'null': {'seed': SEED, 'replicates': NULLS,
                 'permutation_array_sha256': sha(json.dumps(permutations, separators=(',', ':')).encode()),
                 'maxima': null,
                 'preserves': 'Label equality/frequency multiset/shared-header relation, canonical0..82 alphabet, adjacent inequality, original physical coordinates and header masks.',
                 'varies': 'Orientation/bit marginals, run counts and lengths, token counts and overflow. Complete menu is recalculated for every null.',
                 'ties': 'Language ties include1e-12 tolerance; printable fractions use exact integer cross-products.'},
        'definition_checks': checks | {'physical_cells_and_trigrams_match': True, 'guarded_helpers_only': True,
                                       'both_framings_cover2676_body_cells': True},
        'corpus_models': corpus_meta,
        'duplicate_check': {'ledger_lines': ledger_lines, 'relevant_map_nodes': relevant_nodes,
                            'A20_scope': previous_run['settings'], 'A33_scope': 'First11 Zeckendorf terminators, not run lengths.',
                            'A20_status': previous_run['status'], 'A33_status': previous_fibonacci['status'],
                            'new_twist': 'Measure alternating binary run lengths and literal paired lengths; do not score centre-delimited base4 contents, fixed5-bit range or Fibonacci codewords.'},
        'limitations': [
            'Finite840-mapping two-corpus screen, not an RLE or integer-cipher family exclusion.',
            'Run start at a declared frame edge is a reset; the final run requires a bit transition and remains UNKNOWN at EOF. The endpoint rule is a stated hypothesis, not an inferred encoder convention.',
            'UNKNOWN/INVALID tokens and their neighboring language pairs remain in denominators. No setting can be called a complete all-nine literal decoding while those persist.',
            'The direct+64 interpretation often produces A/B/C from short runs. That automatic alphabetic appearance is not independent evidence; the whole-menu reconstructed-label null controls it.',
            'Printable-byte density is separately menu-calibrated but cannot promote a lead. There is no post-result choice between language and syntax metrics.',
            'Existing Kalevala joint-bigram ranking is a crude proxy. No source/scorer tuning, additional language, fitted alphabet, modulo or recovery run was used.',
            'All nine known messages reused; no held-out, blind or fresh message9 claim. Local menu calibration does not correct the entire creative search program.',
        ],
        'elapsed_seconds': time.time() - start,
    }
    script_bytes = Path(__file__).read_bytes()
    inputs = {
        'screen': 'A24', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_read_allowlist': {'root_files': list(ROOT_FILES),
                                 'worktree_files': ['data/derived/messages.json', *CORPORA.values()]},
        'root_files': [receipt(args.root / name, b) for name, b in files.items()],
        'messages': receipt(packet_path, packet_bytes), 'corpora': corpus_receipts,
        'guarded_definitions': ['tier1_music.streams', 'tier1_themes.model'],
        'menu': MENU, 'seed': SEED, 'null_replicates': NULLS,
        'script': receipt(Path(__file__).resolve(), script_bytes),
        'dependencies': ['Python standard library only'], 'generated_manifest': [],
        'regenerate': f'python {SCRIPT} --root "{args.root}"',
        'safeguards': 'No private fixture, broad artifact search, run_all.py, game/Lua execution, external posting, peer agents, freeze, review, map edit or commit.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': status, 'primary': result['primary'], 'printable_diagnostic': result['printable_diagnostic'],
                      'language_winner': observed['language_winner'], 'mapping_cases': observed['eligible_mapping_cases'],
                      'framing': result['framing_metadata'], 'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
