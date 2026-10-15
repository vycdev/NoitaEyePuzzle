#!/usr/bin/env python3
"""Screen30: exact fixed-insertion crib/rank projection over F83.

No side assignment, initial-order completion, rank-palette search or old solver.
Every actual letter beyond a crib is conditional on a valid full key existing.
"""
import argparse
import collections
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_insertion_crib_projection_20261015'
SOURCE = 'results/grimm_small_cribs_20261012/'
PINS = {
    SOURCE + 'COMPACT_PREFIXES.json': '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
    SOURCE + 'ALPHABETS.json': 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08',
    SOURCE + 'RESULT.json': '50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e',
    SOURCE + 'INPUTS.json': '731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2',
    SOURCE + 'MANIFEST.json': '7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2',
    'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
GROUPS = {'G24': ('east1', 'west1', 'east2'), 'G20': ('east4', 'west4', 'east5')}
ZERO82 = (0,) * 82


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def rank_forms(cipher):
    """Integer rows for twice(rank-k); None for unmodeled first occurrences."""
    first = cipher[0]
    labels = [c for c in range(83) if c != first]
    owner = {card: i for i, card in enumerate(labels)}
    owner[first] = None
    last, pivot, forms = {first: 0}, first, [None]
    for t, card in enumerate(cipher[1:], 1):
        if card == pivot:
            forms.append(ZERO82)
        elif card in last:
            newer = [c for c, stamp in last.items() if stamp > last[card] and c != pivot]
            row = [0] * 82
            row[owner[card]] = len(newer) + 2
            for other in newer:
                row[owner[other]] += 1
            forms.append(tuple(row))
        else:
            forms.append(None)
        if card != pivot:
            owner[pivot], owner[card] = owner[card], None
        pivot, last[card] = card, t
    return labels, forms


def field_form(double_row):
    return tuple(x * 42 % 83 for x in double_row)


class Homogeneous:
    """Row space only: no free variable is assigned as a side or key entry."""
    def __init__(self, rows, n):
        self.n, self.rows = n, {}
        for original in rows:
            row = [x % 83 for x in original]
            for pivot in sorted(self.rows):
                factor = row[pivot]
                if factor:
                    old = self.rows[pivot]
                    row = [(x - factor * y) % 83 for x, y in zip(row, old)]
            pivot = next((i for i, x in enumerate(row) if x), None)
            if pivot is not None:
                inv = pow(row[pivot], -1, 83)
                self.rows[pivot] = tuple(x * inv % 83 for x in row)
        self.pivots = sorted(self.rows)

    def signature(self, original):
        row = [x % 83 for x in original]
        for pivot in self.pivots:
            factor = row[pivot]
            if factor:
                row = [(x - factor * y) % 83 for x, y in zip(row, self.rows[pivot])]
        return tuple(row)

    def export(self):
        return {'prime': 83, 'variables': self.n, 'rank': len(self.rows),
                'pivot_rows': [list(self.rows[p]) for p in self.pivots],
                'pivots': self.pivots, 'free_variables': [i for i in range(self.n) if i not in self.rows],
                'free_variables_assigned': 0, 'note': 'linear relaxation, not signed/order/key witness'}


def unit(n, i):
    row = [0] * n
    row[i] = 1
    return row


def solve_case(specs, all_forms):
    letters = ''.join(sorted(set(''.join(text for text, _ in specs))))
    index, n = {ch: i for i, ch in enumerate(letters)}, 82 + len(letters)
    rows, omitted, nonhold = [], 0, set()
    for text, forms in specs:
        nonhold.update(text[1:])
        for t, ch in enumerate(text):
            if forms[t] is None:
                omitted += 1
                continue
            row = list(forms[t]) + [0] * len(letters)
            row[82 + index[ch]] = -1
            rows.append(row)
    space = Homogeneous(rows, n)
    zero = (0,) * n
    result = {'letters': letters, 'equations': len(rows),
              'unique_equations': len({tuple(x % 83 for x in row) for row in rows}),
              'omitted_first_occurrence_crib_events': omitted,
              'rank': len(space.rows), 'free_dimension': n - len(space.rows),
              'status': 'RELAXATION_ONLY'}
    for i in range(82):
        if space.signature(unit(n, i)) == zero:
            result.update(status='FORCED_ZERO_SIDE', coordinate=i)
            return result, space, {}, {}
    anchors = {}
    for ch, i in index.items():
        signature = space.signature(unit(n, 82 + i))
        if signature == zero and ch in nonhold:
            result.update(status='FORCED_NONHOLD_ZERO', character=ch)
            return result, space, {}, {}
        if signature in anchors:
            result.update(status='FORCED_RANK_COLLISION', characters=[anchors[signature], ch])
            return result, space, {}, {}
        anchors[signature] = ch
    projected = {}
    for f in all_forms:
        signature = space.signature(list(f) + [0] * len(letters))
        if signature == zero and any(f):
            result.update(status='FORCED_NONPIVOT_ZERO', rank_row=list(f))
            return result, space, {}, {}
        projected[f] = anchors.get(signature)
    return result, space, anchors, projected


def known_prefix(rows, name, cipher):
    known = ''
    for row in rows:
        length = min(len(row['text']), lcp(cipher[name], cipher[row['members'][0]]))
        candidate = row['text'][:length]
        assert known[:min(len(known), length)] == candidate[:min(len(known), length)]
        if length > len(known):
            known = candidate
    return known


def project_symbols(forms, projected, known):
    symbols = [None] * len(forms)
    symbols[:len(known)] = known
    for t, f in enumerate(forms):
        if f is not None:
            ch = projected.get(f)
            if t < len(known):
                assert ch == known[t]
            elif ch is not None:
                symbols[t] = ch
    return symbols


def spans(symbols, start):
    result, chars, began = [], [], None
    for t in range(start, len(symbols) + 1):
        ch = symbols[t] if t < len(symbols) else None
        if ch is None:
            if chars:
                result.append((began, ''.join(chars)))
            began, chars = None, []
        else:
            if began is None:
                began = t
            chars.append(ch)
    return result


def encrypt(text, deck, k, rankbook):
    deck, cipher, ranks, after_first = list(deck), [], [], None
    for ch in text:
        rank = rankbook[ch]
        ranks.append(rank)
        card = deck.pop(rank)
        cipher.append(card)
        deck.insert(k, card)
        if after_first is None:
            after_first = list(deck)
    return cipher, ranks, after_first


def controls():
    assertions, receipts, literal_checks = 0, [], 0

    def check(condition):
        nonlocal assertions
        assert condition
        assertions += 1

    for seed, ((aid, alphabet), k) in enumerate(zip(ALPHABETS.items(), (0, 20, 62, 82)), 30300):
        rng, deck = random.Random(seed), list(range(83))
        rng.shuffle(deck)
        ends = [82] if k == 0 else [0] if k == 82 else [0, 82]
        rest = [r for r in range(83) if r != k and r not in ends]
        rankbook = dict(zip(alphabet, ends + rng.sample(rest, len(alphabet) - len(ends))))
        if k == 0 or k == 82:
            coverage = alphabet[0] * 83
        else:
            coverage = alphabet[0] * (k + 1) + alphabet[1] * (83 - k)
        crib = coverage + ''.join(rng.choice(alphabet) for _ in range(2000 - len(coverage)))
        tail = ''.join(rng.choice(alphabet) for _ in range(200))
        text = crib + tail
        cipher, ranks, post = encrypt(text, deck, k, rankbook)
        labels, doubles = rank_forms(cipher)
        signs = [1 if post.index(card) > k else -1 for card in labels]
        check(len(set(cipher[:len(coverage)])) == 83)
        check(all(a != b for a, b in zip(cipher, cipher[1:])))
        for t, row in enumerate(doubles):
            if row is not None:
                numerator = sum(a * z for a, z in zip(row, signs))
                check(numerator % 2 == 0 and numerator // 2 == ranks[t] - k)
                literal_checks += 1
        forms = [field_form(f) if f is not None else None for f in doubles]
        unique = set(f for f in forms if f is not None)
        result, space, _, projected = solve_case([(crib, forms)], unique)
        check(result['status'] == 'RELAXATION_ONLY')
        physical = signs + [(rankbook[ch] - k) % 83 for ch in result['letters']]
        check(all(sum(a * z for a, z in zip(row, physical)) % 83 == 0 for row in space.rows.values()))
        symbols = project_symbols(forms, projected, crib)
        check(''.join(symbols) == text)
        check(spans(symbols, len(crib)) == [(2000, tail)])
        # All emitted labels in the tail have appeared; no first-order gap hidden.
        check(all(f is not None for f in forms[2000:]))
        receipts.append({'alphabet': aid, 'seed': seed, 'depth': k,
                         'known_characters': len(crib), 'tail_characters': len(tail),
                         'linear_rank': result['rank'], 'free_dimension': result['free_dimension'],
                         'deck_SHA256': sha(bytes(deck)), 'rankbook': rankbook,
                         'plaintext_SHA256': sha(text.encode()), 'cipher_SHA256': sha(bytes(cipher)),
                         'tail_forced_correctly': 200, 'wrong': 0,
                         'ordinary_literal_roundtrip': True})
    # Explicit UNKNOWN/UNKNOWN/forced continuation; numeric state must not stop.
    text, book = 'XXXQYX', {'X': 1, 'Q': 5, 'Y': 2}
    cipher, _, _ = encrypt(text, range(83), 0, book)
    check(cipher == [1, 0, 1, 5, 0, 5])
    _, doubles = rank_forms(cipher)
    forms = [field_form(f) if f is not None else None for f in doubles]
    result, _, _, projected = solve_case([('XXX', forms)], set(f for f in forms if f is not None))
    check(result['status'] == 'RELAXATION_ONLY')
    check(project_symbols(forms, projected, 'XXX') == ['X', 'X', 'X', None, None, 'X'])
    check(spans(project_symbols(forms, projected, 'XXX'), 3) == [(5, 'X')])
    # With only first-event plaintext, unused actions stay free and all else unknown.
    result, _, _, projected = solve_case([('X', forms)], set(f for f in forms if f is not None))
    check(result['status'] == 'RELAXATION_ONLY')
    check(project_symbols(forms, projected, 'X') == ['X', None, None, None, None, None])
    # First hold-rank letter is allowed if it never appears after event0.
    cipher, _, _ = encrypt('ABCBCBC', range(83), 20, {'A': 20, 'B': 0, 'C': 82})
    _, doubles = rank_forms(cipher)
    forms = [field_form(f) if f is not None else None for f in doubles]
    check(solve_case([('ABCBCBC', forms)], set(f for f in forms if f is not None))[0]['status'] == 'RELAXATION_ONLY')
    space = Homogeneous([[1, -1, 0]], 3)
    check(space.signature([1, 0, 0]) == space.signature([0, 1, 0]))
    check(space.signature([1, 0, 0]) != space.signature([0, 0, 1]))
    check(Homogeneous([[1, 0]], 2).signature([1, 0]) == (0, 0))
    check(unicodedata.normalize('NFC', 'A\u0308') == '\u00c4')
    return {'status': 'PASS', 'time': now(), 'assertions': assertions,
            'literal_repeat_rank_checks': literal_checks, 'public_fixtures': receipts,
            'gap_toy_projection': ['X', 'X', 'X', None, None, 'X'],
            'scope': 'public long-crib projection controls; no actual key recovery or blind gate credit'}


def actual(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Fresh output path required'
    save(out / 'CONTROLS.json', controls())
    inputs, pins = {}, []
    for relative, digest in PINS.items():
        raw = (ROOT / relative).read_bytes()
        assert sha(raw) == digest, relative
        inputs[relative] = json.loads(raw)
        pins.append({'path': relative, 'size': len(raw), 'SHA256': sha(raw)})
    assert {r['id']: r['characters'] for r in inputs[SOURCE + 'ALPHABETS.json']['inventories']} == ALPHABETS
    cribs = inputs[SOURCE + 'COMPACT_PREFIXES.json']['hypotheses']
    assert len(cribs) == 312
    for row in cribs:
        text = row['text']
        assert text and len(text) == row['length'] and sha(text.encode()) == row['UTF8_sha256']
        assert unicodedata.normalize('NFC', text) == text
        assert tuple(row['members']) == GROUPS[row['group']]
        assert set(row['eligible_inventory_ids']) == {aid for aid, a in ALPHABETS.items() if all(ch in a for ch in text)}
    messages = inputs['data/derived/messages.json']['messages']
    cipher = {name: messages[name]['values'][1:] for name in NAMES}
    assert tuple(len(messages[n]['values']) for n in NAMES) == (99, 103, 118, 102, 137, 124, 119, 120, 114)
    assert all(type(c) is int and 0 <= c < 83 for seq in cipher.values() for c in seq)
    assert all(a != b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
    assert len({seq[0] for seq in cipher.values()}) == 1
    for group, members in GROUPS.items():
        length = 24 if group == 'G24' else 20
        assert len({tuple(cipher[m][:length]) for m in members}) == 1
    forms, owner_labels = {}, None
    for name in NAMES:
        labels, doubles = rank_forms(cipher[name])
        assert owner_labels is None or labels == owner_labels
        owner_labels = labels
        forms[name] = [field_form(f) if f is not None else None for f in doubles]
    unique = set(f for rows in forms.values() for f in rows if f is not None)
    generated = out / 'generated'
    generated.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'INPUTS.json', pins)
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(source), 'actual_seconds_cap': 300})
    save(generated / 'RANK_FORMS.json', {'owners': owner_labels, 'forms': forms})
    counts, single, origins = collections.Counter(), {}, collections.defaultdict(list)
    began, capped = time.monotonic(), False
    trial = gzip.open(generated / 'TRIALS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    output = gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    systems = gzip.open(generated / 'SYSTEMS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')

    def emit(stream, obj):
        stream.write(json.dumps(obj, ensure_ascii=False) + '\n')

    def evaluate(case_id, rows, inventories):
        specs = [(r['text'], forms[r['members'][0]]) for r in rows]
        result, space, _, projected = solve_case(specs, unique)
        counts['systems_solved'] += 1
        counts['system_' + result['status']] += 1
        for row in rows:
            for member in row['members'][1:]:
                assert forms[member][:len(row['text'])] == forms[row['members'][0]][:len(row['text'])]
                counts['shared_member_row_checks'] += 1
        emit(trial, {'id': case_id, 'crib_ids': [r['id'] for r in rows],
                     'inventories': sorted(inventories), **result})
        if result['status'] != 'RELAXATION_ONLY':
            return result['status']
        emit(systems, {'id': case_id, 'letters': result['letters'], 'space': space.export()})
        counts['conditional_cases'] += 1
        for name in NAMES:
            known = known_prefix(rows, name, cipher)
            symbols = project_symbols(forms[name], projected, known)
            pieces = spans(symbols, len(known))
            counts['conditional_message_arrays'] += 1
            counts['known_source_positions_including_duplicates'] += len(known)
            counts['unknown_positions_including_duplicates'] += sum(ch is None for ch in symbols)
            counts['conditional_uncribbed_positions_including_duplicates'] += sum(len(s) for _, s in pieces)
            emit(output, {'case': case_id, 'message': name, 'symbols': symbols,
                          'known_prefix_length': len(known), 'uncribbed_spans': pieces,
                          'valid_signed_order_key_existence_proved': False})
            for start, text in pieces:
                counts['conditional_spans_including_duplicates'] += 1
                origins[text].append({'case': case_id, 'message': name, 'canonical_start': start + 1})
        return result['status']

    try:
        for row in cribs:
            if time.monotonic() - began > 300:
                capped = True
                break
            counts['single_sources_visited'] += 1
            counts['single_nominal_inventory_rows'] += 4
            counts['single_eligible_inventory_rows'] += len(row['eligible_inventory_ids'])
            if not row['eligible_inventory_ids']:
                single[row['id']] = 'UNSUPPORTED'
                counts['single_UNSUPPORTED'] += 1
                emit(trial, {'id': row['id'], 'status': 'UNSUPPORTED'})
            else:
                single[row['id']] = evaluate(row['id'], [row], row['eligible_inventory_ids'])
        groups = [[r for r in cribs if r['group'] == group] for group in ('G24', 'G20')]
        pair_total = len(groups[0]) * len(groups[1])
        for left, right in itertools.product(*groups):
            if capped or time.monotonic() - began > 300:
                capped = True
                break
            counts['pair_sources_visited'] += 1
            eligible = set(left['eligible_inventory_ids']) & set(right['eligible_inventory_ids'])
            counts['pair_eligible_inventory_rows'] += len(eligible)
            case_id = left['id'] + '+' + right['id']
            if not eligible:
                status = 'UNSUPPORTED_PAIR'
            elif any(single[r['id']] != 'RELAXATION_ONLY' for r in (left, right)):
                status = 'PRIOR_SINGLE_OBSTRUCTION'
            else:
                m = min(len(left['text']), len(right['text']))
                if min(lcp(left['text'], right['text']), m) != min(lcp(cipher[left['members'][0]], cipher[right['members'][0]]), m):
                    status = 'COMMON_RESET_LCP_OBSTRUCTION'
                else:
                    status = evaluate(case_id, [left, right], eligible)
            counts['pair_' + status] += 1
            if status in ('UNSUPPORTED_PAIR', 'PRIOR_SINGLE_OBSTRUCTION', 'COMMON_RESET_LCP_OBSTRUCTION'):
                emit(trial, {'id': case_id, 'status': status, 'inventories': sorted(eligible)})
    finally:
        trial.close()
        output.close()
        systems.close()
    packet = []
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for i, (text, refs) in enumerate(sorted(origins.items()), 1):
            packet.append({'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]})
            for ref in refs:
                emit(stream, {'reading_id': i, **ref})
    save(out / 'READING_PACKET.json', packet)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet else 'NOTHING',
              'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'model': 'fixed-depth insertion; arbitrary common initial deck/injective letter ranks; F83 side/rank relaxation',
              'frame': 'c0 metadata; c1 text; header15 carries; common reset/depth/key across nine',
              'counts': dict(counts), 'source_total': len(cribs), 'pair_total': pair_total,
              'single_unvisited': len(cribs) - counts['single_sources_visited'],
              'pair_unvisited': pair_total - counts['pair_sources_visited'],
              'rank_events': sum(f is not None for rows in forms.values() for f in rows),
              'unique_rank_forms': len(unique), 'unique_reading_spans': len(packet),
              'unique_reading_characters': sum(len(r['text']) for r in packet),
              'first_occurrence_bindings_filled': 0, 'side_assignments_searched_or_filled': 0,
              'rank_palette_searches': 0, 'valid_key_existence_proofs': 0,
              'ordinary_actual_reencryptions': 0,
              'limits': 'Fixed cribs/reset/framing. Relaxation ignores binary signs/first-order constraints; '
                        'survival and conditional letters do not prove a valid deck/key or solution.'}
    save(out / 'RESULT.json', result)
    source_path = Path(__file__).resolve().relative_to(ROOT).as_posix()
    save(out / 'MANIFEST.json', {'source': {'path': source_path, 'size': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'size': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; exact six pinned inputs',
        'regeneration': f'python {source_path} actual --out results/tier1_insertion_crib_projection_20261015/generated/reproduction',
        'note': 'Fresh output path. Generated arrays/rank forms/row spaces/origins ignored. gzip timestamps vary; decoded content deterministic absent cap.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        result = controls()
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        actual(args.out)
