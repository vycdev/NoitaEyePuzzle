#!/usr/bin/env python3
"""Sourced-prefix fixed83 affine wheel, analytical complete-key Tier1 screen.
prepare proves synthetic controls before run reads canonical Eye input.
No old module execution, fitted coordinates, scoring, source fetch or repair.
"""
import argparse
import collections
import datetime
import gzip
import hashlib
import itertools
import json
import pathlib
import random

MOD = 83
REGISTRY = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
REGISTRY_SHA = '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'
PACKET = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
PACKET_SHA = 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'
SOURCE_INSTANCES = 'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
INSTANCES_SHA = 'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
ORDER = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
GROUPS = (('A', ('east1', 'west1', 'east2'), 23), ('B', ('east4', 'west4', 'east5'), 19))
DOCS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
        'notes/DECRYPTION_ASSUMPTIONS.md', 'notes/CRIB_ATTACK_PLAN.md',
        'notes/PLAINTEXT_ALPHABETS.md', 'notes/SOURCED_OPENING_CRIBS.md',
        'results/sourced_opening_cribs_20261011/INPUTS.json',
        'results/sourced_opening_cribs_20261011/RESULT.json', 'scripts/tier1_crib_affine_autokey.py')
EQUATION = 'p[t]=A*(c[t+2]-c[t+1])+B mod83; A1..82,B0..82'
INVERSE = 'next_c=(previous_c+inverse(A)*(p-B)) mod83'
RECOVERY = 'Earliest lexicographic0<=t<u with distinct raw-coordinate F83 gap residues; A=(p[t]-p[u])*inverse(g[t]-g[u]) mod83, B=p[t]-A*g[t] mod83; no V. A0 rejected, rank deficiency unguessed.'
FRAME = {
    'cipher_coordinates': 'literal identity0..82; no relabeling', 'direction': 'canonical forward',
    'c0': 'ignored metadata; never decoded or used as virtual state',
    'c1': 'observed initial wheel state; no plaintext character',
    'first_plaintext_cipher_index': 2, 'first_plaintext_slot': 0,
    'header_cipher_indices': '2..15', 'header_plaintext_slots': '0..13',
    'body_first_cipher_index': 16, 'body_first_plaintext_slot': 14,
    'body_entry_state': 'observed previous label c15; same A/B, no reset',
    'original_message_reset': 'observed c1 for each message; one unchanged A/B for all9',
    'padding': 'none', 'deleted_slots': 0, 'trailing_rule': 'one text character per observed transition',
    'case_space_punctuation': 'exact unchanged source prefix and fixed alphabet characters',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def pin(path, label=None):
    raw = path.read_bytes()
    lf = raw.replace(b'\r\n', b'\n')
    return {'path': label or str(path), 'bytes': len(raw), 'raw_sha256': sha(raw),
            'BOM_preserving_LF_bytes': len(lf), 'BOM_preserving_LF_sha256': sha(lf)}


def read_json(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('utf-8'))


def encode(plaintext, key, previous):
    assert 1 <= key['A'] < MOD and 0 <= key['B'] < MOD and 0 <= previous < MOD
    inv = pow(key['A'], -1, MOD)
    wire = []
    for p in plaintext:
        assert type(p) is int and 0 <= p < MOD
        previous = (previous + inv * (p - key['B'])) % MOD
        wire.append(previous)
    return wire


def decode(ciphertext, key, previous):
    assert 1 <= key['A'] < MOD and 0 <= key['B'] < MOD and 0 <= previous < MOD
    plain = []
    for c in ciphertext:
        assert type(c) is int and 0 <= c < MOD
        plain.append((key['A'] * (c - previous) + key['B']) % MOD)
        previous = c
    return plain


def recover(crib, observed):
    # observed includes c1 initial label and one subsequent label per crib slot.
    assert len(observed) == len(crib) + 1
    signed = [observed[t + 1] - observed[t] for t in range(len(crib))]
    gaps = [g % MOD for g in signed]
    pair = next(((t, u) for t, u in itertools.combinations(range(len(crib)), 2)
                 if gaps[t] != gaps[u]), None)
    base = {'selected_plaintext_pair': list(pair) if pair else None,
            'raw_signed_gaps': signed, 'F83_gap_residues': gaps,
            'actual_key': {'A': None, 'B': None}, 'free_key_entries': ['A', 'B'],
            'whole_crib_consistent': False, 'predicted_crib_residues': None,
            'contradiction_plaintext_slots': [], 'contradiction_cipher_indices': [],
            'first_contradiction': None}
    if pair is None:
        return {**base, 'status': 'UNCLEAR:rank_deficient',
                'reason': 'No unequal F83 gap residues; no parameter guessed.'}
    t, u = pair
    a = (crib[t] - crib[u]) * pow((gaps[t] - gaps[u]) % MOD, -1, MOD) % MOD
    b = (crib[t] - a * gaps[t]) % MOD
    key = {'A': a, 'B': b}
    if a == 0:
        return {**base, 'status': 'NOTHING:A0', 'actual_key': key,
                'free_key_entries': [], 'reason': 'Derived A0 is outside the permitted multiplier domain.'}
    predicted = decode(observed[1:], key, observed[0])
    errors = [t for t, (p, q) in enumerate(zip(crib, predicted)) if p != q]
    witness = None
    if errors:
        t = errors[0]
        witness = {'plaintext_slot': t, 'cipher_index': t + 2,
                   'previous_cipher_index': t + 1, 'previous_label': observed[t],
                   'label': observed[t + 1], 'raw_signed_gap': signed[t],
                   'F83_gap': gaps[t], 'imposed_p': crib[t], 'predicted_p': predicted[t]}
    return {**base, 'status': 'CRIB HIT' if not errors else 'NOTHING:contradiction',
            'actual_key': key, 'free_key_entries': [], 'whole_crib_consistent': not errors,
            'predicted_crib_residues': predicted, 'contradiction_plaintext_slots': errors,
            'contradiction_cipher_indices': [t + 2 for t in errors], 'first_contradiction': witness}


def oracle_encode(plaintext, key, seed):
    inverse = pow(key['A'], MOD - 2, MOD)
    increments = [inverse * (p - key['B']) % MOD for p in plaintext]
    return [(seed + sum(increments[:t + 1])) % MOD for t in range(len(plaintext))]


def oracle_decode(ciphertext, key, seed):
    previous = [seed] + list(ciphertext[:-1])
    return [(key['A'] * (c - old) + key['B']) % MOD for c, old in zip(ciphertext, previous)]


def controls():
    rng = random.Random(2026101123)
    fixtures = []
    keys = set()
    for index in range(4):
        while True:
            key = {'A': rng.randrange(1, MOD), 'B': rng.randrange(MOD)}
            if (key['A'], key['B']) not in keys:
                keys.add((key['A'], key['B']))
                break
        seed, metadata = rng.randrange(MOD), rng.randrange(MOD)
        plaintext = [rng.randrange(MOD) for _ in range(91 + index)]
        wire = encode(plaintext, key, seed)
        assert wire == oracle_encode(plaintext, key, seed)
        assert decode(wire, key, seed) == oracle_decode(wire, key, seed) == plaintext
        recovered = recover(plaintext[:19], [seed] + wire[:19])
        assert recovered['status'] == 'CRIB HIT' and recovered['actual_key'] == key
        assert decode(wire, recovered['actual_key'], seed) == plaintext
        packet = [metadata, seed] + wire
        assert decode(packet[2:], key, packet[1]) == plaintext
        changed = [(metadata + 1) % MOD] + packet[1:]
        assert decode(changed[2:], key, changed[1]) == plaintext
        assert encode(plaintext[14:], key, packet[15]) == packet[16:]
        assert decode(packet[16:], key, packet[15]) == plaintext[14:]
        assert encode(plaintext, key, seed) == wire
        pair = recovered['selected_plaintext_pair']
        unused = next(i for i in range(19) if i not in pair)
        negative = plaintext[:19]
        negative[unused] = (negative[unused] + 1) % MOD
        assert recover(negative, [seed] + wire[:19])['status'] == 'NOTHING:contradiction'
        assert encode([key['B']] * 4, key, seed) == [seed] * 4
        fixtures.append({'id': index + 1, 'seed': 2026101123,
                         'actual_key': key, 'recovered_key': recovered['actual_key'],
                         'metadata_c0': metadata, 'observed_c1': seed,
                         'full_plaintext_residues': plaintext, 'full_cipher_packet': packet,
                         'identifying_pair': pair, 'crib_slots': 19,
                         'exact_parameter_recovery': True, 'exact_full_plaintext_recovery': True,
                         'ordinary_full_reencryption': True, 'ordinary_carried_body_reencryption': True,
                         'negative_crib_rejection': True, 'c0_ignored': True, 'pB_allows_repeats': True})
    assert recover([5] * 4, [0, 1, 3, 6, 10])['status'] == 'NOTHING:A0'
    assert recover([5] * 4, [0, 2, 4, 6, 8])['status'] == 'UNCLEAR:rank_deficient'
    assert recover([7] * 2, [80, 2, 7])['status'] == 'UNCLEAR:rank_deficient'
    assert recover([], [6])['status'] == 'UNCLEAR:rank_deficient'
    assert recover([4], [3, 7])['status'] == 'UNCLEAR:rank_deficient'
    assert encode([], {'A': 82, 'B': 9}, 72) == []
    assert decode([], {'A': 82, 'B': 9}, 72) == []
    one_step = 0
    for a in range(1, MOD):
        for p in range(MOD):
            key = {'A': a, 'B': 37}
            assert decode(encode([p], key, 82), key, 82) == [p]
            one_step += 1
    return {'status': 'PASS', 'four_fresh_complete_key_and_plaintext_recoveries': 4,
            'fixtures': fixtures, 'all_nonzero_multiplier_symbol_inverse_checks': one_step,
            'independent_oracles': 'materialized prefix sums/Fermat inverse and direct neighboring differences',
            'boundaries': 'empty/singleton/reset/c0 ignore/c1 seed/header14 carry/rank deficiency/A0/wrap/negative crib/pB repeats',
            'limitations': 'Known numeric synthetic implementation controls; no blinded or fitted-key solver recovery claim.'}


def registry(data):
    alphabets = data['alphabets']
    assert len(alphabets) == 29 and len({a['characters'] for a in alphabets}) == 29
    assert [a['id'] for a in alphabets] == [f'P83-{i:03d}' for i in range(1, 30)]
    for a in alphabets:
        chars = a['characters']
        assert a['size'] == len(chars) == len(set(chars)) == MOD
        assert a['codepoints'] == [f'U+{ord(c):04X}' for c in chars]
        assert a['UTF8_sha256'] == sha(chars.encode('utf-8'))
    return alphabets


def capacity(alphabet, crib, limit):
    unsupported = [{'character': ch, 'codepoint': f'U+{ord(ch):04X}'}
                   for ch in sorted(set(crib['text']) - set(alphabet['characters']), key=ord)]
    reasons = (['unsupported_characters'] if unsupported else [])
    if len(crib['text']) > limit:
        reasons.append('whole_crib_exceeds_shared_transitions')
    return {'eligible': not reasons, 'reasons': reasons, 'unsupported_characters': unsupported,
            'whole_crib_length': len(crib['text']), 'group_transition_capacity': limit}


def prepare(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    assert not out.exists(), 'Use a fresh output folder; preserve historical packages.'
    checks = controls()
    source = pathlib.Path(__file__).resolve()
    raw = source.read_bytes()
    assert b'\r' not in raw and raw.endswith(b'\n') and not raw.endswith(b'\n\n')
    assert sha((root / REGISTRY).read_bytes()) == REGISTRY_SHA
    assert sha((root / PACKET).read_bytes()) == PACKET_SHA
    assert sha((root / SOURCE_INSTANCES).read_bytes()) == INSTANCES_SHA
    alphabets = registry(read_json(root / REGISTRY))
    packet = read_json(root / PACKET)
    instances = read_json(root / SOURCE_INSTANCES)
    assert packet['schema'] == 'sourced_opening_crib_packet_v1'
    cribs = packet['cribs']
    assert [c['id'] for c in cribs] == [f'SOC{i:03d}' for i in range(1, 39)]
    assert len({c['text'] for c in cribs}) == 38
    assert len(instances['source_instances']) == 56
    source_ids = {s['id'] for s in instances['source_instances']}
    assert {i for c in cribs for i in c['source_instance_ids']} == source_ids
    for c in cribs:
        assert c['length_codepoints'] == len(c['text']) <= 19
        assert c['UTF8_sha256'] == sha(c['text'].encode('utf-8'))
        assert [a['id'] for a in alphabets if set(c['text']) <= set(a['characters'])] == c['eligible_alphabet_ids']
    preflight = [{'alphabet_id': a['id'], 'crib_id': c['id'], 'group_id': gid,
                  **capacity(a, c, limit)}
                 for a in alphabets for c in cribs for gid, _, limit in GROUPS]
    generated = out / 'generated'
    generated.mkdir(parents=True)
    (generated / 'EXECUTED_SOURCE.py').write_bytes(raw)
    write_json(generated / 'CONTROLS.json', checks)
    write_json(generated / 'CAPACITY_PREFLIGHT.json', preflight)
    pins = [pin(root / name, name) for name in (*DOCS, REGISTRY, PACKET, SOURCE_INSTANCES)]
    inputs = {'schema': 'sourced_affine_wheel_inputs_v1', 'date': '2026-10-11',
              'prepared_utc': now(), 'input_allowlist_pins': pins, 'executed_source': pin(source),
              'owned_paths': ['scripts/tier1_sourced_crib_affine_wheel.py',
                              'results/tier1_sourced_crib_affine_wheel_20261011/'],
              'equation': EQUATION, 'inverse': INVERSE, 'recovery': RECOVERY, 'frame': FRAME,
              'alphabet_registry': {'path': REGISTRY, 'raw_sha256': REGISTRY_SHA,
                                    'IDs': [a['id'] for a in alphabets]},
              'source_prefix_packet': {'path': PACKET, 'raw_sha256': PACKET_SHA,
                                       'IDs': [c['id'] for c in cribs],
                                       'assumptions': packet['assumptions']},
              'source_instances': {'path': SOURCE_INSTANCES, 'raw_sha256': INSTANCES_SHA,
                                   'origins': 56, 'distinct_execution_prefixes': 38},
              'key_domains': {'A': '1..82', 'B': '0..82', 'V': 'absent'},
              'key_equivalence': 'Exact ordered83 alphabet,exact A/B and the fixed c2 frame; source/group aliases retain origins.',
              'groups': [{'id': gid, 'messages': list(mids), 'shared_c2_transition_capacity': limit}
                         for gid, mids, limit in GROUPS],
              'controls_before_Eye': {'status': 'PASS', 'four_fresh_exact_recoveries': 4,
                                      'synthetic_seed': 2026101123},
              'pre_Eye_capacity': {'nominal_attempts': len(preflight),
                                  'eligible_attempts': sum(p['eligible'] for p in preflight),
                                  'capacity_skips': sum(not p['eligible'] for p in preflight)},
              'future_actual_input': {'path': EYE, 'bytes': 834847, 'raw_sha256': EYE_SHA},
              'duplicate_disposition': 'Earlier named affine script has c1 first plaintext and fitted virtualV with generated guesses; this exact observedc1/c2 frame has noV and all38 source prefixes/cases. Old script read only, not imported/executed.',
              'interpretation_limits': ['Current English source strings are not authenticated October2020 wording.',
                                        'A crib match is imposed compatibility, not independent content evidence.',
                                        'p=B gives repeated ciphertext; no universal no-repeat/flatness/mod101/isomorph claim.',
                                        'Allnine already exposed; no blinded validation or historical supplied-word-pair credit.'],
              'private_input_and_scope': 'No private fixture,broad source/result/raw/scratch/truth searches,oldCLI,fitting,scorer,null,pvalue,review,freeze,map,network,native/game execution.'}
    write_json(out / 'INPUTS.json', inputs)
    print(json.dumps({'stage': 'prepared', 'controls': 'PASS', 'source': inputs['executed_source'],
                      **inputs['pre_Eye_capacity']}, ensure_ascii=True))


def guard(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    inputs = read_json(out / 'INPUTS.json')
    raw = pathlib.Path(__file__).resolve().read_bytes()
    assert sha(raw) == inputs['executed_source']['raw_sha256']
    assert raw == (out / 'generated/EXECUTED_SOURCE.py').read_bytes()
    assert read_json(out / 'generated/CONTROLS.json')['status'] == 'PASS'
    assert sha((root / REGISTRY).read_bytes()) == REGISTRY_SHA
    assert sha((root / PACKET).read_bytes()) == PACKET_SHA
    assert sha((root / SOURCE_INSTANCES).read_bytes()) == INSTANCES_SHA
    return root, out, inputs


def run(args):
    root, out, inputs = guard(args)
    assert not (out / 'generated/ATTEMPTS.jsonl.gz').exists(), 'One unchanged actual run only.'
    raw = (root / EYE).read_bytes()  # first actual Eye read, after saved controls/pins
    assert len(raw) == 834847 and sha(raw) == EYE_SHA
    data = json.loads(raw)
    messages = data['messages']
    assert isinstance(messages, dict) and list(messages) == list(ORDER)
    values = {mid: messages[mid]['values'] for mid in ORDER}
    assert tuple(len(values[mid]) for mid in ORDER) == LENGTHS
    assert all(type(seq) is list and all(type(x) is int and 0 <= x < MOD for x in seq)
               for seq in values.values())
    assert set(x for seq in values.values() for x in seq) == set(range(MOD))
    for _, mids, count in GROUPS:
        assert all(values[m][1:count + 2] == values[mids[0]][1:count + 2] for m in mids)
        assert len({values[m][count + 2] for m in mids}) > 1
    alphabets = registry(read_json(root / REGISTRY))
    packet = read_json(root / PACKET)
    cribs = packet['cribs']
    counts = {k: 0 for k in ('nominal_attempts', 'capacity_skips', 'eligible_attempts',
                             'message_recovery_attempts', 'complete_message_specific_key_derivations',
                             'rank_deficient_attempts', 'A0_rejections', 'contradictory_attempts',
                             'group_crib_hits', 'unique_complete_keys', 'hit_aliases',
                             'all9_decryption_sets', 'message_decryptions', 'decoded_text_slots',
                             'ordinary_full_reencryptions', 'ordinary_context_body_reencryptions',
                             'numeric_wire_replays')}
    records, candidates = [], {}
    first_witnesses = collections.Counter()
    rows = ['# Sourced opening affine-wheel attempts', '',
            'All29 fixed ordered alphabets x38 unchanged source prefixes x2 groups. Complete A/B records, identifying pairs and contradiction witnesses are in manifest-pinned generated/ATTEMPTS.jsonl.gz. No virtualV. A crib hit is compatibility, not plaintext confirmation.', '',
            '| Attempt | Alphabet | Group | Crib | Whole-tuple status | Actual A/B or candidate | First contradiction c-index |',
            '|---|---|---|---|---|---|---:|']
    for a in alphabets:
        alphabet = a['characters']
        for crib in cribs:
            for gid, mids, limit in GROUPS:
                attempt = f"{a['id']}-{gid}-{crib['id']}"
                cap = capacity(a, crib, limit)
                counts['nominal_attempts'] += 1
                record = {'attempt_id': attempt, 'family': 'fixed83_sourced_affine_gap_wheel',
                          'executed_source_sha256': inputs['executed_source']['raw_sha256'],
                          'equation': EQUATION, 'inverse': INVERSE, 'recovery_rule': RECOVERY,
                          'modulus': MOD, 'frame': FRAME,
                          'alphabet': {'id': a['id'], 'characters': alphabet,
                                       'ordering': a['ordering'], 'UTF8_sha256': a['UTF8_sha256'],
                                       'registry_path': REGISTRY, 'registry_raw_sha256': REGISTRY_SHA},
                          'crib': {'id': crib['id'], 'text': crib['text'],
                                   'length': len(crib['text']), 'UTF8_sha256': crib['UTF8_sha256'],
                                   'source_instance_ids': crib['source_instance_ids'],
                                   'packet_path': PACKET, 'packet_raw_sha256': PACKET_SHA,
                                   'source_instance_path': SOURCE_INSTANCES,
                                   'source_instance_raw_sha256': INSTANCES_SHA,
                                   'normalization': 'Exact unchanged packet NFC_original_case or NFC_uppercase first19; no new normalization.',
                                   'provenance': 'Current English tablet field/October XML reference; not authenticated October wording.',
                                   'first_plaintext_cipher_index': 2, 'whole_window_required': True},
                          'group': {'id': gid, 'messages': list(mids), 'shared_transition_capacity': limit},
                          'key_assumptions': {'A': '1..82', 'B': '0..82', 'V': 'absent',
                                              'complete_same_key_all9': True,
                                              'independent_supplied_word_keys': 0,
                                              'no_free_coordinate_entries': True},
                          'capacity': cap, 'recovery_by_message': None,
                          'candidate_id': None, 'new_full_decryption_credit': 0}
                first_error, display = None, 'NONE'
                if not cap['eligible']:
                    status = 'UNCLEAR:capacity'
                    counts['capacity_skips'] += 1
                else:
                    counts['eligible_attempts'] += 1
                    plain = [alphabet.index(ch) for ch in crib['text']]
                    checks = {mid: recover(plain, values[mid][1:2 + len(plain)]) for mid in mids}
                    record['recovery_by_message'] = checks
                    counts['message_recovery_attempts'] += len(mids)
                    counts['complete_message_specific_key_derivations'] += sum(
                        c['actual_key']['A'] not in (None, 0) for c in checks.values())
                    first = checks[mids[0]]
                    display = json.dumps(first['actual_key'], separators=(',', ':'))
                    if any(c['status'] == 'UNCLEAR:rank_deficient' for c in checks.values()):
                        status = 'UNCLEAR:rank_deficient'
                        counts['rank_deficient_attempts'] += 1
                    elif any(c['status'] == 'NOTHING:A0' for c in checks.values()):
                        status = 'NOTHING:A0'
                        counts['A0_rejections'] += 1
                    elif not all(c['whole_crib_consistent'] for c in checks.values()):
                        status = 'NOTHING:contradiction'
                        counts['contradictory_attempts'] += 1
                        first_error = first['first_contradiction']['cipher_index']
                        first_witnesses[first_error] += 1
                    else:
                        keys = [(c['actual_key']['A'], c['actual_key']['B']) for c in checks.values()]
                        assert len(set(keys)) == 1, 'Shared gaps impose same complete A/B tautologically.'
                        counts['group_crib_hits'] += 1
                        fingerprint = (alphabet, keys[0], json.dumps(FRAME, sort_keys=True))
                        if fingerprint in candidates:
                            candidate = candidates[fingerprint]
                            status = 'CRIB HIT:alias'
                            counts['hit_aliases'] += 1
                        else:
                            candidate = {'id': f'C{len(candidates) + 1:04d}',
                                         'alphabet': a, 'key': first['actual_key'], 'origins': []}
                            candidates[fingerprint] = candidate
                            counts['unique_complete_keys'] += 1
                            status = 'CRIB HIT:unique'
                            record['new_full_decryption_credit'] = 1
                        candidate['origins'].append(attempt)
                        record['candidate_id'] = candidate['id']
                        display = candidate['id'] + ' ' + display
                record['status'] = status
                records.append(record)
                rows.append(f"| {attempt} | {a['id']} | {gid} | {crib['id']} | {status} | {display} | {first_error if first_error is not None else '-'} |")
    payload = ''.join(json.dumps(record, ensure_ascii=True, separators=(',', ':')) + '\n'
                      for record in records).encode('utf-8')
    (out / 'generated/ATTEMPTS.jsonl.gz').write_bytes(gzip.compress(payload, mtime=0))
    (out / 'KEY_TRIAL_ROWS.md').write_bytes(('\n'.join(rows) + '\n').encode('utf-8'))
    transcripts = []
    for candidate in candidates.values():
        alphabet, key = candidate['alphabet']['characters'], candidate['key']
        outputs = []
        for mid in ORDER:
            observed = values[mid]
            plaintext = decode(observed[2:], key, observed[1])
            text = ''.join(alphabet[p] for p in plaintext)
            from_text = [alphabet.index(ch) for ch in text]
            assert encode(from_text, key, observed[1]) == observed[2:]
            assert encode(from_text[14:], key, observed[15]) == observed[16:]
            assert [observed[0], observed[1]] + encode(from_text, key, observed[1]) == observed
            outputs.append({'message_id': mid, 'metadata_c0': observed[0],
                            'initial_wheel_c1': observed[1], 'FULL': text,
                            'header14': text[:14], 'BODY': text[14:],
                            'decoded_slots': len(text), 'ordinary_full_reencryption': True,
                            'ordinary_context_body_reencryption': True,
                            'numeric_wire_replay': True, 'literal_metadata_framing': True})
        transcripts.append({**candidate, 'frame': FRAME, 'messages': outputs})
    counts['all9_decryption_sets'] = len(transcripts)
    counts['message_decryptions'] = len(transcripts) * 9
    counts['decoded_text_slots'] = sum(m['decoded_slots'] for t in transcripts for m in t['messages'])
    counts['ordinary_full_reencryptions'] = counts['message_decryptions']
    counts['ordinary_context_body_reencryptions'] = counts['message_decryptions']
    counts['numeric_wire_replays'] = counts['message_decryptions']
    write_json(out / 'generated/TRANSCRIPTS.json', transcripts)
    write_json(out / 'generated/INSPECTION.json', {
        'read_candidate_ids': [], 'coherent_candidate_ids': [],
        'assessment': 'No complete consistent key, so no plaintext outputs exist to read.' if not transcripts
                      else 'Awaiting manual full/header14/body reading; imposed crib alone is not SIGNAL.'})
    write_json(out / 'generated/RUN_SUMMARY.json', {
        'ran_utc': now(), 'counts': counts, 'Eye_pin': pin(root / EYE, EYE),
        'exact_group_geometry_rechecked': True, 'raw_identity_support_0_to_82': True,
        'first_contradiction_cipher_index_counts': dict(sorted(first_witnesses.items())),
        'uncompressed_attempt_bytes': len(payload)})
    print(json.dumps({'stage': 'run', 'counts': counts,
                      'first_contradiction_cipher_index_counts': dict(sorted(first_witnesses.items()))}, ensure_ascii=True))


def read_candidates(args):
    _, out, _ = guard(args)
    selected = set(args.ids.split(',')) if args.ids else None
    for candidate in read_json(out / 'generated/TRANSCRIPTS.json'):
        if selected is None or candidate['id'] in selected:
            print(json.dumps(candidate, ensure_ascii=True, indent=2))


def mark(args):
    _, out, _ = guard(args)
    available = {t['id'] for t in read_json(out / 'generated/TRANSCRIPTS.json')}
    selected = set(args.ids.split(',')) if args.ids else set()
    assert selected <= available and args.assessment
    inspection = read_json(out / 'generated/INSPECTION.json')
    inspection['read_candidate_ids'] = sorted(set(inspection['read_candidate_ids']) | selected)
    if args.coherent:
        inspection['coherent_candidate_ids'] = sorted(set(inspection['coherent_candidate_ids']) | selected)
    inspection['assessment'] = args.assessment
    write_json(out / 'generated/INSPECTION.json', inspection)


def finalize(args):
    _, out, inputs = guard(args)
    summary = read_json(out / 'generated/RUN_SUMMARY.json')
    inspection = read_json(out / 'generated/INSPECTION.json')
    counts = summary['counts']
    counts['all9_sets_actually_read'] = len(inspection['read_candidate_ids'])
    counts['full_header14_body_outputs_read'] = counts['all9_sets_actually_read'] * 9
    counts['unread_complete_keys'] = counts['unique_complete_keys'] - counts['all9_sets_actually_read']
    counts['coherent_uncribbed_passages'] = len(inspection['coherent_candidate_ids'])
    counts['historical_supplied_word_pair_credit'] = 0
    status = 'SIGNAL' if counts['coherent_uncribbed_passages'] else (
        'UNCLEAR' if counts['unread_complete_keys'] or counts['rank_deficient_attempts'] else 'NOTHING')
    generated_names = ('EXECUTED_SOURCE.py', 'CONTROLS.json', 'CAPACITY_PREFLIGHT.json',
                       'ATTEMPTS.jsonl.gz', 'TRANSCRIPTS.json', 'INSPECTION.json', 'RUN_SUMMARY.json')
    manifest = [pin(out / 'generated' / name, 'generated/' + name) for name in generated_names]
    command = 'python scripts/tier1_sourced_crib_affine_wheel.py --root . --out results/tier1_sourced_crib_affine_wheel_FRESH_REGEN --stage '
    commands = [command + stage for stage in ('prepare', 'run', 'read', 'finalize')]
    result = {'schema': 'sourced_affine_wheel_result_v1', 'date': '2026-10-11',
              'status': status, 'counts': counts, 'equation': EQUATION, 'inverse': INVERSE,
              'recovery': RECOVERY, 'frame': FRAME, 'executed_source': inputs['executed_source'],
              'source_after_Eye': 'Unchanged; matches prepared source and executed snapshot.',
              'registry_sha256': REGISTRY_SHA, 'source_packet_sha256': PACKET_SHA,
              'source_origins': 56, 'distinct_prefixes': 38, 'fixed_ordered_alphabets': 29,
              'Eye_pin': summary['Eye_pin'], 'controls': inputs['controls_before_Eye'],
              'first_contradiction_cipher_index_counts': summary['first_contradiction_cipher_index_counts'],
              'inspection': inspection, 'generated_manifest': manifest,
              'regeneration': commands, 'dependencies': 'Python3 standard library only',
              'control_seed': 2026101123, 'actual_nulls_or_optimization': 0,
              'scope': 'Only these fixed83 orders,all38 sourced windows,two groups and exact observedc1/c2 affine wheel; no broader family exclusion.',
              'limits': inputs['interpretation_limits'] + [
                  'Unsupported prefixes are unexecuted capacity rows, not negative cipher evidence.',
                  'Shared crib gaps duplicate evidence; deriving the same key in three messages is not independent validation.',
                  'Complete printable output and roundtrip alone would not establish coherent plaintext.']}
    write_json(out / 'RESULT.json', result)
    write_json(out / 'READING.json', {'counts': {k: counts[k] for k in (
        'all9_sets_actually_read', 'full_header14_body_outputs_read', 'unread_complete_keys',
        'coherent_uncribbed_passages')}, **inspection})
    (out / 'SCOPE_REGEN.md').write_bytes(('\n'.join([
        '# Sourced affine wheel - scope and regeneration', '', EQUATION, '', INVERSE, '', RECOVERY, '',
        'Fixed c0 metadata,c1 observed state,c2 first text;14 decoded header characters and bodyc16 carry c15. NoV, fitted coordinate map, cipher/offset/case menu, source repair, score, null or p-value.', '',
        f"Result {status}: {counts['eligible_attempts']} eligible of {counts['nominal_attempts']} nominal tuples; {counts['capacity_skips']} capacity rows; {counts['group_crib_hits']} crib hits; {counts['unique_complete_keys']} complete all-nine keys; {counts['message_decryptions']} full decryptions; {counts['full_header14_body_outputs_read']} outputs actually read.", '',
        'All29 fixed ordered alphabets and38 deduplicated source prefixes retain56 current-English/OctoberXML origins in the exact source packet. Current wording is not authenticated October2020 text. No historical supplied-word-pair credit. Allnine ciphertexts were already exposed.', '',
        'Four fresh identifiable A/B and complete plaintext controls, independent prefix-sum/Fermat and neighbor-gap oracles,6806 one-step inverse checks and framing/rank/A0/empty controls passed before actual Eye access. These are implementation controls, not a blind fitted-key gate.', '',
        'Use a fresh output folder. Source guards prevent post-preparation changes; actual run guard permits one run. Restore only the exact pinned local registry/source packet and canonical messages, with permitted notes/receipts. No old module is imported/executed. Review all candidate outputs after read; mark only actually read IDs before finalize if any exist.', '',
        '```text', *commands, '```', '',
        'Compact records: INPUTS.json, RESULT.json, KEY_TRIAL_ROWS.md, READING.json. Every attempt has complete assumptions/key/witness in ignored generated/ATTEMPTS.jsonl.gz. Seven ignored files are pinned by RESULT.generated_manifest. Source snapshot retains exact executed bytes. All compact files are below1MiB; root owns ledger/Git integration.'
    ]) + '\n').encode('utf-8'))
    print(json.dumps({'stage': 'finalized', 'status': status, 'counts': counts,
                      'source': inputs['executed_source']}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--stage', choices=('prepare', 'run', 'read', 'mark', 'finalize'), required=True)
    parser.add_argument('--ids')
    parser.add_argument('--assessment')
    parser.add_argument('--coherent', action='store_true')
    args = parser.parse_args()
    {'prepare': prepare, 'run': run, 'read': read_candidates, 'mark': mark,
     'finalize': finalize}[args.stage](args)


if __name__ == '__main__':
    main()
