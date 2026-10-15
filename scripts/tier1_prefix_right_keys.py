#!/usr/bin/env python3
"""43: complete ordered-book small-alphabet prefix-right keys, no fitted entries."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_prefix_right_keys_20261015'
BASE = 'scripts/tier1_lore_prefix_cuts.py'
BASE_PIN = 'fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44'
N = 83
LIMIT = 300


def helper():
    raw = (ROOT / BASE).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BASE_PIN
    spec = importlib.util.spec_from_file_location('fixed_metadata_for43', ROOT / BASE)
    lib = importlib.util.module_from_spec(spec); spec.loader.exec_module(lib)
    return lib


def update(deck, j):
    part = deck[:j + 1][::-1] + deck[j + 1:]
    return part[-1:] + part[:-1]


def moved(position, j):
    return ((j - position if position <= j else position) + 1) % N


def allowed(n):
    return [v for v in range(N) if all((p + v) % N != 1 for p in range(n))]


def encode_ids(ids, v, rho):
    deck = [(i + rho) % N for i in range(N)]; cipher, states = [], []
    for p in ids:
        j = (p + v) % N; cipher.append(deck[j]); deck = update(deck, j)
        states.append(tuple(deck))
    return cipher, states


def oracle_ids(ids, v, rho):
    positions = [(card - rho) % N for card in range(N)]; cipher, states = [], []
    for p in ids:
        j = (p + v) % N; cipher.append(positions.index(j))
        positions = [moved(pos, j) for pos in positions]
        state = [None] * N
        for card, pos in enumerate(positions):
            state[pos] = card
        states.append(tuple(state))
    return cipher, states


class Cache:
    def __init__(self, wire):
        self.wire, self.rows, self.events = wire, {}, 0

    def get(self, rho, name, t):
        key = rho, name
        if key not in self.rows:
            self.rows[key] = {'deck': [(i + rho) % N for i in range(N)], 'ranks': []}
        row = self.rows[key]
        while len(row['ranks']) <= t:
            i = len(row['ranks']); j = row['deck'].index(self.wire[name][i])
            if i and j == 1:
                assert self.wire[name][i] == self.wire[name][i - 1]
            row['ranks'].append(j); row['deck'] = update(row['deck'], j); self.events += 1
        return row['ranks'][t]


def evaluate(alphabet, v, rho, wire, names, cache):
    parts, failure = [], None
    for name in names:
        ids = []
        for t in range(len(wire[name])):
            j = cache.get(rho, name, t); p = (j - v) % N
            if p >= len(alphabet):
                failure = {'message': name, 'text_index': t, 'canonical_index': t + 1,
                    'selected_rank': j, 'decoded_unused_id': p, 'observed_cipher': wire[name][t],
                    'later_message_slots_not_evaluated': len(wire[name]) - t - 1,
                    'later_messages_not_evaluated': list(names[names.index(name) + 1:])}
                break
            ids.append(p)
        text = ''.join(alphabet[p] for p in ids)
        if ids:
            assert encode_ids(ids, v, rho)[0] == wire[name][:len(ids)]
        parts.append((name, text))
        if failure:
            break
    return failure, parts


def controls(base):
    rng = random.Random(43000); deck = list(range(N)); rng.shuffle(deck)
    for j in range(N):
        scattered = [None] * N
        for pos, card in enumerate(deck):
            scattered[moved(pos, j)] = card
        assert scattered == update(deck, j) and scattered[1] == deck[j]
    assert sum(len(a) * len(allowed(len(a))) for a in base.ALPHABETS.values()) == 6380
    fixtures = []
    for seed, (aid, alphabet) in zip(range(43300, 43304), base.ALPHABETS.items(), strict=True):
        rng = random.Random(seed); v = rng.choice(allowed(len(alphabet))); rho = rng.randrange(N)
        tail = alphabet + alphabet[0] * 3 + ''.join(rng.choice(alphabet) for _ in range(197 - len(alphabet)))
        text = rng.choice(alphabet) + tail; ids = [alphabet.index(ch) for ch in text]
        cipher, states = encode_ids(ids, v, rho)
        assert (cipher, states) == oracle_ids(ids, v, rho)
        assert all(x != y for x, y in zip(cipher, cipher[1:]))
        assert (cipher[0] - (ids[0] + v)) % N == rho
        all_candidates = {(vv, (cipher[0] - (p + vv)) % N) for vv in allowed(len(alphabet)) for p in range(len(alphabet))}
        assert (v, rho) in all_candidates and len(all_candidates) == len(alphabet) * (N - len(alphabet))
        wire = {'east1': cipher}; cache = Cache(wire)
        assert evaluate(alphabet, v, rho, wire, ('east1',), cache) == (None, [('east1', text)])
        events = cache.events
        assert evaluate(alphabet, v, rho, wire, ('east1',), cache) == (None, [('east1', text)]) and cache.events == events
        carry = list(states[14]); after = []
        for p in ids[15:]:
            j = (p + v) % N; after.append(carry[j]); carry = update(carry, j)
        assert after == cipher[15:] and tuple(carry) == states[-1]
        meta = [rng.randrange(N)] + cipher
        assert evaluate(alphabet, v, rho, {'east1': meta[1:]}, ('east1',), Cache({'east1': meta[1:]}))[1][0][1] == text
        dummy = next(p for p in range(len(alphabet), N) if (p + v) % N != 1)
        bad_wire = encode_ids([ids[0], dummy, ids[-1]], v, rho)[0]
        bad_cache = Cache({'east1': bad_wire})
        failure, prefix = evaluate(alphabet, v, rho, {'east1': bad_wire}, ('east1',), bad_cache)
        assert failure['text_index'] == 1 and failure['decoded_unused_id'] == dummy and prefix == [('east1', text[0])]
        assert failure['later_message_slots_not_evaluated'] == 1
        assert (bad_cache.get(rho, 'east1', 2) - v) % N == ids[-1]
        alt = ids[:24] + [(ids[24] + 1) % len(alphabet)]
        assert encode_ids(alt, v, rho)[0][:24] == cipher[:24]
        sigma = list(range(N)); rng.shuffle(sigma); current = [sigma[(i + rho) % N] for i in range(N)]; relabeled = []
        for p in ids:
            j = (p + v) % N; relabeled.append(current[j]); current = update(current, j)
        assert relabeled == [sigma[c] for c in cipher]
        # Selecting rank1 immediately after any emission repeats that card.
        repeated = encode_ids([0, (1 - v) % N], v, rho)[0]
        assert repeated[0] == repeated[1]
        fixtures.append({'public_seed': seed, 'inventory': aid, 'v': v, 'rho': rho,
            'known_characters': 1, 'exact_tail_characters': 200, 'position_oracle_full_states': True,
            'header_carry_metadata_shared_reset': True, 'cache_reuse_invalid_stop': True,
            'no_adjacent_repeats_and_conditional_relabeling': True})
    return {'status': 'PASS', 'all_rank_action_checks': 83, 'public_given_key_fixtures': fixtures,
            'exact_tail_characters': 800, 'blind_fitted_recovery_gate_credit': 0}


def actual(args, base):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    checked = controls(base); out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    inputs = []; base.pinned(BASE, BASE_PIN, inputs); base.save(out / 'CONTROLS.json', checked)
    models = [{'id': aid + f':v{v:02d}', 'inventory': aid, 'alphabet': a, 'v': v, 'size': len(a),
               'keys_from_all_first_characters': len(a)} for aid, a in base.ALPHABETS.items() for v in allowed(len(a))]
    assert len(models) == 210 and sum(m['size'] for m in models) == 6380
    base.save(out / 'MODELS.json', models)
    began = time.monotonic(); base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': base.sha(source),
        'cap_seconds': LIMIT, 'key_count': 6380, 'model_count': 210, 'rank1_palette_exclusion': True})
    canonical = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
    wire = {n: canonical[n]['values'][1:] for n in base.NAMES}; cache = Cache(wire)
    counts, hist, summaries, origins, valid = collections.Counter(), collections.Counter(), [], collections.defaultdict(list), []
    capped = False
    with gzip.open(generated / 'TRIAL_ROWS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as trials:
        for model in models:
            local = collections.Counter(); max_prefix = 0
            for first, char in enumerate(model['alphabet']):
                if time.monotonic() - began > LIMIT:
                    capped = True; break
                v = model['v']; rho = (wire['east1'][0] - (first + v)) % N; case = model['id'] + f':rho{rho:02d}'
                failure, parts = evaluate(model['alphabet'], v, rho, wire, base.NAMES, cache)
                assert parts[0][1][0] == char
                status = 'INVALID_COMPLETE_KEY' if failure else 'FULLY_VALID_NINE_NEEDS_READING'
                counts[status] += 1; local[status] += 1; counts['keys_checked'] += 1
                max_prefix = max(max_prefix, *(len(text) for _, text in parts))
                if failure:
                    hist[(failure['message'], failure['text_index'])] += 1
                else:
                    texts = dict(parts)
                    assert len({texts[n][:24] for n in ('east1', 'west1', 'east2')}) == 1
                    assert len({texts[n][:20] for n in ('east4', 'west4', 'east5')}) == 1
                    valid.append({'case': case, 'v': v, 'rho': rho, 'inventory': model['inventory'], 'texts': texts})
                base.emit(trials, {'case': case, 'model': model['id'], 'inventory': model['inventory'], 'v': v, 'rho': rho,
                    'first_character_crib': char, 'status': status, 'failure': failure, 'valid_prefixes': dict(parts),
                    'free_entries_filled': 0})
                for name, text in parts:
                    known = min(1, base.lcp(wire[name], wire['east1'])); uncribbed = text[known:]
                    if uncribbed:
                        origins[uncribbed].append({'case': case, 'message': name, 'canonical_start': known + 1,
                            'candidate_known_invalid': failure is not None})
            summaries.append({'model': model['id'], 'status': 'CAPPED_UNKNOWN' if capped else 'COMPLETE',
                'counts': dict(local), 'max_valid_prefix': max_prefix})
            if capped:
                break
    with gzip.open(generated / 'NUMERIC_RANKS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for (rho, name), row in sorted(cache.rows.items()):
            base.emit(stream, {'rho': rho, 'message': name, 'ranks': row['ranks']})
    packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'all_origins_known_invalid': all(r['candidate_known_invalid'] for r in refs),
               'sample_origins': refs[:3]} for i, (text, refs) in enumerate(sorted(origins.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in origins[row['text']]:
                base.emit(stream, {'reading_id': row['id'], **ref})
    base.save(out / 'READING_PACKET.json', packet); base.save(out / 'VALID_KEYS.json', valid)
    base.save(out / 'MODEL_SUMMARIES.json', summaries); base.save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet or valid else 'NOTHING', 'is_SIGNAL': False,
        'time': base.now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT, 'counts': dict(counts),
        'total_complete_keys': 6380, 'complete_keys_unvisited': 6380 - counts['keys_checked'],
        'fully_valid_nine_message_keys': len(valid), 'numeric_initial_states_used': len({rho for rho, _ in cache.rows}),
        'unique_numeric_events_decoded': cache.events, 'failure_histogram': [{'message': n, 'text_index': t, 'keys': c} for (n, t), c in sorted(hist.items())],
        'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
        'source_crib_files_opened': False, 'free_key_entries_filled': 0,
        'frame': 'c0metadata/c1text/header15carry/commonreset',
        'limits': 'Ordered rotated initial book; consecutive small-letter ranks with offset; reverse0..j then rotate whole deck right1; no rank1 in palette. Not arbitrary decks/codebooks or all prefix-right ciphers.'}
    base.save(out / 'RESULT.json', result)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': base.sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': base.sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()], 'dependencies': 'Python3.12 standard library; pinned metadata helper',
        'regeneration': 'python scripts/tier1_prefix_right_keys.py actual --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output path; all scientific inputs pinned, bulk ignored; gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual')); parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args(); base = helper()
    if args.mode == 'controls':
        print(json.dumps(controls(base), indent=2))
    else:
        actual(args, base)
