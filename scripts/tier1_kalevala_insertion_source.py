#!/usr/bin/env python3
"""Screen31: full PG7000 source candidates, fixed-insertion necessary equations.

No side assignment, key fitting, decoder completion or historical solver import.
Reject only with an independently multiplied F3 zero-side certificate or an
identical integer rank-form/injective-letter contradiction. Survivors UNKNOWN.
"""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_kalevala_insertion_source_20261015'
DEP = 'scripts/tier1_insertion_crib_projection.py'
SOURCE = 'data/reference_texts/kalevala_finnish_pg7000.txt'
PINS = {
    DEP: '860942dc27594210cdc06cd8a96634b7d5aae0ce8871ebe63dc3f87ab88d4208',
    SOURCE: '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
    'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
}
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
ALPHABET = LETTERS + ' '
NAMES = ('east1', 'west1', 'east2')
LENGTHS = (98, 102, 117)
LIMIT = 900


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def emit(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n')


def dependency():
    path = ROOT / DEP
    assert sha(path.read_bytes()) == PINS[DEP]
    spec = importlib.util.spec_from_file_location('insertion31_math', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pack(row):
    one = two = 0
    for i, v in enumerate(row):
        if v % 3 == 1:
            one |= 1 << i
        elif v % 3 == 2:
            two |= 1 << i
    return one, two


def plus(a, b):
    a1, a2 = a
    b1, b2 = b
    an, bn = a1 | a2, b1 | b2
    return ((a1 & ~bn) | (b1 & ~an) | (a2 & b2),
            (a2 & ~bn) | (b2 & ~an) | (a1 & b1))


def twice(a):
    return a[1], a[0]


class F3:
    """RREF and exact equation-combination receipts; no variable assignments."""
    def __init__(self):
        self.rows = {}
        self.inputs = []
        self.certificate = None

    def add(self, raw):
        index = len(self.inputs)
        self.inputs.append(tuple(raw))
        row, combo = pack(raw), (1 << index, 0)
        for pivot, (old, old_combo) in sorted(self.rows.items()):
            factor = 1 if row[0] >> pivot & 1 else 2 if row[1] >> pivot & 1 else 0
            if factor:
                row = plus(row, twice(old) if factor == 1 else old)
                combo = plus(combo, twice(old_combo) if factor == 1 else old_combo)
        occupied = row[0] | row[1]
        if not occupied:
            return
        pivot = (occupied & -occupied).bit_length() - 1
        if row[1] >> pivot & 1:
            row, combo = twice(row), twice(combo)
        for p, (old, old_combo) in list(self.rows.items()):
            factor = 1 if old[0] >> pivot & 1 else 2 if old[1] >> pivot & 1 else 0
            if factor:
                self.rows[p] = (plus(old, twice(row) if factor == 1 else row),
                                plus(old_combo, twice(combo) if factor == 1 else combo))
        self.rows[pivot] = row, combo
        for p, (r, c) in self.rows.items():
            if r == (1 << p, 0):
                self.certificate = self.verify(p, c)
                return

    def verify(self, coordinate, combination):
        # Ordinary integer-list multiplication, independent of packed F3 code.
        coeffs = [1 if combination[0] >> j & 1 else 2 if combination[1] >> j & 1 else 0
                  for j in range(len(self.inputs))]
        product = [sum(c * row[i] for c, row in zip(coeffs, self.inputs)) % 3
                   for i in range(82)]
        assert product == [int(i == coordinate) for i in range(82)]
        return {'coordinate': coordinate, 'multipliers_mod3': coeffs,
                'rows_mod3': [[v % 3 for v in row] for row in self.inputs],
                'integer_list_product_verified': True}


def necessary(specs):
    """Full known text only; integer double-rank rows in a common owner basis."""
    by_letter, by_form, equations = {}, {}, []
    matrix = F3()
    for name, text, forms in specs:
        assert len(text) == len(forms)
        for t, (letter, form) in enumerate(zip(text, forms)):
            if form is None:
                continue
            ref = [name, t]
            if form in by_form and by_form[form][0] != letter:
                old_letter, old_ref = by_form[form]
                return {'status': 'IDENTICAL_FORM_DIFFERENT_LETTER', 'events': [old_ref, ref],
                        'letters': [old_letter, letter], 'integer_form': list(form)}
            by_form.setdefault(form, (letter, ref))
            if letter in by_letter:
                anchor, anchor_ref = by_letter[letter]
                row = tuple(a - b for a, b in zip(form, anchor))
                if any(v % 3 for v in row):
                    equations.append([ref, anchor_ref])
                    matrix.add(row)
                    if matrix.certificate:
                        return {'status': 'F3_ZERO_SIDE', 'certificate': matrix.certificate,
                                'equation_events': equations, 'rank': len(matrix.rows)}
            else:
                by_letter[letter] = form, ref
    return {'status': 'UNKNOWN', 'equations': len(matrix.inputs), 'rank_mod3': len(matrix.rows),
            'free_dimension_mod3': 82 - len(matrix.rows), 'key_existence_proved': False}


def normalize(raw):
    upper = unicodedata.normalize('NFC', raw.decode('utf-8')).upper()
    allowed = set(LETTERS)
    return {'L': ''.join(c for c in upper if c in allowed),
            'S': ' '.join(''.join(c if c in allowed else ' ' for c in upper).split())}


def triples_count(roles, weight=lambda r: 1):
    counters = [collections.Counter() for _ in range(3)]
    for counter, rows in zip(counters, roles):
        for row in rows:
            counter[row['text'][24]] += weight(row)
    a, b, c = counters
    total_c = sum(c.values())
    return sum(n * m * (total_c - c[x] - c[y])
               for x, n in a.items() for y, m in b.items() if x != y)


def catalog(text, variant):
    prefixes = collections.defaultdict(list)
    # Every eligible role needs at least98 characters; other lengths checked below.
    for start in range(len(text) - min(LENGTHS) + 1):
        prefixes[text[start:start + 24]].append(start)
    groups, total_origins, serial = [], 0, 0
    for prefix, starts in sorted(prefixes.items()):
        if len({text[i + 24] for i in starts}) < 3:
            continue
        roles = []
        for role, length in zip(NAMES, LENGTHS):
            windows = collections.defaultdict(list)
            for start in starts:
                if start + length <= len(text):
                    windows[text[start:start + length]].append(start)
            rows = []
            for window, origins in sorted(windows.items()):
                serial += 1
                rows.append({'id': f'{variant}-{role}-{serial:06d}', 'role': role,
                             'text': window, 'starts_zero_based': origins})
            roles.append(rows)
        if triples_count(roles):
            groups.append({'prefix': prefix, 'roles': roles})
            total_origins += sum(len(r['starts_zero_based']) for rs in roles for r in rs)
    return groups, total_origins


def controls():
    module, checks = dependency(), 0
    toy = normalize('A-\u00e4\n\u00f6  2B'.encode())
    assert toy == {'L': 'A\u00c4\u00d6B', 'S': 'A \u00c4 \u00d6 B'}
    prefix = 'ABCD' * 6
    source_toy = ''.join(prefix + c * 130 + sep for c, sep in zip('XYZX', 'QRST'))
    groups, _ = catalog(source_toy, 'toy')
    selected = next(g for g in groups if g['prefix'] == prefix)
    assert triples_count(selected['roles']) == 6
    assert triples_count(selected['roles'], lambda r: len(r['starts_zero_based'])) == 12
    for group in groups:
        brute = [rows for rows in itertools.product(*group['roles']) if len({r['text'][24] for r in rows}) == 3]
        assert triples_count(group['roles']) == len(brute)
        assert triples_count(group['roles'], lambda r: len(r['starts_zero_based'])) == sum(
            len(a['starts_zero_based']) * len(b['starts_zero_based']) * len(c['starts_zero_based'])
            for a, b, c in brute)
        checks += 2
    checks += 3
    rng = random.Random(313131)
    for _ in range(500):
        a, b = [[rng.randrange(3) for _ in range(82)] for _ in range(2)]
        assert plus(pack(a), pack(b)) == pack([(x + y) % 3 for x, y in zip(a, b)])
        assert twice(pack(a)) == pack([(2 * x) % 3 for x in a])
        checks += 2
    receipts, literal_checks, negative_certificates = [], 0, 0
    for seed, k in zip(range(31300, 31304), (0, 20, 62, 82)):
        rng = random.Random(seed)
        deck = list(range(83))
        rng.shuffle(deck)
        endpoints = [82] if k == 0 else [0] if k == 82 else [0, 82]
        rest = [r for r in range(83) if r != k and r not in endpoints]
        book = dict(zip(ALPHABET, endpoints + rng.sample(rest, len(ALPHABET) - len(endpoints))))
        opening = ''.join(rng.choice(ALPHABET) for _ in range(24))
        specs, texts = [], []
        for name, length, next_ch in zip(NAMES, LENGTHS, 'XYZ'):
            text = opening + next_ch + ''.join(rng.choice(ALPHABET) for _ in range(length - 25))
            cipher, ranks, post = module.encrypt(text, deck, k, book)
            labels, forms = module.rank_forms(cipher)
            signs = [1 if post.index(c) > k else -1 for c in labels]
            assert labels == [c for c in range(83) if c != cipher[0]]
            for rank, form in zip(ranks, forms):
                if form is not None:
                    assert sum(a * b for a, b in zip(form, signs)) == 2 * (rank - k)
                    literal_checks += 1
            specs.append((name, text, forms))
            texts.append(text)
        result = necessary(specs)
        assert result['status'] == 'UNKNOWN', result
        wrong = [(name, 'A' * len(text), forms) for name, text, forms in specs]
        bad = necessary(wrong)
        assert bad['status'] == 'F3_ZERO_SIDE', bad
        negative_certificates += 1
        receipts.append({'public_seed': seed, 'depth': k, 'valid': result,
                         'wrong_all_A_certificate_coordinate': bad['certificate']['coordinate']})
    # Unit implication can be created by elimination, not only an input unit row.
    matrix = F3()
    for raw in ([1, 1] + [0] * 80, [1, 2] + [0] * 80):
        matrix.add(raw)
    assert matrix.certificate is not None
    checks += literal_checks + 4 * 2 + 1
    return {'status': 'PASS', 'assertions': checks, 'literal_rank_checks': literal_checks,
            'public_valid_keys': receipts, 'negative_certificates_verified': negative_certificates + 1,
            'recovered_keys': 0, 'blind_gate_credit': 0,
            'normalization_toy': toy, 'catalog_toy_unique_triples': 6,
            'catalog_toy_occurrence_triples': 12}


def actual(out):
    if out.exists():
        raise RuntimeError('Use a fresh output path; never overwrite a result.')
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    started = time.monotonic()
    source_bytes = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source_bytes)
    module = dependency()
    inputs, data = [], {}
    for path, expected in PINS.items():
        raw = (ROOT / path).read_bytes()
        assert sha(raw) == expected, path
        data[path] = raw
        inputs.append({'path': path, 'bytes': len(raw), 'SHA256': expected})
    save(out / 'INPUTS.json', inputs)
    save(out / 'CONTROLS.json', controls())
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'cap_seconds': LIMIT,
                                      'source_SHA256': sha(source_bytes), 'no_key_search': True})
    canonical = json.loads(data['data/derived/messages.json'])['messages']
    cipher = {n: canonical[n]['values'][1:] for n in NAMES}
    assert tuple(map(len, cipher.values())) == LENGTHS
    assert all(module.lcp(cipher[a], cipher[b]) == 24 for a, b in itertools.combinations(NAMES, 2))
    forms = {n: module.rank_forms(cipher[n])[1] for n in NAMES}
    save(generated / 'INTEGER_RANK_FORMS.json', forms)
    normalized = normalize(data[SOURCE])
    normalization_pins = {key: {'length': len(text), 'utf8_SHA256': sha(text.encode())}
                          for key, text in normalized.items()}
    save(out / 'NORMALIZATIONS.json', normalization_pins)
    counts, summaries, proof_id = collections.Counter(), {}, 0
    trial = gzip.open(generated / 'TRIALS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    proofs = gzip.open(generated / 'CERTIFICATES.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    catalogs = gzip.open(generated / 'SOURCE_WINDOWS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    survivors = gzip.open(generated / 'SURVIVORS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    capped = False

    def evaluate(rows, kind):
        nonlocal proof_id
        result = necessary([(r['role'], r['text'], forms[r['role']]) for r in rows])
        status = result['status']
        brief = {k: v for k, v in result.items() if k not in ('certificate', 'equation_events', 'integer_form')}
        if status != 'UNKNOWN':
            proof_id += 1
            brief['proof_id'] = proof_id
            emit(proofs, {'proof_id': proof_id, 'candidate_ids': [r['id'] for r in rows], **result})
        else:
            emit(survivors, {'kind': kind, 'candidate_ids': [r['id'] for r in rows], **brief})
        emit(trial, {'kind': kind, 'candidate_ids': [r['id'] for r in rows], **brief})
        counts[kind + '_' + status] += 1
        return status

    try:
        for variant, text in normalized.items():
            groups, origins = catalog(text, variant)
            total = sum(triples_count(g['roles']) for g in groups)
            total_occurrences = sum(triples_count(g['roles'], lambda r: len(r['starts_zero_based'])) for g in groups)
            singles = [r for g in groups for rs in g['roles'] for r in rs]
            for row in singles:
                emit(catalogs, {'variant': variant, **row})
            meta = {'prefix_groups': len(groups), 'single_unique_role_windows': len(singles),
                    'single_occurrences': origins, 'total_unique_plaintext_triples': total,
                    'total_source_occurrence_triples': total_occurrences,
                    'single_visited': 0, 'triple_visited': 0}
            summaries[variant] = meta
            single_status = {}
            for row in singles:
                if time.monotonic() - started > LIMIT:
                    capped = True
                    break
                single_status[row['id']] = evaluate([row], 'single_' + variant)
                meta['single_visited'] += 1
            if capped:
                meta['single_unvisited'] = len(singles) - meta['single_visited']
                meta['triple_unvisited_upper_bound'] = total
                break
            remaining = 0
            for group in groups:
                filtered = [[r for r in rs if single_status[r['id']] == 'UNKNOWN'] for rs in group['roles']]
                remaining += triples_count(filtered)
            meta['triples_after_single_constraints'] = remaining
            meta['triples_rejected_by_single_constraints'] = total - remaining
            for group in groups:
                filtered = [[r for r in rs if single_status[r['id']] == 'UNKNOWN'] for rs in group['roles']]
                for rows in itertools.product(*filtered):
                    if len({r['text'][24] for r in rows}) != 3:
                        continue
                    if time.monotonic() - started > LIMIT:
                        capped = True
                        break
                    evaluate(rows, 'triple_' + variant)
                    meta['triple_visited'] += 1
                if capped:
                    break
            meta['single_unvisited'] = 0
            meta['triple_unvisited'] = remaining - meta['triple_visited']
            print(json.dumps({'variant': variant, **meta, 'elapsed': time.monotonic() - started}), flush=True)
            if capped:
                break
    finally:
        for stream in (trial, proofs, catalogs, survivors):
            stream.close()
    status = 'CAPPED_UNKNOWN' if capped else 'UNKNOWN' if any(counts['triple_' + v + '_UNKNOWN'] for v in normalized) else 'NOTHING'
    result = {'status': status, 'is_SIGNAL': False, 'time': now(),
              'elapsed_seconds': time.monotonic() - started, 'cap_seconds': LIMIT,
              'source': SOURCE, 'normalizations': normalization_pins, 'counts': dict(counts),
              'variants': summaries, 'certificates_independently_multiplied': proof_id,
              'complete_keys': 0, 'actual_reencryptions': 0, 'newly_decoded_characters': 0,
              'side_assignments_searched': 0, 'first_order_entries_filled': 0,
              'scope': 'Necessary E1/W1/E2 test of full PG7000 contiguous windows under L/S normalization, '
                       'common-reset injective fixed-insertion rank key; c0metadata/c1text/headercarry.',
              'limits': 'F3 or integer-form contradictions reject exact source/model combinations only. '
                        'Survivors omit sign feasibility, integer ranks/injectivity and first-occurrence order. '
                        'No decoder, no arbitrary-deck family exclusion or fresh holdout.'}
    save(out / 'RESULT.json', result)
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
                'bytes': len(source_bytes), 'SHA256': sha(source_bytes)},
        'dependency': {'path': DEP, 'SHA256': PINS[DEP]},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size,
                       'SHA256': sha(p.read_bytes())} for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; pinned screen30 integer-row helper',
        'regeneration': 'python scripts/tier1_kalevala_insertion_source.py actual --out results/tier1_kalevala_insertion_source_20261015/generated/reproduction',
        'note': 'Fresh output path. SOURCE_WINDOWS records normalized offsets and supplied text, not recovered text. '
                'Generated files ignored; gzip timestamps may vary. Capped survivors/unvisited remain UNKNOWN.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), indent=2))
    else:
        actual(args.out)
