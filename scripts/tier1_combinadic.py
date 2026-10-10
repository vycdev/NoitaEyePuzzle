"""A67 Tier1: literal weight-three nine-bit codewords for 83 labels.

python scripts/tier1_combinadic.py --nulls 199 --seed 2026101067
Mathematical coincidence, not an independently authored Noita codebook.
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
OUT = WORK / 'results/tier1_combinadic_20261010'
FRAMINGS = ('canonical_full', 'canonical_body16')
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ROOT_INPUTS = ('notes/IDEAS.md', 'data/research-map.json',
               'scripts/tier1_music.py', 'scripts/tier1_themes.py',
               'scripts/tier1_voxel.py', 'scripts/tier1_utf8_bits.py',
               'data/derived/messages.json', *CORPORA.values())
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


def colex_rank(positions):
    assert tuple(sorted(positions)) == tuple(positions) and len(set(positions)) == 3
    return sum(math.comb(p, i + 1) for i, p in enumerate(positions))


def colex_unrank(rank):
    assert 0 <= rank < math.comb(9, 3)
    remaining, limit, chosen = rank, 8, []
    for k in (3, 2, 1):
        position = next(p for p in range(limit, k - 2, -1) if math.comb(p, k) <= remaining)
        remaining -= math.comb(position, k)
        chosen.append(position)
        limit = position - 1
    assert remaining == 0
    return tuple(reversed(chosen))


def lex_rank(positions):
    assert tuple(sorted(positions)) == tuple(positions) and len(set(positions)) == 3
    rank, start = 0, 0
    for i, position in enumerate(positions):
        rank += sum(math.comb(8 - p, 2 - i) for p in range(start, position))
        start = position + 1
    return rank


def lex_unrank(rank):
    assert 0 <= rank < math.comb(9, 3)
    remaining, start, chosen = rank, 0, []
    for k in (3, 2, 1):
        for p in range(start, 10 - k):
            count = math.comb(8 - p, k - 1)
            if remaining < count:
                chosen.append(p)
                start = p + 1
                break
            remaining -= count
        else:
            raise AssertionError('Unranking failed')
    assert remaining == 0
    return tuple(chosen)


def codebooks():
    books = []
    for order, reserved, reverse_bits in itertools.product(('lex', 'colex'), ('first', 'last'), (False, True)):
        unrank = lex_unrank if order == 'lex' else colex_unrank
        offset = int(reserved == 'first')
        bits = []
        for label in range(83):
            positions = unrank(label + offset)
            word = tuple(int(p in positions) for p in range(9))
            bits.append(word[::-1] if reverse_bits else word)
        words = [sum(bit << (8 - i) for i, bit in enumerate(word)) for word in bits]
        assert len(set(words)) == 83 and all(word.bit_count() == 3 for word in words)
        books.append({'order': order, 'reserved_pattern': reserved, 'reverse_codeword_bits': reverse_bits,
                      'rank_offset': offset, 'words': tuple(words)})
    return books


def concatenated(labels, words):
    value = 0
    for label in labels:
        value = (value << 9) | words[label]
    return value, 9 * len(labels)


def packed_octets(value, bit_length, phase):
    prefix = min(phase, bit_length)
    byte_count, tail = divmod(bit_length - prefix, 8)
    byte_value = (value >> tail) & ((1 << (8 * byte_count)) - 1)
    raw = byte_value.to_bytes(byte_count, 'big')
    assert 8 * len(raw) + prefix + tail == bit_length
    return raw, prefix, tail


def decoded_frame(value, bit_length, phase):
    raw, prefix, tail = packed_octets(value, bit_length, phase)
    tokens = [ASCII_MODEL[b] for b in raw]
    counts = Counter(input_bits=bit_length, complete_bytes=len(raw),
                     unmatched_prefix_bits=prefix, unmatched_tail_bits=tail,
                     LETTER=sum(c is not None and c != ' ' for c in tokens),
                     SPACE=tokens.count(' '), UNKNOWN_BYTE=tokens.count(None),
                     UNKNOWN_NON_ASCII_BYTE=sum(b >= 128 for b in raw),
                     UNKNOWN_CONTROL_BYTE=sum(b < 32 or b == 127 for b in raw),
                     UNKNOWN_ASCII_NON_TEXT_BYTE=sum(32 <= b < 127 and ASCII_MODEL[b] is None for b in raw))
    assert counts['UNKNOWN_BYTE'] == (counts['UNKNOWN_NON_ASCII_BYTE'] +
                                      counts['UNKNOWN_CONTROL_BYTE'] + counts['UNKNOWN_ASCII_NON_TEXT_BYTE'])
    if prefix:
        tokens.insert(0, None)
        counts['UNKNOWN_BIT_PREFIX'] += 1
    if tail:
        tokens.append(None)
        counts['UNKNOWN_BIT_TAIL'] += 1
    if not tokens:
        tokens.append(None)
        counts['UNKNOWN_EMPTY_FRAME'] += 1
    counts['output_slots'] = len(tokens)
    return tokens, counts


def framed_messages(messages, permutation):
    assert sorted(permutation) == list(range(83))
    return {framing: [(name, tuple(permutation[v] for v in message['values'][start:]))
                      for name, message in messages.items()]
            for framing, start in zip(FRAMINGS, (0, 16))}


def token_edges(tokens):
    assert tokens
    return Counter({(None, None): 1}) if len(tokens) == 1 else Counter(zip(tokens, tokens[1:]))


def evaluate(framed, books, models, names, retain=False):
    winner, eligible = None, 0
    for book, framing, reverse in itertools.product(books, FRAMINGS, (False, True)):
        packed = [(name, *concatenated(labels[::-1] if reverse else labels, book['words']))
                  for name, labels in framed[framing]]
        for phase in range(8):
            edges, counts, message_counts, distinct_letters, samples = Counter(), Counter(), {}, set(), []
            for name, value, bit_length in packed:
                tokens, diagnostic = decoded_frame(value, bit_length, phase)
                counts.update(diagnostic)
                message_counts[name] = dict(diagnostic)
                distinct_letters.update(c for c in tokens if c is not None and c != ' ')
                edges.update(token_edges(tokens))
                if len(tokens) == 1:
                    counts['singleton_frame_floor_units'] += 1
                if retain:
                    samples.append({'message': name, 'first80_slots': ''.join(c if c is not None else '?' for c in tokens[:80]),
                                    'slots': len(tokens)})
            denominator = sum(edges.values())
            if denominator <= 0 or len(distinct_letters) < 2 or any(message_counts[n]['LETTER'] < 2 for n in names):
                continue
            eligible += 1
            for language, (scores, floor) in models.items():
                value = math.fsum(count * scores.get(pair, floor) for pair, count in edges.items()) / denominator
                if winner is None or value > winner['score']:
                    winner = {'score': value, 'setting': {k: v for k, v in book.items() if k != 'words'}}
                    winner['setting'].update(framing=framing, direction='reverse_label_order' if reverse else 'forward_label_order',
                                             leading_bit_phase=phase, byte_bit_order='MSB_first', corpus=language)
                    if retain:
                        winner.update(diagnostic=dict(counts), message_diagnostic=message_counts, samples=samples,
                                      score_units=denominator, floor_score_units=sum(c for (a, b), c in edges.items() if a is None or b is None),
                                      distinct_letters=len(distinct_letters))
    if winner is None:
        winner = {'score': max(floor for _, floor in models.values()), 'setting': None}
    winner['eligible_readings'] = eligible
    winner['eligible_scored_columns'] = 2 * eligible
    return winner


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    for message in packet['messages'].values():
        seen = set()
        for j, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83 and message['values'][j] == value and trigram['index'] == j
            digits = [value // 25, value // 5 % 5, value % 5]
            assert trigram['digits'] == digits and len(trigram['coordinates']) == 3
            for (row, col), digit in zip(trigram['coordinates'], digits):
                assert (row, col) not in seen and message['rows'][row][col] == digit
                seen.add((row, col))
        assert len(seen) == sum(map(len, message['rows']))
        assert not any(a == b for a, b in zip(message['values'], message['values'][1:]))
    assert len(packet['messages']) == 9


def implementation_checks(books, streams):
    enumerated = list(itertools.combinations(range(9), 3))
    independent_colex = sorted(enumerated, key=lambda positions: tuple(reversed(positions)))
    assert math.comb(9, 3) == 84 and len(enumerated) == 84
    for rank in range(84):
        assert lex_unrank(rank) == enumerated[rank] and lex_rank(enumerated[rank]) == rank
        assert colex_unrank(rank) == independent_colex[rank] and colex_rank(independent_colex[rank]) == rank
    for book in books:
        unrank = lex_unrank if book['order'] == 'lex' else colex_unrank
        reserved_rank = 0 if book['reserved_pattern'] == 'first' else 83
        positions = unrank(reserved_rank)
        word = ''.join(str(int(p in positions)) for p in range(9))
        if book['reverse_codeword_bits']:
            word = word[::-1]
        assert int(word, 2) not in book['words']
        assert len(set(book['words'])) == 83 and all(w.bit_count() == 3 for w in book['words'])
    # Independent bit-string packer checks all phases, codewords and small label frames.
    cases = 0
    for book in books:
        for labels in ((), (0,), (82,), (0, 82), (1, 3, 7), (0, 1, 2, 3)):
            for reverse in (False, True):
                ordered = labels[::-1] if reverse else labels
                bits = ''.join(format(book['words'][v], '09b') for v in ordered)
                value, length = concatenated(ordered, book['words'])
                assert length == len(bits) and value == (int(bits, 2) if bits else 0)
                for phase in range(8):
                    raw, prefix, tail = packed_octets(value, length, phase)
                    middle = bits[prefix:len(bits) - tail if tail else len(bits)]
                    assert raw == bytes(int(middle[j:j + 8], 2) for j in range(0, len(middle), 8))
                    tokens, counts = decoded_frame(value, length, phase)
                    assert 8 * len(raw) + prefix + tail == length
                    assert len(tokens) == len(raw) + bool(prefix) + bool(tail) or not length and tokens == [None]
                    cases += 1
    for byte in range(256):
        raw, prefix, tail = packed_octets(byte, 8, 0)
        assert raw == bytes([byte]) and prefix == tail == 0
    assert decoded_frame(int.from_bytes(b'Hello world', 'big'), 88, 0)[0] == list('HELLO WORLD')
    assert decoded_frame(int.from_bytes(b'A\x00B0\x7f\xff', 'big'), 48, 0)[0] == ['A', None, 'B', None, None, None]
    assert decoded_frame(1, 1, 0)[0] == [None]
    assert decoded_frame(0, 0, 0)[0] == [None]
    assert token_edges(decoded_frame(0, 0, 0)[0]) == {(None, None): 1}
    assert token_edges(['A']) == {(None, None): 1}
    assert token_edges(['A', None, 'B']) == {('A', None): 1, (None, 'B'): 1}
    # Null invariants are checked on a wholly synthetic packet before actual input.
    messages = {}
    for name, labels in (('synthetic_a', list(range(20))),
                         ('synthetic_b', list(range(16)) + [20, 21, 20, 22])):
        row, trigrams = [], []
        for j, value in enumerate(labels):
            digits = [value // 25, value // 5 % 5, value % 5]
            row.extend(digits)
            trigrams.append({'value': value, 'coordinates': [[0, 3 * j + i] for i in range(3)]})
        messages[name] = {'values': labels, 'rows': [row], 'trigrams': trigrams}
    permutation = [(17 * i + 11) % 83 for i in range(83)]
    framed = framed_messages(messages, permutation)
    assert framed['canonical_full'][0][1][:16] == framed['canonical_full'][1][1][:16]
    for name, labels in framed['canonical_full']:
        original = messages[name]['values']
        assert len(labels) == len(original) and not any(a == b for a, b in zip(labels, labels[1:]))
        assert all((original[i] == original[j]) == (labels[i] == labels[j])
                   for i in range(len(labels)) for j in range(len(labels)))
        body = next(v for n, v in framed['canonical_body16'] if n == name)
        assert body == labels[16:]
        canonical_digits = streams({name: messages[name]}, permutation)['canonical_digits'][0]
        assert canonical_digits == ''.join(f'{v // 25}{v // 5 % 5}{v % 5}' for v in body)
    return {'count_binomial_9_3': 84, 'independent_enumerated_lex_colex_rank_unrank_roundtrips': 168,
            'all_eight_endpoint_codebooks_83_unique_weight3_words': True,
            'independent_bit_string_phase_partial_reverse_fixtures': cases,
            'all256_MSB_octets_and_ASCII_control_invalid_fixtures': True,
            'empty_and_singleton_UNKNOWN_floor_fixtures': True,
            'synthetic_common_label_null_shared_headers_equality_no_adjacent_repeat_and_music_body_reconstruction': True,
            'performed_before_actual_Eye_evaluation': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101067)
    args = parser.parse_args()
    assert args.nulls == 199
    assert not any((OUT / n).exists() for n in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    namespace = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata}
    streams, stream_receipt = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams', namespace)
    model, model_receipt = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model', namespace)
    books = codebooks()
    checks = implementation_checks(books, streams)
    inputs = {name: receipt(ROOT / name) for name in ROOT_INPUTS}
    menu = {
        'orders': ['lex', 'colex'], 'reserved_patterns': ['first', 'last'],
        'codeword_bit_reversal': [False, True], 'label_directions': ['forward', 'reverse'],
        'byte_phases': list(range(8)), 'framings': list(FRAMINGS),
        'readings': 256, 'corpus_models': 2, 'maximum_scored_columns': 512,
        'lex_definition': 'Increasing lexicographic triples of occupied zero-based positions0..8; position0 is the first emitted bit.',
        'colex_definition': 'Increasing colexicographic triples: rank=sum(C(p_i,i+1)), i=0..2; position0 first emitted bit.',
        'endpoint_rule': 'Reserve first rank0 means label v has rank v+1; reserve last rank83 means label v has rank v. No other rank offset/permutation.',
        'bit_rule': 'Emit exactly nine bits per label, three ones; optionally reverse each codeword. Direction reverses label order within each original message, before expansion; it does not join messages.',
        'frame_rule': 'Canonical trigram label order only. Full includes all labels; body removes first16 labels before reversal/expansion. Physical row cells are not reassigned to an invented nine-position geometry.',
        'byte_rule': 'MSB-first ordinary ASCII octets. Only A-Z/a-z and literal byte32 space modeled; uppercase lowercase. All controls, digits, punctuation and non-ASCII bytes get one UNKNOWN slot. No UTF8 or other byte convention in this screen.',
        'partials': 'One UNKNOWN per nonempty leading phase prefix and final incomplete octet; retain exact bit counts. Empty frame one UNKNOWN; singleton one floor score unit.',
        'eligibility': 'At least2 decoded ASCII letters in every original message, at least2 distinct decoded letters globally and a positive score denominator. Spaces/UNKNOWN do not count.',
        'primary': 'One unchanged S07 joint-bigram mean, within fixed message frames. UNKNOWN endpoints score corpus floor. Whole-menu maximum includes both fixed English/Finnish Kalevala models.',
        'decision': 'All199 shared common83-label controls run exactly the same full menu; ties>=actual included; add-one p<=.01 SIGNAL. If actual all ineligible, UNCLEAR.',
        'diagnostics': 'ASCII validity/letter and bit coverage are descriptive only for the primary language-selected winner, not a separate significance metric.',
        'all_ineligible_null': 'Best of the two corpus floor values.',
        'extensions_after_actual': 'None; no inferred alphabet, alternate reservation/rank offset, fitted codeword order, decoder/scorer tuning or unreported metrics.',
    }
    record = {
        'tier': 1, 'idea': 'A67', 'hypothesis': '83=C(9,3)-1 may rank literal three-of-nine bit patterns with one endpoint reserved.',
        'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'generated')],
        'exact_input_allowlist': inputs, 'guarded_helpers': [stream_receipt, model_receipt],
        'duplicate_scope': {'check': 'Exact root IDEAS and research-map searched before implementation; no combinadic/three-of-nine test found in map.',
                            'A45_ledger_scope_only': 'Direct radix83 packing/whole-frame integers differs from weight-three combinatorial unranking; no A45 script/receipt accessed.',
                            'A12_ledger_scope_only': 'Centre/noncentre physical2x3 Braille differs from nine-bit numerical label codewords; no A12 receipt accessed.',
                            'Code39': 'No Code39 semantics/font/source claim; only the numerical coincidence is tested.',
                            'consulted_definition_limits': 'Allowed voxel and UTF8 script definitions only consulted/hashed; no voxel or UTF8 module/function executed. Only music.streams synthetic fixture and themes.model guarded functions run.'},
        'menu': menu,
        'codebooks': [{**{k: v for k, v in b.items() if k != 'words'}, 'words_MSB_first': [format(w, '09b') for w in b['words']]} for b in books],
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'Uniform permutation of numeric labels0..82, identical in all nine messages; preserve original canonical label positions and framing. Entire256-reading/two-model menu repeated.',
                 'preserves': ['exact lengths/framing and full/body16 boundaries', 'all repeated-label equality',
                               'known shared header equality under the same permutation', 'absence of adjacent repeated labels',
                               'each emitted codeword weight3 and nine-bit length'],
                 'does_not_preserve': 'Original numeric rank order or marginal physical eye orientation counts; no physical picture claim is tested.'},
        'implementation_fixtures': checks,
        'limits': ['All-nine already exposed input; no hidden holdout, independent prediction, review, recovery or cipher-family exclusion.',
                   'The binomial coincidence is mathematical, not an independently authored Noita combination selector or Code39 clue.',
                   'Full-header readings remain in the corrected menu; shared headers are preserved by the common-label null, not a fresh repeated-text discovery.',
                   'ASCII-only fixed letter/space interpretation cannot exclude UTF8 or other languages/encodings; Finnish corpus model here scores its unaccented A-Z subset.',
                   'UNKNOWN partial segments preserve all unmatched bit counts but are one output slot each, an experimental fixed penalty policy.',
                   'Source codebook ordering, endpoint reservation, bit reversal, phase and frame menu were fixed before actual evaluation.'],
        'source_script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library; only exact guarded root themes.model plus music.streams for synthetic fixture.',
        'regenerate': f'python scripts/tier1_combinadic.py --nulls {args.nulls} --seed {args.seed}',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', record)
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    verify_packet(packet)
    messages = packet['messages']
    models = {name: model(ROOT / path) for name, path in CORPORA.items()}
    actual_frames = framed_messages(messages, list(range(83)))
    actual = evaluate(actual_frames, books, models, tuple(messages), retain=True)
    rng, null_results = random.Random(args.seed), []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        null_results.append(evaluate(framed_messages(messages, permutation), books, models, tuple(messages)))
        if (trial + 1) % 20 == 0:
            print(f'null {trial + 1}/{args.nulls}', flush=True)
    values = [v['score'] for v in null_results]
    exceed = sum(v >= actual['score'] for v in values)
    p_value = (exceed + 1) / (args.nulls + 1)
    result = {
        'tier': 1, 'idea': 'A67', 'result': 'UNCLEAR' if not actual['eligible_readings'] else 'SIGNAL' if p_value <= .01 else 'NOTHING',
        'best_score': actual['score'], 'exceedances': exceed, 'nulls': args.nulls, 'p_add_one': p_value,
        'seed': args.seed, 'null_mean': sum(values) / len(values), 'null_min': min(values), 'null_max': max(values),
        'all_ineligible_nulls': sum(v['eligible_readings'] == 0 for v in null_results),
        'actual': actual, 'null_menu_maxima': null_results, 'menu': menu,
        'coverage': {f: {'original_messages': len(frames), 'labels': sum(len(v) for _, v in frames),
                         'encoded_bits': 9 * sum(len(v) for _, v in frames)} for f, frames in actual_frames.items()},
        'null_definition': record['null'], 'duplicate_scope': record['duplicate_scope'],
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': record['source_script'],
        'implementation_fixtures': checks, 'limits': record['limits'], 'generated_manifest': [],
        'dependencies': record['dependencies'], 'regenerate': record['regenerate'],
        'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('idea', 'result', 'best_score', 'exceedances', 'nulls',
                                            'p_add_one', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
