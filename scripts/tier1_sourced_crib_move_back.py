"""One fixed83 move-to-back crib screen and an unread recency-only packet.

Standard-library, supplied-rule Tier1 implementation. No prior module imports,
alphabet fitting, deck completion, source fetch, scores, nulls or recovery solver.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

KEYWORD = 'LUMIKKI'
UNKNOWN = '\u25a1'
REGISTRY_PATH = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
REGISTRY_SHA = '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'
PACKET_PATH = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
PACKET_SHA = 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'
EYE_PATH = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
MESSAGE_NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
ALIASES = dict(zip(MESSAGE_NAMES, ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')))
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
GROUPS = {'A': ('east1', 'west1', 'east2'), 'B': ('east4', 'west4', 'east5')}
CAPACITIES = {'A': 24, 'B': 20}
BEFORE_EYE = (
    'AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
    'notes/CRIB_ATTACK_PLAN.md', 'notes/DECRYPTION_ASSUMPTIONS.md',
    'notes/PLAINTEXT_ALPHABETS.md', 'notes/SOURCED_OPENING_CRIBS.md',
    REGISTRY_PATH, PACKET_PATH,
    'results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json',
    'results/sourced_opening_cribs_20261011/INPUTS.json',
    'results/sourced_opening_cribs_20261011/RESULT.json',
)
PRE_EYE_CORRECTIONS = [{
    'prior_source_sha256': '0220abee3f1c036b0010975e2e1175accf72d9eb45905887b3603af187e41155',
    'timing': 'First prepare failed on source-packet schema before controls/output creation/Eye access.',
    'change': 'Read pinned crib length_codepoints field, not an assumed length field; strengthened independent reset/body and negative-crib controls before preparation.',
    'cipher_rule_changed': False,
}]
RULE = {
    'family': 'Existing fixed-depth-insertion-deck at depth82; new fixed83/crib-derived rotation restriction.',
    'keyword': KEYWORD,
    'alphabet': 'All29 unchanged fixed ordered83 registry entries; no character/order repair.',
    'initial_book': 'A=stableunique(LUMIKKI+P); Dbase=[index_P(x) for x in A].',
    'left_rotation': 'D_rho[v]=Dbase[(v+rho)%83].',
    'encryption': 'v=index_P(p); C=D[v]; remove card at v and append at position82.',
    'decryption': 'v=index_D(C); plaintext=P[v]; remove observed card and append at82.',
    'key_derivation': 'rho=(index_Dbase(c1)-index_P(crib[0]))%83; no free deck entries.',
    'key_rule_for_group': 'Derive from leader; verify one common rho and the entire unchanged prefix in all3 group messages.',
    'contradiction_tie': 'Earliest plaintext index, then declared group message order.',
    'framing': 'c0 ignored metadata;c1 event0;header15 plaintext events;body c16 at text slot15 carries deck;full forward;common reset per original message.',
    'capacity': 'Unsupported symbols/keyword or whole crib beyond shared24/20 => zero cipher calculation/decode credit.',
    'tail': 'Every final singleton is one ordinary event; empty text has no event and cannot identify rho.',
    'repeat_limit': 'After any event, adjacent ciphertext repeats iff the next plaintext rank is82. P[82] remains supported.',
    'isomorph': 'Identical rank words under card-label-substitution-related decks give substitution-related output; converse not claimed.',
    'partial': 'Repeated C at event t has v=82-number of distinct intervening cards since its latest occurrence. First occurrences UNKNOWN; arbitrary83! decks, no completion.',
    'partial_header': 'Recency is continuous from c1, including header; body is the carried suffix, never a fresh reset.',
    'success': 'CRIB HIT is compatibility only; sustained coherent uncribbed FI/EN plus ordinary from-text reencryption is SIGNAL.',
    'reading': 'Complete-key hits must be read; all29x9 partial displays remain COMPUTED_UNREAD/UNCLEAR for root handoff.',
    'limits': 'All nine exposed; no source-authored Noita rule, novel family, universal no-repeat, flatness or mod101 claim.',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, relative=None):
    raw = path.read_bytes()
    normalized = raw.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
    return {'path': str(path.resolve()), 'relative_path': relative, 'bytes': len(raw),
            'sha256': sha(raw), 'canonical_LF_sha256': sha(normalized),
            'utf8_BOM_preserved': raw.startswith(b'\xef\xbb\xbf')}


def write_json(path, value, exclusive=True):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    with path.open('xb' if exclusive else 'wb') as handle:
        handle.write(raw)


def read_json(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def book(P):
    assert len(P) == len(set(P)) == 83 and all(c in P for c in KEYWORD)
    chars = ''.join(dict.fromkeys(KEYWORD + P))
    D = [P.index(c) for c in chars]
    assert sorted(D) == list(range(83))
    return D


def rotate(D, rho):
    assert 0 <= rho < 83 and sorted(D) == list(range(83))
    return D[rho:] + D[:rho]


def encrypt(text, P, D):
    state, wire, ranks = D[:], [], []
    for char in text:
        v = P.index(char)
        C = state.pop(v)
        state.append(C)
        wire.append(C)
        ranks.append(v)
    return wire, state, ranks


def decrypt(cards, P, D):
    state, chars, ranks = D[:], [], []
    for C in cards:
        v = state.index(C)
        chars.append(P[v])
        ranks.append(v)
        state.append(state.pop(v))
    return ''.join(chars), state, ranks


def recover_rho(first_card, first_char, P, Dbase):
    return (Dbase.index(first_card) - P.index(first_char)) % 83


def oracle(text, P, D):
    """Tuple/list-materialization oracle; never calls encrypt/decrypt/update."""
    state, wire = tuple(D), []
    for char in text:
        position = next(i for i, c in enumerate(P) if c == char)
        C = state[position]
        wire.append(C)
        state = state[:position] + state[position + 1:] + (C,)
    return wire, list(state)


def inverse_update(new_state, v):
    return new_state[:v] + [new_state[-1]] + new_state[v:-1]


def partial_ranks(cards):
    last, ranks, witnesses = {}, [], []
    for t, C in enumerate(cards):
        previous = last.get(C)
        if previous is None:
            ranks.append(None)
        else:
            others = sorted(set(cards[previous + 1:t]))
            v = 82 - len(others)
            assert 0 <= v <= 82 and C not in others
            ranks.append(v)
            witnesses.append({'event_index': t, 'canonical_index': t + 1, 'card': C,
                              'previous_event_index': previous, 'distinct_intervening': len(others), 'rank': v})
        last[C] = t
    return ranks, witnesses


def age_oracle(cards):
    """Independent last-use ordered-list formula, no interval sets/slices."""
    recent, ranks = [], []
    for C in cards:
        if C in recent:
            j = recent.index(C)
            ranks.append(82 - (len(recent) - 1 - j))
            recent.remove(C)
        else:
            ranks.append(None)
        recent.append(C)
    return ranks


def controls(alphabets):
    by_id = {a['id']: a['characters'] for a in alphabets}
    cases = (
        ('P83-003', 7, 'HEADER123456789 HELLO TRAVELLER! THIS IS A KNOWN KEY CONTROL.'),
        ('P83-015', 19, 'HEADER123456789 HYVAA PAIVAA! \u00c5\u00c4\u00d6 OVAT MUKANA.'),
        ('P83-016', 43, 'HEADER123456789 TERVE MATKAAJA, T\u00c4M\u00c4 ON KOETEKSTI.'),
        ('P83-028', 68, 'HEADER123456789 WELCOME. KEEP EVERY CHARACTER AND SPACE!'),
    )
    rng = random.Random(202610110831)
    records, rank_updates, partial_checks = [], 0, 0
    for ID, rho, text in cases:
        P = by_id[ID]
        assert all(c in P for c in text)
        base, D = book(P), rotate(book(P), rho)
        wire, final_state, ranks = encrypt(text, P, D)
        expected, expected_state = oracle(text, P, D)
        assert wire == expected and final_state == expected_state
        got_rho = recover_rho(wire[0], text[0], P, base)
        decoded, decoded_state, got_ranks = decrypt(wire, P, rotate(base, got_rho))
        assert got_rho == rho and decoded == text and got_ranks == ranks and decoded_state == final_state
        assert encrypt(decoded, P, D)[0] == wire
        prefix_wire, carry, _ = encrypt(text[:15], P, D)
        assert encrypt(text[15:], P, carry)[0] == wire[15:]
        assert decrypt(wire[15:], P, carry)[0] == text[15:]
        assert prefix_wire == wire[:15]
        assert D == rotate(base, rho)
        assert encrypt(text, P, D)[0] == wire  # Reset after an intervening full use.
        assert oracle(text[15:], P, carry)[0] == wire[15:]
        bad = text[0] + next(c for c in P if c != text[1]) + text[2:19]
        assert recover_rho(wire[0], bad[0], P, base) == rho
        assert decrypt(wire[:len(bad)], P, D)[0] != bad
        for metadata in (0, 37, 82):
            assert decrypt(([metadata] + wire)[1:], P, D)[0] == text
        assert encrypt('', P, D) == ([], D, [])
        assert decrypt([], P, D) == ('', D, [])
        for char in P:
            assert decrypt(encrypt(char, P, D)[0], P, D)[0] == char
        for v in range(83):
            new = D[:v] + D[v + 1:] + [D[v]]
            assert inverse_update(new, v) == D
            assert encrypt(P[v], P, D)[1] == new
            rank_updates += 1
        assert encrypt(P[82] * 2, P, D)[0][0] == encrypt(P[82] * 2, P, D)[0][1]
        action = P[0] + P[0] + P[81]
        aba = encrypt(action, P, D)[0]
        assert aba[0] == aba[2] != aba[1]
        nonhold_text = ''.join(P[i] for i in range(82)) * 3
        nonhold_wire = encrypt(nonhold_text, P, D)[0]
        assert all(a != b for a, b in zip(nonhold_wire, nonhold_wire[1:]))
        assert len(set(encrypt(P[0] * 83, P, D)[0])) == 83
        substitution = list(range(83))
        rng.shuffle(substitution)
        substituted = [substitution[x] for x in D]
        assert encrypt(text, P, substituted)[0] == [substitution[x] for x in wire]
        common = 'HEADER123456789 '
        assert encrypt(common + text, P, D)[0][:len(common)] == encrypt(common, P, D)[0]
        synthetic_text = ''.join(P[i] for i in list(range(83)) + [0, 1, 81, 82, 17, 0, 17] * 17)
        arbitrary = list(range(83))
        rng.shuffle(arbitrary)
        for initial in (D, arbitrary):
            trace, _, literal_ranks = encrypt(synthetic_text, P, initial)
            inferred, witnesses = partial_ranks(trace)
            assert inferred == age_oracle(trace)
            for t, v in enumerate(inferred):
                if v is not None:
                    assert v == literal_ranks[t]
                    partial_checks += 1
            assert len(witnesses) == sum(v is not None for v in inferred)
        records.append({'alphabet_id': ID, 'planted_rho': rho, 'recovered_rho': got_rho,
                        'planted_text': text, 'wire': wire,
                        'exact_full_plaintext': decoded == text, 'full_ordinary_reencryption': True,
                        'body_context_ordinary_reencryption': True, 'text_slots': len(text),
                        'metadata_values_tested': [0, 37, 82]})
    assert partial_ranks([]) == ([], []) and age_oracle([]) == []
    assert partial_ranks([4])[0] == [None]
    assert partial_ranks([4, 4])[0] == [None, 82]
    assert partial_ranks([4, 8, 4])[0] == [None, None, 81]
    assert partial_ranks([4, 8, 8, 4])[0] == [None, None, 82, 81]
    return {'status': 'PASS', 'fresh_exact_rotation_full_plaintext_recoveries': records,
            'fresh_controls': 4, 'all83_rank_inverse_checks': rank_updates,
            'independent_recency_rank_checks': partial_checks,
            'seed': 202610110831, 'randomness': 'Only deterministic synthetic label substitutions/arbitrary initial decks.',
            'tests': ['independent tuple-materialization oracle', 'inverse update incl rank82 identity',
                      'empty and every singleton', 'full/reset/c0-ignore/header15/body carry',
                      'intentional last-character adjacent repeats', 'rank81 ABA',
                      'nonhold no-adjacent repeats and rank0 all83 reach',
                      'arbitrary card-label substitution', 'common plaintext prefix',
                      'interval-distinct recency vs ordered-last-use oracle vs literal deck ranks'],
            'limits': 'Known supplied-rule implementation/identification controls; not blind recovery or a fitted solver gate.'}


def prepare(root, out):
    assert not out.exists(), 'Use a fresh output directory.'
    inputs = [pin(root / name, name) for name in BEFORE_EYE]
    input_map = {x['relative_path']: x for x in inputs}
    assert input_map[REGISTRY_PATH]['sha256'] == REGISTRY_SHA
    assert input_map[PACKET_PATH]['sha256'] == PACKET_SHA
    registry, packet = read_json(root / REGISTRY_PATH), read_json(root / PACKET_PATH)
    alphabets, cribs = registry['alphabets'], packet['cribs']
    assert [a['id'] for a in alphabets] == [f'P83-{n:03d}' for n in range(1, 30)]
    assert len(cribs) == 38 and len({c['text'] for c in cribs}) == 38
    assert all(len(a['characters']) == len(set(a['characters'])) == 83 for a in alphabets)
    assert all(UNKNOWN not in a['characters'] for a in alphabets)
    assert all(len(c['text']) == c['length_codepoints'] and c['text'] for c in cribs)
    assert all(sha(c['text'].encode('utf-8')) == c['UTF8_sha256'] for c in cribs)
    tested = controls(alphabets)
    preflight = []
    for a in alphabets:
        P = a['characters']
        for crib in cribs:
            missing = sorted(set(KEYWORD + crib['text']) - set(P))
            for group in GROUPS:
                reasons = []
                if missing:
                    reasons.append('UNSUPPORTED')
                if len(crib['text']) > CAPACITIES[group]:
                    reasons.append('TOO_LONG')
                preflight.append({'alphabet_id': a['id'], 'crib_id': crib['id'], 'group': group,
                                  'status': 'ELIGIBLE' if not reasons else '+'.join(reasons),
                                  'missing': missing, 'length': len(crib['text'])})
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    source_path = Path(__file__).resolve()
    source = source_path.read_bytes()
    assert source.endswith(b'\n') and not source.endswith(b'\n\n') and b'\r' not in source
    (generated / 'EXECUTED_SOURCE.py').write_bytes(source)
    config = {'rule': RULE, 'alphabets': alphabets, 'cribs': cribs, 'groups': GROUPS,
              'capacities': CAPACITIES, 'preflight': preflight, 'message_aliases': ALIASES,
              'declared_schema': {'top_level': 'dict.messages insertion-ordered dict', 'numeric_field': 'values',
                                  'names': MESSAGE_NAMES, 'full_lengths': LENGTHS}}
    write_json(generated / 'CONFIG.json', config)
    write_json(generated / 'CONTROLS.json', tested)
    prepared = {'stage': 'PREPARED_CONTROLS_PASS_BEFORE_EYE', 'input_root': str(root.resolve()),
                'owned_script': str(source_path), 'source': pin(source_path), 'inputs': inputs,
                'read_policy': 'Exact allowlist only. No old module/code execution/import; canonical Eye not opened during prepare.',
                'allowlist_deviations': [], 'controls_before_Eye': tested['status'],
                'pre_Eye_source_corrections': PRE_EYE_CORRECTIONS,
                'all_nine_previously_exposed': True, 'new_supplied_word_pair_credit': 0}
    write_json(out / 'INPUTS.json', prepared)
    write_json(generated / 'PREPARE_INPUTS.json', prepared)
    print(json.dumps({'stage': prepared['stage'], 'source': prepared['source'], 'controls': tested,
                      'nominal_attempts': len(preflight), 'eligible': sum(x['status'] == 'ELIGIBLE' for x in preflight)}, ensure_ascii=False))


def load_prepared(out):
    inputs = read_json(out / 'INPUTS.json')
    assert pin(Path(__file__).resolve())['sha256'] == inputs['source']['sha256']
    assert sha((out / 'generated/EXECUTED_SOURCE.py').read_bytes()) == inputs['source']['sha256']
    assert read_json(out / 'generated/CONTROLS.json')['status'] == 'PASS'
    return inputs, read_json(out / 'generated/CONFIG.json')


def ordinary_checks(text, cards, P, D):
    full_wire, _, _ = encrypt(text, P, D)
    assert full_wire == cards
    _, carry, _ = encrypt(text[:15], P, D)
    assert encrypt(text[15:], P, carry)[0] == cards[15:]
    return {'ordinary_full_from_text': True, 'ordinary_carried_body_from_text': True,
            'body_context': 'Deck after encrypting the decoded15 header characters; no fresh reset.',
            'wire_replay_is_not_substituted_for_plaintext_validation': True}


def run(root, out):
    inputs, config = load_prepared(out)
    assert str(root.resolve()) == inputs['input_root']
    generated = out / 'generated'
    assert not (generated / 'RUN.json').exists(), 'Run once; use a fresh regeneration destination.'
    eye_pin = pin(root / EYE_PATH, EYE_PATH)
    assert eye_pin['sha256'] == EYE_SHA and eye_pin['bytes'] == 834847
    messages = read_json(root / EYE_PATH)['messages']
    assert isinstance(messages, dict) and tuple(messages) == MESSAGE_NAMES
    assert tuple(len(messages[n]['values']) for n in MESSAGE_NAMES) == LENGTHS
    sequences = {n: messages[n]['values'][1:] for n in MESSAGE_NAMES}
    assert all(type(c) is int and 0 <= c < 83 for n in MESSAGE_NAMES for c in messages[n]['values'])
    assert all(all(x != y for x, y in zip(messages[n]['values'], messages[n]['values'][1:])) for n in MESSAGE_NAMES)
    for group, names in GROUPS.items():
        capacity = CAPACITIES[group]
        assert all(sequences[n][:capacity] == sequences[names[0]][:capacity] for n in names)
        assert len({sequences[n][capacity] for n in names}) == 3
    inputs['stage'] = 'CONTROLS_PASS_THEN_ONE_EYE_RUN'
    inputs['inputs'].append(eye_pin)
    inputs['Eye_timing'] = 'Canonical packet read only after prepared four exact controls PASS and source snapshot/pin.'
    write_json(out / 'INPUTS.json', inputs, exclusive=False)
    alphabets, cribs = config['alphabets'], config['cribs']
    by_a, by_c = {a['id']: a for a in alphabets}, {c['id']: c for c in cribs}
    attempts, hits, derived_keys = [], {}, set()
    rows = ['# Move-to-back83 sourced-crib attempts', '',
            'Existing endpoint insertion family; one fixed LUMIKKI-derived book plus one analytically recovered rotation. No historical supplied-word-pair credit.', '',
            '| Alphabet | Source prefix | Group | Capacity/check result | rho | Earliest contradiction |',
            '| --- | --- | --- | --- | --- | --- |']
    for prepared in config['preflight']:
        a, crib = by_a[prepared['alphabet_id']], by_c[prepared['crib_id']]
        P, text, group = a['characters'], crib['text'], prepared['group']
        entry = dict(prepared)
        entry['assumptions'] = {'rule': RULE, 'alphabet': a, 'crib': crib, 'group_messages': GROUPS[group],
                                'shared_capacity': CAPACITIES[group], 'input_packet_sha256': eye_pin['sha256']}
        entry.update({'actual_key': None, 'message_specific_rhos': {}, 'first_contradiction': None,
                      'cipher_computation_credit': 0, 'full_message_decryption_credit': 0})
        if prepared['status'] != 'ELIGIBLE':
            rows.append(f"| {a['id']} | {crib['id']} | {group} | {prepared['status']} | - | unsupported/capacity;0 calculation |")
            attempts.append(entry)
            continue
        Dbase = book(P)
        names = GROUPS[group]
        rhos = {n: recover_rho(sequences[n][0], text[0], P, Dbase) for n in names}
        rho = rhos[names[0]]
        D = rotate(Dbase, rho)
        entry['cipher_computation_credit'] = 1
        entry['message_specific_rhos'] = rhos
        entry['actual_key'] = {'rho': rho, 'complete_initial_deck': D, 'Dbase': Dbase,
                               'independent_supplied_keyword': KEYWORD, 'free_deck_entries': 0}
        derived_keys.add((P, tuple(D), RULE['framing']))
        decoded = {n: decrypt(sequences[n][:len(text)], P, D)[0] for n in names}
        entry['decoded_prefixes'] = decoded
        mismatch = next(({'message': n, 'alias': ALIASES[n], 'plaintext_index': t,
                          'canonical_index': t + 1, 'expected': text[t], 'decoded': decoded[n][t],
                          'observed_card': sequences[n][t]}
                         for t in range(len(text)) for n in names if decoded[n][t] != text[t]), None)
        entry['first_contradiction'] = mismatch
        entry['status'] = 'CRIB_HIT_COMPATIBILITY' if mismatch is None else 'CONTRADICTION'
        assert (mismatch is None) == (len(set(rhos.values())) == 1 and all(decoded[n] == text for n in names))
        if mismatch is None:
            signature = (P, tuple(D), RULE['framing'])
            if signature not in hits:
                hits[signature] = {'id': f'HIT-{len(hits) + 1:04d}', 'alphabet_id': a['id'], 'P': P,
                                   'rho': rho, 'D': D, 'origins': [], 'messages': []}
            hits[signature]['origins'].append({'crib_id': crib['id'], 'group': group})
            note = 'complete key;compatibility only'
        else:
            note = f"{ALIASES[mismatch['message']]}:c{mismatch['canonical_index']}"
        rows.append(f"| {a['id']} | {crib['id']} | {group} | {entry['status']} | {rho} | {note} |")
        attempts.append(entry)
    hit_records = list(hits.values())
    for hit in hit_records:
        for n in MESSAGE_NAMES:
            text, _, ranks = decrypt(sequences[n], hit['P'], hit['D'])
            checks = ordinary_checks(text, sequences[n], hit['P'], hit['D'])
            hit['messages'].append({'message': n, 'alias': ALIASES[n], 'full_text': text,
                                    'header_text': text[:15], 'body_text': text[15:],
                                    'full_slots': len(text), 'header_slots': 15, 'body_slots': len(text[15:]),
                                    'ranks': ranks, 'checks': checks})
    inferred = {n: partial_ranks(sequences[n]) for n in MESSAGE_NAMES}
    assert all(inferred[n][0] == age_oracle(sequences[n]) for n in MESSAGE_NAMES)
    partials = []
    for a in alphabets:
        P, displays = a['characters'], []
        for n in MESSAGE_NAMES:
            ranks, witnesses = inferred[n]
            text = ''.join(UNKNOWN if v is None else P[v] for v in ranks)
            mask = [v is not None for v in ranks]
            unknown_positions = [t + 1 for t, v in enumerate(ranks) if v is None]
            assert len(text) == len(sequences[n]) == len(mask)
            assert text.count(UNKNOWN) == len(unknown_positions) and unknown_positions
            displays.append({'message': n, 'alias': ALIASES[n], 'full_text': text,
                             'header_text': text[:15], 'body_text': text[15:],
                             'full_slots': len(text), 'header_slots': 15, 'body_slots': len(text[15:]),
                             'known_mask': mask, 'header_known_mask': mask[:15], 'body_known_mask': mask[15:],
                             'unknown_positions_canonical': unknown_positions,
                             'header_unknown_positions_canonical': [t for t in unknown_positions if t < 16],
                             'body_unknown_positions_canonical': [t for t in unknown_positions if t >= 16],
                             'known_slots': sum(mask), 'unknown_slots': len(unknown_positions),
                             'reading_status': 'COMPUTED_UNREAD', 'full_key_credit': 0, 'full_plaintext_credit': 0,
                             'ordinary_from_partial_text_reencryption': 'UNAVAILABLE: first occurrences remain UNKNOWN; no deck completion.'})
        partials.append({'id': a['id'] + '-MTB-PARTIAL', 'alphabet_id': a['id'], 'characters': P,
                         'initial_deck_scope': 'All83! permutations; no initial deck chosen/completed.',
                         'rule': RULE['partial'], 'frame': RULE['framing'], 'unknown_glyph': UNKNOWN,
                         'reading_status': 'COMPUTED_UNREAD', 'partials': displays})
    write_json(generated / 'PARTIALS.json', partials)
    write_json(generated / 'RECENCY_WITNESSES.json', {n: {'ranks': inferred[n][0], 'witnesses': inferred[n][1]} for n in MESSAGE_NAMES})
    write_json(generated / 'HITS.json', hit_records)
    with (generated / 'ATTEMPTS.jsonl.gz').open('xb') as handle:
        with gzip.GzipFile(filename='', mode='wb', fileobj=handle, mtime=0) as compressed:
            for entry in attempts:
                compressed.write((json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8'))
    row_bytes = ('\n'.join(rows) + '\n').encode('utf-8')
    assert len(row_bytes) < 1024 * 1024
    (out / 'KEY_TRIAL_ROWS.md').write_bytes(row_bytes)
    eligible = [e for e in attempts if e['cipher_computation_credit']]
    summary = {'nominal_attempts': len(attempts), 'eligible_attempts': len(eligible),
               'capacity_zero_computation': len(attempts) - len(eligible),
               'contradictions': sum(e['status'] == 'CONTRADICTION' for e in eligible),
               'crib_hit_attempts': sum(e['status'] == 'CRIB_HIT_COMPATIBILITY' for e in eligible),
               'message_specific_rho_derivations': 3 * len(eligible),
               'distinct_complete_derived_keys_before_crib_filter': len(derived_keys),
               'distinct_consistent_complete_keys': len(hit_records),
               'full_message_decryptions': 9 * len(hit_records),
               'ordinary_full_reencryptions': 9 * len(hit_records),
               'ordinary_carried_body_reencryptions': 9 * len(hit_records),
               'new_historical_supplied_word_pairs': 0,
               'partial_groups': len(partials), 'partial_displays': 9 * len(partials),
               'partial_full_slots': sum(d['full_slots'] for g in partials for d in g['partials']),
               'partial_header_slots': sum(d['header_slots'] for g in partials for d in g['partials']),
               'partial_body_slots': sum(d['body_slots'] for g in partials for d in g['partials']),
               'partial_known_slots': sum(d['known_slots'] for g in partials for d in g['partials']),
               'partial_unknown_slots': sum(d['unknown_slots'] for g in partials for d in g['partials']),
               'partial_read_displays': 0, 'partial_unread_displays': 9 * len(partials),
               'partial_reading_status': 'COMPUTED_UNREAD/UNCLEAR',
               'partial_full_key_or_full_plaintext_credit': 0,
               'per_message_partial_coverage_one_alphabet': {n: {'known': sum(v is not None for v in inferred[n][0]),
                                                               'unknown': sum(v is None for v in inferred[n][0]),
                                                               'header_known': sum(v is not None for v in inferred[n][0][:15]),
                                                               'body_known': sum(v is not None for v in inferred[n][0][15:])}
                                                           for n in MESSAGE_NAMES}}
    write_json(generated / 'RUN.json', summary)
    write_json(generated / 'INSPECTION.json', {'complete_hit_ids_read': [], 'complete_hit_outputs_read': 0,
                                              'coherent_uncribbed_passages': 0,
                                              'assessment': 'No complete-key hits to inspect.' if not hit_records else 'Pending full output reading.',
                                              'partial_outputs_read': 0,
                                              'partial_assessment': 'COMPUTED_UNREAD; root will delegate readers; no NOTHING/readability credit.'})
    print(json.dumps({'stage': 'ONE_RUN_DONE_PARTIAL_PACKET_READY', 'numbers': summary,
                      'partial_packet': pin(generated / 'PARTIALS.json'),
                      'schema': 'JSON list29 groups{id,alphabet_id,characters,partials:[9{message,alias,full_text,header_text,body_text,known_mask,positions,slots,reading_status}]}',
                      'hit_packet': pin(generated / 'HITS.json')}, ensure_ascii=False))


def display_hits(out, start, stop):
    load_prepared(out)
    hits = read_json(out / 'generated/HITS.json')
    assert 0 <= start <= stop <= len(hits)
    for hit in hits[start:stop]:
        print('HIT', hit['id'], hit['alphabet_id'], 'rho', hit['rho'], 'origins', hit['origins'])
        for message in hit['messages']:
            print(message['message'], 'FULL', json.dumps(message['full_text'], ensure_ascii=False))
            print('HEADER15', json.dumps(message['header_text'], ensure_ascii=False))
            print('BODY', json.dumps(message['body_text'], ensure_ascii=False))


def finalize(out, inspected_ids, assessment):
    inputs, config = load_prepared(out)
    generated = out / 'generated'
    assert not (out / 'RESULT.json').exists(), 'Finalize once.'
    run_summary = read_json(generated / 'RUN.json')
    hits = read_json(generated / 'HITS.json')
    actual_ids = {h['id'] for h in hits}
    assert len(inspected_ids) == len(set(inspected_ids)) and set(inspected_ids) <= actual_ids
    assert assessment or not hits
    inspection = read_json(generated / 'INSPECTION.json')
    inspection.update({'complete_hit_ids_read': inspected_ids, 'complete_hit_outputs_read': 9 * len(inspected_ids),
                       'assessment': assessment or 'No complete-key hits to inspect;0 full plaintext outputs/read credit.',
                       'unread_complete_keys': sorted(actual_ids - set(inspected_ids))})
    write_json(generated / 'INSPECTION.json', inspection, exclusive=False)
    regen = 'python -X utf8 scripts/tier1_sourced_crib_move_back.py --input-root . --out results/tier1_sourced_crib_move_back_FRESH_REGEN --stage '
    manifests = []
    names = ('EXECUTED_SOURCE.py', 'CONFIG.json', 'CONTROLS.json', 'PREPARE_INPUTS.json',
             'ATTEMPTS.jsonl.gz', 'HITS.json', 'PARTIALS.json', 'RECENCY_WITNESSES.json', 'RUN.json', 'INSPECTION.json')
    for name in names:
        item = pin(generated / name, 'generated/' + name)
        item['regenerate'] = regen + 'prepare; then same command with run; then finalize (manual hit-read assessment if applicable).'
        manifests.append(item)
    result = {'schema': 'sourced_crib_move_back83_v1', 'status': 'NOTHING' if not hits else 'UNCLEAR',
              'crib_screen_status': 'NOTHING' if not hits else 'CRIB_HIT_COMPATIBILITY',
              'partial_readout_status': 'COMPUTED_UNREAD/UNCLEAR', 'rule': RULE,
              'numbers': run_summary, 'controls': read_json(generated / 'CONTROLS.json'),
              'inspection': inspection, 'source': inputs['source'],
              'execution_source_matches_snapshot': True, 'post_Eye_source_changes': [],
              'scope': 'One existing move-to-back83 family restriction, all29 fixed alphabet orders/all38 unchanged source prefixes/both groups; not a family exclusion.',
              'overlap': 'Existing fixed-depth-insertion-deck at depth82. Previous static30/complete82 literal-key settings differ; old fitted searches remain closed.',
              'limits': ['All9 messages already exposed; no blind or fresh-message holdout claim.',
                         'Crib consistency under identical openings is compatibility, not independent confirmation.',
                         'Plaintext P[82] is valid and causes adjacent ciphertext repeats after the first event.',
                         'Partial ranks hold for every initial permutation; UNKNOWN first occurrences retained. No arbitrary completion.',
                         'Partials not read by implementation; no coherent/NOTHING inference or full-key/full-text credit from them.',
                         'Current English tablet wording/unchanged source windows are not authenticated October2020 Eye text.',
                         'No source-authored Noita mechanism, flatness/mod101 explanation, p-value/null/scorer/fitting or Tier1 review.'],
              'generated_manifest': manifests, 'dependencies': 'Python3 standard library only',
              'commands': {'prepare': regen + 'prepare', 'run': regen + 'run', 'finalize': regen + 'finalize'}}
    write_json(out / 'RESULT.json', result)
    scope = '# Scope and portable regeneration\n\n' + '\n\n'.join((
        RULE['family'], RULE['initial_book'] + ' ' + RULE['left_rotation'],
        RULE['key_derivation'], RULE['encryption'] + ' ' + RULE['decryption'],
        RULE['framing'], RULE['repeat_limit'], RULE['partial'] + ' ' + RULE['partial_header'],
        'Every complete attempt/key/earliest contradiction is in ignored ATTEMPTS.jsonl.gz; unchanged alphabet/source assumptions in CONFIG.json. Unsupported rows receive0 computation credit.',
        'All partial displays remain COMPUTED_UNREAD/UNCLEAR for root execution readers. Initial deck scope83!,no completion,0 full-key/full-plaintext/read credit.',
        'Known-key synthetic controls are implementation checks,not blind recovery. All9 Eye messages were already exposed. No scores,null,p-values,source fetch,private inputs,review or fitted recovery.',
        'Use a fresh directory and the stopped source. Restore only exact INPUTS allowlisted files; original receipts untouched.',
        '```text\n' + regen + 'prepare\n' + regen + 'run\n' + regen + 'finalize\n```',
        'Full complete-key hit outputs,if any, must actually be displayed/read before finalize uses --inspected-hit-ids and --assessment. Partials are handed off unread without an assessment selector.'
    )) + '\n'
    (out / 'SCOPE_REGEN.md').write_bytes(scope.encode('utf-8'))
    assert all((out / n).stat().st_size < 1024 * 1024 for n in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md', 'SCOPE_REGEN.md'))
    print(json.dumps({'stage': 'FINALIZED_SOURCE_UNCHANGED_EDITING_STOPPED', 'numbers': run_summary,
                      'compact_pins': [pin(Path(__file__).resolve())] + [pin(out / n) for n in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md', 'SCOPE_REGEN.md')],
                      'generated_manifest': manifests}, ensure_ascii=False))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-root', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--stage', choices=('prepare', 'run', 'display-hits', 'finalize'), required=True)
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--stop', type=int, default=0)
    parser.add_argument('--inspected-hit-ids', default='')
    parser.add_argument('--assessment', default='')
    args = parser.parse_args()
    root, out = args.input_root.resolve(), args.out.resolve()
    assert root != out and out.name.startswith('tier1_sourced_crib_move_back_')
    if args.stage == 'prepare':
        prepare(root, out)
    elif args.stage == 'run':
        run(root, out)
    elif args.stage == 'display-hits':
        display_hits(out, args.start, args.stop)
    else:
        inspected_ids = args.inspected_hit_ids.split(',') if args.inspected_hit_ids else []
        finalize(out, inspected_ids, args.assessment)


if __name__ == '__main__':
    main()
