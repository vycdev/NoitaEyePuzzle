#!/usr/bin/env python3
"""38: full Finnish Kalevala windows, anchored involutions, rotate/full-flip.

Exact adjacent-double gate first; homogeneous F83 action constraints only for
survivors. No free letter/cell assignment, source variants or fitted optimizer.
"""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_involutive_source_20261015'
SOURCE = 'data/reference_texts/kalevala_finnish_pg7000.txt'
CANON = 'data/derived/messages.json'
PINS = {SOURCE: '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
        CANON: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
ALPHABET = LETTERS + ' '
ALPHABETS = ('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', ALPHABET,
             'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', LETTERS + ' .,!?')
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LIMIT = 300
MOD = 83


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


def emit(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=True, separators=(',', ':')) + '\n')


class Linear:
    """Exact equation space; last column is RHS. No point selection."""
    def __init__(self, n):
        self.n, self.rows, self.inconsistent = n, {}, False

    def reduce(self, coefficients, rhs=0):
        row = [int(x) % MOD for x in coefficients] + [rhs % MOD]
        assert len(row) == self.n + 1
        for pivot, old in sorted(self.rows.items()):
            factor = row[pivot]
            if factor:
                row = [(x - factor * y) % MOD for x, y in zip(row, old)]
        return row

    def add(self, coefficients, rhs=0):
        row = self.reduce(coefficients, rhs)
        pivot = next((i for i, x in enumerate(row[:-1]) if x), None)
        if pivot is None:
            self.inconsistent |= row[-1] != 0
            return
        inv = pow(row[pivot], -1, MOD)
        self.rows[pivot] = [(x * inv) % MOD for x in row]

    def form(self, coefficients):
        row = self.reduce(coefficients)
        return tuple(row[:-1]), -row[-1] % MOD

    def fixed(self, coefficients):
        free, value = self.form(coefficients)
        return value if not any(free) else None

    def forced_zero(self, coefficients):
        return self.fixed(coefficients) == 0

    def possible_zero(self, coefficients):
        free, value = self.form(coefficients)
        return any(free) or value == 0


def unit(n, i):
    return tuple(int(j == i) for j in range(n))


def difference(a, b, sign=1):
    return tuple((sign * (x - y)) % MOD for x, y in zip(a, b))


def forms(text, alphabet):
    index = {ch: i for i, ch in enumerate(alphabet)}
    vector, result = [0] * len(alphabet), []
    for t, ch in enumerate(text):
        vector[index[ch]] = (vector[index[ch]] + (-1 if t % 2 else 1)) % MOD
        result.append(tuple(vector))
    return result


def literal(text, alphabet, cuts, book):
    # Physical old deck D: emit D[j], left-rotate j, reverse all83.
    # E(i)=D(i-1), so E_initial(i)=book[i-1].
    index = {ch: i for i, ch in enumerate(alphabet)}
    deck, cipher = list(book), []
    for ch in text:
        j = (cuts[index[ch]] - 1) % MOD
        cipher.append(deck[j])
        deck = (deck[j:] + deck[:j])[::-1]
    return cipher


def profile(cipher):
    return tuple(cipher[t - 1] == cipher[t + 1] for t in range(1, len(cipher) - 1))


def matching_starts(text, length, target, deadline):
    """Rolling exact double bits; first pair deliberately omitted."""
    width = length - 2
    assert len(target) == width and length >= 3
    target_bits = sum(int(v) << i for i, v in enumerate(target))
    if len(text) < length:
        return [], 0, False
    bits = sum(int(text[i + 1] == text[i + 2]) << i for i in range(width))
    starts, visited = [], 0
    for start in range(len(text) - length + 1):
        if start % 4096 == 0 and time.monotonic() > deadline:
            return starts, visited, True
        visited += 1
        if bits == target_bits:
            starts.append(start)
        following = start + length
        if following < len(text):
            bits = (bits >> 1) | (int(text[following - 1] == text[following]) << (width - 1))
    return starts, visited, False


def constrain(text, cipher, alphabet):
    fs, anchors, system = forms(text, alphabet), {}, Linear(len(alphabet))
    for card, vector in zip(cipher, fs, strict=True):
        if card in anchors:
            system.add(difference(vector, anchors[card]))
        else:
            anchors[card] = vector
    active = sorted(set(text), key=alphabet.index)
    us = {ch: unit(len(alphabet), alphabet.index(ch)) for ch in active}
    for ch in active:
        if system.forced_zero(us[ch]):
            return {'status': 'FORCED_ZERO_ACTIVE_CUT', 'letter': ch}, None
    for i, ch in enumerate(active):
        for other in active[:i]:
            if system.forced_zero(difference(us[ch], us[other])):
                return {'status': 'FORCED_ACTIVE_CUT_COLLISION', 'letters': [ch, other]}, None
    items = list(anchors.items())
    for i, (card, vector) in enumerate(items):
        for other, previous in items[:i]:
            if system.forced_zero(difference(vector, previous)):
                return {'status': 'FORCED_CARD_COORDINATE_COLLISION', 'cards': [card, other]}, None
    rank_before = len(system.rows)
    system.add(us[text[0]], 1)  # Nonzero global scale gauge; no free-point choice.
    assert not system.inconsistent
    cuts = {ch: system.fixed(vector) for ch, vector in us.items()}
    xs = {card: system.fixed(vector) for card, vector in anchors.items()}
    return {'status': 'PARTIAL_SPACE', 'homogeneous_rank': rank_before,
            'gauge_rank': len(system.rows), 'full_inventory_free_dimensions': len(alphabet) - len(system.rows),
            'active_letters': len(active), 'observed_card_coordinates': len(anchors),
            'fixed_active_cut_count': sum(v is not None for v in cuts.values()),
            'fixed_card_coordinate_count': sum(v is not None for v in xs.values()),
            'gauge': 'U[first supplied letter]=1', 'fixed_active_cuts': cuts,
            'fixed_observed_coordinates': xs, 'free_entries_filled': 0}, (system, anchors)


def project(cipher, alphabet, system, anchors):
    symbols, impossible = [], []
    zero = (0,) * len(alphabet)
    for t, card in enumerate(cipher):
        if card not in anchors or (t and cipher[t - 1] not in anchors):
            symbols.append(None)
            continue
        previous = anchors[cipher[t - 1]] if t else zero
        edge = difference(anchors[card], previous, -1 if t % 2 else 1)
        forced, possible = [], []
        for i, ch in enumerate(alphabet):
            delta = difference(edge, unit(len(alphabet), i))
            if system.forced_zero(delta):
                forced.append(ch)
            if system.possible_zero(delta):
                possible.append(ch)
        assert len(forced) <= 1
        symbols.append(forced[0] if forced else None)
        if not possible:
            impossible.append(t)
    return symbols, impossible


def spans(symbols, start):
    result, begin, current = [], None, []
    for t in range(start, len(symbols) + 1):
        ch = symbols[t] if t < len(symbols) else None
        if ch is None:
            if current:
                result.append((begin, ''.join(current)))
            begin, current = None, []
        else:
            if begin is None:
                begin = t
            current.append(ch)
    return result


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def controls():
    receipts = []
    for seed, alphabet in zip(range(38300, 38304), ALPHABETS):
        rng = random.Random(seed)
        book = list(range(MOD)); rng.shuffle(book)
        cuts = rng.sample(list(range(1, MOD)), len(alphabet))
        known = alphabet * 2 + ''.join(rng.choice(alphabet) for _ in range(1100))
        tail = ''.join(rng.choice(alphabet) for _ in range(180))
        text = known + tail
        cipher = literal(text, alphabet, cuts, book)
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        assert profile(cipher) == tuple(text[t] == text[t + 1] for t in range(1, len(text) - 1))
        initial_E = book[-1:] + book[:-1]
        expected = [initial_E[sum(v * u for v, u in zip(f, cuts)) % MOD] for f in forms(text, alphabet)]
        assert expected == cipher
        packet, state = constrain(known, cipher[:len(known)], alphabet)
        assert state and packet['fixed_active_cut_count'] == len(alphabet)
        system, anchors = state
        normalized = [u * pow(cuts[0], -1, MOD) % MOD for u in cuts]
        assert [packet['fixed_active_cuts'][ch] for ch in alphabet] == normalized
        decoded, invalid = project(cipher, alphabet, system, anchors)
        assert not invalid and ''.join(decoded) == text and len(anchors) == 83
        # Independent physical encode with the recovered normalized partial key.
        normalized_E = [None] * MOD
        for card, x in packet['fixed_observed_coordinates'].items():
            normalized_E[x] = card
        recovered_D = normalized_E[1:] + normalized_E[:1]
        assert literal(text, alphabet, normalized, recovered_D) == cipher
        partial_anchors = dict(anchors)
        missing = cipher[len(known) + 3]
        del partial_anchors[missing]
        nullable, _ = project(cipher, alphabet, system, partial_anchors)
        assert any(ch is None for ch in nullable)
        assert all(ch is None or ch == text[t] for t, ch in enumerate(nullable))
        assert any(nullable[t] is None and nullable[t + 1] is not None for t in range(len(nullable) - 1))
        short, short_state = constrain(known[:2], cipher[:2], alphabet)
        assert short_state and short['full_inventory_free_dimensions'] > 0
        receipts.append({'public_seed': seed, 'inventory_size': len(alphabet),
                         'known_characters': len(known), 'exact_tail_characters': len(tail),
                         'all83_coordinates_identified': True, 'normalized_actions_exact': True,
                         'literal_reencryption': True, 'unknown_gap_preserved': True})
    # Rolling matcher versus literal profiles, including omitted initial pair.
    rng = random.Random(38400)
    sample = ''.join(rng.choice('ABC ') for _ in range(250))
    wanted = tuple(sample[40 + t] == sample[41 + t] for t in range(1, 38))
    starts, visited, capped = matching_starts(sample, 39, wanted, time.monotonic() + 10)
    direct = [s for s in range(len(sample) - 38)
              if tuple(sample[s + t] == sample[s + t + 1] for t in range(1, 38)) == wanted]
    assert starts == direct and 40 in starts and visited == 212 and not capped
    linear = Linear(3); linear.add([1, -1, 0]); assert linear.forced_zero([1, -1, 0])
    linear.add([1, 0, 0], 1); assert linear.fixed([0, 1, 0]) == 1
    assert linear.possible_zero([0, 0, 1]) and linear.fixed([0, 0, 1]) is None
    bad, _ = constrain('AAB', [1, 2, 1], 'AB ')
    assert bad['status'] == 'FORCED_ACTIVE_CUT_COLLISION'
    zero_cut, _ = constrain('AB', [1, 1], 'AB ')
    assert zero_cut['status'] == 'FORCED_ZERO_ACTIVE_CUT'
    card_collision, _ = constrain('AAA', [1, 2, 3], 'AB ')
    assert card_collision['status'] == 'FORCED_CARD_COORDINATE_COLLISION'
    inconsistent = Linear(2); inconsistent.add([1, 0], 1); inconsistent.add([1, 0], 2)
    assert inconsistent.inconsistent
    assert spans(['A', None, 'B', 'C'], 0) == [(0, 'A'), (2, 'BC')]
    return {'status': 'PASS', 'public_given_key_fixtures': receipts,
            'exact_tail_characters': 720, 'blind_recovery_gate_credit': 0,
            'note': 'Constructed full known plaintext; exact linear propagation, no fitted campaign.'}


def actual(args):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    out.mkdir(parents=True)
    generated = out / 'generated'; generated.mkdir()
    raw_script = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_script)
    save(out / 'CONTROLS.json', controls())
    began = time.monotonic(); deadline = began + LIMIT
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(raw_script), 'cap_seconds': LIMIT})
    inputs = []
    def read(path):
        raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path]
        inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
        return raw
    canonical = json.loads(read(CANON))['messages']
    cipher = {n: canonical[n]['values'][1:] for n in NAMES}
    upper = unicodedata.normalize('NFC', read(SOURCE).decode('utf-8')).upper()
    allowed = set(LETTERS)
    sources = {'L': ''.join(ch for ch in upper if ch in allowed),
               'S': ' '.join(''.join(ch if ch in allowed else ' ' for ch in upper).split())}
    wanted, counts, source_rows = profile(cipher['east1']), collections.Counter(), []
    reading, capped = collections.defaultdict(list), False
    trials = gzip.open(generated / 'SOURCE_TRIALS.jsonl.gz', 'wt', encoding='ascii', newline='\n')
    outputs = gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='ascii', newline='\n')
    try:
        for encoding, source in sources.items():
            starts, visited, hit_cap = matching_starts(source, len(cipher['east1']), wanted, deadline)
            capped |= hit_cap
            source_rows.append({'encoding': encoding, 'length': len(source), 'UTF8_SHA256': sha(source.encode('utf-8')),
                'full_E1_windows_total': max(0, len(source) - len(cipher['east1']) + 1),
                'windows_checked': visited, 'double_pattern_survivors': len(starts),
                'double_pattern_survivor_offsets': starts, 'capped': hit_cap})
            counts['double_pattern_windows_checked'] += visited
            counts['double_pattern_survivors'] += len(starts)
            for start in starts:
                if time.monotonic() > deadline:
                    capped = True
                    break
                text = source[start:start + len(cipher['east1'])]
                packet, state = constrain(text, cipher['east1'], ALPHABET)
                case = f'{encoding}:{start}'
                counts['linear_source_candidates_checked'] += 1
                counts[packet['status']] += 1
                emit(trials, {'case': case, 'source_text': text, **packet})
                if state is None:
                    continue
                system, anchors = state
                all_outputs, bad = [], []
                for name in NAMES:
                    symbols, invalid = project(cipher[name], ALPHABET, system, anchors)
                    known = min(len(text), lcp(cipher[name], cipher['east1']))
                    assert symbols[:known] == list(text[:known])
                    bad += [(name, t) for t in invalid]
                    all_outputs.append((name, symbols, known))
                if bad:
                    counts['known_coordinate_extension_obstructions'] += 1
                    emit(trials, {'case': case, 'status': 'NO_POSSIBLE_LETTER_AT_KNOWN_EDGE', 'events': bad})
                    continue
                for name, symbols, known in all_outputs:
                    parts = spans(symbols, known)
                    counts['nullable_message_arrays'] += 1
                    counts['uncribbed_positions_including_duplicates'] += sum(len(t) for _, t in parts)
                    emit(outputs, {'case': case, 'message': name, 'symbols': symbols,
                                   'source_prefix_length': known, 'uncribbed_spans': parts, 'free_entries_filled': 0})
                    for t, fragment in parts:
                        reading[fragment].append({'case': case, 'message': name, 'canonical_start': t + 1})
            if capped:
                break
    finally:
        trials.close(); outputs.close()
    packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]}
              for i, (text, refs) in enumerate(sorted(reading.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in reading[row['text']]:
                emit(stream, {'reading_id': row['id'], **ref})
    save(out / 'READING_PACKET.json', packet)
    save(out / 'INPUTS.json', inputs)
    save(out / 'SOURCE_ENCODINGS.json', source_rows)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet else 'NOTHING',
        'is_SIGNAL': False, 'time': now(), 'elapsed_seconds': time.monotonic() - began,
        'cap_seconds': LIMIT, 'counts': dict(counts), 'plaintext_membership': ALPHABET,
        'E1_text_events': len(cipher['east1']), 'required_adjacent_double_pattern': [int(x) for x in wanted],
        'first_plaintext_pair_tested': False, 'free_entries_filled': 0,
        'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
        'frame': 'c0metadata/c1text/header15carry/commonreset',
        'scope': 'E1 is a complete contiguous PG7000 window in L or S; anchored involution necessary test; '
                 'rotate/full-flip arbitrary common B and injective nonzero U only for survivors',
        'limits': 'No new normalization/source, no free completion, no unknown-key optimizer; '
                  'compatible linear spaces are not proved injective keys; unvisited cases UNKNOWN.'}
    save(out / 'RESULT.json', result)
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
        'bytes': len(raw_script), 'SHA256': sha(raw_script)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library',
        'regeneration': 'python scripts/tier1_involutive_source.py actual --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Exact source/canonical pins enforced. Fresh output path; bulk ignored; gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), indent=2))
    else:
        actual(args)
