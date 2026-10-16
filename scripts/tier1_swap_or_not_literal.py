"""108: one fixed word-keyed involutive pairing bank; complete literal keys only."""
import argparse
from collections import Counter
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = 'results/tier1_swap_or_not_literal_20261016'
NOTE = 'notes/SWAP_OR_NOT_LITERAL_20261016.md'
EYE = 'data/derived/messages.json'
EYE_PIN = (834847, 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
WORDS = ['LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
         'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI']
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
GROUPS = {'G24': ['east1', 'west1', 'east2'], 'G20': ['east4', 'west4', 'east5']}


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def clock_guard(out):
    if out == (ROOT/DEFAULT).resolve():
        assert dt.datetime.now(dt.timezone.utc) < dt.datetime(2026, 10, 16, 19, 25, tzinfo=dt.timezone.utc)


def enc(obj):
    return (json.dumps(obj, ensure_ascii=True, indent=2, sort_keys=True)+'\n').encode('utf8')


def save(path, obj):
    assert not path.exists(), f'Immutable receipt exists: {path}'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(enc(obj))


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def pin(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def base(word):
    letters = unicodedata.normalize('NFC', word.upper())
    assert letters == word
    out = list(dict.fromkeys(ord(ch) % 83 for ch in letters))
    return out+[c for c in range(83) if c not in out]


def should_swap(word, k, x, y):
    assert (x+y) % 83 == k
    if x == y:
        return False
    if min(x, y) == 0:
        return True
    return bool(hashlib.sha256(word.encode('utf8')+bytes([0, k, max(x, y)])).digest()[0] & 1)


def bank(word, size):
    return [[(k-x) % 83 if should_swap(word, k, x, (k-x) % 83) else x
             for x in range(83)] for k in range(1, size+1)]


def update(deck, action):
    return [deck[x] for x in action]


def oracle_update(deck, word, k):
    out = deck[:]
    for x in range(83):
        y = (k-x) % 83
        if x < y and (x == 0 or hashlib.sha256(word.encode('utf8')+bytes([0, k, y])).digest()[0] % 2 == 1):
            out[x], out[y] = out[y], out[x]
    return out


def orbit(actions):
    seen = {0}
    pending = [0]
    while pending:
        x = pending.pop()
        for action in actions:
            y = action[x]
            if y not in seen:
                seen.add(y)
                pending.append(y)
    return sorted(seen)


def encode(values, deck, actions, word, oracle=False):
    wire = []
    states = []
    current = deck[:]
    for p in values:
        assert 0 <= p < len(actions)
        current = oracle_update(current, word, p+1) if oracle else update(current, actions[p])
        wire.append(current[0])
        states.append(current)
    return wire, states


def decode(cipher, deck, actions):
    values = []
    states = []
    current = deck[:]
    for t, c in enumerate(cipher):
        r = current.index(c)
        if not 1 <= r <= len(actions):
            return values, states, {'event': t, 'c_index': t+1, 'rank': r, 'state_after': 'STATE_UNKNOWN'}
        values.append(r-1)
        current = update(current, actions[r-1])
        assert current[0] == c
        states.append(current)
    return values, states, None


def fixture_texts(inventory):
    english = inventory.startswith('EN')
    if english:
        first = 'THIS IS THE WORD OF THE OLD WORLD AND THE LIGHT '
        second = 'THERE IS A SECRET IN THE MOUNTAIN AND THE LAKE '
        singles = {'west2': 'THOU SHALL READ THE WORDS WITH CARE ',
                   'east3': 'THEY WHO SEEK WILL FIND THE HIDDEN WAY ',
                   'west3': 'THEN THE SUN WILL RISE ABOVE THE LAND '}
        tail = ' THE SECRET LIVES IN THE EYES AND THE WORDS ARE CLEAR '
    else:
        first = 'VAKA VANHA V\u00c4IN\u00c4M\u00d6INEN LAULAA SANAT JA ETSII SAMPOA '
        second = 'VANHA TIET\u00c4J\u00c4 N\u00c4KEE MAAN JA TAIVAAN SALAISUUDET '
        singles = {'west2': 'VAIN TUULI KULKEE MAAN YLL\u00c4 JA LAULAA ',
                   'east3': 'VARMA TIETO ON VANHAN KANSAN SANOISSA ',
                   'west3': 'VAHVAT SANAT KERTOVAT MISS\u00c4 SAMPO ON '}
        tail = ' SAMPO ON PIILOSSA JA TIET\u00c4J\u00c4 TUNTEE VANHAT SANAT '
    if inventory in ['EN31', 'FI34']:
        tail += '.,!? '
    alphabet = ALPHABETS[inventory]
    texts = {}
    for j, (name, length) in enumerate(zip(NAMES, LENGTHS)):
        if name in GROUPS['G24']:
            beginning = first[:24]+alphabet[j]
        elif name in GROUPS['G20']:
            beginning = second[:20]+alphabet[j]
        else:
            beginning = singles[name]
        full = beginning+tail*((length//len(tail))+1)
        texts[name] = full[:length]
        assert set(texts[name]) <= set(alphabet)
    assert len({text[:2] for text in texts.values()}) == 1
    assert len({text[:3] for text in texts.values()}) > 1
    assert len({text[:15] for text in texts.values()}) == 5
    for group, length in [('G24', 24), ('G20', 20)]:
        assert len({texts[n][:length] for n in GROUPS[group]}) == 1
        assert len({texts[n][length] for n in GROUPS[group]}) == 3
    return texts


def controls(out):
    clock_guard(out)
    assert not (out/'CONTROL.json').exists()
    generated = out/'generated'
    generated.mkdir(parents=True, exist_ok=True)
    (generated/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    (generated/'SPECIFICATION_AT_START.md').write_bytes((ROOT/NOTE).read_bytes())
    bank_rows = []
    entries = pairs = 0
    for word in WORDS:
        for inventory, alphabet in ALPHABETS.items():
            actions = bank(word, len(alphabet))
            for p, action in enumerate(actions):
                assert sorted(action) == list(range(83))
                assert all(action[action[x]] == x for x in range(83))
                assert action[0] == p+1 and action[p+1] == 0
                assert update(list(range(83)), action) == oracle_update(list(range(83)), word, p+1)
                entries += 83
                for other, second in enumerate(actions):
                    assert (action[second[0]] == 0) == (p == other)
                    pairs += 1
            reached = orbit(actions)
            bank_rows.append({'word': word, 'inventory': inventory, 'reachable_positions': len(reached),
                              'bank_sha256': hashlib.sha256(enc(actions)).hexdigest()})
    cases, details = [], []
    events = carry = 0
    for ordinal, (inventory, alphabet) in enumerate(ALPHABETS.items()):
        word = WORDS[ordinal]
        rho = [0, 17, 59, 82][ordinal]
        b = base(word)
        deck = b[rho:]+b[:rho]
        actions = bank(word, len(alphabet))
        assert len(orbit(actions)) == 83
        texts = fixture_texts(inventory)
        wires = {}
        for j, name in enumerate(NAMES):
            values = [alphabet.index(ch) for ch in texts[name]]
            wire, states = encode(values, deck, actions, word)
            independent, independent_states = encode(values, deck, actions, word, True)
            assert wire == independent and states == independent_states
            assert all(a != b for a, b in zip(wire, wire[1:]))
            assert (b.index(wire[0])-(values[0]+1)) % 83 == rho
            decoded, ds, bad = decode(wire, deck, actions)
            assert decoded == values and ds == states and bad is None
            body, body_states, bad = decode(wire[15:], states[14], actions)
            assert body == values[15:] and body_states == states[15:] and bad is None
            assert encode(body, states[14], actions, word, True)[0] == wire[15:]
            for t in range(2, len(values)):
                assert (wire[t] == wire[t-2]) == (values[t] == values[t-1])
            # Distinct c0 is explicitly excluded from ciphertext text/action events.
            wires[name] = [j]+wire
            assert decode(wires[name][1:], deck, actions)[0] == values
            events += len(values)
            carry += 1
        assert decode([deck[0]], deck, actions)[2]['rank'] == 0
        assert decode([deck[len(alphabet)+1]], deck, actions)[2]['rank'] == len(alphabet)+1
        cases.append({'inventory': inventory, 'word': word, 'rho': rho, 'all_nine_full_plaintexts_exact': True,
                      'first_character_forces_true_rho': True, 'not_blind_optimizer_gate': True})
        details.append({'case': cases[-1], 'texts': texts, 'wire': wires})
    (generated/'PUBLIC_CONTROLS.json.gz').write_bytes(gzip.compress(enc(details), mtime=0))
    save(out/'CONTROL.json', {'status': 'PASS', 'time_utc': utc(), 'before_Eye': True,
        'source': pin(Path(__file__)), 'bank_rows': bank_rows, 'bank_classes': 32,
        'permutation_involution_entries': entries, 'existing38_involution_pair_checks': pairs,
        'cases': cases, 'known_keys': 4, 'full_messages': 36, 'events': events, 'body_carry': carry,
        'actual_header_prefix_geometry_in_known_plaintext_controls': True,
        'invalid_rank_checks': 8, 'blind_fitted_gate_credit': 0})
    print(json.dumps({'status': 'PASS', 'banks': 32, 'reachability': dict(Counter(x['reachable_positions'] for x in bank_rows)),
                      'entries': entries, 'pair_checks': pairs, 'events': events, 'full_messages': 36}))


def actual(out):
    clock_guard(out)
    control = load(out/'CONTROL.json')
    assert control['status'] == 'PASS' and control['source'] == pin(Path(__file__))
    assert not (out/'ACTUAL_STARTED.json').exists()
    admissible = {(x['word'], x['inventory']) for x in control['bank_rows'] if x['reachable_positions'] == 83}
    assert admissible, 'All banks fail capacity: stop before Eye access'
    save(out/'ACTUAL_STARTED.json', {'time_utc': utc(), 'source': pin(Path(__file__)),
         'exact_Eye_allowlist': [EYE], 'Eye_pin': EYE_PIN, 'all_nine_exposed': True,
         'specification_snapshot': pin(out/'generated'/'SPECIFICATION_AT_START.md')})
    begin = time.monotonic()
    assert tuple(pin(ROOT/EYE).values()) == EYE_PIN
    doc = load(ROOT/EYE)
    wires = {n: doc['messages'][n]['values'][1:] for n in NAMES}
    assert [len(wires[n]) for n in NAMES] == LENGTHS
    proposals, seen, rows = 0, set(), []
    for word in WORDS:
        b = base(word)
        for inventory, alphabet in ALPHABETS.items():
            if (word, inventory) not in admissible:
                continue
            actions = bank(word, len(alphabet))
            for first in range(len(alphabet)):
                proposals += 1
                rho = (b.index(wires['east1'][0])-(first+1)) % 83
                deck = b[rho:]+b[:rho]
                digest = hashlib.sha256(enc([alphabet, deck, actions])).hexdigest()
                if digest in seen:
                    continue
                seen.add(digest)
                row = {'word': word, 'inventory': inventory, 'rho': rho,
                       'first_plaintext': alphabet[first], 'full_key_sha256': digest, 'messages': {}}
                for name in NAMES:
                    values, _, bad = decode(wires[name], deck, actions)
                    assert encode(values, deck, actions, word, True)[0] == wires[name][:len(values)]
                    assert values and values[0] == first if name == 'east1' else True
                    row['messages'][name] = {'text': ''.join(alphabet[p] for p in values),
                        'valid_events': len(values), 'invalid': bad}
                    if bad is not None:
                        break
                row['full_nine_valid'] = len(row['messages']) == 9 and all(x['invalid'] is None for x in row['messages'].values())
                rows.append(row)
            clock_guard(out)
    (out/'generated'/'TRIALS.json.gz').write_bytes(gzip.compress(enc(rows), mtime=0))
    strings = Counter(x['text'] for row in rows for x in row['messages'].values())
    failures = Counter(x['invalid']['c_index'] for row in rows for x in row['messages'].values() if x['invalid'])
    save(out/'RESULT.json', {'status': 'AWAITING_READING', 'time_utc': utc(),
        'elapsed_seconds': time.monotonic()-begin, 'source': pin(Path(__file__)),
        'nominal_complete_proposals': proposals, 'unique_full_keys': len(rows),
        'first_output_membership_precluded_nominal_rotations': sum(83-len(ALPHABETS[i]) for w, i in admissible),
        'disconnected_bank_classes_excluded': 32-len(admissible),
        'full_E1_valid': sum(r['messages']['east1']['invalid'] is None for r in rows),
        'full_nine_valid': sum(r['full_nine_valid'] for r in rows),
        'decoded_message_count': sum(len(r['messages']) for r in rows),
        'invalid_c_index_histogram': dict(sorted(failures.items())), 'diagnostic_strings': sum(strings.values()),
        'diagnostic_characters': sum(len(s)*n for s, n in strings.items()), 'distinct_strings': len(strings),
        'distinct_string_characters': sum(map(len, strings)), 'longest_prefix': max(map(len, strings), default=0),
        'not_claimed': ['general swap-or-not exclusion', 'arbitrary initial book exclusion', 'Noita authored use',
                        'mod101 explanation', 'blind optimizer gate', 'full S83 generated-group proof']})
    print(json.dumps({'proposals': proposals, 'unique_keys': len(rows), 'full_E1': sum(r['messages']['east1']['invalid'] is None for r in rows),
                      'distinct_strings': len(strings), 'characters': sum(len(s)*n for s, n in strings.items()),
                      'longest_prefix': max(map(len, strings), default=0), 'elapsed': time.monotonic()-begin}))


def manifest(out):
    assert load(out/'CONTROL.json')['source'] == pin(Path(__file__)) == load(out/'RESULT.json')['source']
    names = ['CONTROL.json', 'ACTUAL_STARTED.json', 'RESULT.json', 'READING.json', 'KEY_PAIRS.md',
             'generated/EXECUTED_SOURCE.py', 'generated/SPECIFICATION_AT_START.md',
             'generated/PUBLIC_CONTROLS.json.gz', 'generated/TRIALS.json.gz']
    save(out/'MANIFEST.json', {'source': {'path': str(Path(__file__).relative_to(ROOT)), **pin(Path(__file__))},
        'files': {p: pin(out/p) for p in names}, 'dependencies': 'Python3 standard library', 'random_seeds': [],
        'regeneration': ['python scripts/tier1_swap_or_not_literal.py controls --out results/tier1_swap_or_not_literal_20261016/generated/reproduction',
                         'python scripts/tier1_swap_or_not_literal.py actual --out results/tier1_swap_or_not_literal_20261016/generated/reproduction'],
        'then': 'Inspect every rendered string and record READING/KEY_PAIRS before manifest mode; receipts have nondeterministic timestamps/durations.'})
    print('Manifest saved')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual', 'manifest'])
    parser.add_argument('--out', default=DEFAULT)
    args = parser.parse_args()
    out = (ROOT/args.out).resolve()
    assert out == (ROOT/DEFAULT).resolve() or out.is_relative_to((ROOT/DEFAULT/'generated').resolve())
    {'controls': controls, 'actual': actual, 'manifest': manifest}[args.mode](out)
