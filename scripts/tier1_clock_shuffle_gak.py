#!/usr/bin/env python3
"""74: one clock-dependent GAK bank, arbitrary effective initial deck."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_clock_shuffle_gak_20261016'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
LITERALS = 'results/tier1_arbitrary_letter_bank_20261016/PUBLIC_LITERAL_KEYS.json'
WIRE = 'data/derived/messages.json'
PINS = {PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        LITERALS: '9f7471f6a08c80f390bc5f2a1b598b37d906a03d65d620079f79214197def9f5',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ORDER = 'LUMIK ABCDEFGHJNOPQRSTVWXYZ\u00c5\u00c4\u00d6'
SEED, MOD, MUL = 1955002029, 2147483647, 16807
DEADLINE = datetime(2026, 10, 16, 14, 0, tzinfo=timezone.utc)
TAIL = 'THESE ARE THE SECRETS' * 2


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(name, value):
    path = OUT / name; assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def crc_bzip2(data):
    crc = 0xffffffff
    for byte in data:
        crc ^= byte << 24
        for _ in range(8):
            crc = ((crc << 1) ^ (0x04c11db7 if crc & 0x80000000 else 0)) & 0xffffffff
    return crc ^ 0xffffffff


def clocks(count):
    state = SEED; rows, boundaries = [], []
    for _ in range(count):
        pool = list(range(1, 83)); row = [0]
        while pool:
            state = MUL * state % MOD
            index = -int(float(len(pool)) * (float(state) * -4.656612875e-10))
            assert 0 <= index < len(pool)
            row.append(pool.pop(index))
        rows.append(row); boundaries.append(state)
    return rows, boundaries


def independent_clocks(count):
    rows, boundaries, draws = [], [], 0
    for _ in range(count):
        remaining = tuple(range(1, 83)); chosen = [0]
        while remaining:
            draws += 1
            state = SEED * pow(MUL, draws, MOD) % MOD
            index = -math.trunc(float(len(remaining)) * (float(state) * -4.656612875e-10))
            selected = remaining[index]; chosen.append(selected)
            remaining = tuple(value for value in remaining if value != selected)
        rows.append(chosen); boundaries.append(state)
    return rows, boundaries, draws


def step_gather(deck, rank, row):
    swapped = list(deck); swapped[0], swapped[rank] = swapped[rank], swapped[0]
    return [swapped[old] for old in row]


def step_scatter(deck, rank, row):
    inverse = [None] * 83
    for destination, origin in enumerate(row):
        inverse[origin] = destination
    new = [None] * 83
    for origin, card in enumerate(deck):
        swapped_origin = rank if origin == 0 else 0 if origin == rank else origin
        new[inverse[swapped_origin]] = card
    return new


def encode(text, initial, rows, scatter=False):
    deck = list(initial); cards, states = [], []
    for ch, row in zip(text, rows):
        rank = 1 + ORDER.index(ch); cards.append(deck[rank])
        deck = (step_scatter if scatter else step_gather)(deck, rank, row)
        states.append(tuple(deck))
    assert len(cards) == len(text)
    return cards, states


def bind(tokens, cards, c0):
    slot_card, card_slot = [None] * 83, [None] * 83
    slot_card[0], card_slot[c0] = c0, 0
    slot_at, card_at = {0: 0}, {c0: 0}
    for t, (slot, card) in enumerate(zip(tokens, cards, strict=True), 1):
        if slot_card[slot] is not None and slot_card[slot] != card:
            return {'status': 'SLOT_TWO_CARDS', 'at_c': t, 'earlier_c': slot_at[slot],
                    'slot': slot, 'old_card': slot_card[slot], 'card': card}
        if card_slot[card] is not None and card_slot[card] != slot:
            return {'status': 'CARD_TWO_SLOTS', 'at_c': t, 'earlier_c': card_at[card],
                    'card': card, 'old_slot': card_slot[card], 'slot': slot}
        slot_card[slot], card_slot[card] = card, slot
        slot_at.setdefault(slot, t); card_at.setdefault(card, t)
    return {'status': 'PARTIAL_EFFECTIVE_E1_DECK', 'known_slots': sum(c is not None for c in slot_card),
            'slot_card': slot_card, 'card_slot': card_slot}


def decode(cards, effective, rows):
    deck = list(effective); text = []
    for t, (card, row) in enumerate(zip(cards, rows), 1):
        if card not in deck:
            return {'status': 'UNKNOWN_CARD_STOP', 'at_c': t, 'text': ''.join(text)}
        rank = deck.index(card)
        if rank < 1 or rank > 30:
            return {'status': 'INVALID_RANK', 'at_c': t, 'text': ''.join(text)}
        text.append(ORDER[rank - 1]); deck = step_gather(deck, rank, row)
    return {'status': 'COMPLETE', 'text': ''.join(text)}


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    assert len(ORDER) == len(set(ORDER)) == 30
    inputs = []; source = Path(__file__).read_bytes()
    literals = json.loads(load(LITERALS, inputs)); assert literals[0]['id'] == 'K0001'
    assert literals[0]['literal'] == 'lumikki' and literals[0]['P'] == ORDER
    sources = json.loads(load(PACK, inputs)); assert len(sources) == 24
    assert all(len(s['text']) == 98 and set(s['text']) <= set(ORDER) for s in sources)
    assert crc_bzip2(b'123456789') == 0xfc891918 and crc_bzip2(b'') == 0
    assert crc_bzip2(b'lumikki') == SEED - 1
    rows, boundaries = clocks(98 + len(TAIL))
    other_rows, other_boundaries, draws = independent_clocks(len(rows))
    assert rows == other_rows and boundaries == other_boundaries and draws == 82 * len(rows)
    controls, events, novel = [], 0, 0
    for seed, src, c0 in zip(range(74300, 74304), sources[:4], (0, 82, 17, 66), strict=True):
        rng = random.Random(seed); base = list(range(83)); rng.shuffle(base)
        initial = list(base); position = initial.index(c0)
        initial[0], initial[position] = initial[position], initial[0]
        text = src['text'] + TAIL
        cards, states = encode(text, initial, rows)
        scattered, scatter_states = encode(text, initial, other_rows, scatter=True)
        assert cards == scattered and states == scatter_states
        assert all(a != b for a, b in zip([c0] + cards, cards))
        assert all(state[0] == card for state, card in zip(states, cards))
        tokens, _ = encode(text, list(range(83)), rows)
        assert cards == [initial[token] for token in tokens]
        mapping = bind(tokens[:98], cards[:98], c0)
        assert mapping['status'] == 'PARTIAL_EFFECTIVE_E1_DECK'
        assert mapping['known_slots'] == len(set([0] + tokens[:98]))
        assert all(card is None or card == initial[slot] for slot, card in enumerate(mapping['slot_card']))
        full = decode(cards, initial, rows)
        assert full == {'status': 'COMPLETE', 'text': text}
        assert encode(full['text'], initial, rows)[0] == cards
        partial = decode(cards, mapping['slot_card'], rows)
        assert partial['status'] != 'INVALID_RANK' and len(partial['text']) >= 98
        assert text.startswith(partial['text'])
        events += len(text); novel += len(partial['text']) - 98
        controls.append({'seed': seed, 'source': src['id'], 'c0': c0, 'status': 'PASS',
                         'full_given_key_characters': len(text), 'known_effective_slots': mapping['known_slots'],
                         'correct_available_novel_prefix': len(partial['text']) - 98, 'partial_status': partial['status']})
    assert bind([1, 1], [3, 4], 0)['status'] == 'SLOT_TWO_CARDS'
    assert bind([1], [0], 0)['status'] == 'CARD_TWO_SLOTS'
    generated = OUT / 'generated'; generated.mkdir(parents=True, exist_ok=True)
    snapshot = generated / 'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(source)
    bulk = generated / 'CLOCKS.json.gz'; assert not bulk.exists()
    bulk.write_bytes(gzip.compress(json.dumps({'rows': rows, 'boundary_states': boundaries}, separators=(',', ':')).encode(), mtime=0))
    save('CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'inputs': inputs, 'controls': controls,
                          'gather_inverse_scatter_token_events': events, 'full_given_key_reencrypted_characters': events,
                          'independent_modular_power_RNG_draws': draws, 'clock_rows': len(rows),
                          'partial_correct_novel_characters': novel, 'head_checks': 4, 'negative_bijection_toys': 2,
                          'fitted_or_blind_key_recovery_credit': 0, 'Eye_payload_accesses': 0})
    save('PREPARE.json', {'status': 'PASS', 'timestamp': now(), 'source_SHA256': sha(source),
                          'clock_SHA256': sha(bulk.read_bytes()), 'seed': SEED, 'action_order': ORDER,
                          'draws_per_event': 82, 'initial_deck_draws': 0,
                          'first_event_end_state': boundaries[0], 'source98_end_state': boundaries[97],
                          'actual_source_guesses': 24, 'actual_cap_seconds': 60})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def prepared_inputs():
    receipt = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert receipt['status'] == 'PASS' and receipt['source_SHA256'] == sha(Path(__file__).read_bytes())
    assert (OUT / 'generated/EXECUTED_SOURCE.py').read_bytes() == Path(__file__).read_bytes()
    control = json.loads((OUT / 'CONTROL.json').read_bytes())
    assert control['status'] == 'PASS' and len(control['controls']) == 4
    raw = (OUT / 'generated/CLOCKS.json.gz').read_bytes(); assert sha(raw) == receipt['clock_SHA256']
    return json.loads(gzip.decompress(raw))['rows']


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    rows = prepared_inputs(); inputs = []; sources = json.loads(load(PACK, inputs))
    packet = json.loads(load(WIRE, inputs))['messages']['east1']['values']
    c0, cards = packet[0], packet[1:]; assert len(cards) == 98
    start = time.monotonic(); systems, compatible = [], []
    for src in sources:
        tokens, _ = encode(src['text'], list(range(83)), rows)
        mapping = bind(tokens, cards, c0)
        systems.append({'source': src['id'], 'token_trace': tokens, 'binding': mapping})
        if mapping['status'] == 'PARTIAL_EFFECTIVE_E1_DECK':
            compatible.append({'source': src['id'], 'mapping': mapping, 'scope': 'E1 compatibility only'})
    assert time.monotonic() - start < 60
    save('SYSTEMS.json', systems); save('COMPATIBLE_E1.json', compatible)
    save('RESULT.json', {'status': 'COMPATIBLE_EFFECTIVE_DECKS_ONLY' if compatible else 'NO_COMPATIBLE_E1_SOURCE',
                         'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                         'literal_banks': 1, 'source_guesses': len(sources), 'all_original_initial_decks_quantified': True,
                         'status_counts': dict(Counter(s['binding']['status'] for s in systems)),
                         'last_conflict_c': max(s['binding'].get('at_c', 0) for s in systems),
                         'conflicts_using_c0': sum(s['binding'].get('earlier_c') == 0 for s in systems),
                         'compatible_E1_pairs': len(compatible), 'other_message_trajectories': 0, 'reading_arrays': 0,
                         'fitted_solver_runs': 0, 'full_key_or_plaintext_reencryption_credit': 0,
                         'SIGNAL': False, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


def check():
    rows = prepared_inputs(); inputs = []; sources = json.loads(load(PACK, inputs))
    by_source = {s['id']: s['text'] for s in sources}
    packet = json.loads(load(WIRE, inputs))['messages']['east1']['values']
    c0, cards = packet[0], packet[1:]
    systems = json.loads((OUT / 'SYSTEMS.json').read_bytes()); events = 0
    for system in systems:
        tokens, _ = encode(by_source[system['source']], list(range(83)), rows, scatter=True)
        assert tokens == system['token_trace']; events += len(tokens)
        proof = system['binding']; assert proof['status'] in ('CARD_TWO_SLOTS', 'SLOT_TWO_CARDS')
        at, before = proof['at_c'], proof['earlier_c']
        old_slot, old_card = (0, c0) if before == 0 else (tokens[before - 1], cards[before - 1])
        if proof['status'] == 'CARD_TWO_SLOTS':
            assert cards[at - 1] == old_card == proof['card']
            assert tokens[at - 1] != old_slot and tokens[at - 1] == proof['slot'] and old_slot == proof['old_slot']
        else:
            assert tokens[at - 1] == old_slot == proof['slot']
            assert cards[at - 1] != old_card and cards[at - 1] == proof['card'] and old_card == proof['old_card']
    save('ROOT_CHECK.json', {'status': 'PASS', 'source_SHA256': sha(Path(__file__).read_bytes()),
                             'independent_inverse_scatter_events': events, 'exact_certificates': len(systems),
                             'c0_binding_checked': True, 'new_key_or_source_trials': 0})
    print((OUT / 'ROOT_CHECK.json').read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual', 'check'))
    {'prepare': prepare, 'actual': actual, 'check': check}[parser.parse_args().mode]()
