#!/usr/bin/env python3
"""46: previously unrun c0 head-swap/common-plaintext necessary occurrence test."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_nonce_head_swap_20261016'
CANON = 'data/derived/messages.json'
PIN = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
GROUPS = {'G24': (24, ('east1', 'west1', 'east2')), 'G20': (20, ('east4', 'west4', 'east5'))}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


def initialize(book, nonce):
    deck = list(book); where = deck.index(nonce); deck[0], deck[where] = deck[where], deck[0]
    return deck


def controls():
    checked, equal_cases, head_in_nonce, outside_head = 0, 0, 0, 0
    for book in itertools.permutations(range(5)):
        for nonces in itertools.permutations(range(5), 3):
            decks = [initialize(book, n) for n in nonces]
            forbidden = set(nonces) | {book[0]}; equal_outputs = set()
            for x in range(5):
                values = [deck[x] for deck in decks]; shared = len(set(values)) == 1
                assert shared == (book[x] not in forbidden)
                if shared:
                    equal_outputs.add(values[0]); equal_cases += 1
                checked += 1
            assert equal_outputs == set(book) - forbidden
            if book[0] in nonces:
                head_in_nonce += 1; assert decks[nonces.index(book[0])] == list(book)
            else:
                outside_head += 1
    assert checked == 36000 and head_in_nonce and outside_head
    fixtures = []
    for seed in range(46300, 46304):
        rng = random.Random(seed); book = list(range(83)); rng.shuffle(book)
        nonces = ([book[0]] + rng.sample(book[1:], 2)) if seed % 2 == 0 else rng.sample(book[1:], 3)
        initialized = [initialize(book, n) for n in nonces]; decks = [list(d) for d in initialized]
        origins = list(range(83)); forbidden = set(nonces) | {book[0]}; same, different = 0, 0
        for t in range(240):
            read = rng.randrange(83); values = [d[read] for d in decks]; x = origins[read]
            assert values == [d[x] for d in initialized]
            equal = len(set(values)) == 1
            assert equal == (book[x] not in forbidden)
            same += equal; different += not equal
            update = list(range(83)); rng.shuffle(update)
            decks = [[d[i] for i in update] for d in decks]; origins = [origins[i] for i in update]
        assert same and different
        fixtures.append({'public_seed': seed, 'head_is_one_nonce': book[0] in nonces,
            'common_action_events': 240, 'equal_outputs': same, 'different_outputs': different,
            'literal_deck_and_transported_position_match': True})
    return {'status': 'PASS', 'tiny_compiled_position_checks': checked, 'tiny_equal_cases': equal_cases,
            'tiny_nonce_triples_with_head_inside': head_in_nonce, 'tiny_nonce_triples_with_head_outside': outside_head,
            'public83_fixtures': fixtures, 'blind_key_recovery_credit': 0}


def run(args):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    checked = controls(); out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'CONTROLS.json', checked)
    save(out / 'ACTUAL_STARTED.json', {'time': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()),
        'source_SHA256': sha(source), 'unexamined_test': 'Group c0 nonces absent from its shared c1..24/c1..20 ciphertext prefix'})
    raw = (ROOT / CANON).read_bytes(); assert sha(raw) == PIN
    messages = json.loads(raw)['messages']; summaries = []; all_shared = set(); total_hits = 0
    for group, (length, names) in GROUPS.items():
        nonces = {n: messages[n]['values'][0] for n in names}; assert len(set(nonces.values())) == 3
        prefixes = [messages[n]['values'][1:1 + length] for n in names]
        assert all(p == prefixes[0] for p in prefixes) and len(prefixes[0]) == length
        common = prefixes[0]; nonce_labels = set(nonces.values()); hits = []
        for index, card in enumerate(common, 1):
            if card in nonce_labels:
                hits.append({'shared_canonical_index': index, 'card': card,
                    'nonce_owner_messages': [name for name, nonce in nonces.items() if nonce == card],
                    'shared_by_messages': list(names)})
        all_shared.update(common); total_hits += len(hits)
        summaries.append({'group': group, 'members': list(names), 'common_prefix_length': length, 'nonces': nonces,
            'common_ciphertext_prefix': common, 'nonce_occurrence_witnesses': hits,
            'conditional_status': 'CONTRADICTION' if hits else 'NECESSARY_COMPATIBILITY_ONLY',
            'initial_head_labels_forbidden_by_common_prefix': sorted(set(common)),
            'initial_head_labels_remaining_if_no_contradiction': sorted(set(range(83)) - set(common)) if not hits else None})
    save(out / 'GROUPS.json', summaries)
    result = {'status': 'CONDITIONAL_FRAMING_CONTRADICTION' if total_hits else 'UNCLEAR_COMPATIBLE_NECESSARY_TEST',
        'is_SIGNAL': False, 'time': time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()),
        'groups_checked': 2, 'shared_positions_checked': 44, 'nonce_occurrence_witnesses': total_hits,
        'groups_with_contradiction': sum(bool(r['nonce_occurrence_witnesses']) for r in summaries),
        'common_initial_head_forbidden_labels': sorted(all_shared),
        'common_initial_head_candidates_if_no_contradiction': sorted(set(range(83)) - all_shared) if not total_hits else None,
        'common_plaintext_assumed_not_inferred': True, 'actual_keys_recovered': 0, 'plaintext_characters_recovered': 0,
        'limits': 'Only c0 head-swap initialization from one common B, identical opening plaintext and fixed common position reads/actions. Does not exclude general nonce handling, different plaintext, label-dependent actions or arbitrary deck ciphers.'}
    save(out / 'RESULT.json', result)
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': sha(source)},
        'inputs': [{'path': CANON, 'bytes': len(raw), 'SHA256': sha(raw)}],
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()], 'dependencies': 'Python3.12 standard library',
        'regeneration': 'python scripts/tier1_nonce_head_swap.py --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output path; previous algebra reused, first raw nonce-occurrence check in this branch. No ninth holdout or novelty claim.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--out', type=Path, default=OUT)
    run(parser.parse_args())
