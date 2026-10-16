#!/usr/bin/env python3
"""62: exact right-slot propagation for eight known LEFT Chaocipher books.

RIGHT is any83-card permutation, one card per plaintext character, reserved82.
Given-key controls are not blind/full-key recovery calibration.
"""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_arbitrary_right_chaocipher_20261016'
LIB = 'scripts/tier1_small_chaocipher.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {LIB: 'f8dde816c5b7026fdbe747d0dd6655c85fdd489bec768832f1828fa4276afb63',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?'}
WORDS = ('LUMIKKI', 'KOLMISILMÄ', 'NOITA', 'SAMPO', 'KALEVALA',
         'VÄINÄMÖINEN', 'ILMARINEN', 'LOUHI')
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
DEADLINE = datetime(2026, 10, 16, 12, 0, tzinfo=timezone.utc)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def read(path, inputs):
    raw = (ROOT / path).read_bytes()
    assert digest(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': digest(raw)})
    return raw


def save(path, data):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def library(inputs):
    tree = ast.parse(read(LIB, inputs).decode('utf-8-sig'))
    names = {'standard_update', 'pin_right', 'encrypt_ids', 'rotate'}
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in selected} == names
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for top in selected for n in ast.walk(top))
    env = {'SIZE': 83, 'MID': 41, 'RESERVED': 82}
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), LIB + ':pure62', 'exec'), env)
    return env


def left_book(word):
    assert word == unicodedata.normalize('NFC', word).upper()
    return list(dict.fromkeys([ord(ch) % 83 for ch in word] + list(range(83))))


def canonical_left(base):
    rho = (base.index(66) - 1) % 83
    return base[rho:] + base[:rho]


def pin_token(tokens):
    result = list(tokens)
    where = result.index(0)
    result[where], result[0] = result[0], result[where]
    return result


def position_oracle(values, j, side):
    """Explicit pull-index formula, independent of pop/insert/slice update."""
    rotation, removed = (j, 1) if side == 'L' else ((j + 1) % 83, 2)
    slots = [i for i in range(83) if i != removed]
    slots = slots[:41] + [removed] + slots[41:]
    return [values[(i + rotation) % 83] for i in slots]


def pull_after_one(j):
    return pin_token(position_oracle(list(range(83)), j, 'R'))


def canonical_right(original, j):
    """K[U1[i]]=O[Uj[i]], pull-map convention; original reserved at0."""
    assert original[0] == 82 and j > 0
    uj, u1, result = pull_after_one(j), pull_after_one(1), [None] * 83
    for i in range(83):
        result[u1[i]] = original[uj[i]]
    assert result[0] == 82 and result[1] == original[j]
    assert sorted(result) == list(range(83))
    return result


def trace(cipher, left, update):
    left, right = list(left), list(range(83))
    tokens, ranks, states = [], [], []
    for at, c in enumerate(cipher):
        right = pin_token(right)
        j = left.index(c)
        if j == 0:
            return {'status': 'RESERVED_RANK', 'at_c': at + 1, 'tokens': tokens, 'ranks': ranks}
        token = right[j]
        assert token != 0
        tokens.append(token); ranks.append(j)
        left, right = update(left, right, j)
        states.append((left, right))
    return {'status': 'OK', 'tokens': tokens, 'ranks': ranks,
            'support': len(set(tokens)), 'states': states}


def oracle_trace(cipher, left):
    left, right, tokens = list(left), list(range(83)), []
    for c in cipher:
        where = right.index(0)
        right = [right[where] if i == 0 else right[0] if i == where else right[i] for i in range(83)]
        j = left.index(c)
        assert j > 0 and right[j] != 0
        tokens.append(right[j])
        left, right = position_oracle(left, j, 'L'), position_oracle(right, j, 'R')
    return tokens


def binding(tokens, text):
    forward, reverse = {}, {}
    assert len(tokens) == len(text)
    for at, (token, ch) in enumerate(zip(tokens, text, strict=True), 1):
        if token in forward and forward[token] != ch:
            return None, {'kind': 'ONE_SLOT_TWO_CHARACTERS', 'at_c': at, 'slot': token}
        if ch in reverse and reverse[ch] != token:
            return None, {'kind': 'ONE_CHARACTER_TWO_SLOTS', 'at_c': at, 'character': ch}
        forward[token], reverse[ch] = ch, token
    return forward, None


def spans(tokens, assignments, mask):
    chars = [assignments.get(t) for t in tokens]
    result, start = [], None
    for i in range(mask, len(chars) + 1):
        ch = chars[i] if i < len(chars) else None
        if ch is not None and start is None:
            start = i
        if ch is None and start is not None:
            result.append({'start_c': start + 1, 'end_c': i, 'text': ''.join(chars[start:i])})
            start = None
    return chars, result


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs)
    models = json.loads(read(PACK, inputs))
    reports, events, aliases = [], 0, 0
    for seed, (aid, alphabet), row, word in zip(range(62300, 62304), ALPHABETS.items(), models[:4],
                                               (WORDS[1], WORDS[5], WORDS[0], WORDS[6]), strict=True):
        text = row['text']; assert len(text) == 98 and set(text) <= set(alphabet)
        tail = 'THESE ARE THE SECRETS' * 2
        if row['origins'][0]['format'] == 'L':
            tail = tail.replace(' ', '')
        target = text[:24] + tail
        assert set(tail) <= set(text)
        ids = [alphabet.index(ch) for ch in text]
        target_ids = [alphabet.index(ch) for ch in target]
        rng = random.Random(seed); original = list(range(83)); rng.shuffle(original)
        original = lib['pin_right'](original)
        j = original.index(ids[0]); base = left_book(word)
        left = lib['rotate'](base, (base.index(66) - j) % 83)
        canonical = canonical_left(base); right = canonical_right(original, j)
        wire, states = lib['encrypt_ids'](ids, left, original)
        canonical_wire, canonical_states = lib['encrypt_ids'](ids, canonical, right)
        assert wire == canonical_wire and wire[0] == 66
        assert all(a != b for a, b in zip(wire, wire[1:]))
        for a, b in zip(states, canonical_states, strict=True):
            assert a[0] == b[0] and lib['pin_right'](a[1]) == lib['pin_right'](b[1])
        for first_j in range(1, 83):
            other = list(original); old = other.index(ids[0])
            other[old], other[first_j] = other[first_j], other[old]
            other_left = lib['rotate'](base, (base.index(66) - first_j) % 83)
            other_right = canonical_right(other, first_j)
            for message in (ids, target_ids):
                a, a_states = lib['encrypt_ids'](message, other_left, other)
                b, b_states = lib['encrypt_ids'](message, canonical, other_right)
                assert a == b and a[0] == 66
                for a_state, b_state in zip(a_states, b_states, strict=True):
                    assert a_state[0] == b_state[0]
                    assert lib['pin_right'](a_state[1]) == lib['pin_right'](b_state[1])
            aliases += 1
        trained = trace(wire, canonical, lib['standard_update'])
        assert trained['status'] == 'OK' and trained['tokens'] == oracle_trace(wire, canonical)
        assert [right[t] for t in trained['tokens']] == ids
        table, conflict = binding(trained['tokens'], text); assert conflict is None
        assert table == {t: alphabet[right[t]] for t in set(trained['tokens'])}
        target_wire, target_states = lib['encrypt_ids'](target_ids, canonical, right)
        test = trace(target_wire, canonical, lib['standard_update'])
        assert target_wire[:24] == wire[:24]
        assert test['tokens'] == oracle_trace(target_wire, canonical)
        decoded, novel = spans(test['tokens'], table, 24)
        assert ''.join(decoded) == target and sum(len(r['text']) for r in novel) == len(tail)
        for (l, r), (known_l, known_r) in zip(trained['states'], canonical_states, strict=True):
            assert tuple(l) == known_l and tuple(right[t] for t in r) == known_r
        # Unknown slots stay unknown, but later assigned slots remain readable.
        chars, gap_spans = spans([1, 2, 3, 1], {1: 'A', 3: 'B'}, 0)
        assert chars == ['A', None, 'B', 'A'] and [s['text'] for s in gap_spans] == ['A', 'BA']
        assert binding([1, 1], 'AB')[1]['kind'] == 'ONE_SLOT_TWO_CHARACTERS'
        assert binding([1, 2], 'AA')[1]['kind'] == 'ONE_CHARACTER_TWO_SLOTS'
        # Metadata ignored, header state carried, all active/dummy identities are distinct.
        assert wire == ([rng.randrange(83)] + wire)[1:]
        body_wire, body_states = lib['encrypt_ids'](ids[15:], *canonical_states[14])
        assert body_wire == wire[15:] and body_states == canonical_states[15:]
        for k in range(1, 83):
            assert pull_after_one(k)[0] == 0 and pull_after_one(k)[82] == k
        assert 0 not in trained['tokens'] and len(table) == len(set(text))
        events += len(ids) + len(target_ids)
        reports.append({'seed': seed, 'inventory': aid, 'word': word, 'source': row['id'],
                        'status': 'PASS_ACTIVE_MAP_AND_ENTIRE_TAIL', 'active_slots': len(table),
                        'unknown_right_slots': 83 - len(table), 'uncribbed_characters': len(tail),
                        'rotation_aliases': 82, 'initial_first_rank': j,
                        'full_or_blind_key_recovery_credit': 0})
    cases = {}
    for word in WORDS:
        key = tuple(canonical_left(left_book(word)))
        cases.setdefault(key, []).append(word)
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': stamp(), 'inputs': inputs,
                              'public_controls': reports, 'controls_passed': 4,
                              'given_key_rotation_alias_checks': aliases, 'independent_trace_events': events,
                              'full_or_blind_key_recovery_credit': 0})
    save(OUT / 'PREPARE.json', {'timestamp': stamp(), 'status': 'READY_AFTER_CONTROLS',
                              'source_SHA256': digest(Path(__file__).read_bytes()),
                              'cases': [{'id': f'L{i:02d}', 'words': words, 'left': list(left)}
                                        for i, (left, words) in enumerate(cases.items(), 1)],
                              'framing': 'c0metadata/c1text/header15carry/commonreset',
                              'right_rule': 'arbitrary permutation; one card per real character; reserved82 pinned every event',
                              'actual_cap_seconds': 300, 'local_deadline': DEADLINE.isoformat()})
    print(json.dumps({'controls': 4, 'aliases': aliases, 'left_classes': len(cases), 'status': 'PASS'}))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    start = time.monotonic(); inputs = []; lib = library(inputs)
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['source_SHA256'] == digest(Path(__file__).read_bytes())
    assert json.loads((OUT / 'CONTROL.json').read_bytes())['controls_passed'] == 4
    payload = json.loads(read(WIRE, inputs))['messages']
    streams = {n: payload[n]['values'][1:] for n in NAMES}
    assert [len(streams[n]) for n in NAMES] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert all(streams[n][0] == 66 for n in NAMES)
    rows, crib_trials, readings, models = [], [], [], None
    for case in prepared['cases']:
        assert time.monotonic() - start < 300 and datetime.now(timezone.utc) < DEADLINE
        first = trace(streams['east1'], case['left'], lib['standard_update'])
        assert first['status'] == 'OK'
        assert first['tokens'] == oracle_trace(streams['east1'], case['left'])
        row = {'id': case['id'], 'words': case['words'], 'east1_support': first['support'],
               'east1_tokens': first['tokens'], 'east1_ranks': first['ranks'],
               'required_slots': sorted(set(first['tokens']))}
        eligible = [aid for aid, alphabet in ALPHABETS.items() if first['support'] <= len(alphabet)]
        if not eligible:
            row['status'] = 'IMPOSSIBLE_E1_SUPPORT_GT34_ANY_RIGHT_KEY'
            row['other_message_trajectories'] = 0
            rows.append(row); continue
        trajectories = {n: trace(streams[n], case['left'], lib['standard_update']) for n in NAMES}
        assert all(t['status'] == 'OK' for t in trajectories.values())
        union = set().union(*(set(t['tokens']) for t in trajectories.values()))
        eligible = [aid for aid in eligible if len(union) <= len(ALPHABETS[aid])]
        row['all_nine_support'] = len(union); row['other_message_trajectories'] = 8
        if not eligible:
            row['status'] = 'IMPOSSIBLE_NINE_SUPPORT_ANY_RIGHT_KEY'
            rows.append(row); continue
        if models is None:
            models = json.loads(read(PACK, inputs))
        row['status'] = 'CRIB_TESTED_AFTER_SUPPORT_PASS'
        for model in models:
            text = model['text']; assert len(text) == 98
            memberships = [aid for aid in eligible if set(text) <= set(ALPHABETS[aid])]
            if not memberships:
                continue
            table, conflict = binding(first['tokens'], text)
            trial = {'left': case['id'], 'source': model['id'], 'memberships': memberships}
            if conflict:
                trial.update(status='CONFLICT', conflict=conflict)
            else:
                trial.update(status='PARTIAL_COMPATIBLE_NOT_FULL_KEY', assignments=table)
                for n in NAMES:
                    # All equal opening text is imposed by a shared state, not fresh validation.
                    mask = 98 if n == 'east1' else 24 if n in ('west1', 'east2') else 15
                    chars, novel = spans(trajectories[n]['tokens'], table, mask)
                    readings.append({'left': case['id'], 'source': model['id'], 'message': n,
                                     'nullable_characters': chars, 'masked_prefix': mask, 'spans': novel})
            crib_trials.append(trial)
        rows.append(row)
    save(OUT / 'TRIALS.json', rows)
    save(OUT / 'CRIB_TRIALS.json', crib_trials)
    save(OUT / 'READINGS.json', readings)
    save(OUT / 'RESULT.json', {'timestamp': stamp(), 'elapsed_seconds': time.monotonic() - start,
                             'inputs': inputs, 'status': 'NO_SIGNAL_PENDING_HUMAN_READING' if readings else 'NOTHING_IN_STATED_FAMILY',
                             'left_classes': len(rows), 'support_rejections': sum('IMPOSSIBLE_' in r['status'] for r in rows),
                             'e1_supports': [r['east1_support'] for r in rows],
                             'crib_trials': len(crib_trials), 'reading_arrays': len(readings),
                             'full_keys_or_recovery_credit': 0, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    args = parser.parse_args()
    (prepare if args.mode == 'prepare' else actual)()


if __name__ == '__main__':
    main()
