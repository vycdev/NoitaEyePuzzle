#!/usr/bin/env python3
"""Tier1 screen25: swap-top, with a keyword gather only after SPACE.

No old modules imported. `controls` reads no scientific corpus; `actual` first
reruns those public implementation checks, then reads only the pinned allowlist.
This is deterministic complete finite-key enumeration, not a fitted-key solver.
"""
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
DEFAULT_OUT = ROOT / 'results/tier1_space_triggered_cribs_20261015'
SOURCE = 'results/grimm_small_cribs_20261012/'
PINS = {
    SOURCE + 'COMPACT_PREFIXES.json': '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
    SOURCE + 'ALPHABETS.json': 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08',
    SOURCE + 'RESULT.json': '50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e',
    SOURCE + 'INPUTS.json': '731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2',
    SOURCE + 'MANIFEST.json': '7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2',
    'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
}
ALPHABETS = {
    'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
    'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
    'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
    'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?',
}
WORDS = ('LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
         'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI')
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3',
         'east4', 'west4', 'east5')
GROUPS = {'G24': ('east1', 'west1', 'east2'),
          'G20': ('east4', 'west4', 'east5')}
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def q_for(word):
    assert word == unicodedata.normalize('NFC', word.upper())
    return [0] + sorted(range(1, N), key=lambda i: (ord(word[(i - 1) % len(word)]), i))


def initial(rho):
    return [(i + rho) % N for i in range(N)]


def advance(deck, j, is_space, q):
    deck[0], deck[j] = deck[j], deck[0]
    return [deck[i] for i in q] if is_space else deck


def encrypt(text, alphabet, v, rho, q):
    deck, result = initial(rho), []
    for ch in text:
        j = (alphabet.index(ch) + v) % N
        result.append(deck[j])
        deck = advance(deck, j, ch == ' ', q)
    return result


def independent_encrypt(text, alphabet, v, rho, q):
    """Card->position state and inverse scatter, independent of list gather."""
    positions = {card: (card - rho) % N for card in range(N)}
    q_inverse = {old: new for new, old in enumerate(q)}
    out = []
    for ch in text:
        cut = (alphabet.index(ch) + v) % N
        emitted = next(card for card, pos in positions.items() if pos == cut)
        out.append(emitted)
        for card, pos in list(positions.items()):
            pos = cut if pos == 0 else 0 if pos == cut else pos
            positions[card] = q_inverse[pos] if ch == ' ' else pos
    return out


def decode(cipher, alphabet, v, rho, q):
    deck, chars = initial(rho), []
    for index, card in enumerate(cipher):
        j = deck.index(card)
        rank = (j - v) % N
        if rank >= len(alphabet):
            return ''.join(chars), {'text_index': index, 'canonical_index': index + 1,
                                    'card': card, 'rank': rank}
        ch = alphabet[rank]
        chars.append(ch)
        deck = advance(deck, j, ch == ' ', q)
    return ''.join(chars), None


def possible_rhos(crib, alphabet, cipher):
    """Exact two-event filter; leading SPACE deliberately takes all83."""
    if len(crib) < 2 or crib[0] == ' ':
        return list(range(N)), 'LEADING_SPACE_OR_SHORT'
    p0, p1 = alphabet.index(crib[0]), alphabet.index(crib[1])
    c1, c2 = cipher[:2]
    if p0 == p1:
        return [c2], 'REPEATED_FIRST_LETTER'
    if (c2 - c1) % N != (p1 - p0) % N:
        return [], 'FIRST_DIFFERENCE_CONTRADICTION'
    # With distinct ciphertext events rho=c2 would force the second cut0.
    return [rho for rho in range(N) if rho != c2], 'DISTINCT_FIRST_LETTERS'


def crib_check(crib, alphabet, v, rho, q, cipher):
    predicted = encrypt(crib, alphabet, v, rho, q)
    return next((i for i, (a, b) in enumerate(zip(predicted, cipher)) if a != b), None)


def controls():
    checks = 0

    def check(value):
        nonlocal checks
        assert value
        checks += 1

    fixtures = [
        ('EN27', 'LUMIKKI', 37, 12, 'HELLO TRAVELLER THE EYES REMEMBER THE SECRET'),
        ('FI30', 'KOLMISILM\u00c4', 41, 70, 'AA ESIIN TULEE V\u00c4IN\u00c4M\u00d6INEN JA SAMPO'),
        ('EN31', 'SAMPO', 39, 0, ' THE EYES ARE OPEN, THE WORDS RETURN!'),
        ('FI34', 'V\u00c4IN\u00c4M\u00d6INEN', 43, 82, 'KOLME SILM\u00c4\u00c4. YKSI SALAISUUS? SAMPO!'),
    ]
    receipts = []
    for aid, word, v, rho, text in fixtures:
        alphabet, q = ALPHABETS[aid], q_for(word)
        check(sorted(q) == list(range(N)) and q[0] == 0)
        cipher = encrypt(text, alphabet, v, rho, q)
        check(cipher == independent_encrypt(text, alphabet, v, rho, q))
        plain, stop = decode(cipher, alphabet, v, rho, q)
        check((plain, stop) == (text, None))
        crib = text[:20]
        rhos, branch = possible_rhos(crib, alphabet, cipher)
        check(rho in rhos)
        keys = [(r, (cipher[0] - r - alphabet.index(crib[0])) % N) for r in rhos]
        fits = [(r, vv) for r, vv in keys
                if crib_check(crib, alphabet, vv, r, q, cipher) is None]
        check((rho, v) in fits)
        # Decode carries the first15 events into body; independent encrypt agrees.
        check(encrypt(plain, alphabet, v, rho, q)[15:] == cipher[15:])
        receipts.append({'alphabet': aid, 'keyword': word, 'v': v, 'rho': rho,
                         'text': text, 'ciphertext': cipher, 'crib': crib,
                         'first_pair_branch': branch, 'matching_complete_keys': fits})
    # Exhaust the two-event formulas on distinct c1/c2; no literal Q assumption
    # enters when the first letter is not SPACE.
    for p0, p1 in ((0, 1), (7, 4), (0, 0), (8, 8), (25, 26)):
        alphabet, q = ALPHABETS['EN27'], q_for('NOITA')
        text = alphabet[p0] + alphabet[p1]
        for rho in range(N):
            for v in (0, 1, 40, 82):
                cipher = encrypt(text, alphabet, v, rho, q)
                if cipher[0] == cipher[1]:
                    continue
                rhos, _ = possible_rhos(text, alphabet, cipher)
                brute = [r for r in range(N)
                         if encrypt(text, alphabet, (cipher[0] - r - p0) % N, r, q) == cipher]
                check(rhos == brute)
    # Cut0 is legal for the model: first, unused symbol, and repeated-output case.
    a, q = ALPHABETS['EN27'], q_for('LOUHI')
    check(encrypt('AB', a, 0, 7, q)[0] == 7)
    check(encrypt('BA', a, 0, 7, q)[0] == encrypt('BA', a, 0, 7, q)[1])
    check(encrypt('BC', a, 0, 7, q)[0] != encrypt('BC', a, 0, 7, q)[1])
    # Deliberately invalid rank stops, preserves its position, never reduces modN.
    text, stop = decode([42, 82], a, 42, 0, q)
    check(text == 'A' and stop['text_index'] == 1 and stop['rank'] == 40)
    check(unicodedata.normalize('NFC', 'A\u0308') == '\u00c4')
    return {'status': 'PASS', 'time': now(), 'assertions': checks,
            'public_fixtures': receipts,
            'scope': 'public implementation controls, not blind fitted-key recovery'}


def read_pinned(relative):
    raw = (ROOT / relative).read_bytes()
    assert sha(raw) == PINS[relative], relative
    return json.loads(raw), {'path': relative, 'size': len(raw), 'SHA256': sha(raw)}


def actual(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Use a fresh output path; no silent rerun'
    control_result = controls()  # Before any scientific input access.
    save(out / 'CONTROLS.json', control_result)
    inputs, pins = {}, []
    for rel in PINS:
        data, pin = read_pinned(rel)
        inputs[rel], pins = data, pins + [pin]
    packet = inputs[SOURCE + 'COMPACT_PREFIXES.json']
    inventories = inputs[SOURCE + 'ALPHABETS.json']['inventories']
    assert {r['id']: r['characters'] for r in inventories} == ALPHABETS
    cribs = packet['hypotheses']
    assert len(cribs) == 312
    for row in cribs:
        text = row['text']
        assert text and text == unicodedata.normalize('NFC', text)
        assert row['length'] == len(text) and row['UTF8_sha256'] == sha(text.encode())
        assert tuple(row['members']) == GROUPS[row['group']]
        assert set(row['eligible_inventory_ids']) == {
            aid for aid, alphabet in ALPHABETS.items() if all(ch in alphabet for ch in text)}
    messages = inputs['data/derived/messages.json']['messages']
    cipher = {name: messages[name]['values'][1:] for name in NAMES}
    assert tuple(len(messages[n]['values']) for n in NAMES) == LENGTHS
    assert all(type(c) is int and 0 <= c < N for seq in cipher.values() for c in seq)
    assert all(a != b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
    for group, members in GROUPS.items():
        length = 24 if group == 'G24' else 20
        assert len({tuple(cipher[m][:length]) for m in members}) == 1
    generated = out / 'generated'
    generated.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'INPUTS.json', pins)
    save(out / 'KEYS.json', {word: q_for(word) for word in WORDS})
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(source)})
    began = time.monotonic()
    counts, branches, conflict_at = collections.Counter(), collections.Counter(), collections.Counter()
    candidate_fits = collections.defaultdict(list)
    with gzip.open(generated / 'TRIALS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for row in cribs:
            text, members = row['text'], row['members']
            for aid, alphabet in ALPHABETS.items():
                eligible = aid in row['eligible_inventory_ids']
                for word in WORDS:
                    counts['nominal_keyword_inventory_crib_tuples'] += 1
                    trial = {'crib': row['id'], 'group': row['group'], 'alphabet': aid, 'keyword': word}
                    if not eligible:
                        counts['unsupported_tuples'] += 1
                        trial['status'] = 'UNSUPPORTED'
                    else:
                        counts['eligible_tuples'] += 1
                        q = q_for(word)
                        rhos, branch = possible_rhos(text, alphabet, cipher[members[0]])
                        branches[branch] += 1
                        counts['rho_branches_precluded_by_first_pair'] += N - len(rhos)
                        fits = []
                        for rho in rhos:
                            v = (cipher[members[0]][0] - rho - alphabet.index(text[0])) % N
                            counts['complete_keys_checked'] += 1
                            member_mismatches = []
                            for member in members:
                                mismatch = crib_check(text, alphabet, v, rho, q, cipher[member])
                                member_mismatches.append(mismatch)
                                counts['shared_member_checks'] += 1
                            if all(value is None for value in member_mismatches):
                                fits.append({'rho': rho, 'v': v})
                                candidate_fits[(aid, word, rho, v)].append(row['id'])
                            else:
                                conflict_at[str(min(i for i in member_mismatches if i is not None) + 1)] += 1
                        trial.update({'first_pair_branch': branch, 'keys_checked': len(rhos), 'fits': fits,
                                      'status': 'COMPLETE_CRIB_FIT' if fits else 'CONTRADICTION'})
                        counts['surviving_tuples' if fits else 'contradicted_tuples'] += 1
                    stream.write(json.dumps(trial, ensure_ascii=False) + '\n')
    rows_by_id = {r['id']: r for r in cribs}
    readings, candidate_records = [], []
    with gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for key_id, ((aid, word, rho, v), fit_ids) in enumerate(sorted(candidate_fits.items()), 1):
            q, alphabet = q_for(word), ALPHABETS[aid]
            candidate_records.append({'id': key_id, 'alphabet': aid, 'keyword': word,
                                      'rho': rho, 'v': v, 'crib_ids': fit_ids})
            known = {name: 0 for name in NAMES}
            for cid in fit_ids:
                row = rows_by_id[cid]
                for member in row['members']:
                    known[member] = max(known[member], len(row['text']))
            for name in NAMES:
                plain, stop = decode(cipher[name], alphabet, v, rho, q)
                reencoded = encrypt(plain, alphabet, v, rho, q)
                assert reencoded == cipher[name][:len(plain)]
                counts['decoded_message_attempts'] += 1
                counts['ordinary_prefix_reencryptions'] += 1
                if stop is None:
                    counts['complete_message_reencryptions'] += 1
                    assert reencoded[15:] == cipher[name][15:]
                    counts['complete_body_reencryptions'] += 1
                output = {'key_id': key_id, 'message': name, 'text': plain, 'stop': stop,
                          'known_crib_length': known[name], 'uncribbed': plain[known[name]:]}
                stream.write(json.dumps(output, ensure_ascii=False) + '\n')
                if output['uncribbed']:
                    readings.append(output)
    save(out / 'CANDIDATES.json', candidate_records)
    save(out / 'READING_PACKET.json', readings)
    result = {'status': 'NOTHING' if not candidate_records else 'NEEDS_HUMAN_READING',
              'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'model': 'ordered rotated D0; j=p+v; emit/swap-top; keyword gather only after SPACE',
              'frame': 'c0 metadata; c1 first text; header15 text/carry; same K,A,rho,v across nine',
              'source_prefixes': len(cribs), 'source_origins': sum(len(r['origins']) for r in cribs),
              'counts': dict(counts), 'first_pair_branches': dict(branches),
              'first_mismatch_text_position': dict(conflict_at),
              'surviving_complete_keys': len(candidate_records), 'reading_items': len(readings),
              'reading_characters': sum(len(r['uncribbed']) for r in readings),
              'limitations': 'Only8 Q, fixed four inventories and312 cribs, ordered initial rotation, '
                             'common reset and plaintext header. No general deck/XGAK exclusion.'}
    save(out / 'RESULT.json', result)
    source_rel = Path(__file__).resolve().relative_to(ROOT).as_posix()
    save(out / 'MANIFEST.json', {
        'time': now(), 'source': {'path': source_rel, 'size': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'size': p.stat().st_size,
                       'SHA256': sha(p.read_bytes())} for p in sorted(out.rglob('*')) if p.is_file()],
        'regeneration': f'python {source_rel} actual --out results/tier1_space_triggered_cribs_20261015/generated/reproduction',
        'dependencies': 'Python3.12 standard library; exact input pins in INPUTS.json',
        'note': 'Generated streams and identical source snapshot ignored; use fresh output path. '
                'gzip timestamp may vary; decoded JSONL content is deterministic.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), ensure_ascii=True, indent=2))
    else:
        actual(args.out)
