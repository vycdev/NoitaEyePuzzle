#!/usr/bin/env python3
"""Screen27: exact per-letter affine-action constraints and conditional reading.

Public implementation controls precede all scientific input. Free action entries
are never assigned. This is linear crib propagation, not a fitted-key campaign.
"""
import argparse
import collections
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_letter_affine_logs_20261015'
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
EXP = [pow(2, k, 83) for k in range(82)]
LOG = {value: k for k, value in enumerate(EXP)}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


class Space:
    def __init__(self, equations, n, prime):
        self.n, self.prime, self.rows, self.consistent = n, prime, {}, True
        for coeff, value in equations:
            row = [x % prime for x in coeff] + [value % prime]
            for pivot in sorted(self.rows):
                factor = row[pivot]
                if factor:
                    old = self.rows[pivot]
                    row = [(x - factor * y) % prime for x, y in zip(row, old)]
            pivot = next((i for i in range(n) if row[i]), None)
            if pivot is None:
                if row[n]:
                    self.consistent = False
                    break
            else:
                inv = pow(row[pivot], -1, prime)
                self.rows[pivot] = [(x * inv) % prime for x in row]
        self.particular, self.nullspace = None, None
        if self.consistent:
            self.particular = self.backsolve(None)
            self.nullspace = [self.backsolve(free) for free in range(n) if free not in self.rows]

    def backsolve(self, free):
        x = [0] * self.n
        if free is not None:
            x[free] = 1
        for pivot in sorted(self.rows, reverse=True):
            row = self.rows[pivot]
            rhs = row[self.n] if free is None else 0
            x[pivot] = (rhs - sum(row[j] * x[j] for j in range(pivot + 1, self.n))) % self.prime
        return x

    def fixed(self, coeff):
        work, value, p = [x % self.prime for x in coeff], 0, self.prime
        for pivot in sorted(self.rows):
            factor = work[pivot]
            if factor:
                row = self.rows[pivot]
                work = [(x - factor * y) % p for x, y in zip(work, row[:self.n])]
                value = (value + factor * row[self.n]) % p
        return None if any(work) else value

    def export(self):
        return {'prime': self.prime, 'consistent': self.consistent,
                'rank': len(self.rows), 'particular': self.particular,
                'nullspace': self.nullspace}


def fixed82(spaces, coeff):
    x2, x41 = (space.fixed(coeff) for space in spaces)
    if x2 is None or x41 is None:
        return None
    return (x41 + 41 * ((x2 - x41) % 2)) % 82


def unit(n, i):
    coeff = [0] * n
    coeff[i] = 1
    return coeff


def equations_for(text, cipher, letters):
    u, index = len(letters), {ch: i for i, ch in enumerate(letters)}
    counts, equations = [0] * u, []
    counts[index[text[0]]] = 1
    for t, ch in enumerate(text[1:], 1):
        delta = (cipher[t] - cipher[t - 1]) % 83
        assert delta
        coeff = counts + [0] * u
        coeff[u + index[ch]] = 1
        equations.append((coeff, LOG[delta]))
        counts[index[ch]] += 1
    return equations


def system(specs):
    letters = ''.join(sorted(set(''.join(text for text, _ in specs))))
    u = len(letters)
    equations = [row for text, cipher in specs for row in equations_for(text, cipher, letters)]
    spaces = [Space(equations, 2 * u, p) for p in (2, 41)]
    result = {'letters': letters, 'equations': len(equations),
              'unique_equations': len({(tuple(c), y) for c, y in equations}),
              'ranks': [len(s.rows) for s in spaces], 'status': 'UNDERIDENTIFIED'}
    if not all(s.consistent for s in spaces):
        result['status'] = 'LINEAR_CONTRADICTION'
        return result, spaces
    for p, q in itertools.combinations(range(u), 2):
        coeff = [0] * (2 * u)
        coeff[u + p], coeff[u + q] = 1, -1
        if fixed82(spaces, coeff) == 0:
            result.update(status='FORCED_B_COLLISION', collision=[letters[p], letters[q]])
            return result, spaces
    result['identified_actions'] = {}
    for i, ch in enumerate(letters):
        av = fixed82(spaces, unit(2 * u, i))
        bv = fixed82(spaces, unit(2 * u, u + i))
        if av is not None and bv is not None:
            result['identified_actions'][ch] = [EXP[av], EXP[bv]]
    if len(result['identified_actions']) == u:
        result['status'] = 'IDENTIFIED_ACTIVE_ACTIONS'
    return result, spaces


def scalar_encrypt(text, actions, rho):
    alpha, beta, result = 1, rho, []
    for ch in text:
        a, b = actions[ch]
        alpha, beta = alpha * a % 83, (beta + alpha * b) % 83
        result.append(beta)
    return result


def literal_encrypt(text, actions, rho):
    deck, result = [(i + rho) % 83 for i in range(83)], []
    for ch in text:
        a, b = actions[ch]
        deck = [deck[(a * i + b) % 83] for i in range(83)]
        result.append(deck[0])
    return result


def forced_decode(cipher, letters, spaces, first_letter, first_card):
    u, index = len(letters), {ch: i for i, ch in enumerate(letters)}
    counts, text = [0] * u, []
    rho = None
    bfirst = fixed82(spaces, unit(2 * u, u + index[first_letter]))
    if bfirst is not None:
        rho = (first_card - EXP[bfirst]) % 83
    if cipher[0] == first_card:
        ch = first_letter
    elif rho is not None and (cipher[0] - rho) % 83:
        z = LOG[(cipher[0] - rho) % 83]
        matches = [ch for i, ch in enumerate(letters)
                   if fixed82(spaces, unit(2 * u, u + i)) == z]
        if len(matches) != 1:
            return '', 'UNFORCED_INITIAL', rho
        ch = matches[0]
    else:
        return '', 'UNFORCED_INITIAL', rho
    text.append(ch)
    counts[index[ch]] += 1
    for t in range(1, len(cipher)):
        delta = (cipher[t] - cipher[t - 1]) % 83
        if not delta:
            return ''.join(text), 'ZERO_GAP', rho
        z, matches = LOG[delta], []
        for i, ch in enumerate(letters):
            coeff = counts + [0] * u
            coeff[u + i] = 1
            if fixed82(spaces, coeff) == z:
                matches.append(ch)
        if not matches:
            return ''.join(text), 'UNFORCED', rho
        if len(matches) > 1:
            return ''.join(text), 'INJECTIVITY_CONTRADICTION', rho
        text.append(matches[0])
        counts[index[matches[0]]] += 1
    return ''.join(text), 'COMPLETE_CONDITIONAL', rho


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def controls():
    assertions, fixtures = 0, []

    def check(condition):
        nonlocal assertions
        assert condition
        assertions += 1

    check(len(LOG) == 82 and set(LOG) == set(range(1, 83)))
    for seed, (aid, alphabet) in enumerate(ALPHABETS.items(), 1):
        actions = {ch: [EXP[(i * i + seed) % 82], EXP[(3 * i + seed) % 82]]
                   for i, ch in enumerate(alphabet)}
        rho = (seed * 19) % 83
        crib = alphabet[0] * 3 + ''.join(ch * 2 for ch in alphabet[1:])
        tail = 'THE EYES ARE OPEN' if aid.startswith('EN') else 'KOLME SILM\u00c4\u00c4 JA SAMPO'
        full = crib + tail
        cipher = scalar_encrypt(full, actions, rho)
        check(cipher == literal_encrypt(full, actions, rho))
        result, spaces = system([(crib, cipher)])
        check(result['status'] == 'IDENTIFIED_ACTIVE_ACTIONS')
        check(result['ranks'] == [2 * len(alphabet)] * 2)
        check(result['identified_actions'] == actions)
        decoded, status, recovered_rho = forced_decode(cipher, result['letters'], spaces, crib[0], cipher[0])
        check(decoded == full and status == 'COMPLETE_CONDITIONAL' and recovered_rho == rho)
        check(scalar_encrypt(decoded, result['identified_actions'], recovered_rho) == cipher)
        for s in spaces:
            for coeff, value in equations_for(crib, cipher, result['letters']):
                check(sum(x * y for x, y in zip(coeff, s.particular)) % s.prime == value % s.prime)
        fixtures.append({'alphabet': aid, 'rho': rho, 'actions': actions, 'crib': crib,
                         'tail': tail, 'ciphertext': cipher, 'ranks': result['ranks'],
                         'status': 'EXACT_ACTIONS_RHO_AND_FULL_TEXT'})
    # Free unused letters stay free; no complete-key claim for a short crib.
    actions = {'A': [7, 1], 'B': [11, 2], 'C': [13, 3]}
    crib, full = 'AAABB', 'AAABBABAABBCAB'
    cipher = literal_encrypt(full, actions, 17)
    result, spaces = system([(crib, cipher)])
    text, status, rho = forced_decode(cipher, result['letters'], spaces, 'A', cipher[0])
    check(text == 'AAABBABAABB' and status == 'UNFORCED' and rho == 17)
    check('C' not in result['identified_actions'])
    # A free linear functional is never declared fixed; CRT uses both fields.
    spaces = [Space([([1, 1], 1)], 2, p) for p in (2, 41)]
    check(fixed82(spaces, [1, 1]) == 1 and fixed82(spaces, [1, 0]) is None)
    for s in spaces:
        check(s.nullspace and all(sum(c * x for c, x in zip([1, 1], n)) % s.prime == 0 for n in s.nullspace))
    check(not Space([([1], 0), ([1], 1)], 1, 2).consistent)
    check(Space([([2], 1)], 1, 41).consistent and not Space([([2], 1)], 1, 2).consistent)
    collision_actions = {'A': [7, 3], 'B': [11, 3]}
    c = literal_encrypt('AAABB', collision_actions, 0)
    check(system([('AAABB', c)])[0]['status'] == 'FORCED_B_COLLISION')
    check(unicodedata.normalize('NFC', 'A\u0308') == '\u00c4')
    return {'status': 'PASS', 'time': now(), 'assertions': assertions, 'public_fixtures': fixtures,
            'scope': 'long public algebra controls, no blind fitted-key gate credit; free-action stop checked'}


def actual(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Fresh output path required'
    save(out / 'CONTROLS.json', controls())  # All controls before scientific access.
    inputs, pins = {}, []
    for relative, digest in PINS.items():
        raw = (ROOT / relative).read_bytes()
        assert sha(raw) == digest, relative
        inputs[relative] = json.loads(raw)
        pins.append({'path': relative, 'size': len(raw), 'SHA256': digest})
    assert {r['id']: r['characters'] for r in inputs[SOURCE + 'ALPHABETS.json']['inventories']} == ALPHABETS
    cribs = inputs[SOURCE + 'COMPACT_PREFIXES.json']['hypotheses']
    assert len(cribs) == 312
    for row in cribs:
        text = row['text']
        assert text and len(text) == row['length'] and sha(text.encode()) == row['UTF8_sha256']
        assert unicodedata.normalize('NFC', text) == text
        assert tuple(row['members']) == GROUPS[row['group']]
        assert set(row['eligible_inventory_ids']) == {
            aid for aid, a in ALPHABETS.items() if all(ch in a for ch in text)}
    messages = inputs['data/derived/messages.json']['messages']
    cipher = {name: messages[name]['values'][1:] for name in NAMES}
    assert tuple(len(messages[n]['values']) for n in NAMES) == (99, 103, 118, 102, 137, 124, 119, 120, 114)
    assert all(type(c) is int and 0 <= c < 83 for seq in cipher.values() for c in seq)
    assert all(x != y for seq in cipher.values() for x, y in zip(seq, seq[1:]))
    for group, members in GROUPS.items():
        length = 24 if group == 'G24' else 20
        assert len({tuple(cipher[m][:length]) for m in members}) == 1
    assert cipher['east1'][0] == cipher['east4'][0]
    generated = out / 'generated'
    generated.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'INPUTS.json', pins)
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(source), 'actual_seconds_cap': 240})
    counts, single, readings, text_origins = collections.Counter(), {}, [], collections.defaultdict(list)
    began = time.monotonic()
    capped = False
    trial_stream = gzip.open(generated / 'TRIALS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    output_stream = gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')
    system_stream = gzip.open(generated / 'SYSTEMS.jsonl.gz', 'wt', encoding='utf-8', newline='\n')

    def emit(stream, obj):
        stream.write(json.dumps(obj, ensure_ascii=False) + '\n')

    def evaluate(case_id, rows, eligible):
        specs = [(row['text'], cipher[row['members'][0]]) for row in rows]
        result, spaces = system(specs)
        record = {'id': case_id, 'cribs': [r['id'] for r in rows], 'inventories': sorted(eligible), **result}
        counts['systems_solved'] += 1
        counts['system_' + result['status']] += 1
        # Check all shared members, without claiming duplicate rows add rank.
        for row in rows:
            base = equations_for(row['text'], cipher[row['members'][0]], result['letters'])
            for member in row['members'][1:]:
                assert equations_for(row['text'], cipher[member], result['letters']) == base
                counts['shared_member_equation_checks'] += 1
        emit(trial_stream, record)
        if result['status'] not in ('UNDERIDENTIFIED', 'IDENTIFIED_ACTIVE_ACTIONS'):
            return result['status']
        emit(system_stream, {'id': case_id, 'letters': result['letters'], 'spaces': [s.export() for s in spaces]})
        counts['conditional_cases'] += 1
        for name in NAMES:
            text, stop, rho = forced_decode(cipher[name], result['letters'], spaces,
                                            rows[0]['text'][0], specs[0][1][0])
            known = 0
            for row in rows:
                src = cipher[row['members'][0]]
                length = min(len(row['text']), lcp(cipher[name], src))
                if length:
                    assert text[:length] == row['text'][:length], (case_id, name)
                known = max(known, length)
            record = {'case': case_id, 'message': name, 'text': text, 'known_prefix_length': known,
                      'uncribbed': text[known:], 'stop': stop,
                      'conditional_on': 'a full injective-b completion exists; existence is not claimed',
                      'ordinary_reencryption': False}
            if rho is not None and all(ch in result['identified_actions'] for ch in text):
                assert scalar_encrypt(text, result['identified_actions'], rho) == cipher[name][:len(text)]
                assert literal_encrypt(text, result['identified_actions'], rho) == cipher[name][:len(text)]
                record['ordinary_reencryption'] = True
                counts['identified_action_prefix_reencryptions'] += 1
                if len(text) == len(cipher[name]):
                    counts['complete_message_reencryptions'] += 1
                    counts['complete_body_reencryptions'] += 1
            counts['conditional_message_attempts'] += 1
            emit(output_stream, record)
            if record['uncribbed']:
                counts['nonempty_conditional_items'] += 1
                counts['conditional_characters_with_duplicates'] += len(record['uncribbed'])
                text_origins[record['uncribbed']].append({'case': case_id, 'message': name, 'start': known + 1})
        return result['status']

    try:
        for row in cribs:
            if time.monotonic() - began > 240:
                capped = True
                break
            counts['single_source_rows_visited'] += 1
            counts['single_nominal_inventory_pairs'] += 4
            counts['single_eligible_inventory_pairs'] += len(row['eligible_inventory_ids'])
            if not row['eligible_inventory_ids']:
                single[row['id']] = 'UNSUPPORTED'
                counts['single_unsupported_sources'] += 1
                emit(trial_stream, {'id': row['id'], 'status': 'UNSUPPORTED'})
            else:
                single[row['id']] = evaluate(row['id'], [row], row['eligible_inventory_ids'])
        groups = [[r for r in cribs if r['group'] == group] for group in ('G24', 'G20')]
        total_pairs = len(groups[0]) * len(groups[1])
        for left, right in itertools.product(*groups):
            if capped or time.monotonic() - began > 240:
                capped = True
                break
            counts['pair_source_rows_visited'] += 1
            eligible = set(left['eligible_inventory_ids']) & set(right['eligible_inventory_ids'])
            counts['pair_eligible_inventory_pairs'] += len(eligible)
            case_id = left['id'] + '+' + right['id']
            if not eligible:
                status = 'UNSUPPORTED_PAIR'
            elif any(single[r['id']] not in ('UNDERIDENTIFIED', 'IDENTIFIED_ACTIVE_ACTIONS') for r in (left, right)):
                status = 'PRIOR_SINGLE_CONTRADICTION'
            else:
                m = min(len(left['text']), len(right['text']))
                if min(lcp(left['text'], right['text']), m) != min(lcp(cipher[left['members'][0]], cipher[right['members'][0]]), m):
                    status = 'COMMON_RESET_LCP_CONTRADICTION'
                else:
                    status = evaluate(case_id, [left, right], eligible)
            counts['pair_' + status] += 1
            if status in ('UNSUPPORTED_PAIR', 'PRIOR_SINGLE_CONTRADICTION', 'COMMON_RESET_LCP_CONTRADICTION'):
                emit(trial_stream, {'id': case_id, 'status': status, 'inventories': sorted(eligible)})
    finally:
        trial_stream.close()
        output_stream.close()
        system_stream.close()
    for index, (text, origins) in enumerate(sorted(text_origins.items()), 1):
        readings.append({'id': index, 'text': text, 'origin_count': len(origins), 'origins': origins})
    save(out / 'READING_PACKET.json', readings)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if readings else 'NOTHING',
              'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'model': 'independent per-letter affine a*x+b mod83; a,b nonzero; b injective; D0=x+rho',
              'frame': 'c0 metadata; c1 text; header15 carries; same actions/rho/reset across nine',
              'counts': dict(counts), 'single_sources_total': len(cribs), 'pair_sources_total': total_pairs,
              'single_unvisited': len(cribs) - counts['single_source_rows_visited'],
              'pair_unvisited': total_pairs - counts['pair_source_rows_visited'],
              'unique_reading_items': len(readings), 'unique_reading_characters': sum(len(r['text']) for r in readings),
              'full_injective_completion_searches': 0, 'free_action_entries_filled': 0,
              'limits': 'Fixed cribs, numeric affine deck and common-reset headertext frame. '
                        'Linear compatibility is not injective-key existence. No arbitrary initial deck/GAK exclusion.'}
    save(out / 'RESULT.json', result)
    source_path = Path(__file__).resolve().relative_to(ROOT).as_posix()
    save(out / 'MANIFEST.json', {'source': {'path': source_path, 'size': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'size': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library, exact INPUTS.json pins',
        'regeneration': f'python {source_path} actual --out results/tier1_letter_affine_logs_20261015/generated/reproduction',
        'note': 'Fresh output path; ignored generated streams/source snapshot. gzip timestamps may vary; JSONL deterministic unless cap reached.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), ensure_ascii=True, indent=2))
    else:
        actual(args.out)
