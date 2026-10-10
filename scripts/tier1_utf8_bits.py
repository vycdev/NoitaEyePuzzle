"""A63 Tier1: all-five-glyph binary classes, literal octets and strict UTF-8.

python scripts/tier1_utf8_bits.py --nulls 199 --seed 2026101063
No arbitrary byte offset, UTF-8 repair/error dropping or hidden holdout.
"""
import argparse
import ast
from collections import Counter
from functools import lru_cache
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
OUT = WORK / 'results/tier1_utf8_bits_20261010'
FRAMINGS = ('canonical_digits', 'physical_rows')
MASKS = tuple(range(1, 31))
MODELED = ' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ROOT_INPUTS = ('notes/IDEAS.md', 'data/research-map.json', 'scripts/tier1_music.py',
               'scripts/tier1_themes.py', 'scripts/tier1_voxel.py',
               'scripts/tier1_bacon.py', 'results/tier1_bacon_20261010/INPUTS.json',
               'results/tier1_bacon_20261010/RESULT.json',
               'scripts/tier1_devlog_binary.py', 'results/tier1_devlog_binary_20261010/INPUTS.json',
               'results/tier1_devlog_binary_20261010/RESULT.json',
               'scripts/tier1_quaternary_bytes.py', 'results/tier1_quaternary_bytes_20261010/INPUTS.json',
               'results/tier1_quaternary_bytes_20261010/RESULT.json')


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
    text = path.read_text('utf-8-sig')
    selected = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(selected) == 1 and not selected[0].decorator_list
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                   for n in ast.walk(selected[0]))
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    segment = ast.get_source_segment(text, selected[0]).replace('\r\n', '\n').replace('\r', '\n')
    return namespace[name], {'path': str(path.resolve()), 'function': name,
                             'normalized_function_source_sha256': sha(segment.encode('utf-8')),
                             'scope': 'Only this FunctionDef, no module imports/main or other experiment execution.'}


@lru_cache(maxsize=65536)
def modeled_character(character):
    # Candidate normalization is per scalar; do not compose across units/errors.
    normalized = unicodedata.normalize('NFC', character).upper()
    if unicodedata.category(character) == 'Cc':
        return None, 'UNKNOWN_CONTROL'
    if len(normalized) != 1 or normalized not in MODELED:
        return None, 'UNKNOWN_OUT_OF_MODEL'
    return normalized, 'SPACE' if normalized == ' ' else 'LETTER'


def utf8_units(raw):
    """Strict RFC3629 byte grammar; every failed byte advances exactly one."""
    tokens, diagnostic = [], Counter(complete_bytes=len(raw))
    i = 0
    while i < len(raw):
        b = raw[i]
        if b <= 0x7F:
            width, low, high = 1, 0, 0
        elif 0xC2 <= b <= 0xDF:
            width, low, high = 2, 0x80, 0xBF
        elif b == 0xE0:
            width, low, high = 3, 0xA0, 0xBF
        elif 0xE1 <= b <= 0xEC or 0xEE <= b <= 0xEF:
            width, low, high = 3, 0x80, 0xBF
        elif b == 0xED:
            width, low, high = 3, 0x80, 0x9F
        elif b == 0xF0:
            width, low, high = 4, 0x90, 0xBF
        elif 0xF1 <= b <= 0xF3:
            width, low, high = 4, 0x80, 0xBF
        elif b == 0xF4:
            width, low, high = 4, 0x80, 0x8F
        else:
            width = 0
        complete = width > 0 and i + width <= len(raw)
        valid = complete and (width == 1 or
                low <= raw[i + 1] <= high and all(0x80 <= v <= 0xBF for v in raw[i + 2:i + width]))
        if not valid:
            state = 'UNKNOWN_TRUNCATED_UTF8_BYTE' if width > 0 and not complete else 'UNKNOWN_INVALID_UTF8_BYTE'
            tokens.append(None)
            diagnostic[state] += 1
            diagnostic['invalid_UTF8_bytes'] += 1
            i += 1
            continue
        character = bytes(raw[i:i + width]).decode('utf-8', errors='strict')
        assert len(character) == 1
        modeled, state = modeled_character(character)
        tokens.append(modeled)
        diagnostic[state] += 1
        diagnostic['valid_UTF8_bytes'] += width
        diagnostic['valid_UTF8_scalars'] += 1
        diagnostic['multibyte_UTF8_scalars'] += width > 1
        if character.isprintable():
            diagnostic['printable_UTF8_bytes'] += width
            diagnostic['printable_UTF8_scalars'] += 1
        i += width
    diagnostic['decoded_slots'] = len(tokens)
    assert diagnostic['valid_UTF8_bytes'] + diagnostic['invalid_UTF8_bytes'] == len(raw)
    return tokens, diagnostic


def packed_bytes(sequence, mask, phase, reverse):
    seq = sequence[::-1] if reverse else sequence
    bits = [(mask >> d) & 1 for d in seq]
    prefix = min(phase, len(bits))
    stop = prefix + (len(bits) - prefix) // 8 * 8
    raw = []
    for j in range(prefix, stop, 8):
        value = 0
        for bit in bits[j:j + 8]:
            value = 2 * value + bit
        raw.append(value)
    tail = len(bits) - stop
    diagnostic = Counter(input_cells=len(bits), complete_byte_groups=len(raw),
                         unmatched_prefix_bits=prefix, unmatched_tail_bits=tail)
    assert 8 * len(raw) + prefix + tail == len(bits)
    return raw, diagnostic


def decoded_frame(sequence, mask, phase, reverse):
    raw, diagnostic = packed_bytes(sequence, mask, phase, reverse)
    tokens, byte_counts = utf8_units(raw)
    diagnostic.update(byte_counts)
    if diagnostic['unmatched_prefix_bits']:
        tokens.insert(0, None)
        diagnostic['UNKNOWN_BIT_PREFIX'] += 1
    if diagnostic['unmatched_tail_bits']:
        tokens.append(None)
        diagnostic['UNKNOWN_BIT_TAIL'] += 1
    if not tokens:
        tokens.append(None)
        diagnostic['UNKNOWN_EMPTY_FRAME'] += 1
    diagnostic['output_slots'] = len(tokens)
    return tokens, diagnostic


def frame_statistics(frames, mask, phase, reverse, retain):
    edges, diagnostic = Counter(), Counter()
    by_message, decoded = {}, []
    for name, ordinal, seq in frames:
        tokens, counts = decoded_frame(seq, mask, phase, reverse)
        diagnostic.update(counts)
        by_message.setdefault(name, Counter()).update(counts)
        if len(tokens) == 1:
            edges[(None, None)] += 1
            diagnostic['singleton_frame_floor_units'] += 1
        else:
            edges.update(zip(tokens, tokens[1:]))
        if retain:
            decoded.append((name, ordinal, tokens))
    diagnostic['score_units'] = sum(edges.values())
    return edges, diagnostic, by_message, decoded


def framed_messages(messages, permutation, streams):
    out = {f: [] for f in FRAMINGS}
    for name, message in messages.items():
        value = streams({name: message}, permutation)
        for kind in FRAMINGS:
            assert sum(map(len, value[kind])) == 3 * (len(message['values']) - 16)
            out[kind].extend((name, j, tuple(int(c) for c in seq)) for j, seq in enumerate(value[kind]))
    return out


def evaluate(framed, models, names, retain=False):
    winner, eligible = None, 0
    for framing, reverse, phase, mask in itertools.product(FRAMINGS, (False, True), range(8), MASKS):
        edges, diagnostic, by_message, decoded = frame_statistics(framed[framing], mask, phase, reverse, retain)
        if diagnostic['score_units'] <= 0 or any(by_message.get(n, {}).get('LETTER', 0) < 2 for n in names):
            continue
        eligible += 1
        for language, (scores, floor) in models.items():
            value = math.fsum(n * scores.get((a, b), floor) for (a, b), n in edges.items()) / diagnostic['score_units']
            if winner is None or value > winner['score']:
                winner = {'score': value, 'setting': {'one_mask': mask,
                            'one_orientations': [d for d in range(5) if (mask >> d) & 1],
                            'zero_orientations': [d for d in range(5) if not (mask >> d) & 1],
                            'framing': framing, 'direction': 'reverse_each_frame' if reverse else 'forward_each_frame',
                            'leading_bit_phase': phase, 'byte_bit_order': 'MSB_first', 'corpus': language}}
                if retain:
                    winner['diagnostic'] = dict(diagnostic)
                    winner['message_diagnostic'] = {n: dict(v) for n, v in by_message.items()}
                    winner['floor_score_units'] = sum(n for (a, b), n in edges.items() if a is None or b is None)
                    winner['samples'] = [{'message': n, 'frame': j, 'first80_slots': ''.join(c if c is not None else '?' for c in tokens[:80]),
                                          'slots': len(tokens)} for n, j, tokens in decoded[:12]]
                    denominator = diagnostic['complete_bytes']
                    winner['coverage_diagnostics_only'] = {
                        'UTF8_valid_byte_fraction': diagnostic['valid_UTF8_bytes'] / denominator if denominator else 0,
                        'printable_UTF8_byte_fraction': diagnostic['printable_UTF8_bytes'] / denominator if denominator else 0,
                        'modeled_token_fraction': (diagnostic['LETTER'] + diagnostic['SPACE']) / diagnostic['output_slots'],
                        'use': 'Only this language-selected winner; no secondary coverage maximum, significance or promotion.'}
    if winner is None:
        winner = {'score': max(floor for _, floor in models.values()), 'setting': None}
    winner['eligible_readings'] = eligible
    winner['eligible_scored_columns'] = 2 * eligible
    if retain:
        winner['frame_counts'] = {n: len(f) for n, f in framed.items()}
    return winner


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    for message in packet['messages'].values():
        seen = set()
        for j, trigram in enumerate(message['trigrams']):
            v = trigram['value']
            assert 0 <= v < 83 and message['values'][j] == v and trigram['index'] == j
            digits = [v // 25, v // 5 % 5, v % 5]
            assert trigram['digits'] == digits and len(trigram['coordinates']) == 3
            for (row, col), digit in zip(trigram['coordinates'], digits):
                assert (row, col) not in seen and message['rows'][row][col] == digit
                seen.add((row, col))
        assert len(seen) == sum(map(len, message['rows']))
        assert not any(a == b for a, b in zip(message['values'], message['values'][1:]))
    assert len(packet['messages']) == 9


def implementation_checks():
    positive = [(b'Hello world', 'HELLO WORLD'),
                ('ÅÄÖåäö'.encode('utf-8'), 'ÅÄÖÅÄÖ')]
    for raw, expected in positive:
        tokens, counts = utf8_units(list(raw))
        assert ''.join(tokens) == expected and counts['invalid_UTF8_bytes'] == 0
        bits = tuple(int(c) for b in raw for c in format(b, '08b'))
        decoded, framed = decoded_frame(bits, 2, 0, False)
        assert decoded == tokens and framed['complete_bytes'] == len(raw)
    invalid = [b'\x80', b'\xc0\x80', b'\xc1\xbf', b'\xed\xa0\x80',
               b'\xf4\x90\x80\x80', b'\xf5\x80\x80\x80', b'\xe2\x82', b'\xc3']
    for raw in invalid:
        tokens, counts = utf8_units(list(raw))
        assert tokens == [None] * len(raw) and counts['invalid_UTF8_bytes'] == len(raw)
    assert utf8_units(list(b'\xc3A'))[0] == [None, 'A']
    assert utf8_units(list(b'A\nB'))[0] == ['A', None, 'B']
    assert utf8_units(list(b'A0B'))[0] == ['A', None, 'B']
    assert utf8_units(list(b'\x00\x20\x7f'))[0] == [None, ' ', None]
    assert utf8_units(list(b'\xc3\x9f'))[0] == [None]  # no uppercase SS expansion
    assert utf8_units(list(b'\xef\xbb\xbfA'))[0] == [None, 'A']  # no BOM stripping
    assert utf8_units(list(b'a\xcc\x88'))[0] == ['A', None]  # no cross-unit composition
    valid_nonmodeled = [b'\xe0\xa0\x80', b'\xed\x9f\xbf', b'\xf0\x90\x80\x80', b'\xf4\x8f\xbf\xbf']
    for raw in valid_nonmodeled:
        tokens, counts = utf8_units(list(raw))
        assert len(tokens) == 1 and counts['invalid_UTF8_bytes'] == 0
        assert counts['valid_UTF8_bytes'] == len(raw)
    for byte in range(256):
        bits = tuple(int(c) for c in format(byte, '08b'))
        raw, counts = packed_bytes(bits, 2, 0, False)
        assert raw == [byte] and counts['unmatched_prefix_bits'] == counts['unmatched_tail_bits'] == 0
    for phase in range(8):
        for length in range(18):
            _, counts = packed_bytes(tuple([0] * length), 2, phase, False)
            assert 8 * counts['complete_byte_groups'] + counts['unmatched_prefix_bits'] + counts['unmatched_tail_bits'] == length
    assert packed_bytes((0, 1, 0, 0, 0, 0, 0, 1), 2, 0, True)[0] == [130]
    assert decoded_frame((), 2, 0, False)[0] == [None]
    edges, counts, _, _ = frame_statistics([('x', 0, (0, 1, 0, 0, 0, 0, 0, 1)), ('x', 1, (0,))], 2, 0, False, True)
    assert edges == {(None, None): 2} and counts['singleton_frame_floor_units'] == 2
    assert len(MASKS) == 30 and all(31 - mask in MASKS for mask in MASKS)
    return {'ASCII_and_Finnish_roundtrip_through_bits': True,
            'invalid_overlong_surrogate_out_of_range_partial_cases': [raw.hex() for raw in invalid],
            'valid_boundary_multibyte_cases': [raw.hex() for raw in valid_nonmodeled],
            'controls_digits_BOM_multichar_uppercase_combining_marks_retained_as_UNKNOWN': True,
            'every_invalid_byte_one_unknown_no_context_bridge': True,
            'all256_MSB_octet_values': True, 'all8_phases_x18_lengths_cell_accounting': True,
            'reverse_and_empty_singleton_floor_checked': True, 'all30_classifier_complements_retained': True,
            'performed_before_Eye_evaluation': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101063)
    args = parser.parse_args()
    assert args.nulls == 199
    assert not any((OUT / n).exists() for n in ('SOURCE_RULES.json', 'INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    checks = implementation_checks()
    inputs = {n: receipt(ROOT / n) for n in ROOT_INPUTS}
    previous = {idea: json.loads((ROOT / path).read_text('utf-8-sig')) for idea, path in (
        ('A57', 'results/tier1_bacon_20261010/INPUTS.json'),
        ('A59', 'results/tier1_devlog_binary_20261010/INPUTS.json'),
        ('A60', 'results/tier1_quaternary_bytes_20261010/INPUTS.json'))}
    namespace = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata}
    streams, stream_receipt = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams', namespace)
    model, model_receipt = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model', namespace)
    packet_path = WORK / 'data/derived/messages.json'
    inputs['data/derived/messages.json'] = receipt(packet_path)
    for name, path in CORPORA.items():
        inputs[path] = receipt(WORK / path)
    grammar = {
        'primary_source': {'url': 'https://www.rfc-editor.org/rfc/rfc3629',
                           'title': 'RFC3629: UTF-8, a transformation format of ISO10646',
                           'date': 'November2003', 'sections_checked': [3, 4],
                           'verification': 'Primary RFC Editor text read before implementation/evaluation; no source code execution or full source payload saved.',
                           'hash_limit': 'Following semantic hash identifies this selected experimental parser/range receipt, not downloaded RFC bytes.'},
        'scalar_ranges': [
            {'lead': [0, 127], 'width': 1}, {'lead': [194, 223], 'width': 2, 'second': [128, 191]},
            {'lead': [224, 224], 'width': 3, 'second': [160, 191]},
            {'lead': [225, 236], 'width': 3, 'second': [128, 191]},
            {'lead': [237, 237], 'width': 3, 'second': [128, 159]},
            {'lead': [238, 239], 'width': 3, 'second': [128, 191]},
            {'lead': [240, 240], 'width': 4, 'second': [144, 191]},
            {'lead': [241, 243], 'width': 4, 'second': [128, 191]},
            {'lead': [244, 244], 'width': 4, 'second': [128, 143]}],
        'later_continuations': [128, 191],
        'invalid_byte_policy': 'Any byte failing a complete allowed sequence is one UNKNOWN; advance one byte and reprocess following byte. Invalid/truncated bytes cannot be dropped or bridge language context.',
        'valid_scalar_policy': 'Single-scalar NFC then uppercase; accept exactly one modeled character in space+A-Z+ÅÄÖ. Cc controls, other/out-of-model scalars and multi-character uppercase are one UNKNOWN each. No cross-scalar composition or BOM stripping.',
        'fixtures': checks,
    }
    grammar_semantic_sha = sha(json.dumps(grammar, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))
    menu = {
        'one_masks': list(MASKS), 'classifier': '(mask>>orientation)&1;0centre1up2right3down4left, all30 nonconstant partitions with complements',
        'phases': list(range(8)), 'directions': ['forward_each_frame', 'reverse_each_frame'],
        'framings': list(FRAMINGS), 'mapping_readings': 960, 'corpus_models': 2, 'maximum_scored_columns': 1920,
        'octets': 'MSB-first groups of8 bits; all glyphs including centre supply bits. No arbitrary offsets/origins or centre delimiter.',
        'header_rule': 'Exact music.streams H16 trim before framing/reversal. Canonical body per message or contiguous surviving physical-row fragment; no joins across rows/gaps/messages.',
        'partials': 'One UNKNOWN per nonempty leading phase-prefix segment and incomplete final octet; every unmatched bit counted. Empty frame yields one UNKNOWN singleton.',
        'UTF8': 'Strict SOURCE_RULES byte grammar, no errors-ignore/replace sequence coalescence. Each invalid byte retains its own UNKNOWN slot.',
        'eligibility': 'At least2 modeled decoded letters in every original message aggregated across its frames; spaces/UNKNOWN never satisfy this criterion. Positive score denominator.',
        'primary': 'Whole-menu maximum unchanged S07 joint-bigram mean over within-frame adjacent output slots; any UNKNOWN neighbor floor, singleton frame one floor unit.',
        'all_ineligible': 'Control with no eligible reading receives the best corpus floor; actual with none is UNCLEAR.',
        'diagnostics': 'UTF8/printable byte and modeled-token coverage only for the language-selected winner; no secondary coverage hypothesis or significance test.',
        'decision': '199 common-label reconstructed controls; conservative ties count every null maximum>=actual; add-one p<=.01 is SIGNAL.',
        'extensions': 'None after evaluation: no error dropping, byte offset, additional decoder/table/classifier/phase fit or scorer tuning.',
    }
    record = {
        'tier': 1, 'idea': 'A63', 'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'exact_local_input_allowlist': inputs, 'guarded_helpers': [stream_receipt, model_receipt],
        'duplicate_scope': {'A57': previous['A57']['menu'], 'A59': previous['A59']['menu'],
                            'A60': previous['A60']['fixed_menu'],
                            'new_rule': 'A57/A59 read five-bit fixed alphabets. A60 packs four-arrow centre-delimited groups into bytes. A63 reads every glyph via binary classes into eight-bit octets and strict multibyte UTF8.',
                            'ledger_A45_scope_only': 'A45 radix83 label packing/whole-frame integers into bytes differs from glyph-class bit packing; no A45 result/script was accessed.',
                            'voxel_definition_scope': 'Named voxel helper definitions consulted only; no voxel helper or experiment executed.'},
        'source_rules': grammar, 'source_rules_semantic_sha256': grammar_semantic_sha,
        'menu': menu,
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'One uniform permutation of canonical0..82 labels, same in all nine messages. Expand3-digit base5 and reconstruct original coordinates, identical H16 mask and whole960-reading/two-corpus menu.',
                 'preserves': ['all lengths and label equality', 'shared header equality before identical suppression',
                               'no adjacent repeated labels', 'ragged physical geometry and header gaps'],
                 'does_not_preserve': 'Original marginal eye-orientation counts.'},
        'implementation_checks_before_actual_evaluation': checks,
        'limits': ['All-nine already exposed inputs; no hidden holdout, fresh recovery, independent review or cipher-family exclusion.',
                   'No independently authored rule maps the Eye glyphs to bits or selects byte phase; this is a finite exploratory screen.',
                   'Strict invalid-byte advancement is the declared penalized partial-decoder policy, not a claim malformed data is valid UTF8.',
                   'Only modeled scalar text receives language scores; unsupported scripts/decomposed accents/multichar uppercase remain UNKNOWN, so this cannot exclude arbitrary UTF8 encodings.',
                   'No deleted controls/bytes/BOM/partials, invented spaces, arbitrary byte offsets or source/score tuning.',
                   'A60 inputs were accessed only after the parent integrated the exact allowlisted root files; no codebooks worktree or alternate result payload was read.'],
        'source_script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library; exact guarded root music.streams and themes.model only.',
        'regenerate': f'python scripts/tier1_utf8_bits.py --nulls {args.nulls} --seed {args.seed}',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'SOURCE_RULES.json', grammar)
    write_json(OUT / 'INPUTS.json', record)
    packet = json.loads(packet_path.read_text('utf-8-sig'))
    verify_packet(packet)
    messages = packet['messages']
    models = {name: model(WORK / path) for name, path in CORPORA.items()}
    actual_frames = framed_messages(messages, list(range(83)), streams)
    actual = evaluate(actual_frames, models, tuple(messages), retain=True)
    rng, null_results = random.Random(args.seed), []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        null_results.append(evaluate(framed_messages(messages, permutation, streams), models, tuple(messages)))
        if (trial + 1) % 20 == 0:
            print(f'null {trial + 1}/{args.nulls}', flush=True)
    values = [v['score'] for v in null_results]
    exceed = sum(v >= actual['score'] for v in values)
    p_value = (exceed + 1) / (args.nulls + 1)
    result = {
        'tier': 1, 'idea': 'A63', 'result': 'UNCLEAR' if not actual['eligible_readings'] else 'SIGNAL' if p_value <= .01 else 'NOTHING',
        'best_score': actual['score'], 'exceedances': exceed, 'nulls': args.nulls, 'p_add_one': p_value,
        'seed': args.seed, 'null_mean': sum(values) / len(values), 'null_min': min(values), 'null_max': max(values),
        'all_ineligible_nulls': sum(v['eligible_readings'] == 0 for v in null_results),
        'tested_readings': 960, 'corpus_models': 2, 'maximum_scored_columns': 1920,
        'actual': actual, 'null_menu_maxima': null_results,
        'coverage': {'messages': len(messages), 'body16_cells': sum(len(s) for _, _, s in actual_frames['canonical_digits']),
                     'canonical_body_frames': len(actual_frames['canonical_digits']), 'physical_body_fragments': len(actual_frames['physical_rows'])},
        'menu': menu, 'null_definition': record['null'], 'duplicate_scope': record['duplicate_scope'],
        'source_rules_semantic_sha256': grammar_semantic_sha,
        'source_rules_receipt_sha256': sha((OUT / 'SOURCE_RULES.json').read_bytes()),
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': record['source_script'],
        'source_fixtures': checks, 'limits': record['limits'], 'generated_manifest': [],
        'dependencies': record['dependencies'], 'regenerate': record['regenerate'],
        'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('idea', 'result', 'best_score', 'exceedances', 'nulls',
                                            'p_add_one', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
