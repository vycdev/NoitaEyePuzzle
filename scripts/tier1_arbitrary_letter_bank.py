#!/usr/bin/env python3
"""73: retained eight letter-CRC banks, exact arbitrary-E1-deck compatibility."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_arbitrary_letter_bank_20261016'
CRC_SOURCE = 'scripts/tier1_game_seeded_keyword_autokey.py'
ROW_SOURCE = 'scripts/tier1_game_seeded_xgak.py'
TABLE = 'results/tier1_letter_crc_xgak_20261011/generated/KEY_TABLES.json'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {CRC_SOURCE: 'f84d1ff366bce42dc64da037b9286beace2717159c4f25cfc0bd7b02349f24e4',
        ROW_SOURCE: '9e0b18b590c768a91fd4d5059ca145e8ba4f76d83d949e82792ace85d7244b33',
        TABLE: 'f3501498a07a488a6772e94c033fd0106340fec5793b37d58d4bfcbabcd1eadb',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
FI30 = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
DEADLINE = datetime(2026, 10, 16, 13, 45, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, obj):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def library(inputs):
    env = {'P': 2147483647, 'A': 16807, 'SCALE': 4.656612875e-10}
    for path, names in ((CRC_SOURCE, {'crc_bzip2', 'draw'}),
                        (ROW_SOURCE, {'removal_shuffle', 'encrypt_positions'})):
        tree = ast.parse(load(path, inputs).decode('utf-8-sig'))
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
        assert {n.name for n in nodes} == names
        exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), path + ':pure73', 'exec'), env)
    env['game'] = {'P': env['P'], 'A': env['A'], 'SCALE': env['SCALE'], 'draw': env['draw']}
    return env


def regenerate(record, lib):
    literal = unicodedata.normalize('NFC', record['literal']); data = literal.encode('utf-8')
    normalized = ' '.join(unicodedata.normalize('NFC', unicodedata.normalize('NFC', literal).upper()).split())
    book = ''.join(dict.fromkeys(normalized + FI30)); assert len(book) == 30 and set(book) == set(FI30)
    seed = 1 + lib['crc_bzip2'](data) % 2147483646
    old_D, old_end = lib['removal_shuffle'](range(83), seed, lib['game'])
    rows, seeds = {}, []
    for r, ch in enumerate(book, 1):
        letter_seed = 1 + lib['crc_bzip2'](data + b'\x00' + ch.encode('utf-8')) % 2147483646
        tail, end = lib['removal_shuffle']([i for i in range(83) if i != r], letter_seed, lib['game'])
        rows[r] = (r,) + tail
        assert sorted(rows[r]) == list(range(83)) and rows[r][0] == r
        seeds.append({'r': r, 'char': ch, 'seed': letter_seed, 'final_state': end})
    digest = sha(json.dumps([old_D, book, [rows[r] for r in range(1, 31)]],
                            ensure_ascii=True, separators=(',', ':')).encode())
    assert digest == record['tuple_sha256'] and book == record['P']
    # Preserve the old tuple digest for integrity; its old initial deck is NOT a target key.
    if 'Q' in record:
        assert rows == {int(k): tuple(v) for k, v in record['Q'].items()}
        assert list(old_D) == record['D'] and old_end == record['D_final_state']
        assert seeds == record['row_seeds']
    row_digest = sha(json.dumps([rows[r] for r in range(1, 31)], separators=(',', ':')).encode())
    if 'row_digest' in record:
        assert row_digest == record['row_digest']
    return {'id': record['id'], 'literal': literal, 'normalized': normalized, 'P': book,
            'literal_UTF8_hex': data.hex(), 'tuple_sha256': digest, 'row_digest': row_digest,
            'Q': rows, 'row_seeds': seeds}


def token_trace(text, bank):
    slots = list(range(83)); output = []
    for ch in text:
        r = 1 + bank['P'].index(ch); output.append(slots[r])
        slots = [slots[q] for q in bank['Q'][r]]
    return output


def bind(tokens, wire, c0):
    slot_card, card_slot = [None] * 83, [None] * 83
    slot_card[0], card_slot[c0] = c0, 0
    slot_at, card_at = {0: 0}, {c0: 0}
    for t, (slot, card) in enumerate(zip(tokens, wire, strict=True), 1):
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


def scatter_encode(text, effective, bank):
    D = list(effective); wire, states = [], []
    for ch in text:
        r = 1 + bank['P'].index(ch); wire.append(D[r])
        new = [None] * 83
        for target, old in enumerate(bank['Q'][r]):
            new[target] = D[old]
        D = new; states.append(tuple(D))
    return wire, states


def partial_read(wire, mapping, bank):
    slots = list(range(83)); text = []
    for t, card in enumerate(wire, 1):
        original = mapping['card_slot'][card]
        if original is None:
            return {'status': 'UNKNOWN_CARD_STOP', 'at_c': t, 'text': ''.join(text)}
        r = slots.index(original)
        if r < 1 or r > 30:
            return {'status': 'INVALID_RANK', 'at_c': t, 'text': ''.join(text)}
        text.append(bank['P'][r - 1]); slots = [slots[q] for q in bank['Q'][r]]
    return {'status': 'IDENTIFIED_PREFIX_COMPLETE', 'text': ''.join(text)}


def prepare(literal_receipt=None, literal_sha=None):
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs); sources = json.loads(load(PACK, inputs))
    if literal_receipt is None:
        records = json.loads(load(TABLE, inputs))
    else:
        assert literal_sha
        raw = Path(literal_receipt).read_bytes(); assert sha(raw) == literal_sha
        inputs.append({'path': str(literal_receipt), 'bytes': len(raw), 'SHA256': sha(raw)})
        records = json.loads(raw)
    assert [r['id'] for r in records] == [f'K{i:04d}' for i in range(1, 9)]
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    banks = [regenerate(record, lib) for record in records]
    assert lib['crc_bzip2'](b'123456789') == 0xFC891918 and lib['crc_bzip2'](b'') == 0
    literals = [{k: bank[k] for k in ('id', 'literal', 'normalized', 'literal_UTF8_hex', 'P', 'tuple_sha256', 'row_digest')} for bank in banks]
    save(OUT / 'PUBLIC_LITERAL_KEYS.json', literals)
    orbit_sizes = []
    for bank in banks:
        reached = {0}
        while True:
            new = reached | {bank['Q'][r][p] for r in range(1, 31) for p in reached}
            if new == reached:
                break
            reached = new
        assert len(reached) == 83; orbit_sizes.append(len(reached))
    controls, events = [], 0
    for seed, bank, source, c0 in zip(range(73300, 73304), banks[:4], sources[:4], (0, 82, 17, 66), strict=True):
        rng = random.Random(seed); base = list(range(83)); rng.shuffle(base)
        effective = list(base); at = effective.index(c0); effective[0], effective[at] = effective[at], effective[0]
        crib = source['text']; text = crib + 'THESE ARE THE SECRETS' * 2
        ranks = [1 + bank['P'].index(ch) for ch in text]
        wire, terminal = lib['encrypt_positions'](ranks, effective, bank['Q'])
        other_wire, states = scatter_encode(text, effective, bank)
        assert wire == other_wire and terminal == list(states[-1])
        assert all(a != b for a, b in zip([c0] + wire, wire))
        tokens = token_trace(text, bank); assert wire == [effective[s] for s in tokens]
        mapping = bind(tokens[:98], wire[:98], c0)
        assert mapping['status'] == 'PARTIAL_EFFECTIVE_E1_DECK'
        assert mapping['slot_card'][0] == c0
        assert all(c is None or effective[s] == c for s, c in enumerate(mapping['slot_card']))
        assert mapping['known_slots'] == len(set([0] + tokens[:98]))
        decoded = partial_read(wire, mapping, bank)
        assert decoded['status'] != 'INVALID_RANK' and len(decoded['text']) >= 98 and text.startswith(decoded['text'])
        events += len(text)
        controls.append({'seed': seed, 'bank': bank['id'], 'source': source['id'], 'c0': c0,
                         'known_effective_slots': mapping['known_slots'], 'source_events': 98,
                         'exact_available_novel_prefix': len(decoded['text']) - 98,
                         'partial_status': decoded['status'], 'status': 'PASS'})
    assert bind([1, 1], [3, 4], 0)['status'] == 'SLOT_TWO_CARDS'
    assert bind([1], [0], 0)['status'] == 'CARD_TWO_SLOTS'
    bank_path = OUT / 'generated/RETAINED_BANKS.json.gz'
    bank_path.write_bytes(gzip.compress(json.dumps(banks, ensure_ascii=False).encode(), mtime=0))
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'inputs': inputs, 'controls': controls,
                              'retained_bank_tuple_checks': 8, 'retained_letter_row_checks': 240,
                              'action_orbits': orbit_sizes, 'scatter_gather_token_events': events,
                              'metadata_head_checks': 4, 'negative_bijection_cases': 2,
                              'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': 'PASS', 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'prepared_banks_SHA256': sha(bank_path.read_bytes()), 'actual_bank_source_pairs': 192,
                              'actual_cap_seconds': 60, 'c0_rule': 'swap c0 into head; constrain effectiveE1[0]=c0'})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    bank_raw = (OUT / 'generated/RETAINED_BANKS.json.gz').read_bytes(); assert sha(bank_raw) == prepared['prepared_banks_SHA256']
    banks = json.loads(gzip.decompress(bank_raw))
    for bank in banks:
        bank['Q'] = {int(k): tuple(v) for k, v in bank['Q'].items()}
    inputs = []; sources = json.loads(load(PACK, inputs))
    packet = json.loads(load(WIRE, inputs))['messages']['east1']['values']
    c0, wire = packet[0], packet[1:]; assert len(wire) == 98
    start = time.monotonic(); systems, compatible, pairs = [], [], []
    for bank in banks:
        counts, positions = Counter(), []
        for source in sources:
            tokens = token_trace(source['text'], bank); mapping = bind(tokens, wire, c0)
            counts[mapping['status']] += 1
            if 'at_c' in mapping:
                positions.append(mapping['at_c'])
            case = f"{bank['id']}/{source['id']}"
            systems.append({'case': case, 'bank': bank['id'], 'source': source['id'], 'token_trace': tokens, 'binding': mapping})
            if mapping['status'] == 'PARTIAL_EFFECTIVE_E1_DECK':
                compatible.append({'case': case, 'bank': bank['id'], 'source': source['id'],
                                   'mapping': mapping, 'scope': 'E1 effective deck only; shared original base untested'})
        pairs.append({'bank': bank['id'], 'literal': bank['literal'], 'plaintext_membership': FI30,
                      'action_order': bank['P'], 'source_guesses': len(sources), 'status_counts': dict(counts),
                      'last_conflict_c': max(positions, default=None)})
    assert time.monotonic() - start < 60
    save(OUT / 'SYSTEMS.json', systems); save(OUT / 'KEY_PAIRS.json', pairs); save(OUT / 'COMPATIBLE_E1.json', compatible)
    save(OUT / 'RESULT.json', {'status': 'COMPATIBLE_EFFECTIVE_DECKS_ONLY' if compatible else 'NO_COMPATIBLE_E1_SOURCE',
                             'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'literal_banks': len(banks), 'source_guesses': len(sources), 'bank_source_pairs': len(systems),
                             'all_original_initial_decks_quantified': True, 'c0': c0,
                             'status_counts': dict(Counter(s['binding']['status'] for s in systems)),
                             'last_conflict_c': max((s['binding'].get('at_c', 0) for s in systems), default=0),
                             'compatible_E1_pairs': len(compatible), 'allnine_common_base_verified': False,
                             'other_message_trajectories': 0, 'reading_arrays': 0, 'fitted_solver_runs': 0,
                             'full_key_or_ordinary_plaintext_reencryption_credit': 0, 'SIGNAL': False,
                             'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    parser.add_argument('--literal-receipt'); parser.add_argument('--literal-sha')
    args = parser.parse_args()
    prepare(args.literal_receipt, args.literal_sha) if args.mode == 'prepare' else actual()
