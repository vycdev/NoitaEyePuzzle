#!/usr/bin/env python3
"""Fixed FRONT83 sourced-crib rotation screen and arbitrary-deck partial reads.
prepare completes independent synthetic controls/source pins before Eye access.
Only local named inputs and own standard-library code; no old module execution.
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
import sys

N = 83
WORD = 'LUMIKKI'
UNKNOWN = chr(0x25A1)
SEED = 2026101137
REGISTRY = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
REGISTRY_SHA = '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'
PREFIXES = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
PREFIXES_SHA = 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'
INSTANCES = 'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
INSTANCES_SHA = 'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
MESSAGE_NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
ALIASES = dict(zip(MESSAGE_NAMES, ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')))
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
GROUPS = (('A', ('east1', 'west1', 'east2'), 24), ('B', ('east4', 'west4', 'east5'), 20))
DOCS = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
        'notes/CRIB_ATTACK_PLAN.md', 'notes/DECRYPTION_ASSUMPTIONS.md',
        'notes/PLAINTEXT_ALPHABETS.md', 'notes/SOURCED_OPENING_CRIBS.md',
        'results/sourced_opening_cribs_20261011/INPUTS.json',
        'results/sourced_opening_cribs_20261011/RESULT.json',
        'scripts/tier1_sourced_crib_move_back.py',
        'results/tier1_sourced_crib_move_back_20261011/RESULT.json')
RULE = {
    'family': 'Existing fixed-depth-insertion-deck at depth0; standard MTF,not a new cipher family.',
    'keyword': WORD, 'alphabet': 'All29 unchanged fixed83 registry orders; no character/order repair.',
    'initial_book': 'A=stableunique(LUMIKKI+P);Dbase=[index_P(x) for x in A].',
    'left_rotation': 'D_rho[v]=Dbase[(v+rho)%83].',
    'encryption': 'v=index_P(p);C=D[v];remove selected card and prepend at0.',
    'decryption': 'v=index_D(C);p=P[v];remove observed card and prepend at0.',
    'key_derivation': 'rho=(index_Dbase(c1)-index_P(crib[0]))%83; no free deck entries.',
    'key_rule_for_group': 'Derive per message and require one rho and the entire unchanged crib in all3.',
    'framing': 'c0 ignored metadata;c1 event0;header15 plaintext events c1..15;body c16 at text slot15 carries deck;full forward;common reset per original message.',
    'capacity': 'Unsupported symbols/keyword or whole crib beyond shared24/20 => zero cipher calculation/decode credit.',
    'tail': 'Every final singleton is an ordinary event; no padding,tail omission or incomplete code.',
    'repeat_limit': 'After event0,adjacent C repeats iff next plaintext is P[0];rank0 is supported.',
    'SPACE_first_annotation': 'All unchanged SOC prefixes contain SPACE after event0. For SPACE-first P this contradicts known no-adjacent repeats; still execute the declared eligible checks,no extra preclusion credit.',
    'isomorph': 'Same plaintext rank actions under card-label-substitution-related initial decks give substituted outputs;matching phases/reset required,converse not claimed.',
    'partial': 'Repeated C rank=count(distinct intervening cards since its latest event occurrence). First occurrences UNKNOWN;all83! initial decks,no completion.',
    'partial_header': 'Recency starts at c1,c0 excluded,includes all header events;body carries history,never resets.',
    'success': 'CRIB HIT is compatibility only;sustained coherent uncribbed FI/EN plus ordinary from-text reencryption is SIGNAL.',
    'reading': 'Complete hits must be read;all29x9 partial displays stay COMPUTED_UNREAD/UNCLEAR for root readers.',
    'limits': 'All9 exposed;no Noita authoring,flatness/mod101,universal no-repeat or novel-family claim.'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, relative=None):
    raw = path.read_bytes()
    return {'path': relative or str(path), 'bytes': len(raw), 'sha256': sha(raw)}


def write_json(path, value, exclusive=True):
    if exclusive:
        assert not path.exists(), 'Preserve historical output: ' + str(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def read_json(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def book(P):
    assert len(P) == len(set(P)) == N and set(WORD) <= set(P)
    chars = ''.join(dict.fromkeys(WORD + P))
    result = [P.index(ch) for ch in chars]
    assert sorted(result) == list(range(N))
    return result


def rotate(D, rho):
    assert 0 <= rho < len(D)
    return D[rho:] + D[:rho]


def advance(D, rank):
    result = D[:]
    result.insert(0, result.pop(rank))
    return result


def oracle_advance(D, rank):
    return [D[rank]] + [card for i, card in enumerate(D) if i != rank]


def inverse_update(new_state, rank):
    return [new_state[i + 1] if i < rank else new_state[0] if i == rank else new_state[i]
            for i in range(len(new_state))]


def encrypt(text, P, D):
    state, wire = D[:], []
    for ch in text:
        rank = P.index(ch)
        wire.append(state[rank])
        state = advance(state, rank)
    return wire, state


def oracle_encrypt(text, P, D):
    state, wire = D[:], []
    for ch in text:
        rank = next(i for i, symbol in enumerate(P) if symbol == ch)
        wire.append(state[rank])
        state = oracle_advance(state, rank)
    return wire, state


def decrypt(cards, P, D):
    state, text, ranks = D[:], [], []
    for card in cards:
        rank = state.index(card)
        text.append(P[rank]); ranks.append(rank)
        state = advance(state, rank)
    return ''.join(text), state, ranks


def recover_rho(first_card, first_char, P, Dbase):
    return (Dbase.index(first_card) - P.index(first_char)) % N


def partial_ranks(cards, n=N):
    last, ranks, witnesses = {}, [], []
    for t, card in enumerate(cards):
        if card not in last:
            ranks.append(None)
        else:
            s = last[card]
            other = sorted(set(cards[s + 1:t]))
            assert card not in other
            rank = len(other)
            assert 0 <= rank < n
            ranks.append(rank)
            witnesses.append({'event_index': t, 'canonical_cipher_index': t + 1,
                'card': card, 'previous_event_index': s, 'previous_canonical_cipher_index': s + 1,
                'distinct_intervening_cards': other, 'distinct_intervening_count': rank, 'rank': rank})
        last[card] = t
    return ranks, witnesses


def last_use_oracle(cards):
    last, ranks = {}, []
    for t, card in enumerate(cards):
        ranks.append(sum(age > last[card] for age in last.values()) if card in last else None)
        last[card] = t
    return ranks


def timestamp_deck_oracle(cards, D):
    last, ranks = {}, []
    for t, card in enumerate(cards):
        seen = sorted(last, key=last.get, reverse=True)
        unseen = [x for x in D if x not in last]
        state = seen + unseen
        ranks.append(state.index(card))
        last[card] = t
    return ranks


def literal_card_ranks(cards, D):
    state, ranks = D[:], []
    for card in cards:
        rank = state.index(card)
        ranks.append(rank)
        state = advance(state, rank)
    return ranks


def ordinary_checks(text, cards, P, D):
    wire, final_state = encrypt(text, P, D)
    assert wire == cards
    header_wire, header_state = encrypt(text[:15], P, D)
    assert header_wire == cards[:15]
    body_wire, body_final = encrypt(text[15:], P, header_state)
    assert body_wire == cards[15:] and body_final == final_state
    assert decrypt(cards[15:], P, header_state)[0] == text[15:]
    return {'ordinary_full_reencryption': True, 'ordinary_carried_body_reencryption': True,
            'header_state': header_state, 'final_state': final_state}


def controls(alphabets):
    by_id = {a['id']: a['characters'] for a in alphabets}
    rng = random.Random(SEED)
    rhos = rng.sample(range(N), 4)
    supplied = (
        ('P83-003', 'HEADER123456789 HELLO TRAVELLER! THIS IS A KNOWN KEY CONTROL.'),
        ('P83-015', 'HEADER123456789 T\u00c4M\u00c4 ON KOETEKSTI. S\u00c4ILYT\u00c4 KAIKKI MERKIT.'),
        ('P83-016', 'header123456789 This supplied text preserves Case, SPACE and marks.'),
        ('P83-025', 'HEADER123456789 T\u00c4M\u00c4 ON TOINEN TESTI! KEEP 0123456789.'))
    recovered = []
    for (aid, text), rho in zip(supplied, rhos):
        P = by_id[aid]; Dbase = book(P); D = rotate(Dbase, rho)
        assert set(text) <= set(P)
        wire, final = oracle_encrypt(text, P, D)
        actual_rho = recover_rho(wire[0], text[0], P, Dbase)
        assert actual_rho == rho
        decoded, decoded_final, ranks = decrypt(wire, P, rotate(Dbase, actual_rho))
        assert decoded == text and decoded_final == final
        checks = ordinary_checks(decoded, wire, P, D)
        assert checks['final_state'] == final
        for metadata in (0, 1, 82):
            wrapped = [metadata] + wire
            assert decrypt(wrapped[1:], P, D)[0] == text
            assert partial_ranks(wrapped[1:])[0] == partial_ranks(wire)[0]
        assert all((wire[t] == wire[t - 1]) == (ranks[t] == 0) for t in range(1, len(wire)))
        recovered.append({'alphabet_id': aid, 'planted_rho': rho, 'recovered_rho': actual_rho,
                          'planted_text': text, 'wire': wire, 'exact_full_text': True,
                          'ordinary_full_and_carried_body_reencryption': True,
                          'final_state': final})
    assert len({x['recovered_rho'] for x in recovered}) == 4
    P = by_id['P83-015']; D = rotate(book(P), rhos[0])
    update_checks = 0
    for size in (3, 5, 83):
        original = list(range(size))
        for rank in range(size):
            new = advance(original, rank)
            assert new == oracle_advance(original, rank)
            assert inverse_update(new, rank) == original and sorted(new) == original
            update_checks += 1
    for rank in range(N):
        wire, state = encrypt(P[rank], P, D)
        assert wire == [D[rank]] and decrypt(wire, P, D) == (P[rank], state, [rank])
    assert encrypt('', P, D) == ([], D) and decrypt([], P, D) == ('', D, [])
    all_symbols = P + P[-1] + P[0]
    wire, final = encrypt(all_symbols, P, D)
    assert oracle_encrypt(all_symbols, P, D) == (wire, final)
    assert decrypt(wire, P, D)[0] == all_symbols
    ordinary_checks(all_symbols, wire, P, D)
    repeat = encrypt(P[17] + P[0], P, D)[0]
    assert repeat[0] == repeat[1]
    aba = encrypt(P[1] * 3, P, D)[0]
    assert aba[0] == aba[2] and aba[0] != aba[1]
    g_values = rng.sample(range(N), N)
    g = dict(enumerate(g_values))
    substituted = [g[c] for c in D]
    other_wire, other_final = encrypt(all_symbols, P, substituted)
    assert other_wire == [g[c] for c in wire] and other_final == [g[c] for c in final]
    assert decrypt(other_wire, P, substituted)[0] == all_symbols
    assert partial_ranks(other_wire)[0] == partial_ranks(wire)[0]
    trace_checks, known_checks = 0, 0
    for initial in itertools.permutations(range(3)):
        for length in range(6):
            for trace in itertools.product(range(3), repeat=length):
                actual = literal_card_ranks(trace, list(initial))
                assert actual == timestamp_deck_oracle(trace, list(initial))
                inferred, unused_witnesses = partial_ranks(trace, 3)
                assert inferred == last_use_oracle(trace)
                for rank, expected in zip(inferred, actual):
                    if rank is not None:
                        assert rank == expected
                        known_checks += 1
                trace_checks += 1
    for fixture in range(8):
        initial = rng.sample(range(N), N)
        trace = initial + [initial[4], initial[8], initial[8], initial[4]] + [rng.randrange(N) for unused in range(170)]
        actual = literal_card_ranks(trace, initial)
        assert actual == timestamp_deck_oracle(trace, initial)
        inferred, unused_witnesses = partial_ranks(trace)
        assert inferred == last_use_oracle(trace)
        for rank, expected in zip(inferred, actual):
            if rank is not None:
                assert rank == expected
                known_checks += 1
        trace_checks += 1
    assert partial_ranks([]) == ([], []) and last_use_oracle([]) == []
    assert partial_ranks([4])[0] == [None]
    assert partial_ranks([4, 4])[0] == [None, 0]
    assert partial_ranks([4, 8, 4])[0] == [None, None, 1]
    assert partial_ranks([4, 8, 8, 4])[0] == [None, None, 0, 1]
    return {'status': 'PASS', 'seed': SEED, 'fresh_exact_rotation_full_plaintext_recoveries': recovered,
            'fresh_distinct_rho_controls': 4, 'independent_all_rank_update_inverse_checks': update_checks,
            'recency_timestamp_trace_checks': trace_checks, 'independent_known_repeated_rank_checks': known_checks,
            'all83_initial_ranks_and_output_labels': True, 'rank0_intentional_repeat': repeat,
            'rank1_ABA': aba, 'empty_singleton_endings_reset_header15_body_carry': True,
            'card_label_substitution_equivariance': True, 'c0_excluded_from_history': True,
            'arbitrary_initial_deck_recency_no_completion': True,
            'meaning': 'Synthetic supplied-key implementation controls only;not blinded recovery,Noita authorship or actual plaintext evidence.'}


def capacity(P, crib, limit):
    missing = sorted(set(crib['text']) - set(P), key=ord)
    reasons = ([] if not missing else ['unsupported_crib'])
    if not set(WORD) <= set(P):
        reasons.append('unsupported_keyword')
    if len(crib['text']) > limit:
        reasons.append('whole_crib_exceeds_shared_run')
    space_slot = crib['text'].find(' ', 1)
    return {'eligible': not reasons, 'reasons': reasons,
            'unsupported_crib': [{'character': ch, 'codepoint': f'U+{ord(ch):04X}'} for ch in missing],
            'whole_crib_length': len(crib['text']), 'shared_c1_capacity': limit,
            'SPACE_first_no_repeat_incompatibility': P[0] == ' ' and space_slot >= 1,
            'first_source_SPACE_slot': space_slot if P[0] == ' ' and space_slot >= 1 else None,
            'annotation_only_additional_preclusion_credit': 0}


def prepare(root, out):
    assert not out.exists(), 'Use fresh output;preserve prior receipts.'
    for name, expected in ((REGISTRY, REGISTRY_SHA), (PREFIXES, PREFIXES_SHA), (INSTANCES, INSTANCES_SHA)):
        assert sha((root / name).read_bytes()) == expected
    alphabets = read_json(root / REGISTRY)['alphabets']
    cribs = read_json(root / PREFIXES)['cribs']
    assert len(alphabets) == 29 and len({a['characters'] for a in alphabets}) == 29
    assert [a['id'] for a in alphabets] == [f'P83-{i:03d}' for i in range(1, 30)]
    for a in alphabets:
        assert len(a['characters']) == len(set(a['characters'])) == N
        assert a['UTF8_sha256'] == sha(a['characters'].encode('utf-8'))
        assert a['codepoints'] == [f'U+{ord(ch):04X}' for ch in a['characters']]
        assert UNKNOWN not in a['characters']
    assert len(cribs) == len({c['text'] for c in cribs}) == 38
    assert [c['id'] for c in cribs] == [f'SOC{i:03d}' for i in range(1, 39)]
    assert len(read_json(root / INSTANCES)['source_instances']) == 56
    for c in cribs:
        assert c['length_codepoints'] == len(c['text']) and 1 <= len(c['text']) <= 19
        assert c['UTF8_sha256'] == sha(c['text'].encode('utf-8'))
        assert c['eligible_alphabet_ids'] == [a['id'] for a in alphabets if set(c['text']) <= set(a['characters'])]
        assert ' ' in c['text'][1:]
    checks = controls(alphabets)  # no Eye input read anywhere in prepare
    preflight = [{'alphabet': a['id'], 'crib': c['id'], 'group': gid,
                  **capacity(a['characters'], c, limit)}
                 for a in alphabets for c in cribs for gid, unused, limit in GROUPS]
    assert len(preflight) == 2204 and sum(r['eligible'] for r in preflight) == 1056
    source = pathlib.Path(__file__).resolve()
    raw = source.read_bytes()
    assert b'\r' not in raw and not raw.startswith(b'\xef\xbb\xbf')
    assert raw.endswith(b'\n') and not raw.endswith(b'\n\n')
    generated = out / 'generated'; generated.mkdir(parents=True)
    (generated / 'EXECUTED_SOURCE.py').write_bytes(raw)
    write_json(generated / 'CONTROLS.json', checks)
    config = {'rule': RULE, 'groups': GROUPS, 'message_order': MESSAGE_NAMES, 'aliases': ALIASES,
              'alphabets': alphabets,
              'cribs': [{k: c[k] for k in ('id', 'text', 'length_codepoints', 'UTF8_sha256', 'source_instance_ids', 'eligible_alphabet_ids')} for c in cribs],
              'unchanged_source_assumptions': read_json(root / PREFIXES)['assumptions'],
              'source_instances': {'path': INSTANCES, 'sha256': INSTANCES_SHA, 'origins': 56},
              'capacity_preflight': preflight, 'synthetic_control_seed': SEED}
    write_json(generated / 'CONFIG.json', config)
    inputs = {'schema': 'sourced_crib_front83_inputs_v1', 'prepared_UTC': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'owned_paths': ['scripts/tier1_sourced_crib_move_front.py', 'results/tier1_sourced_crib_move_front_20261011/'],
              'source': dict(pin(source), raw_is_canonical_LF=True, canonical_LF_sha256=sha(raw)),
              'executed_snapshot': 'generated/EXECUTED_SOURCE.py', 'rule': RULE,
              'named_inputs': [pin(root / name, name) for name in (*DOCS, REGISTRY, PREFIXES, INSTANCES)],
              'future_actual_input': {'path': EYE, 'bytes': 834847, 'sha256': EYE_SHA,
                                     'access': 'Only run stage after immutable controls/source snapshot.'},
              'config': pin(generated / 'CONFIG.json', 'generated/CONFIG.json'),
              'controls': {'status': 'PASS', 'fresh_distinct_rho_fulltext_controls': 4, 'seed': SEED},
              'pre_Eye_capacity': {'nominal': 2204, 'eligible': 1056, 'unsupported': 1148},
              'fixed_SPACE_first_orders': [a['id'] for a in alphabets if a['characters'][0] == ' '],
              'duplicate_check': 'Depth0 of existing fixed-depth-insertion-deck. Old printable82 rank0 reserved/deck recipe/framing differ;A75 observed literal MTF ranks,not emitted card identities. Current29 fixed orders have no reversed-order pairs. No family novelty or old solver reopening.',
              'input_schema': 'Ordered dict messages with exact canonical east1/west1/east2/west2/east3/west3/east4/west4/east5 records.values.',
              'input_identity_support': 'Use literal0..82 values;no sorted-label recoding.',
              'complete_key_equivalence': 'Exact initial numeric deck,P ordered83,front update and c0-metadata/full-forward frame.',
              'partial_scope': 'All83! initial decks;first occurrences UNKNOWN;no completions or numerical reencryptions from partial text.',
              'reading_plan': 'Read every consistent complete-key full/header/body set. All261 partial displays handed to root COMPUTED_UNREAD/UNCLEAR.',
              'no_extra_preclusion_credit': 'SPACE-first incompatibility annotated before input;all1056 eligible derivations/checks still run.',
              'privacy': 'Only exact named inputs;no private/raw/truth/scratch search,old module import/execution,source fetch/game/native execution,fit/scorer/null/pvalue/reviewer/freeze/map/root/Git write.',
              'outside_allowlist_inputs': []}
    write_json(generated / 'PREPARE_INPUTS.json', inputs)
    write_json(out / 'INPUTS.json', inputs)
    print(json.dumps({'stage': 'PREPARED_BEFORE_EYE', 'controls': 'PASS', 'source': inputs['source'],
          'capacity': inputs['pre_Eye_capacity'], 'SPACE_first_orders': inputs['fixed_SPACE_first_orders']}, ensure_ascii=True))


def load_prepared(out):
    inputs = read_json(out / 'INPUTS.json')
    raw = pathlib.Path(__file__).resolve().read_bytes()
    assert sha(raw) == inputs['source']['sha256']
    assert raw == (out / 'generated/EXECUTED_SOURCE.py').read_bytes()
    assert read_json(out / 'generated/CONTROLS.json')['status'] == 'PASS'
    config = read_json(out / 'generated/CONFIG.json')
    assert pin(out / 'generated/CONFIG.json', 'generated/CONFIG.json') == inputs['config']
    assert config['rule'] == RULE and config['synthetic_control_seed'] == SEED
    return inputs, config


def run(root, out):
    inputs, config = load_prepared(out)
    generated = out / 'generated'
    assert not (generated / 'ATTEMPTS.jsonl.gz').exists(), 'One immutable candidate run only.'
    for name, expected in ((REGISTRY, REGISTRY_SHA), (PREFIXES, PREFIXES_SHA), (INSTANCES, INSTANCES_SHA)):
        assert sha((root / name).read_bytes()) == expected
    raw = (root / EYE).read_bytes()  # first actual input access after controls/source pins
    assert len(raw) == 834847 and sha(raw) == EYE_SHA
    packet = json.loads(raw)
    assert isinstance(packet['messages'], dict) and list(packet['messages']) == list(MESSAGE_NAMES)
    full_values = {n: packet['messages'][n]['values'] for n in MESSAGE_NAMES}
    assert tuple(len(full_values[n]) for n in MESSAGE_NAMES) == LENGTHS
    assert all(isinstance(cards, list) and all(type(c) is int and 0 <= c < N for c in cards)
               for cards in full_values.values())
    assert set(c for cards in full_values.values() for c in cards) == set(range(N))
    assert all(all(cards[t] != cards[t - 1] for t in range(1, len(cards))) for cards in full_values.values())
    sequences = {n: full_values[n][1:] for n in MESSAGE_NAMES}
    for gid, names, limit in GROUPS:
        assert all(sequences[n][:limit] == sequences[names[0]][:limit] for n in names)
        assert len({sequences[n][limit] for n in names}) > 1
    attempts, hits, derived_keys = [], {}, set()
    histogram = collections.Counter()
    rows = ['# Fixed FRONT83 complete sourced-crib checks', '',
            'All29 fixed orders x38 unchanged SOC x2 groups. First crib derives the complete rho;all actual keys/assumptions/contradictions are in generated/ATTEMPTS.jsonl.gz. SPACE-first incompatibility is annotation only,not extra preclusion credit. Partial readings are separate COMPUTED_UNREAD outputs.', '',
            '| Attempt | Alphabet | Group | SOC | Status | Actual rho | First contradiction c-index | SPACE-first incompatible |',
            '|---|---|---|---|---|---:|---:|---|']
    for a in config['alphabets']:
        P = a['characters']; Dbase = book(P)
        for crib in config['cribs']:
            for gid, names, limit in GROUPS:
                aid = a['id'] + '-' + gid + '-' + crib['id']
                cap = capacity(P, crib, limit)
                record = {'attempt_id': aid, 'family': 'fixed_front83', 'rule': RULE,
                    'executed_source_sha256': inputs['source']['sha256'],
                    'alphabet': {'id': a['id'], 'characters': P, 'ordering': a['ordering'], 'UTF8_sha256': a['UTF8_sha256'],
                                 'registry_path': REGISTRY, 'registry_sha256': REGISTRY_SHA},
                    'crib': {'id': crib['id'], 'text': crib['text'], 'length': len(crib['text']),
                             'UTF8_sha256': crib['UTF8_sha256'], 'source_instance_ids': crib['source_instance_ids'],
                             'packet_path': PREFIXES, 'packet_sha256': PREFIXES_SHA,
                             'origins_path': INSTANCES, 'origins_sha256': INSTANCES_SHA,
                             'unchanged_case_spaces_punctuation': True, 'starts_c1_event0': True},
                    'group': {'id': gid, 'messages': names, 'shared_c1_capacity': limit},
                    'capacity': cap, 'cipher_computation_credit': int(cap['eligible']),
                    'actual_rho': None, 'complete_initial_deck': None, 'free_entries': [],
                    'message_specific_derivations': [], 'first_contradiction': None,
                    'complete_key_hit_id': None, 'extra_preclusion_credit': 0}
                rho_display, first_index = '-', '-'
                if not cap['eligible']:
                    status = 'UNCLEAR_CAPACITY'
                else:
                    rhos = [recover_rho(sequences[n][0], crib['text'][0], P, Dbase) for n in names]
                    assert len(set(rhos)) == 1
                    rho = rhos[0]; D = rotate(Dbase, rho); rho_display = str(rho)
                    record['actual_rho'] = rho; record['complete_initial_deck'] = D
                    record['message_specific_derivations'] = [{'message': n, 'observed_c1': sequences[n][0],
                        'index_Dbase_c1': Dbase.index(sequences[n][0]), 'crib0_rank': P.index(crib['text'][0]), 'rho': value}
                        for n, value in zip(names, rhos)]
                    record['identical_opening_group_constraints_are_reused_evidence'] = True
                    derived_keys.add((P, tuple(D)))
                    prefix_checks = []
                    for n in names:
                        text, final_state, ranks = decrypt(sequences[n][:len(crib['text'])], P, D)
                        assert text[0] == crib['text'][0]
                        errors = [t for t, (observed, expected) in enumerate(zip(text, crib['text'])) if observed != expected]
                        first = None
                        if errors:
                            t = errors[0]
                            first = {'message': n, 'event_index': t, 'canonical_cipher_index': t + 1,
                                     'observed_card': sequences[n][t], 'expected': crib['text'][t], 'decoded': text[t]}
                        prefix_checks.append({'message': n, 'prefix_text': text, 'ranks': ranks,
                                              'whole_crib_consistent': not errors, 'contradiction_events': errors,
                                              'first_contradiction': first})
                    record['whole_prefix_checks'] = prefix_checks
                    errors = [p['first_contradiction'] for p in prefix_checks if p['first_contradiction'] is not None]
                    if errors:
                        first = min(errors, key=lambda e: (e['event_index'], list(names).index(e['message'])))
                        record['first_contradiction'] = first; first_index = str(first['canonical_cipher_index'])
                        histogram[first['canonical_cipher_index']] += 1
                        status = 'CONTRADICTION'
                    else:
                        fingerprint = (P, tuple(D), RULE['framing'])
                        if fingerprint not in hits:
                            hits[fingerprint] = {'id': 'MTF-HIT-' + str(len(hits) + 1).zfill(4), 'alphabet_id': a['id'],
                                'characters': P, 'rho': rho, 'complete_initial_deck': D, 'origins': [], 'messages': []}
                        hits[fingerprint]['origins'].append(aid)
                        record['complete_key_hit_id'] = hits[fingerprint]['id']
                        status = 'CRIB_HIT_COMPATIBILITY'
                record['status'] = status; attempts.append(record)
                rows.append(f"| {aid} | {a['id']} | {gid} | {crib['id']} | {status} | {rho_display} | {first_index} | {cap['SPACE_first_no_repeat_incompatibility']} |")
    hit_records = list(hits.values())
    for hit in hit_records:
        P, D = hit['characters'], hit['complete_initial_deck']
        for n in MESSAGE_NAMES:
            text, final_state, ranks = decrypt(sequences[n], P, D)
            checks = ordinary_checks(text, sequences[n], P, D)
            assert checks['final_state'] == final_state
            wire_state, replay = D[:], []
            for c in sequences[n]:
                rank = wire_state.index(c); replay.append(wire_state[rank]); wire_state = advance(wire_state, rank)
            assert replay == sequences[n] and wire_state == final_state
            hit['messages'].append({'message': n, 'alias': ALIASES[n], 'metadata_c0': full_values[n][0],
                                   'full_text': text, 'header_text': text[:15], 'body_text': text[15:],
                                   'full_slots': len(text), 'header_slots': 15, 'body_slots': len(text[15:]),
                                   'ordinary_full_reencryption': True, 'ordinary_carried_body_reencryption': True,
                                   'numeric_wire_replay': True, 'UNKNOWN_slots': 0, 'reading_status': 'COMPUTED_UNREAD'})
    inferred = {n: partial_ranks(sequences[n]) for n in MESSAGE_NAMES}
    assert all(inferred[n][0] == last_use_oracle(sequences[n]) for n in MESSAGE_NAMES)
    partials = []
    for a in config['alphabets']:
        P, displays = a['characters'], []
        for n in MESSAGE_NAMES:
            ranks, witnesses = inferred[n]
            text = ''.join(UNKNOWN if rank is None else P[rank] for rank in ranks)
            mask = [rank is not None for rank in ranks]
            unknown_positions = [t + 1 for t, rank in enumerate(ranks) if rank is None]
            assert len(text) == len(sequences[n]) == len(mask)
            assert text.count(chr(0x25A1)) == len(unknown_positions) and unknown_positions[0] == 1
            displays.append({'message': n, 'alias': ALIASES[n], 'full_text': text,
                'header_text': text[:15], 'body_text': text[15:],
                'full_slots': len(text), 'header_slots': 15, 'body_slots': len(text[15:]),
                'known_mask': mask, 'header_known_mask': mask[:15], 'body_known_mask': mask[15:],
                'unknown_positions_canonical': unknown_positions,
                'header_unknown_positions_canonical': [t for t in unknown_positions if t < 16],
                'body_unknown_positions_canonical': [t for t in unknown_positions if t >= 16],
                'known_slots': sum(mask), 'unknown_slots': len(unknown_positions),
                'reading_status': 'COMPUTED_UNREAD', 'full_key_credit': 0, 'full_plaintext_credit': 0,
                'ordinary_from_partial_text_reencryption': 'UNAVAILABLE:first occurrences UNKNOWN;no deck completion.'})
        partials.append({'id': a['id'] + '-MTF-PARTIAL', 'alphabet_id': a['id'], 'characters': P,
            'initial_deck_scope': 'All83! permutations;no initial deck selected/completed.',
            'rule': RULE['partial'], 'frame': RULE['framing'], 'unknown_glyph': UNKNOWN,
            'reading_status': 'COMPUTED_UNREAD', 'partials': displays})
    write_json(generated / 'PARTIALS.json', partials)
    write_json(generated / 'RECENCY_WITNESSES.json', {n: {'ranks': inferred[n][0], 'witnesses': inferred[n][1]} for n in MESSAGE_NAMES})
    write_json(generated / 'HITS.json', hit_records)
    attempt_raw = b''.join((json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8') for entry in attempts)
    (generated / 'ATTEMPTS.jsonl.gz').write_bytes(gzip.compress(attempt_raw, mtime=0))
    row_bytes = ('\n'.join(rows) + '\n').encode('utf-8')
    assert len(row_bytes) < 1048576
    (out / 'KEY_TRIAL_ROWS.md').write_bytes(row_bytes)
    eligible = [e for e in attempts if e['cipher_computation_credit']]
    summary = {'nominal_attempts': len(attempts), 'eligible_attempts': len(eligible),
        'capacity_zero_computation': len(attempts) - len(eligible),
        'contradictions': sum(e['status'] == 'CONTRADICTION' for e in eligible),
        'crib_hit_attempts': sum(e['status'] == 'CRIB_HIT_COMPATIBILITY' for e in eligible),
        'message_specific_rho_derivations': 3 * len(eligible),
        'message_prefix_decryptions': 3 * len(eligible),
        'prefix_decoded_slots': sum(3 * e['crib']['length'] for e in eligible),
        'distinct_complete_derived_keys_before_crib_filter': len(derived_keys),
        'distinct_consistent_complete_keys': len(hit_records),
        'full_message_decryptions': 9 * len(hit_records),
        'full_plaintext_slots': sum(m['full_slots'] for h in hit_records for m in h['messages']),
        'ordinary_full_reencryptions': 9 * len(hit_records),
        'ordinary_carried_body_reencryptions': 9 * len(hit_records),
        'numeric_full_wire_replays': 9 * len(hit_records),
        'SPACE_first_incompatible_eligible_annotations': sum(e['capacity']['SPACE_first_no_repeat_incompatibility'] for e in eligible),
        'additional_preclusion_credit': 0, 'new_historical_supplied_word_pairs': 0,
        'partial_groups': len(partials), 'partial_displays': 9 * len(partials),
        'partial_full_slots': sum(d['full_slots'] for g in partials for d in g['partials']),
        'partial_header_slots': sum(d['header_slots'] for g in partials for d in g['partials']),
        'partial_body_slots': sum(d['body_slots'] for g in partials for d in g['partials']),
        'partial_known_slots': sum(d['known_slots'] for g in partials for d in g['partials']),
        'partial_unknown_slots': sum(d['unknown_slots'] for g in partials for d in g['partials']),
        'partial_read_displays': 0, 'partial_unread_displays': 9 * len(partials),
        'partial_reading_status': 'COMPUTED_UNREAD/UNCLEAR', 'partial_full_key_or_full_plaintext_credit': 0,
        'per_message_partial_coverage_one_alphabet': {n: {
            'known': sum(v is not None for v in inferred[n][0]),
            'unknown': sum(v is None for v in inferred[n][0]),
            'header_known': sum(v is not None for v in inferred[n][0][:15]),
            'body_known': sum(v is not None for v in inferred[n][0][15:])} for n in MESSAGE_NAMES},
        'first_contradiction_canonical_index_histogram': dict(sorted(histogram.items())),
        'actual_Eye_pin': pin(root / EYE, EYE), 'uncompressed_attempt_bytes': len(attempt_raw)}
    assert summary['nominal_attempts'] == 2204 and summary['eligible_attempts'] == 1056
    assert summary['partial_groups'] == 29 and summary['partial_displays'] == 261
    assert summary['partial_full_slots'] == 29783 and summary['partial_header_slots'] == 3915
    assert summary['partial_body_slots'] == 25868
    assert summary['partial_known_slots'] + summary['partial_unknown_slots'] == summary['partial_full_slots']
    write_json(generated / 'RUN.json', summary)
    write_json(generated / 'INSPECTION.json', {'complete_hit_ids_read': [], 'complete_hit_outputs_read': 0,
        'coherent_uncribbed_hit_ids': [], 'coherent_uncribbed_passages': 0,
        'assessment': 'No complete-key hits to inspect.' if not hit_records else 'Pending actual full/header/body reading.',
        'partial_outputs_read': 0, 'partial_assessment': 'COMPUTED_UNREAD;root delegates readers,no NOTHING/readability credit.'})
    print(json.dumps({'stage': 'ONE_RUN_DONE_PARTIAL_PACKET_READY', 'numbers': summary,
        'partial_packet': pin(generated / 'PARTIALS.json'),
        'schema': 'JSON list29 groups{id:P83-NNN-MTF-PARTIAL,alphabet_id,characters,partials:[9{message,alias,full_text,header_text,body_text,known_mask,canonical_unknown_positions,slot_counts,reading_status}]}',
        'hit_packet': pin(generated / 'HITS.json')}, ensure_ascii=True))


def display_hits(out, start, stop):
    load_prepared(out)
    hits = read_json(out / 'generated/HITS.json')
    assert 0 <= start <= stop <= len(hits)
    for hit in hits[start:stop]:
        print('HIT', hit['id'], 'alphabet', hit['alphabet_id'], 'rho', hit['rho'], 'origins', hit['origins'])
        for m in hit['messages']:
            print(m['message'], 'FULL', json.dumps(m['full_text'], ensure_ascii=False))
            print('HEADER15', json.dumps(m['header_text'], ensure_ascii=False))
            print('BODY', json.dumps(m['body_text'], ensure_ascii=False))
    if not hits:
        print('Zero complete-key hits;zero full candidate output/read credit.')


def finalize(out, inspected_ids, coherent_ids, assessment):
    inputs, config = load_prepared(out)
    assert not (out / 'RESULT.json').exists(), 'Finalize once;preserve historical outputs.'
    generated = out / 'generated'; hits = read_json(generated / 'HITS.json')
    actual_ids = {h['id'] for h in hits}
    assert len(inspected_ids) == len(set(inspected_ids)) and set(inspected_ids) <= actual_ids
    assert set(coherent_ids) <= set(inspected_ids)
    assert assessment or not hits
    inspection = read_json(generated / 'INSPECTION.json')
    inspection.update({'complete_hit_ids_read': inspected_ids, 'complete_hit_outputs_read': 9 * len(inspected_ids),
        'coherent_uncribbed_hit_ids': coherent_ids, 'coherent_uncribbed_passages': len(coherent_ids),
        'assessment': assessment or 'No complete-key hits;0 full plaintext output/read credit.',
        'unread_complete_keys': sorted(actual_ids - set(inspected_ids))})
    write_json(generated / 'INSPECTION.json', inspection, exclusive=False)
    numbers = read_json(generated / 'RUN.json')
    numbers.update({'complete_hit_sets_actually_read': len(inspected_ids), 'complete_hit_outputs_actually_read': 9 * len(inspected_ids),
                    'unread_complete_hit_sets': len(actual_ids - set(inspected_ids)), 'coherent_uncribbed_hit_sets': len(coherent_ids)})
    # Partials remain unread regardless of complete-key disposition.
    status = 'SIGNAL' if coherent_ids else 'UNCLEAR'
    crib_status = 'NOTHING' if not hits else ('SIGNAL' if coherent_ids else 'CRIB_HIT_COMPATIBILITY')
    names = ('EXECUTED_SOURCE.py', 'CONFIG.json', 'CONTROLS.json', 'PREPARE_INPUTS.json',
             'ATTEMPTS.jsonl.gz', 'HITS.json', 'PARTIALS.json', 'RECENCY_WITNESSES.json', 'RUN.json', 'INSPECTION.json')
    manifest = [pin(generated / name, 'generated/' + name) for name in names]
    regen = 'python -X utf8 scripts/tier1_sourced_crib_move_front.py --input-root . --out results/tier1_sourced_crib_move_front_FRESH_REGEN --stage '
    commands = {s: regen + s for s in ('prepare', 'run', 'finalize')}
    commands['display_hits_actual_range'] = regen + 'display-hits --start 0 --stop NUMBER_OF_HITS'
    result = {'schema': 'sourced_crib_move_front83_v1', 'status': status, 'crib_screen_status': crib_status,
        'partial_readout_status': 'COMPUTED_UNREAD/UNCLEAR', 'rule': RULE, 'numbers': numbers,
        'controls': read_json(generated / 'CONTROLS.json'), 'inspection': inspection,
        'source': inputs['source'], 'execution_source_matches_snapshot': True, 'post_Eye_source_changes': [],
        'scope': 'One standard move-to-front83 restriction;all29 fixed ordered inventories/all38 unchanged source prefixes/both groups;no wider family exclusion.',
        'overlap': inputs['duplicate_check'],
        'partial_packet_schema': {'top_level': 'list of29 alphabet groups', 'group_id': 'P83-NNN-MTF-PARTIAL',
            'messages': 'partials list in canonical9-message order', 'text_fields': ['full_text', 'header_text', 'body_text'],
            'masks': ['known_mask', 'header_known_mask', 'body_known_mask'],
            'unknown_positions': 'Canonical c-index;header1..15/body16 onward;c0 absent.',
            'unknown_placeholder': 'U+25A1 WHITE SQUARE', 'reading_status': 'COMPUTED_UNREAD',
            'history': 'All c1 onward retained continuously;body is full_text[15:].'},
        'limits': ['All9 exposed;no blind/held-out claim.',
            'Shared ciphertext openings repeat imposed crib constraints;not independent confirmation.',
            'P[0] is ordinary supported plaintext and causes adjacent repetitions after event0;no space removal.',
            'SPACE-first incompatibilities annotated,not counted as additional skipped/failed trials.',
            'Partial ranks are invariant for all83! initial decks;first occurrences UNKNOWN,no arbitrary completion.',
            'Partials computed but not read by implementation;no readability conclusion,complete key or full plaintext credit.',
            'Current English localized source wording is not authenticated October2020 Eye text;no Finnish source column.',
            'No Noita source/authorship,novel cipher family,flatness/mod101 claim,fit/scorer/null/pvalue/reviewer/freeze/map node.'],
        'generated_manifest': manifest, 'manifest_hash_definition': 'Raw bytes/size/SHA256 only,including gzip. No canonical-LF claim for compressed payload.',
        'dependencies': 'Python standard library only;exact pinned local allowed inputs',
        'commands': commands, 'outside_allowlist_inputs': []}
    write_json(out / 'RESULT.json', result)
    write_json(out / 'READING.json', {'complete_key_status': crib_status, 'complete_key_ids_read': inspected_ids,
        'complete_full_header_body_outputs_read': 9 * len(inspected_ids), 'assessment': inspection['assessment'],
        'partial_status': 'COMPUTED_UNREAD/UNCLEAR', 'partial_outputs_available': 261, 'partial_outputs_read': 0,
        'partial_UNREAD_group_ids': [a['id'] + '-MTF-PARTIAL' for a in config['alphabets']],
        'partial_complete_key_or_full_plaintext_credit': 0})
    scope = '# FRONT83 scope and regeneration\n\n' + '\n\n'.join((
        RULE['family'], RULE['initial_book'] + ' ' + RULE['left_rotation'],
        RULE['key_derivation'], RULE['encryption'] + ' ' + RULE['decryption'],
        RULE['framing'], RULE['repeat_limit'], RULE['SPACE_first_annotation'],
        RULE['partial'] + ' ' + RULE['partial_header'],
        'Complete-key status: ' + crib_status + '. Partial readability remains COMPUTED_UNREAD/UNCLEAR;all261 displays are handed to root readers with0 read/full-key/full-plaintext credit.',
        'All assumptions,complete actual keys and earliest contradictions are in ignored ATTEMPTS.jsonl.gz. Unsupported rows receive0 computation credit. No source-case/space/punctuation transformation or further menu.',
        'The exact source snapshot and controls were saved before Eye access;source unchanged thereafter. Raw-only generated manifests use package-relative paths;gzip has no LF normalization assertion.',
        'Only exact named notes/registry/source-prefix packet/canonical Eye input and own outputs were read. Named old back83 source/result were inspected statically for schema/overlap only;no old module executed/imported. No private fixture,game/native execution,source fetch or broad searches.',
        'Use a fresh output directory and restore only the exact INPUTS named inputs. Commands are repository portable;root docs/Git/prior outputs remain unchanged.',
        '```text\n' + regen + 'prepare\n' + regen + 'run\n' + regen + 'finalize\n```',
        'If complete-key hits exist,display all full/header/body sets first,then finalize with exact --inspected-hit-ids and --assessment. Coherent uncribbed passages require immediate notification and ordinary reencryption. The partial reading fields must remain unread until separately documented actual inspection.',
        'This is a bounded fixed-book/rotation/source-crib attempt and a standard key-independent partial read,not an unknown-deck recovery campaign or cipher-family exclusion.')) + '\n'
    (out / 'SCOPE_REGEN.md').write_bytes(scope.encode('utf-8'))
    assert all((out / n).stat().st_size < 1048576 for n in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md', 'READING.json', 'SCOPE_REGEN.md'))
    print(json.dumps({'stage': 'FINALIZED_EDITING_STOPPED', 'status': status, 'crib_status': crib_status, 'numbers': numbers,
        'compact_pins': [pin(pathlib.Path(__file__).resolve())] + [pin(out / n) for n in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md', 'READING.json', 'SCOPE_REGEN.md')],
        'generated_manifest': manifest}, ensure_ascii=True))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-root', required=True, type=pathlib.Path)
    parser.add_argument('--out', required=True, type=pathlib.Path)
    parser.add_argument('--stage', choices=('prepare', 'run', 'display-hits', 'finalize'), required=True)
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--stop', type=int, default=0)
    parser.add_argument('--inspected-hit-ids', default='')
    parser.add_argument('--coherent-hit-ids', default='')
    parser.add_argument('--assessment', default='')
    args = parser.parse_args()
    root, out = args.input_root.resolve(), args.out.resolve()
    assert root != out and out.name.startswith('tier1_sourced_crib_move_front_')
    if args.stage == 'prepare':
        prepare(root, out)
    elif args.stage == 'run':
        run(root, out)
    elif args.stage == 'display-hits':
        display_hits(out, args.start, args.stop)
    else:
        ids = args.inspected_hit_ids.split(',') if args.inspected_hit_ids else []
        coherent = args.coherent_hit_ids.split(',') if args.coherent_hit_ids else []
        finalize(out, ids, coherent, args.assessment)


if __name__ == '__main__':
    main()
