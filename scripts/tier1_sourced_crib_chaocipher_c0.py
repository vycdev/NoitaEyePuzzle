#!/usr/bin/env python3
"""Fixed83 sourced Chaocipher, decoded c0 with crib beginning at c1.
Own standard-library implementation; no old module imports/execution.
prepare completes controls and pins before run may read canonical Eye input.
"""
import argparse
import collections
import datetime
import gzip
import hashlib
import json
import pathlib
import random

WORD = 'LUMIKKI'
MOD, MIDPOINT = 83, 41
REGISTRY = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
REGISTRY_SHA = '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'
PACKET = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
PACKET_SHA = 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'
INSTANCES = 'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
INSTANCES_SHA = 'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d'
CONTROL = 'results/chaocipher_rotation_source_20261011/CONTROL.json'
CONTROL_SHA = 'e506f2adf43877242f786feccbf23a594c4f49e924411b4617c5d61a112ee3b3'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
ORDER = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
GROUPS = (('A', ('east1', 'west1', 'east2'), 24), ('B', ('east4', 'west4', 'east5'), 20))
DOCS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
        'notes/DECRYPTION_ASSUMPTIONS.md', 'notes/CRIB_ATTACK_PLAN.md',
        'notes/PLAINTEXT_ALPHABETS.md', 'notes/SOURCED_OPENING_CRIBS.md',
        'results/sourced_opening_cribs_20261011/INPUTS.json',
        'results/sourced_opening_cribs_20261011/RESULT.json',
        'scripts/tier1_crib_chaocipher_rotation.py')
RULE = 'A=stableunique(LUMIKKI+P83);L0[i]=P83.index(A[i]);R0rho[i]=A[(i+rho)%83]. Equal current index selects cipher/plaintext. Left rotate usedj then move index1 to final41; right rotate usedj+1 then move index2 to final41.'
DERIVE = 'j0=index_L0(c0);L1=leftupdate(L0,j0);Q=rightupdate(identity0..82,j0);j1=index_L1(c1);alpha=index_A(crib0);rho=(alpha-Q[j1])mod83. Derived p0=A[(rho+j0)mod83],never guessed. Require one rho across all3 and every whole crib character.'
FRAME = {'direction': 'canonical forward', 'cipher_coordinates': 'literal identity0..82',
         'first_plaintext_cipher_index': 0, 'c0': 'decoded ordinary event0; updates both books',
         'crib_first_cipher_index': 1, 'crib_first_plaintext_slot': 1,
         'metadata_indices': [], 'header_cipher_indices': '0..15', 'header_plaintext_slots': '0..15',
         'body_first_cipher_index': 16, 'body_first_plaintext_slot': 16,
         'body_entry': 'both books after all16 header updates; no reset',
         'original_message_reset': 'same L0,R0rho with one common rho for all9',
         'tail': 'decode/update every final ordinary symbol; no padding or special ending',
         'reserved_positions': [], 'deleted_slots': 0,
         'case_space_punctuation': 'exact unchanged source prefixes and fixed alphabet'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def pin(path, label=None):
    raw = path.read_bytes()
    lf = raw.replace(b'\r\n', b'\n')
    return {'path': label or str(path), 'bytes': len(raw), 'raw_sha256': sha(raw),
            'BOM_preserving_LF_bytes': len(lf), 'BOM_preserving_LF_sha256': sha(lf)}


def load(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('utf-8'))


def books(p, rho):
    assert len(p) == len(set(p)) == MOD and set(WORD) <= set(p) and 0 <= rho < MOD
    a = ''.join(dict.fromkeys(WORD + p))
    assert len(a) == MOD
    return a, [p.index(ch) for ch in a], list(a[rho:] + a[:rho])


def deal(book, rotation, removed, midpoint):
    rotation %= len(book)
    result = list(book[rotation:]) + list(book[:rotation])
    result.insert(midpoint, result.pop(removed))
    return result


def update(left, right, j, midpoint=MIDPOINT):
    return deal(left, j, 1, midpoint), deal(right, j + 1, 2, midpoint)


def oracle_deal(book, rotation, removed, midpoint):
    # Independent new-position -> old-position calculation, no slices/pop/insert.
    n = len(book)
    result = []
    for new in range(n):
        if new == midpoint:
            old = removed
        else:
            shortened = new - int(new > midpoint)
            old = shortened + int(shortened >= removed)
        result.append(book[(old + rotation) % n])
    return result


def oracle_update(left, right, j, midpoint=MIDPOINT):
    return oracle_deal(left, j, 1, midpoint), oracle_deal(right, j + 1, 2, midpoint)


def encrypt(text, left, right, midpoint=MIDPOINT, oracle=False):
    left, right = list(left), list(right)
    result = []
    advance = oracle_update if oracle else update
    for ch in text:
        j = right.index(ch)
        result.append(left[j])
        left, right = advance(left, right, j, midpoint)
    return result, left, right


def decrypt(cipher, left, right, midpoint=MIDPOINT):
    left, right = list(left), list(right)
    result = []
    for c in cipher:
        j = left.index(c)
        result.append(right[j])
        left, right = update(left, right, j, midpoint)
    return ''.join(result), left, right


def recover(p, crib, observed):
    assert crib and len(observed) == len(crib) + 1
    a, left0, unused = books(p, 0)
    j0 = left0.index(observed[0])
    left1 = deal(left0, j0, 1, MIDPOINT)
    q = deal(list(range(MOD)), j0 + 1, 2, MIDPOINT)
    j1 = left1.index(observed[1])
    alpha = a.index(crib[0])
    rho = (alpha - q[j1]) % MOD
    unused, left, right = books(p, rho)
    decoded, final_left, final_right = decrypt(observed, left, right)
    assert decoded[0] == a[(rho + j0) % MOD] and decoded[1] == crib[0]
    errors = [i for i, (expected, actual) in enumerate(zip(crib, decoded[1:])) if expected != actual]
    witness = None
    if errors:
        i = errors[0]
        witness = {'crib_slot_zero_based': i, 'plaintext_slot': i + 1,
                   'cipher_index': i + 1, 'observed_label': observed[i + 1],
                   'imposed_character': crib[i], 'decoded_character': decoded[i + 1]}
    return {'actual_rho': rho, 'free_key_entries': [],
            'initial_key': {'left': left, 'right': ''.join(right), 'rho': rho},
            'derivation': {'c0': observed[0], 'c1': observed[1], 'j0': j0, 'L1': left1,
                           'Q': q, 'j1': j1, 'alpha': alpha, 'Q_at_j1': q[j1]},
            'derived_p0': decoded[0], 'prefix_including_p0': decoded,
            'decoded_whole_crib': decoded[1:], 'whole_crib_consistent': not errors,
            'contradiction_crib_slots': errors,
            'contradiction_cipher_indices': [i + 1 for i in errors],
            'first_contradiction': witness,
            'status': 'MESSAGE CRIB HIT' if not errors else 'NOTHING:message_crib_contradiction'}


def registry(data):
    alphabets = data['alphabets']
    assert len(alphabets) == 29 and len({a['characters'] for a in alphabets}) == 29
    assert [a['id'] for a in alphabets] == [f'P83-{i:03d}' for i in range(1, 30)]
    for a in alphabets:
        p = a['characters']
        assert a['size'] == len(p) == len(set(p)) == MOD
        assert a['UTF8_sha256'] == sha(p.encode('utf-8'))
        assert a['codepoints'] == [f'U+{ord(ch):04X}' for ch in p]
    return alphabets


def controls(primary, alphabets):
    c = primary['control26']
    l, r = list(c['left']), list(c['right'])
    wire, unused_l, unused_r = encrypt(c['plaintext'], l, r, 13)
    assert ''.join(wire) == c['ciphertext']
    assert decrypt(list(c['ciphertext']), l, r, 13)[0] == c['plaintext']
    first_w, wl, wr = encrypt('W', l, r, 13)
    assert ''.join(wl) == c['after_first_W_left'] and ''.join(wr) == c['after_first_W_right']
    first_a, al, ar = encrypt('A', l, r, 13)
    assert ''.join(first_a) == c['single_A_ciphertext']
    assert ''.join(al) == c['after_single_A_left'] and ''.join(ar) == c['after_single_A_right']
    oracle_checks = 0
    for n, midpoint in ((5, 2), (26, 13), (83, 41)):
        for j in range(n):
            actual = update(list(range(n)), list(reversed(range(n))), j, midpoint)
            assert actual == oracle_update(list(range(n)), list(reversed(range(n))), j, midpoint)
            assert all(sorted(b) == list(range(n)) for b in actual)
            oracle_checks += 1
    p = next(a['characters'] for a in alphabets if a['id'] == 'P83-015')
    a, l0, unused_r = books(p, 0)
    q_checks = 0
    for j0 in range(MOD):
        q = deal(list(range(MOD)), j0 + 1, 2, MIDPOINT)
        assert q == oracle_deal(list(range(MOD)), j0 + 1, 2, MIDPOINT)
        for rho in range(MOD):
            unused, l, r = books(p, rho)
            actual = deal(r, j0 + 1, 2, MIDPOINT)
            assert actual == [a[(rho + source_index) % MOD] for source_index in q]
            q_checks += 1
    rng = random.Random(2026101127)
    rhos = rng.sample(range(MOD), 4)
    prefixes = ('Emerald Tablet - vo', 'Heed my warning or ', 'Secretorum Hermetis', 'Map of Gnosis')
    tails = (' The supplied control continues with exact case.',
             'use this known key test. Keep every SPACE.',
             ' T\u00c4M\u00c4 ON KOETEKSTI. \u00c4l\u00e4 muuta v\u00e4lej\u00e4.',
             ' A complete key permits this test. 0123456789.')
    initial_chars = ('X', '\u00c5', '?')
    fixtures, ignore_c0_differs = [], False
    for fid, (rho, crib, tail) in enumerate(zip(rhos, prefixes, tails), 1):
        contexts = []
        unused, left, right = books(p, rho)
        for initial in initial_chars:
            text = initial + crib + tail
            assert set(text) <= set(p)
            wire, final_l, final_r = encrypt(text, left, right, oracle=True)
            rec = recover(p, crib, wire[:len(crib) + 1])
            assert rec['actual_rho'] == rho and rec['whole_crib_consistent']
            decoded, dl, dr = decrypt(wire, left, right)
            assert decoded == text and (dl, dr) == (final_l, final_r)
            assert encrypt(decoded, left, right)[0] == wire
            header, hl, hr = encrypt(decoded[:16], left, right)
            assert header == wire[:16]
            assert encrypt(decoded[16:], hl, hr)[0] == wire[16:]
            assert decrypt(wire[16:], hl, hr)[0] == decoded[16:]
            assert decrypt(wire, left, right)[0] == text
            ignore_c0_differs |= decrypt(wire[1:], left, right)[0] != text[1:]
            contexts.append({'initial_plaintext': initial, 'c0': wire[0], 'rho': rec['actual_rho'],
                             'derived_p0': rec['derived_p0'], 'plaintext': text,
                             'ciphertext': wire, 'exact_full_plaintext': True,
                             'ordinary_full_and_carried_body_reencryption': True,
                             'derivation': rec['derivation']})
        assert len({x['c0'] for x in contexts}) == 3
        assert len({x['rho'] for x in contexts}) == 1
        fixtures.append({'id': fid, 'actual_rho': rho, 'crib': crib,
                         'three_varied_c0_contexts': contexts, 'exact_rotation_recovery': True})
    assert ignore_c0_differs
    unused, left, right = books(p, rhos[0])
    assert encrypt('', left, right) == ([], left, right)
    assert decrypt([], left, right) == ('', left, right)
    for j in range(MOD):
        wire, fl, fr = encrypt(right[j], left, right)
        assert wire == [left[j]] and decrypt(wire, left, right) == (right[j], fl, fr)
    sequential = ''.join(right)
    wire, fl, fr = encrypt(sequential, left, right)
    assert encrypt(sequential, left, right, oracle=True) == (wire, fl, fr)
    assert decrypt(wire, left, right) == (sequential, fl, fr)
    first = right[0]
    initial_c = left[0]
    unused, l1, r1 = encrypt(first, left, right)
    second = r1[l1.index(initial_c)]
    repeated = encrypt(first + second, left, right)[0]
    assert repeated == [initial_c, initial_c]
    return {'status': 'PASS', 'published26_vector_and_W_A_states': True,
            'independent_positional_update_oracle_checks': oracle_checks,
            'identity_Q_rotation_checks': q_checks,
            'fresh_exact_rho_fulltext_recoveries': 4, 'varied_c0_contexts': 12,
            'synthetic_seed': 2026101127, 'fixtures': fixtures,
            'all83_initial_positions_and_sequential_roundtrip': True,
            'empty_reset_end_header16_carry': True, 'dropping_c0_changes_control_text': True,
            'adjacent_repeat_witness': {'plaintext': first + second, 'ciphertext': repeated},
            'limitations': 'Known supplied numerical/character controls,not a blinded or fitted-key recovery gate. Published vector is26 only;83 midpoint/book/frame are our assumptions.'}


def capacity(p, crib, limit):
    missing = [{'character': ch, 'codepoint': f'U+{ord(ch):04X}'}
               for ch in sorted(set(crib['text']) - set(p), key=ord)]
    word_missing = sorted(set(WORD) - set(p), key=ord)
    reasons = (['unsupported_crib'] if missing else []) + (['unsupported_word'] if word_missing else [])
    if len(crib['text']) > limit:
        reasons.append('whole_crib_exceeds_shared_run')
    return {'eligible': not reasons, 'reasons': reasons, 'unsupported_crib_characters': missing,
            'unsupported_word_characters': word_missing, 'whole_crib_length': len(crib['text']),
            'crib_cipher_start': 1, 'shared_c1_capacity': limit}


def prepare(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    assert not out.exists(), 'Use a fresh output folder; preserve historical results.'
    assert sha((root / REGISTRY).read_bytes()) == REGISTRY_SHA
    assert sha((root / PACKET).read_bytes()) == PACKET_SHA
    assert sha((root / INSTANCES).read_bytes()) == INSTANCES_SHA
    assert sha((root / CONTROL).read_bytes()) == CONTROL_SHA
    alphabets = registry(load(root / REGISTRY))
    primary = load(root / CONTROL)
    checks = controls(primary, alphabets)  # no actual Eye input
    packet, sources = load(root / PACKET), load(root / INSTANCES)
    cribs = packet['cribs']
    assert len(cribs) == 38 and len({c['text'] for c in cribs}) == 38
    assert [c['id'] for c in cribs] == [f'SOC{i:03d}' for i in range(1, 39)]
    assert len(sources['source_instances']) == 56
    for c in cribs:
        assert 1 <= len(c['text']) <= 19 and len(c['text']) == c['length_codepoints']
        assert sha(c['text'].encode('utf-8')) == c['UTF8_sha256']
        assert [a['id'] for a in alphabets if set(c['text']) <= set(a['characters'])] == c['eligible_alphabet_ids']
    preflight = [{'alphabet_id': a['id'], 'crib_id': c['id'], 'group_id': gid,
                  **capacity(a['characters'], c, limit)}
                 for a in alphabets for c in cribs for gid, unused, limit in GROUPS]
    source = pathlib.Path(__file__).resolve()
    raw = source.read_bytes()
    assert b'\r' not in raw and raw.endswith(b'\n') and not raw.endswith(b'\n\n')
    generated = out / 'generated'
    generated.mkdir(parents=True)
    (generated / 'EXECUTED_SOURCE.py').write_bytes(raw)
    save(generated / 'CONTROLS.json', checks)
    save(generated / 'CAPACITY_PREFLIGHT.json', preflight)
    inputs = {'schema': 'sourced_chaocipher_c0_inputs_v1', 'date': '2026-10-11',
              'prepared_utc': now(), 'executed_source': pin(source),
              'input_allowlist_pins': [pin(root / name, name) for name in (*DOCS, REGISTRY, PACKET, INSTANCES, CONTROL)],
              'owned_paths': ['scripts/tier1_sourced_crib_chaocipher_c0.py',
                              'results/tier1_sourced_crib_chaocipher_c0_20261011/'],
              'rule': RULE, 'derivation': DERIVE, 'frame': FRAME, 'fixed_word': WORD,
              'unknown_key': 'rho only,0..82; no left rotation/freebook entries/other word',
              'complete_key_equivalence': 'Exact initial numeric left book,initial character right book,midpoint41 and full decodedc0 frame.',
              'alphabet_registry': {'path': REGISTRY, 'raw_sha256': REGISTRY_SHA,
                                    'IDs': [a['id'] for a in alphabets]},
              'source_prefix_packet': {'path': PACKET, 'raw_sha256': PACKET_SHA,
                                       'IDs': [c['id'] for c in cribs], 'assumptions': packet['assumptions']},
              'source_origins': {'path': INSTANCES, 'raw_sha256': INSTANCES_SHA,
                                 'origins': 56, 'distinct_execution_prefixes': 38},
              'primary26_source': primary['source'], 'primary26_control_pin': pin(root / CONTROL, CONTROL),
              'controls_before_Eye': {'status': 'PASS', 'fresh_exact_rho_fulltext_recoveries': 4,
                                      'varied_c0_contexts': 12, 'synthetic_seed': 2026101127},
              'pre_Eye_capacity': {'nominal_attempts': len(preflight),
                                  'eligible_attempts': sum(x['eligible'] for x in preflight),
                                  'capacity_skips': sum(not x['eligible'] for x in preflight)},
              'future_actual_input': {'path': EYE, 'bytes': 834847, 'raw_sha256': EYE_SHA,
                                      'schema': 'ordered messages dict; exact canonical keys and values field'},
              'message_order': list(ORDER),
              'groups': [{'id': gid, 'messages': list(mids), 'shared_c1_run': limit}
                         for gid, mids, limit in GROUPS],
              'duplicate_disposition': 'Earlier fixed83 rotation screen ignores c0. Historical decodedc0 trials use30-readable,repeated or unequal83/82 books. This exact fixedLUMIKKI/P83/sourcecrib/unknownrho/decodedc0 tuple is not recorded. Old source read only,never executed/imported. Simultaneous left/right rotations would be exact aliases and are not enumerated.',
              'limits': ['Current English source wording not authenticated for October2020; no Finnish column.',
                         'Crib compatibility is imposed,not independent plaintext confirmation.',
                         'Ordinary83 Chaocipher permits adjacent repeats and supplies no universal actualisomorph/flatness/mod101 guarantee.',
                         'Midpoint41,keyword book recipe and decodedc0 framing are our adaptation,not Noita source or historical83 protocol.',
                         'Allnine previously exposed;0 supplied-word-pair credit and no blind/fitted-key gate claim.'],
              'privacy': 'Only exact named notes/registry/packet/control and canonical messages after controls. No private/broad raw/results/scratch/truth search,oldmoduleexecution,fetch,scorer,null,pvalue,solver,review,freeze,map or game/native code.'}
    save(out / 'INPUTS.json', inputs)
    print(json.dumps({'stage': 'prepared', 'controls': 'PASS', 'source': inputs['executed_source'],
                      **inputs['pre_Eye_capacity']}, ensure_ascii=True))


def guard(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    inputs = load(out / 'INPUTS.json')
    raw = pathlib.Path(__file__).resolve().read_bytes()
    assert sha(raw) == inputs['executed_source']['raw_sha256']
    assert raw == (out / 'generated/EXECUTED_SOURCE.py').read_bytes()
    assert load(out / 'generated/CONTROLS.json')['status'] == 'PASS'
    for name, expected in ((REGISTRY, REGISTRY_SHA), (PACKET, PACKET_SHA), (INSTANCES, INSTANCES_SHA), (CONTROL, CONTROL_SHA)):
        assert sha((root / name).read_bytes()) == expected
    return root, out, inputs


def run(args):
    root, out, inputs = guard(args)
    assert not (out / 'generated/ATTEMPTS.jsonl.gz').exists(), 'One unchanged actual run only.'
    raw = (root / EYE).read_bytes()  # first actual input access after saved controls/source
    assert len(raw) == 834847 and sha(raw) == EYE_SHA
    data = json.loads(raw)
    messages = data['messages']
    assert isinstance(messages, dict) and list(messages) == list(ORDER)
    values = {mid: messages[mid]['values'] for mid in ORDER}
    assert tuple(len(values[mid]) for mid in ORDER) == LENGTHS
    assert all(type(seq) is list and all(type(c) is int and 0 <= c < MOD for c in seq)
               for seq in values.values())
    assert set(c for seq in values.values() for c in seq) == set(range(MOD))
    for gid, mids, limit in GROUPS:
        assert all(values[mid][1:limit + 1] == values[mids[0]][1:limit + 1] for mid in mids)
        assert len({values[mid][limit + 1] for mid in mids}) > 1
        assert len({values[mid][0] for mid in mids}) == 3
    alphabets = registry(load(root / REGISTRY))
    cribs = load(root / PACKET)['cribs']
    counts = {k: 0 for k in ('nominal_attempts', 'capacity_skips', 'eligible_attempts',
                             'message_rotation_derivations', 'message_prefix_decodes', 'prefix_decoded_slots',
                             'individual_message_crib_matches', 'common_rho_disagreements',
                             'common_rho_crib_contradictions', 'group_crib_hits', 'unique_complete_keys',
                             'hit_aliases', 'all9_decryption_sets', 'message_full_decryptions',
                             'full_plaintext_slots', 'header_plaintext_slots', 'body_plaintext_slots',
                             'ordinary_full_reencryptions', 'ordinary_carried_body_reencryptions',
                             'numeric_wire_replays')}
    records, candidates, derived_keys = [], {}, set()
    first_witnesses = collections.Counter()
    rows = ['# Decoded-c0 sourced Chaocipher crib attempts', '',
            'All29 fixed83 orders x38 unchanged SOC prefixes x2 groups. Full assumptions,actual rotations,derivedp0,Q and contradiction witnesses are preserved in generated/ATTEMPTS.jsonl.gz. Source/ciphertext groups reuse known information. Crib compatibility is not readable plaintext confirmation.', '',
            '| Attempt | Alphabet | Group | Crib | Status | Derived rho by message | First individual crib contradiction c-index | Candidate |',
            '|---|---|---|---|---|---|---:|---|']
    for a in alphabets:
        p = a['characters']
        for crib in cribs:
            for gid, mids, limit in GROUPS:
                attempt_id = f"{a['id']}-{gid}-{crib['id']}"
                cap = capacity(p, crib, limit)
                counts['nominal_attempts'] += 1
                record = {'attempt_id': attempt_id, 'family': 'fixed83_chaocipher_decodedc0',
                          'executed_source_sha256': inputs['executed_source']['raw_sha256'],
                          'rule': RULE, 'derivation': DERIVE, 'frame': FRAME,
                          '83_adaptation': {'N': MOD, 'midpoint': MIDPOINT,
                                            'cipher_labels': 'identity0..82', 'ordinary_positions': 'all0..82',
                                            'reserved': [], 'repeat_prevention': 'none'},
                          'alphabet': {'id': a['id'], 'characters': p, 'ordering': a['ordering'],
                                       'UTF8_sha256': a['UTF8_sha256'], 'registry_raw_sha256': REGISTRY_SHA},
                          'crib': {'id': crib['id'], 'text': crib['text'], 'length': len(crib['text']),
                                   'UTF8_sha256': crib['UTF8_sha256'],
                                   'source_instance_ids': crib['source_instance_ids'],
                                   'packet_path': PACKET, 'packet_raw_sha256': PACKET_SHA,
                                   'source_instance_path': INSTANCES, 'source_instance_raw_sha256': INSTANCES_SHA,
                                   'normalization': 'Unchanged packet case and first19; no additional transformations.',
                                   'first_cipher_index': 1, 'whole_crib_required': True},
                          'group': {'id': gid, 'messages': list(mids), 'shared_c1_run': limit},
                          'key_rule': {'fixed_word': WORD, 'unknown': 'rho0..82 only',
                                       'common_rho_all9': True, 'p0': 'derived,not guessed',
                                       'no_free_book_entries': True},
                          'capacity': cap, 'message_recoveries': None,
                          'common_rho': None, 'candidate_id': None, 'new_full_decryption_credit': 0}
                first_index, candidate_id, displayed = None, '-', 'NONE'
                if not cap['eligible']:
                    status = 'UNCLEAR:capacity'
                    counts['capacity_skips'] += 1
                else:
                    counts['eligible_attempts'] += 1
                    recovered = {mid: recover(p, crib['text'], values[mid][:len(crib['text']) + 1]) for mid in mids}
                    record['message_recoveries'] = recovered
                    rho_by_message = {mid: rec['actual_rho'] for mid, rec in recovered.items()}
                    record['rho_by_message'] = rho_by_message
                    common = len(set(rho_by_message.values())) == 1
                    record['common_rho'] = common
                    counts['message_rotation_derivations'] += 3
                    counts['message_prefix_decodes'] += 3
                    counts['prefix_decoded_slots'] += 3 * (len(crib['text']) + 1)
                    counts['individual_message_crib_matches'] += sum(rec['whole_crib_consistent'] for rec in recovered.values())
                    displayed = ','.join(f'{mid}:{rho}' for mid, rho in rho_by_message.items())
                    first_errors = [rec['first_contradiction']['cipher_index']
                                    for rec in recovered.values() if rec['first_contradiction'] is not None]
                    first_index = min(first_errors) if first_errors else None
                    if first_index is not None:
                        first_witnesses[first_index] += 1
                    for rec in recovered.values():
                        derived_keys.add((tuple(rec['initial_key']['left']), rec['initial_key']['right']))
                    if not common:
                        status = 'NOTHING:rho_disagreement'
                        counts['common_rho_disagreements'] += 1
                        record['group_failure_witness'] = {'reason': 'No one initial right rotation matches all first crib characters after distinctc0 contexts.', 'rho_by_message': rho_by_message}
                    elif not all(rec['whole_crib_consistent'] for rec in recovered.values()):
                        status = 'NOTHING:whole_crib_contradiction'
                        counts['common_rho_crib_contradictions'] += 1
                    else:
                        counts['group_crib_hits'] += 1
                        first = recovered[mids[0]]
                        fingerprint = (tuple(first['initial_key']['left']), first['initial_key']['right'],
                                       json.dumps(FRAME, sort_keys=True), MIDPOINT)
                        if fingerprint in candidates:
                            candidate = candidates[fingerprint]
                            status = 'CRIB HIT:alias'
                            counts['hit_aliases'] += 1
                        else:
                            candidate = {'id': f'C{len(candidates) + 1:04d}', 'alphabet': a,
                                         'rho': first['actual_rho'], 'initial_key': first['initial_key'],
                                         'origins': []}
                            candidates[fingerprint] = candidate
                            counts['unique_complete_keys'] += 1
                            status = 'CRIB HIT:unique'
                            record['new_full_decryption_credit'] = 1
                        candidate['origins'].append(attempt_id)
                        candidate_id = candidate['id']
                        record['candidate_id'] = candidate_id
                record['status'] = status
                records.append(record)
                rows.append(f"| {attempt_id} | {a['id']} | {gid} | {crib['id']} | {status} | {displayed} | {first_index if first_index is not None else '-'} | {candidate_id} |")
    counts['distinct_complete_initial_keys_before_filter'] = len(derived_keys)
    attempts_raw = b''.join((json.dumps(rec, ensure_ascii=True, separators=(',', ':')) + '\n').encode('utf-8') for rec in records)
    (out / 'generated/ATTEMPTS.jsonl.gz').write_bytes(gzip.compress(attempts_raw, mtime=0))
    (out / 'KEY_TRIAL_ROWS.md').write_bytes(('\n'.join(rows) + '\n').encode('utf-8'))
    transcripts = []
    for candidate in candidates.values():
        p = candidate['alphabet']['characters']
        a, left, right = books(p, candidate['rho'])
        assert left == candidate['initial_key']['left'] and ''.join(right) == candidate['initial_key']['right']
        messages = []
        for mid in ORDER:
            observed = values[mid]
            decoded, final_l, final_r = decrypt(observed, left, right)
            assert len(decoded) == len(observed)
            ordinary, el, er = encrypt(decoded, left, right)
            assert ordinary == observed and (el, er) == (final_l, final_r)
            header, hl, hr = encrypt(decoded[:16], left, right)
            assert header == observed[:16]
            body, bl, br = encrypt(decoded[16:], hl, hr)
            assert body == observed[16:] and (bl, br) == (final_l, final_r)
            assert decrypt(observed[16:], hl, hr)[0] == decoded[16:]
            # Numerical wire replay uses observed positions, separately from text encoding.
            wl, wr, wire = list(left), list(right), []
            for c in observed:
                j = wl.index(c)
                wire.append(wl[j])
                wl, wr = update(wl, wr, j)
            assert wire == observed and (wl, wr) == (final_l, final_r)
            messages.append({'message_id': mid, 'FULL': decoded, 'header16': decoded[:16],
                             'BODY': decoded[16:], 'decoded_slots': len(decoded),
                             'derived_p0': decoded[0], 'UNKNOWN_slots': 0,
                             'ordinary_full_reencryption': True,
                             'ordinary_carried_body_reencryption': True,
                             'numeric_wire_replay': True})
            counts['message_full_decryptions'] += 1
            counts['full_plaintext_slots'] += len(decoded)
            counts['header_plaintext_slots'] += 16
            counts['body_plaintext_slots'] += len(decoded) - 16
            counts['ordinary_full_reencryptions'] += 1
            counts['ordinary_carried_body_reencryptions'] += 1
            counts['numeric_wire_replays'] += 1
        counts['all9_decryption_sets'] += 1
        transcripts.append({'id': candidate['id'], 'alphabet_id': candidate['alphabet']['id'],
                            'alphabet_UTF8_sha256': candidate['alphabet']['UTF8_sha256'],
                            'actual_rho': candidate['rho'], 'initial_key': candidate['initial_key'],
                            'origins': candidate['origins'], 'frame': FRAME, 'messages': messages})
    save(out / 'generated/TRANSCRIPTS.json', {'candidates': transcripts, 'frame': FRAME})
    save(out / 'generated/INSPECTION.json', {'read_candidate_ids': [], 'coherent_candidate_ids': [],
         'assessment': 'No whole-group crib hit,therefore no full candidate text to inspect.' if not transcripts else 'Awaiting actual full/header/body reading.'})
    save(out / 'generated/RUN_SUMMARY.json', {'executed_at_UTC': now(), 'counts': counts,
         'actual_Eye_pin': pin(root / EYE, EYE),
         'group_geometry': {gid: {'messages': list(mids), 'shared_c1_capacity': limit,
                                 'distinct_c0': len({values[mid][0] for mid in mids})}
                            for gid, mids, limit in GROUPS},
         'first_individual_whole_crib_contradiction_cipher_index_histogram': dict(sorted(first_witnesses.items())),
         'uncompressed_attempt_bytes': len(attempts_raw),
         'unchanged_source_after_Eye_access': True})
    print(json.dumps({'run': 'complete', 'counts': counts,
          'first_contradictions': dict(sorted(first_witnesses.items()))}, ensure_ascii=True))


def read_candidates(args):
    root, out, inputs = guard(args)
    data = load(out / 'generated/TRANSCRIPTS.json')
    wanted = set(args.ids or [c['id'] for c in data['candidates']])
    assert wanted <= {c['id'] for c in data['candidates']}
    selected = [c for c in data['candidates'] if c['id'] in wanted]
    print(json.dumps({'candidate_count': len(selected), 'candidates': selected}, ensure_ascii=True, indent=2))


def mark(args):
    root, out, inputs = guard(args)
    available = {c['id'] for c in load(out / 'generated/TRANSCRIPTS.json')['candidates']}
    assert args.ids and set(args.ids) <= available and args.assessment
    inspection = load(out / 'generated/INSPECTION.json')
    inspection['read_candidate_ids'] = sorted(set(inspection['read_candidate_ids']) | set(args.ids))
    if args.coherent:
        inspection['coherent_candidate_ids'] = sorted(set(inspection['coherent_candidate_ids']) | set(args.ids))
    inspection['assessment'] = args.assessment
    inspection['last_actual_read_mark_UTC'] = now()
    save(out / 'generated/INSPECTION.json', inspection)
    print(json.dumps(inspection, ensure_ascii=True))


def finalize(args):
    root, out, inputs = guard(args)
    assert not (out / 'RESULT.json').exists(), 'Historical result must not be overwritten.'
    summary = load(out / 'generated/RUN_SUMMARY.json')
    inspection = load(out / 'generated/INSPECTION.json')
    transcripts = load(out / 'generated/TRANSCRIPTS.json')['candidates']
    all_ids = {c['id'] for c in transcripts}
    read_ids, coherent_ids = set(inspection['read_candidate_ids']), set(inspection['coherent_candidate_ids'])
    assert coherent_ids <= read_ids <= all_ids
    counts = dict(summary['counts'])
    counts.update({'actually_read_candidate_sets': len(read_ids), 'actually_read_full_header_body_outputs': 9 * len(read_ids),
                   'unread_candidate_sets': len(all_ids - read_ids), 'coherent_candidate_sets': len(coherent_ids),
                   'new_historical_supplied_word_pair_credit': 0, 'nulls': 0, 'p_values': 0})
    status = 'SIGNAL' if coherent_ids else ('UNCLEAR' if all_ids - read_ids else 'NOTHING')
    generated = ('EXECUTED_SOURCE.py', 'CONTROLS.json', 'CAPACITY_PREFLIGHT.json', 'ATTEMPTS.jsonl.gz',
                 'TRANSCRIPTS.json', 'INSPECTION.json', 'RUN_SUMMARY.json')
    manifest = [pin(out / 'generated' / name, 'generated/' + name) for name in generated]
    command = 'python scripts/tier1_sourced_crib_chaocipher_c0.py --root . --out results/tier1_sourced_crib_chaocipher_c0_FRESH_REGEN --stage '
    commands = {stage: command + stage for stage in ('prepare', 'run', 'read', 'finalize')}
    commands['mark_actual_read_candidates_only'] = command + 'mark --ids C0001 --assessment "Actual full/header/body reading assessment"'
    result = {'schema': 'sourced_crib_chaocipher_decoded_c0_tier1_v1', 'status': status,
              'scope': 'Exactly29 fixed P83 inventories x38 unchanged sourced prefixes x2 groups; fixed LUMIKKI books,only rho unknown;decodedc0 cribc1.',
              'rule': RULE, 'derivation': DERIVE, 'frame': FRAME, 'counts': counts,
              'source': inputs['executed_source'], 'source_immutability': {'unchanged_source_after_Eye_access': True,
                 'executed_snapshot': 'generated/EXECUTED_SOURCE.py', 'snapshot_matches_current_source': True},
              'registry_pin': inputs['alphabet_registry'], 'source_packet_pin': inputs['source_prefix_packet'],
              'source_instances_pin': inputs['source_origins'], 'primary26_control_pin': inputs['primary26_control_pin'],
              'pre_Eye_controls': inputs['controls_before_Eye'],
              'actual_Eye_pin': summary['actual_Eye_pin'], 'group_geometry': summary['group_geometry'],
              'first_individual_whole_crib_contradiction_cipher_index_histogram': summary['first_individual_whole_crib_contradiction_cipher_index_histogram'],
              'inspection': inspection,
              'interpretation': 'Whole-prefix consistency is necessary,not proof of intended plaintext. No complete key survives if group_crib_hits=0; unsupported tuples are capacity skips,not negative cipher evidence.',
              'limitations': ['Only fixed LUMIKKI keyword books and one right rotation with decodedc0/cribc1 were tested.',
                 'Published26 Chaocipher is a control only;83 midpoint/books/Noita association remain assumptions.',
                 'All83 ordinary positions permit adjacent repeated ciphertext; no universal no-repeat,flatness or mod101 explanation is claimed.',
                 'Initial-left label substitution is conditional on matching right book/actions; distinct c0 contexts may change states.',
                 'Current English localized source fields are not authenticated October2020 wording;no Finnish source column.',
                 'All nine inputs were already exposed;no held-out or blind validation,no statistical null,no family-level exclusion.',
                 'Generated per-attempt prefix text is diagnostic under imposed crib;uncribbed full candidates require actual reading and ordinary reencryption.'],
              'generated_manifest': manifest, 'regeneration_commands': commands,
              'dependencies': 'Python standard library only;exact pinned allowed local JSON/notes/primary control receipt',
              'seeds': {'synthetic_controls_only': 2026101127}, 'outside_allowlist_inputs': []}
    save(out / 'RESULT.json', result)
    save(out / 'READING.json', {'status': status, 'candidate_sets_available': len(all_ids),
         'candidate_sets_actually_read': len(read_ids), 'full_header_body_outputs_actually_read': 9 * len(read_ids),
         'read_candidate_ids': sorted(read_ids), 'coherent_candidate_ids': sorted(coherent_ids),
         'unread_candidate_ids': sorted(all_ids - read_ids), 'assessment': inspection['assessment'],
         'all83_printability_or_roundtrip_is_not_SIGNAL': True})
    scope = '# Decoded-c0 sourced Chaocipher scope and regeneration\n\n'
    scope += f"Result: {status}. {counts['nominal_attempts']} nominal tuples, {counts['eligible_attempts']} actual eligible group checks, {counts['capacity_skips']} source-capacity skips; {counts['group_crib_hits']} whole-group hits and {counts['unique_complete_keys']} surviving complete keys.\n\n"
    scope += RULE + '\n\n' + DERIVE + '\n\n'
    scope += 'c0 is decoded event0. Every original message resets to the same supplied initial books. The unchanged sourced crib starts c1; all16 header updates carry into c16 body. No metadata deletion,frame menu or tail omission.\n\n'
    scope += 'The prior two-initial-rotation c0-ignored proposal was a gauge alias and was not run. This scope processes c0 before imposing c1 plaintext,so its three message-specific contexts must derive one common rho. Original published26 vector validates the implementation only;83 midpoint and books are experimental assumptions.\n\n'
    scope += 'Exact source,controls and input receipt were saved before Eye access. Source bytes are unchanged after access. No old module imported/executed,no additional metadata inputs,no source downloads,no private fixture/no raw searches.\n\n'
    scope += 'Use a fresh output directory; historical outputs are guarded against overwrite. First prepare then run. Read every candidate FULL/header16/BODY output; only after actual inspection use mark with its exact IDs and assessment. If none exist,read reports zero. Finalize records the manifest.\n\n```powershell\n'
    scope += '\n'.join(commands[stage] for stage in ('prepare', 'run', 'read')) + '\n'
    scope += '# Only if candidates exist and were actually read:\n' + commands['mark_actual_read_candidates_only'] + '\n'
    scope += commands['finalize'] + '\n```\n\n'
    scope += 'Primary control source: Moshe Rubin, Chaocipher Revealed: The Algorithm (2010), as pinned by CONTROL.json. The original26 vector is not a verified83/Noita cipher. Current-English quoted fields retain their source provenance and wording limits. No statistical p-value,unspecified alphabet recovery or universal exclusion.\n'
    (out / 'SCOPE_REGEN.md').write_bytes(scope.encode('utf-8'))
    print(json.dumps({'status': status, 'counts': counts, 'compact_outputs': ['INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md', 'READING.json', 'SCOPE_REGEN.md']}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--stage', required=True, choices=('prepare', 'run', 'read', 'mark', 'finalize'))
    parser.add_argument('--ids', nargs='*')
    parser.add_argument('--assessment')
    parser.add_argument('--coherent', action='store_true')
    args = parser.parse_args()
    {'prepare': prepare, 'run': run, 'read': read_candidates, 'mark': mark, 'finalize': finalize}[args.stage](args)


if __name__ == '__main__':
    main()
