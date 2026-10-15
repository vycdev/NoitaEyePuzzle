#!/usr/bin/env python3
"""Tier1 screen26: small-alphabet prefix reversal, complete crib-derived keys."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import time
import unicodedata

N = 83
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_prefix_reversal_small_20261015'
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


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def initial(rho):
    return [(i + rho) % N for i in range(N)]


def encrypt(text, alphabet, rho, v):
    deck, result = initial(rho), []
    for ch in text:
        j = (alphabet.index(ch) + v) % N
        result.append(deck[j])
        deck[:j + 1] = reversed(deck[:j + 1])
    return result


def independent_encrypt(text, alphabet, rho, v):
    positions, out = {card: (card - rho) % N for card in range(N)}, []
    for ch in text:
        j = (alphabet.index(ch) + v) % N
        out.append(next(c for c, p in positions.items() if p == j))
        positions = {c: j - p if p <= j else p for c, p in positions.items()}
    return out


def decode(cipher, alphabet, rho, v):
    deck, chars = initial(rho), []
    for index, card in enumerate(cipher):
        j = deck.index(card)
        p = (j - v) % N
        if p >= len(alphabet):
            return ''.join(chars), {'text_index': index, 'canonical_index': index + 1,
                                    'card': card, 'rank': p}
        chars.append(alphabet[p])
        deck[:j + 1] = reversed(deck[:j + 1])
    return ''.join(chars), None


def derive(crib, alphabet, cipher):
    assert crib
    p0 = alphabet.index(crib[0])
    if len(crib) == 1:
        return [(rho, (cipher[0] - rho - p0) % N) for rho in range(N)]
    p1, c1, c2 = alphabet.index(crib[1]), *cipher[:2]
    candidates = set()
    v = (c1 - c2 - p1) % N
    if (p1 + v) % N <= (p0 + v) % N:
        candidates.add(((c1 - p0 - v) % N, v))
    if (c2 - c1) % N == (p1 - p0) % N:
        for v in range(N):
            if (p1 + v) % N > (p0 + v) % N:
                candidates.add(((c1 - p0 - v) % N, v))
    return sorted(candidates)


def controls():
    assertions = 0

    def check(condition):
        nonlocal assertions
        assert condition
        assertions += 1

    fixtures = [('EN27', 12, 37, 'HELLO TRAVELLER THE EYES REMEMBER THE SECRET'),
                ('FI30', 70, 41, 'AA ESIIN TULEE V\u00c4IN\u00c4M\u00d6INEN JA SAMPO'),
                ('EN31', 0, 39, ' THE EYES ARE OPEN, THE WORDS RETURN!'),
                ('FI34', 82, 43, 'KOLME SILM\u00c4\u00c4. YKSI SALAISUUS? SAMPO!')]
    receipt = []
    for aid, rho, v, text in fixtures:
        a = ALPHABETS[aid]
        cipher = encrypt(text, a, rho, v)
        check(cipher == independent_encrypt(text, a, rho, v))
        check(decode(cipher, a, rho, v) == (text, None))
        crib = text[:20]
        keys = derive(crib, a, cipher)
        check((rho, v) in keys)
        fits = [key for key in keys if encrypt(crib, a, *key) == cipher[:len(crib)]]
        check((rho, v) in fits)
        check(encrypt(text, a, rho, v)[15:] == cipher[15:])
        receipt.append({'alphabet': aid, 'rho': rho, 'v': v, 'text': text,
                        'crib': crib, 'cipher': cipher, 'matching_keys': fits})
    # Both analytic branches, wrapping, repeated letters and zero cuts.
    a = ALPHABETS['EN27']
    for p0, p1 in ((0, 1), (25, 0), (0, 0), (26, 19), (7, 4)):
        text = a[p0] + a[p1]
        for rho in (0, 1, 40, 82):
            for v in range(N):
                cipher = independent_encrypt(text, a, rho, v)
                brute = [(r, vv) for vv in range(N)
                         for r in [(cipher[0] - p0 - vv) % N]
                         if encrypt(text, a, r, vv) == cipher]
                check(derive(text, a, cipher) == sorted(brute))
    for v in range(N):
        deck = initial(11)
        j = (a.index('H') + v) % N
        for _ in range(2):
            deck[:j + 1] = reversed(deck[:j + 1])
        check(deck == initial(11))
        c = encrypt('HHH', a, 11, v)
        check(c[0] == c[2])
    check(encrypt('AB', a, 0, 0)[0] == 0)  # First cut0 is allowed.
    text, stop = decode([42, 82], a, 0, 42)
    check(text == 'A' and stop['rank'] == 40 and stop['text_index'] == 1)
    check(unicodedata.normalize('NFC', 'A\u0308') == '\u00c4')
    return {'status': 'PASS', 'time': now(), 'assertions': assertions,
            'fixtures': receipt, 'scope': 'public implementation checks, no blind fitted-key gate credit'}


def actual(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / 'ACTUAL_STARTED.json').exists()
    save(out / 'CONTROLS.json', controls())  # Before scientific data access.
    inputs, pins = {}, []
    for path, digest in PINS.items():
        raw = (ROOT / path).read_bytes()
        assert sha(raw) == digest, path
        inputs[path] = json.loads(raw)
        pins.append({'path': path, 'size': len(raw), 'SHA256': digest})
    assert {r['id']: r['characters'] for r in inputs[SOURCE + 'ALPHABETS.json']['inventories']} == ALPHABETS
    cribs = inputs[SOURCE + 'COMPACT_PREFIXES.json']['hypotheses']
    assert len(cribs) == 312
    for row in cribs:
        text = row['text']
        assert text and row['length'] == len(text)
        assert unicodedata.normalize('NFC', text) == text and sha(text.encode()) == row['UTF8_sha256']
        assert tuple(row['members']) == GROUPS[row['group']]
        assert set(row['eligible_inventory_ids']) == {
            aid for aid, a in ALPHABETS.items() if all(ch in a for ch in text)}
    messages = inputs['data/derived/messages.json']['messages']
    cipher = {name: messages[name]['values'][1:] for name in NAMES}
    assert tuple(len(messages[n]['values']) for n in NAMES) == (99, 103, 118, 102, 137, 124, 119, 120, 114)
    assert all(type(c) is int and 0 <= c < N for seq in cipher.values() for c in seq)
    assert all(x != y for seq in cipher.values() for x, y in zip(seq, seq[1:]))
    for group, members in GROUPS.items():
        length = 24 if group == 'G24' else 20
        assert len({tuple(cipher[m][:length]) for m in members}) == 1
    generated = out / 'generated'
    generated.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'INPUTS.json', pins)
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(source)})
    began, counts, mismatches = time.monotonic(), collections.Counter(), collections.Counter()
    fits = collections.defaultdict(list)
    with gzip.open(generated / 'TRIALS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for row in cribs:
            text, members = row['text'], row['members']
            for aid, a in ALPHABETS.items():
                trial = {'crib': row['id'], 'group': row['group'], 'alphabet': aid}
                counts['nominal_inventory_crib_pairs'] += 1
                if aid not in row['eligible_inventory_ids']:
                    counts['unsupported_pairs'] += 1
                    trial['status'] = 'UNSUPPORTED'
                else:
                    counts['eligible_pairs'] += 1
                    keys = derive(text, a, cipher[members[0]])
                    trial['derived_complete_keys'] = keys
                    counts['complete_keys_checked'] += len(keys)
                    matched = []
                    for rho, v in keys:
                        conflict = []
                        for member in members:
                            prediction = encrypt(text, a, rho, v)
                            bad = next((i for i, (x, y) in enumerate(zip(prediction, cipher[member])) if x != y), None)
                            counts['shared_member_checks'] += 1
                            conflict.append(bad)
                        if all(bad is None for bad in conflict):
                            matched.append((rho, v))
                            fits[(aid, rho, v)].append(row['id'])
                        else:
                            mismatches[str(min(b for b in conflict if b is not None) + 1)] += 1
                    trial['matched_keys'] = matched
                    trial['status'] = 'COMPLETE_CRIB_FIT' if matched else 'CONTRADICTION'
                    counts['surviving_pairs' if matched else 'contradicted_pairs'] += 1
                stream.write(json.dumps(trial, ensure_ascii=False) + '\n')
    lookup, candidates, readings = {r['id']: r for r in cribs}, [], []
    with gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for kid, ((aid, rho, v), ids) in enumerate(sorted(fits.items()), 1):
            a = ALPHABETS[aid]
            candidates.append({'id': kid, 'alphabet': aid, 'rho': rho, 'v': v, 'crib_ids': ids})
            known = {name: 0 for name in NAMES}
            for cid in ids:
                row = lookup[cid]
                for member in row['members']:
                    known[member] = max(known[member], len(row['text']))
            for name in NAMES:
                text, stop = decode(cipher[name], a, rho, v)
                check = encrypt(text, a, rho, v)
                assert check == cipher[name][:len(text)]
                counts['ordinary_prefix_reencryptions'] += 1
                if stop is None:
                    counts['complete_message_reencryptions'] += 1
                    assert check[15:] == cipher[name][15:]
                    counts['complete_body_reencryptions'] += 1
                result = {'key_id': kid, 'message': name, 'text': text, 'stop': stop,
                          'known_crib_length': known[name], 'uncribbed': text[known[name]:]}
                stream.write(json.dumps(result, ensure_ascii=False) + '\n')
                if result['uncribbed']:
                    readings.append(result)
    save(out / 'CANDIDATES.json', candidates)
    save(out / 'READING_PACKET.json', readings)
    result = {'status': 'NOTHING' if not candidates else 'NEEDS_HUMAN_READING',
              'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'model': 'D0[i]=i+rho; j=p+v mod83; emitD[j]; reverse0..j inclusive',
              'frame': 'c0 metadata; c1 text; header15 carries; common reset and same A/rho/v across nine',
              'source_prefixes': len(cribs), 'source_origins': sum(len(r['origins']) for r in cribs),
              'counts': dict(counts), 'first_mismatch_text_position': dict(mismatches),
              'surviving_complete_keys': len(candidates), 'reading_items': len(readings),
              'reading_characters': sum(len(r['uncribbed']) for r in readings),
              'limits': 'Fixed four inventories,312 cribs, ordered rotated initial deck and read rule; '
                        'other initial books/actions/framing not excluded. No general GAK claim.'}
    save(out / 'RESULT.json', result)
    source_path = Path(__file__).resolve().relative_to(ROOT).as_posix()
    save(out / 'MANIFEST.json', {'source': {'path': source_path, 'size': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'size': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library, exact INPUTS.json pins',
        'regeneration': f'python {source_path} actual --out results/tier1_prefix_reversal_small_20261015/generated/reproduction',
        'note': 'Fresh output path required; generated streams/snapshot ignored. gzip timestamps vary; decoded JSONL deterministic.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), ensure_ascii=True, indent=2))
    else:
        actual(args.out)
