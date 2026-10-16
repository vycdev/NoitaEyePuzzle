#!/usr/bin/env python3
"""63: complete-key crib trials for a plaintext-count Josephus83-card deck."""
import argparse
from collections import Counter, deque
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_josephus_deck_20261016'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
DEADLINE = datetime(2026, 10, 16, 12, 0, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return json.loads(raw)


def deal(j):
    remaining, order = deque(range(83)), []
    while remaining:
        remaining.rotate(-j)
        order.append(remaining.popleft())
    return order


def literal_deal(j):
    remaining, order, cursor = list(range(83)), [], 0
    while remaining:
        for _ in range(j):
            cursor = (cursor + 1) % len(remaining)
        order.append(remaining[cursor])
        del remaining[cursor]
        if remaining:
            cursor %= len(remaining)
    return order


def mutate(deck, order):
    return [deck[i] for i in order]


def encode(text, alphabet, v, rho, tables):
    deck = [(i + rho) % 83 for i in range(83)]
    wire, states = [], []
    for ch in text:
        j = alphabet.index(ch) + v
        assert 1 <= j <= 82
        wire.append(deck[j]); deck = mutate(deck, tables[j])
        states.append(tuple(deck))
    return wire, states


def numeric_trace(wire, rho, tables):
    deck = [(i + rho) % 83 for i in range(83)]
    ranks, states = [], []
    for c in wire:
        j = deck.index(c)
        assert j > 0, 'reserved rank cannot encode a real character'
        ranks.append(j); deck = mutate(deck, tables[j]); states.append(tuple(deck))
    return ranks, states


def read_prefix(ranks, alphabet, v):
    result = []
    for at, rank in enumerate(ranks, 1):
        p = rank - v
        if not 0 <= p < len(alphabet):
            return ''.join(result), {'at_c': at, 'forced_rank': rank, 'allowed': [v, v + len(alphabet) - 1]}
        result.append(alphabet[p])
    return ''.join(result), None


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; models = load(PACK, inputs)
    tables = {j: deal(j) for j in range(1, 83)}
    literal = {j: literal_deal(j) for j in range(1, 83)}
    assert tables == literal
    rng = random.Random(63299); deck = list(range(83)); rng.shuffle(deck)
    for j, order in tables.items():
        assert sorted(order) == list(range(83)) and order[0] == j
        changed = mutate(deck, order); restored = [None] * 83
        for i, source in enumerate(order):
            restored[source] = changed[i]
        assert restored == deck
    controls, total_events = [], 0
    for seed, (aid, alphabet), row in zip(range(63300, 63304), ALPHABETS.items(), models[:4], strict=True):
        rng = random.Random(seed); v = rng.randint(1, 83 - len(alphabet)); rho = rng.randrange(83)
        crib = row['text']; assert len(crib) == 98 and set(crib) <= set(alphabet)
        text = crib + alphabet * 2 + ''.join(rng.choice(alphabet) for _ in range(137))
        wire, states = encode(text, alphabet, v, rho, tables)
        assert (wire, states) == encode(text, alphabet, v, rho, literal)
        assert all(a != b for a, b in zip(wire, wire[1:]))
        ranks, traced = numeric_trace(wire, rho, tables)
        decoded, conflict = read_prefix(ranks, alphabet, v)
        assert decoded == text and conflict is None and traced == states
        assert encode(decoded, alphabet, v, rho, tables)[0] == wire
        assert (wire[0] - alphabet.index(crib[0]) - v) % 83 == rho
        matches = []
        for proposed_v in range(1, 84 - len(alphabet)):
            proposed_rho = (wire[0] - alphabet.index(crib[0]) - proposed_v) % 83
            if encode(crib, alphabet, proposed_v, proposed_rho, tables)[0] == wire[:98]:
                matches.append((proposed_v, proposed_rho))
        assert matches == [(v, rho)], matches
        # Real state replay from the carried header, independent of a reset.
        body_deck, replay = list(states[14]), []
        for ch in text[15:]:
            j = alphabet.index(ch) + v; replay.append(body_deck[j]); body_deck = mutate(body_deck, literal[j])
        assert replay == wire[15:] and tuple(body_deck) == states[-1]
        total_events += len(text)
        controls.append({'seed': seed, 'inventory': aid, 'source': row['id'], 'v': v, 'rho': rho,
                         'status': 'PASS_EXACT_DERIVED_KEY_AND_ALL_TEXT', 'crib_keys': len(matches),
                         'all_text_characters': len(text), 'uncribbed_characters': len(text) - 98,
                         'full_or_blind_fitted_key_gate_credit': 0})
    save(OUT / 'CONTROL.json', {'status': 'PASS', 'timestamp': now(), 'inputs': inputs,
                              'count_orders_independently_checked': 82, 'permutation_inverse_checks': 82,
                              'controls_passed': 4, 'events': total_events, 'controls': controls,
                              'full_or_blind_fitted_key_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': 'READY', 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'inventory_key_counts': {aid: len(a) * (83 - len(a)) for aid, a in ALPHABETS.items()},
                              'key_count': sum(len(a) * (83 - len(a)) for a in ALPHABETS.values()),
                              'framing': 'c0metadata/c1text/header15carry/commonreset',
                              'actual_cap_seconds': 300, 'local_deadline': DEADLINE.isoformat()})
    print(json.dumps({'status': 'PASS', 'controls': 4, 'events': total_events, 'keys': 6380}))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    start = time.monotonic(); inputs = []
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    assert json.loads((OUT / 'CONTROL.json').read_bytes())['controls_passed'] == 4
    payload = load(WIRE, inputs)['messages']
    wire = {n: payload[n]['values'][1:] for n in NAMES}
    assert [len(wire[n]) for n in NAMES] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert all(wire[n][0] == 66 for n in NAMES)
    tables = {j: deal(j) for j in range(1, 83)}
    rank_cache = {rho: numeric_trace(wire['east1'], rho, tables)[0] for rho in range(83) if rho != 66}
    trials, diagnostics, valid, full_e1, models = [], Counter(), [], 0, None
    inventory_rows = []
    for aid, alphabet in ALPHABETS.items():
        count, first_bad = 0, Counter()
        for v in range(1, 84 - len(alphabet)):
            for first_p in range(len(alphabet)):
                assert time.monotonic() - start < 300 and datetime.now(timezone.utc) < DEADLINE
                rho = (66 - first_p - v) % 83
                text, conflict = read_prefix(rank_cache[rho], alphabet, v)
                assert text and text[0] == alphabet[first_p]
                row = {'inventory': aid, 'v': v, 'rho': rho, 'first_plaintext': alphabet[first_p]}
                count += 1
                if conflict:
                    row.update(status='INVALID_E1', conflict=conflict, prefix=text)
                    diagnostics[text] += 1; first_bad[conflict['at_c']] += 1
                    trials.append(row); continue
                full_e1 += 1
                if models is None:
                    models = load(PACK, inputs)
                row['exact_tablet_matches'] = [m['id'] for m in models if m['text'] == text]
                plaintexts, other_bad = {'east1': text}, None
                for n in NAMES[1:]:
                    ranks, _ = numeric_trace(wire[n], rho, tables)
                    decoded, bad = read_prefix(ranks, alphabet, v)
                    if bad:
                        other_bad = {'message': n, **bad}; diagnostics[decoded] += 1
                        break
                    plaintexts[n] = decoded
                if other_bad:
                    row.update(status='INVALID_OTHER_MESSAGE', conflict=other_bad)
                else:
                    for n, decoded in plaintexts.items():
                        assert encode(decoded, alphabet, v, rho, tables)[0] == wire[n]
                    assert plaintexts['east1'][:24] == plaintexts['west1'][:24] == plaintexts['east2'][:24]
                    assert plaintexts['east4'][:20] == plaintexts['west4'][:20] == plaintexts['east5'][:20]
                    row['status'] = 'FULLY_VALID_NEEDS_HUMAN_READING'
                    valid.append({**row, 'plaintexts': plaintexts})
                trials.append(row)
        inventory_rows.append({'inventory': aid, 'keys': count, 'first_invalid_c_counts': dict(sorted(first_bad.items()))})
    assert len(trials) == 6380 and len({(r['inventory'], r['v'], r['rho']) for r in trials}) == 6380
    save(OUT / 'DIAGNOSTICS.json', [{'text': text, 'key_count': count} for text, count in sorted(diagnostics.items())])
    save(OUT / 'VALID.json', valid)
    bulk = OUT / 'generated/KEY_TRIALS.jsonl.gz'; assert not bulk.exists(); bulk.parent.mkdir(parents=True, exist_ok=True)
    bulk.write_bytes(gzip.compress(('\n'.join(json.dumps(t, ensure_ascii=False) for t in trials) + '\n').encode(), mtime=0))
    save(OUT / 'RESULT.json', {'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'status': 'READING_PENDING', 'keys': len(trials), 'inventory_rows': inventory_rows,
                             'numeric_e1_trajectories': len(rank_cache), 'numeric_e1_events': 98 * len(rank_cache),
                             'full_e1_keys': full_e1, 'all_nine_valid_keys': len(valid),
                             'distinct_diagnostic_strings': len(diagnostics),
                             'diagnostic_characters': sum(len(s) for s in diagnostics),
                             'longest_diagnostic': max(map(len, diagnostics), default=0),
                             'full_or_blind_fitted_key_gate_credit': 0,
                             'bulk': {'path': str(bulk.relative_to(ROOT)).replace('\\', '/'),
                                      'bytes': bulk.stat().st_size, 'SHA256': sha(bulk.read_bytes())},
                             'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    args = parser.parse_args(); (prepare if args.mode == 'prepare' else actual)()
