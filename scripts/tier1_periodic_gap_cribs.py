"""106: exact phase-covered crib propagation; no optimizer or key completion."""
import argparse
from collections import Counter, defaultdict
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = 'results/tier1_periodic_gap_cribs_20261016'
NOTE = 'notes/PERIODIC_GAP_CRIBS_20261016.md'
EYE = 'data/derived/messages.json'
SOURCE = 'results/grimm_small_cribs_20261012/'
PINS = {
    EYE: (834847, 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'),
    SOURCE+'COMPACT_PREFIXES.json': (400837, '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3'),
    SOURCE+'ALPHABETS.json': (3855, 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08'),
}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
WORDS = ['LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
         'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI']
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
GROUPS = {'G24': ['east1', 'west1', 'east2'], 'G20': ['east4', 'west4', 'east5']}
CAPACITIES = {'G24': 24, 'G20': 20}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def check_clock():
    # Reproduction after the research window is a named existing experiment.
    # Only the dated original output is prevented from silently starting late.
    if ORIGINAL:
        assert dt.datetime.now(dt.timezone.utc) < dt.datetime(2026, 10, 16, 19, 10, tzinfo=dt.timezone.utc)


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)+'\n').encode('utf8')


def save(path, obj):
    assert not path.exists(), f'Immutable receipt exists: {path}'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(obj))


def pin(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def pinned(rel):
    p = ROOT/rel
    actual = pin(p)
    assert (actual['bytes'], actual['sha256']) == PINS[rel], rel
    return load(p)


def book(word):
    out = list(dict.fromkeys(ord(ch) % 83 for ch in unicodedata.normalize('NFC', word.upper())))
    return out+[v for v in range(83) if v not in out]


def inverse(deck):
    assert sorted(deck) == list(range(83))
    return [deck.index(v) for v in range(83)]


def primitive(mask):
    for n in range(1, len(mask)+1):
        if len(mask) % n == 0 and all(v == mask[j % n] for j, v in enumerate(mask)):
            return tuple(mask[:n])
    raise AssertionError('No primitive period')


def encode(values, deck, mask, seed, phase=0):
    out = []
    z = seed
    for t, p in enumerate(values):
        assert 0 <= p < 82
        z = (z+1+(p+mask[(phase+t) % len(mask)]) % 82) % 83
        out.append(deck[z])
    return out


def oracle_encode(values, deck, mask, seed, phase=0):
    current = deck[seed]
    out = []
    for t, p in enumerate(values):
        k = deck.index(current)
        successors = deck[k+1:]+deck[:k+1]
        current = successors[(p+mask[(phase+t) % len(mask)]) % 82]
        out.append(current)
    return out


def derive(cipher, values, ranks, period):
    assert len(cipher) == len(values) and values
    if len(values)-1 < period:
        return 'UNDERIDENTIFIED', None
    mask = [None]*period
    for t in range(1, len(values)):
        d = (ranks[cipher[t]]-ranks[cipher[t-1]]) % 83
        if d == 0:
            return 'ZERO_GAP', None
        k = (d-1-values[t]) % 82
        phase = t % period
        if mask[phase] is not None and mask[phase] != k:
            return 'CONTRADICTION', None
        mask[phase] = k
    assert all(v is not None for v in mask)
    seed = (ranks[cipher[0]]-1-(values[0]+mask[0]) % 82) % 83
    return 'COMPLETE', (primitive(mask), seed)


def decode(cipher, ranks, mask, seed, size, phase=0):
    values = []
    z = seed
    for t, c in enumerate(cipher):
        new_z = ranks[c]
        d = (new_z-z) % 83
        p = None if d == 0 else (d-1-mask[(phase+t) % len(mask)]) % 82
        if p is None or p >= size:
            return values, {'event': phase+t, 'c_index': phase+t+1,
                            'reason': 'ZERO_GAP' if p is None else 'OUTSIDE_PLAINTEXT',
                            'rank': p, 'state_after': 'STATE_UNKNOWN'}
        values.append(p)
        z = new_z
    return values, None


def oracle_decode(cipher, deck, mask, seed, size, phase=0):
    current = deck[seed]
    out = []
    for t, c in enumerate(cipher):
        if c == current:
            break
        k = deck.index(current)
        successors = deck[k+1:]+deck[:k+1]
        p = (successors.index(c)-mask[(phase+t) % len(mask)]) % 82
        if p >= size:
            break
        out.append(p)
        current = c
    return out


def control_case(ordinal, name, alphabet):
    period = [1, 3, 7, 10][ordinal]
    mask = tuple((81+17*j+j*j) % 82 for j in range(period))
    assert primitive(mask) == mask
    seed = [82, 0, 47, 29][ordinal]
    deck = book(WORDS[ordinal])
    ranks = inverse(deck)
    if name.startswith('EN'):
        first = 'THE EYES CAN SEE THE WAY AND THE LIGHT IN THE DARK '
        second = 'THERE IS A SECRET UNDER THE MOUNTAIN AND THE LAKE '
        other = 'THOSE WHO SEEK WILL FIND THE WORDS OF THE OLD WORLD '
    else:
        first = 'VAKA VANHA V\u00c4IN\u00c4M\u00d6INEN LAULAA SANAT JA ETSII SAMPOA '
        second = 'VANHA TIET\u00c4J\u00c4 N\u00c4KEE MAAN JA TAIVAAN SALAISUUDET '
        other = 'VAIN YKSI TIET\u00c4\u00c4 MISS\u00c4 KULTAINEN SAMPO ON '
    if name.endswith(('31', '34')):
        other += '.,!? '
    texts = {}
    for j, (message, length) in enumerate(zip(NAMES, LENGTHS)):
        if message in GROUPS['G24']:
            text = first[:24]+other
        elif message in GROUPS['G20']:
            text = second[:20]+other
        else:
            text = other
        texts[message] = (text*((length//len(text))+1))[:length]
    wires = {}
    events = 0
    for j, (message, text) in enumerate(texts.items()):
        vals = [alphabet.index(ch) for ch in text]
        wire = encode(vals, deck, mask, seed)
        assert wire == oracle_encode(vals, deck, mask, seed)
        assert all(a != b for a, b in zip(wire, wire[1:]))
        # Distinct c0 is metadata: not passed to the decoder at all.
        wires[message] = [j]+wire
        got, bad = decode(wires[message][1:], ranks, mask, seed, len(alphabet))
        assert bad is None and got == vals == oracle_decode(wire, deck, mask, seed, len(alphabet))
        body, bad = decode(wire[15:], ranks, mask, ranks[wire[14]], len(alphabet), 15)
        assert bad is None and body == vals[15:]
        assert encode(body, deck, mask, ranks[wire[14]], 15) == wire[15:]
        events += len(vals)
    group = 'G24' if ordinal % 2 == 0 else 'G20'
    size = CAPACITIES[group]
    leader = GROUPS[group][0]
    crib = texts[leader][:size]
    values = [alphabet.index(ch) for ch in crib]
    for message in GROUPS[group]:
        status, recovered = derive(wires[message][1:1+size], values, ranks, period)
        assert status == 'COMPLETE' and recovered == (mask, seed)
    damaged = values[:]
    damaged[1] = (damaged[1]+1) % len(alphabet)
    assert derive(wires[leader][1:1+size], damaged, ranks, period)[0] == 'CONTRADICTION'
    assert derive(wires[leader][1:1+period], values[:period], ranks, period)[0] == 'UNDERIDENTIFIED'
    invalid = encode([len(alphabet), 0, 1], deck, mask, seed)
    got, bad = decode(invalid, ranks, mask, seed, len(alphabet))
    assert got == [] and bad['c_index'] == 1 and bad['reason'] == 'OUTSIDE_PLAINTEXT'
    got, bad = decode([deck[seed]], ranks, mask, seed, len(alphabet))
    assert got == [] and bad['reason'] == 'ZERO_GAP'
    return {'inventory': name, 'word': WORDS[ordinal], 'mask': mask, 'Z0': seed,
            'crib': crib, 'source_group': group, 'events': events,
            'full_key_exact': True, 'all_nine_plaintexts_exact': True,
            'body_carry_checks': 9, 'distinct_c0_ignored': True,
            'known_rule_public_not_blind_gate': True}, {'texts': texts, 'wire': wires}


def controls(out):
    check_clock()
    assert not (out/'CONTROL.json').exists()
    rows, cases = [], []
    for ordinal, (name, alphabet) in enumerate(ALPHABETS.items()):
        row, case = control_case(ordinal, name, alphabet)
        rows.append(row)
        cases.append(case)
    assert primitive((81, 0, 81, 0)) == (81, 0)
    # Nonzero outer steps permit ABA even with a fixed small plaintext alphabet.
    assert encode([0, 0], list(range(83)), [0, 81], 0) == [1, 0]
    # Exhaust every inner-mask/plaintext residue boundary, not only prose paths.
    boundary_checks = 0
    for k in range(82):
        for p in range(82):
            wire = encode([p], list(range(83)), [k], 82)
            got, bad = decode(wire, list(range(83)), [k], 82, 82)
            assert got == [p] and bad is None
            boundary_checks += 1
    generated = out/'generated'
    generated.mkdir(parents=True, exist_ok=True)
    (generated/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    (generated/'PUBLIC_CONTROLS.json.gz').write_bytes(gzip.compress(encoded(cases), mtime=0))
    save(out/'CONTROL.json', {'status': 'PASS', 'time_utc': now(), 'before_source_and_Eye': True,
         'source': pin(Path(__file__)), 'cases': rows, 'exact_keys': 4,
         'full_plaintext_messages': 36, 'events': sum(x['events'] for x in rows),
         'carry_checks': 36, 'boundary_checks': boundary_checks,
         'wrong_crib_rejected': 4, 'missing_phase_rejected': 4,
         'primitive_alias_check': True, 'ABA_check': True,
         'blind_optimizer_gate_credit': 0})
    print(json.dumps({'control': 'PASS', 'exact_keys': 4, 'messages': 36,
                      'events': sum(x['events'] for x in rows), 'boundary_checks': boundary_checks}))


def actual(out):
    check_clock()
    control = load(out/'CONTROL.json')
    assert control['status'] == 'PASS' and control['source'] == pin(Path(__file__))
    assert not (out/'RESULT.json').exists() and not (out/'ACTUAL_STARTED.json').exists()
    save(out/'ACTUAL_STARTED.json', {'time_utc': now(), 'source': pin(Path(__file__)),
         'input_allowlist': PINS, 'specification': {'path': NOTE, **pin(ROOT/NOTE)},
         'all_nine_exposed_not_holdout': True, 'periods': list(range(1, 11)),
         'source_used_for_exact_algebra_not_optimization': True})
    start = time.monotonic()
    packet = pinned(SOURCE+'COMPACT_PREFIXES.json')
    alph = pinned(SOURCE+'ALPHABETS.json')
    assert packet['schema'] == 'small_plaintext_cribs_grimm_supplement_v1'
    assert len(packet['hypotheses']) == 312
    assert {x['id']: x['characters'] for x in alph['inventories']} == ALPHABETS
    doc = pinned(EYE)
    wires = {n: doc['messages'][n]['values'][1:] for n in NAMES}
    assert [len(wires[n]) for n in NAMES] == LENGTHS
    for group, members in GROUPS.items():
        assert len({tuple(wires[n][:CAPACITIES[group]]) for n in members}) == 1
    eligibility = Counter()
    unique_keys = {}
    summary = Counter()
    per_book = defaultdict(Counter)
    per_period = defaultdict(Counter)
    row_counts = Counter()
    for hypothesis in packet['hypotheses']:
        text, group = hypothesis['text'], hypothesis['group']
        assert text and len(text) <= CAPACITIES[group]
        assert hypothesis['length'] == len(text) and hypothesis['members'] == GROUPS[group]
        assert unicodedata.normalize('NFC', text.upper()) == text
        assert hashlib.sha256(text.encode('utf8')).hexdigest() == hypothesis['UTF8_sha256']
        for inventory, alphabet in ALPHABETS.items():
            if set(text)-set(alphabet):
                continue
            eligibility[inventory] += 1
            assert inventory in hypothesis['eligible_inventory_ids']
            values = [alphabet.index(ch) for ch in text]
            for word in WORDS:
                deck = book(word)
                ranks = inverse(deck)
                for period in range(1, 11):
                    status, key = derive(wires[GROUPS[group][0]][:len(text)], values, ranks, period)
                    if key is not None:
                        for member in GROUPS[group]:
                            assert derive(wires[member][:len(text)], values, ranks, period) == (status, key)
                        mask, seed = key
                        assert encode(values, deck, mask, seed) == wires[GROUPS[group][0]][:len(text)]
                        signature = (inventory, tuple(deck), mask, seed)
                        if signature not in unique_keys:
                            unique_keys[signature] = {'inventory': inventory, 'word': word,
                                'mask': mask, 'Z0': seed, 'origins': []}
                        unique_keys[signature]['origins'].append({'id': hypothesis['id'], 'group': group,
                            'text': text, 'tried_period': period, 'crib_length': len(text)})
                    summary[status] += 1
                    per_book[word][status] += 1
                    per_period[str(period)][status] += 1
                    row_counts[(hypothesis['id'], inventory, word, status)] += 1
        check_clock()
    assert eligibility == {'EN27': 126, 'FI30': 215, 'EN31': 166, 'FI34': 272}
    assert sum(summary.values()) == 779*8*10
    readings = []
    full_nine = 0
    for candidate in unique_keys.values():
        alphabet = ALPHABETS[candidate['inventory']]
        deck = book(candidate['word'])
        ranks = inverse(deck)
        candidate['messages'] = {}
        for name in NAMES:
            values, bad = decode(wires[name], ranks, candidate['mask'], candidate['Z0'], len(alphabet))
            assert values == oracle_decode(wires[name], deck, candidate['mask'], candidate['Z0'], len(alphabet))
            assert encode(values, deck, candidate['mask'], candidate['Z0']) == wires[name][:len(values)]
            candidate['messages'][name] = {'text': ''.join(alphabet[p] for p in values),
                                         'valid_events': len(values), 'invalid': bad}
        candidate['full_nine_valid'] = all(x['invalid'] is None for x in candidate['messages'].values())
        full_nine += candidate['full_nine_valid']
        readings.append(candidate)
    bulk = {'complete_keys': readings, 'row_counts': [list(k)+[v] for k, v in sorted(row_counts.items())]}
    (out/'generated'/'TRIALS.json.gz').write_bytes(gzip.compress(encoded(bulk), mtime=0))
    full_messages = sum(x['invalid'] is None for r in readings for x in r['messages'].values())
    save(out/'RESULT.json', {'status': 'AWAITING_READING' if readings else 'NOTHING', 'time_utc': now(),
         'elapsed_seconds': time.monotonic()-start, 'hypotheses': 312,
         'supported_crib_inventory_pairs': dict(eligibility), 'pairs_total': 779,
         'words': WORDS, 'periods': list(range(1, 11)), 'nominal_trials': sum(summary.values()),
         'outcomes': dict(summary), 'per_book': dict(per_book), 'per_period': dict(per_period),
         'unique_complete_keys': len(readings), 'full_nine_valid': full_nine,
         'fully_valid_messages': full_messages, 'rendered_diagnostic_strings': len(readings)*9,
         'rendered_characters': sum(x['valid_events'] for r in readings for x in r['messages'].values()),
         'scope': 'Only eight known books/periods1..10/four small ordered inventories/312 supplied single openings/c1 common reset.',
         'not_claimed': ['whole periodic-gap family exclusion', 'unknown D exclusion', 'plaintext equivalence from copied ciphertext',
                         'independent shared-prefix validation', 'blind planted recovery gate', 'all-isomorph compatibility'],
         'source': pin(Path(__file__)), 'input_pins': PINS})
    print(json.dumps({'trials': sum(summary.values()), 'outcomes': dict(summary),
                      'unique_keys': len(readings), 'full_nine_valid': full_nine,
                      'fully_valid_messages': full_messages, 'elapsed': time.monotonic()-start}))


def manifest(out):
    assert load(out/'CONTROL.json')['source'] == pin(Path(__file__))
    assert load(out/'RESULT.json')['source'] == pin(Path(__file__))
    paths = ['CONTROL.json', 'ACTUAL_STARTED.json', 'RESULT.json',
             'generated/EXECUTED_SOURCE.py', 'generated/PUBLIC_CONTROLS.json.gz', 'generated/TRIALS.json.gz']
    save(out/'MANIFEST.json', {'source': {'path': str(Path(__file__).relative_to(ROOT)), **pin(Path(__file__))},
        'files': {p: pin(out/p) for p in paths}, 'dependencies': 'Python3 standard library',
        'random_seeds': [], 'input_pins': PINS,
        'regeneration': ['python scripts/tier1_periodic_gap_cribs.py controls --out results/tier1_periodic_gap_cribs_20261016/generated/reproduction',
                         'python scripts/tier1_periodic_gap_cribs.py actual --out results/tier1_periodic_gap_cribs_20261016/generated/reproduction',
                         'python scripts/tier1_periodic_gap_cribs.py manifest --out results/tier1_periodic_gap_cribs_20261016/generated/reproduction'],
        'receipt_time_elapsed_not_deterministic': True})
    print('Manifest saved')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual', 'manifest'])
    parser.add_argument('--out', default=DEFAULT)
    args = parser.parse_args()
    out = (ROOT/args.out).resolve()
    assert out.is_relative_to((ROOT/'results').resolve())
    ORIGINAL = out == (ROOT/DEFAULT).resolve()
    if not ORIGINAL:
        assert out.is_relative_to((ROOT/DEFAULT/'generated').resolve())
    {'controls': controls, 'actual': actual, 'manifest': manifest}[args.mode](out)
