#!/usr/bin/env python3
"""47: complete recorded lore books, transferred inverse-J crib maps, c0 head swap."""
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
OUT = ROOT / 'results/tier1_nonce_lore_books_20261016'
BASE = 'scripts/tier1_lore_prefix_cuts.py'
BASE_PIN = 'fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44'
REGISTRY = 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
REGISTRY_PIN = 'cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe'
OLD = 'results/tier1_arbitrary_inverse_deck_20261015/'
OLD_MANIFEST_PIN = 'dbcb5be3ebba4df8216a0dd645cbf74ec5862b88bcd52af8ced781af12890017'
OLD_RESULT_PIN = '7ed5c1e4116c0e7422dc69d1cd10d95255ea7c76fba0a5e776ccd6d59b2f6940'
MAPS = ROOT / (OLD + 'generated/PARTIAL_MAPS.jsonl.gz')
MAP_CONTENT_PIN = '1ea8a9ef24f80680b50143fedbe413adff489142d70178645fa53b68a965e61d'
MAP_STORED_PIN = '38fa7ac8507bc471a21e8f4ecb6f8b492c99e406f1b1cfa4f1bd262ddda1bc58'
HEAD_RESULT = 'results/tier1_nonce_head_swap_20261016/RESULT.json'
HEAD_PIN = 'dbcd55ca723ff2bd0ce62b32e496f30acfb4755f4b26075fe35fb5e9424586a1'
INV = [0] + [pow(i, -1, 83) for i in range(1, 83)]


def helper():
    assert hashlib.sha256((ROOT / BASE).read_bytes()).hexdigest() == BASE_PIN
    spec = importlib.util.spec_from_file_location('fixed47_metadata', ROOT / BASE)
    lib = importlib.util.module_from_spec(spec); spec.loader.exec_module(lib)
    return lib


def initial(book, nonce):
    deck = list(book); at = deck.index(nonce); deck[0], deck[at] = deck[at], deck[0]
    return deck


def update(deck, j):
    return [deck[(j + INV[i]) % 83] for i in range(83)]


def encode(text, alphabet, v, book, nonce=None):
    deck = list(book) if nonce is None else initial(book, nonce); cipher = []
    for ch in text:
        j = (alphabet.index(ch) + v) % 83; cipher.append(deck[j]); deck = update(deck, j)
    return cipher


def decode(cipher, alphabet, v, book, nonce):
    deck = initial(book, nonce); text, failure = [], None
    for t, c in enumerate(cipher):
        j = deck.index(c); p = (j - v) % 83
        if p >= len(alphabet):
            failure = {'text_index': t, 'canonical_index': t + 1, 'cipher': c, 'cut': j,
                'unused_plaintext_id': p, 'unevaluated_suffix': len(cipher) - t - 1}; break
        text.append(alphabet[p]); deck = update(deck, j)
    text = ''.join(text); assert encode(text, alphabet, v, book, nonce) == cipher[:len(text)]
    return text, failure


def filter_maps(maps, books, forbidden_heads):
    eligible = {bid for bid, book in books.items() if book[0] not in forbidden_heads}
    index = collections.defaultdict(set)
    for bid in eligible:
        for slot, card in enumerate(books[bid]):
            index[slot, card].add(bid)
    for row in maps:
        candidates = set(eligible); empty_at = None
        for slot, card in row['assignments']:
            candidates.intersection_update(index[slot, card])
            if not candidates:
                empty_at = [slot, card]; break
        yield row, sorted(candidates), empty_at


def controls(base):
    fixtures = []
    for seed, (aid, alphabet) in zip(range(47300, 47304), base.ALPHABETS.items(), strict=True):
        rng = random.Random(seed); book, _ = base.seeded_book(seed); v = rng.randrange(1, 84 - len(alphabet))
        deck, origins, prefix, cards, assignments = list(book), list(range(83)), [], [], {}
        for t in range(24):
            p = next(p for p in [(t + k) % len(alphabet) for k in range(len(alphabet))]
                     if deck[(p + v) % 83] != book[0])
            j = (p + v) % 83; prefix.append(alphabet[p]); cards.append(deck[j]); assignments[origins[j]] = deck[j]
            deck, origins = update(deck, j), update(origins, j)
        prefix = ''.join(prefix); candidates = sorted(set(range(83)) - set(cards) - {book[0]})
        nonces = ([book[0]] + rng.sample(candidates, 2)) if seed % 2 == 0 else rng.sample(candidates, 3)
        assert all(encode(prefix, alphabet, v, book, n) == cards for n in nonces)
        # A prior post-crib KNOWN_INVALID tag must never suppress a compatible map.
        row = {'id': 'PUBLIC', 'inventory': aid, 'v': v, 'assignments': sorted(assignments.items()), 'status': 'KNOWN_INVALID'}
        decoy = list(book); first = row['assignments'][0][0]; other = (first + 1) % 83
        decoy[first], decoy[other] = decoy[other], decoy[first]
        assert list(filter_maps([row], {'TRUE': book, 'DECOY': decoy}, set(cards)))[0][1] == ['TRUE']
        tail = ''.join(rng.choice(alphabet) for _ in range(200)); text = prefix + tail
        for nonce in nonces:
            cipher = encode(text, alphabet, v, book, nonce)
            assert decode(cipher, alphabet, v, book, nonce) == (text, None)
            assert all(a != b for a, b in zip([nonce] + cipher, cipher))
        fixtures.append({'public_seed': seed, 'inventory': aid, 'v': v, 'known_prefix': 24,
            'bound_slots': len(assignments), 'nonce_count': 3, 'head_is_one_nonce': book[0] in nonces,
            'stored_post_crib_invalid_tag_ignored': True, 'true_book_only_filter': True,
            'exact_tail_characters_across_three_messages': 600})
    return {'status': 'PASS', 'public_given_book_fixtures': fixtures, 'exact_tail_characters': 2400,
            'blind_recovery_gate_credit': 0, 'note': 'Designed positive prefixes avoid head; no natural-language or blind-recovery claim.'}


def run(args, base):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    checked = controls(base); out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    base.save(out / 'CONTROLS.json', checked); inputs = []; base.pinned(BASE, BASE_PIN, inputs)
    old_manifest = json.loads(base.pinned(OLD + 'MANIFEST.json', OLD_MANIFEST_PIN, inputs))
    old_result = json.loads(base.pinned(OLD + 'RESULT.json', OLD_RESULT_PIN, inputs))
    assert old_manifest['decoded']['generated/PARTIAL_MAPS.jsonl.gz']['uncompressed_sha256'] == MAP_CONTENT_PIN
    assert old_result['counts']['unique_partial_maps'] == 2164
    head = json.loads(base.pinned(HEAD_RESULT, HEAD_PIN, inputs)); forbidden = set(head['common_initial_head_forbidden_labels'])
    assert head['nonce_occurrence_witnesses'] == 0 and len(forbidden) == 31
    base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': base.sha(source),
        'scope': 'All1176 exact literal books and all2164 old crib-compatible maps; c0 head-swap, no old continuation transfer'})
    raw = base.pinned(REGISTRY, REGISTRY_PIN, inputs); registry = [json.loads(line) for line in raw.splitlines()]
    books = {}
    for record in registry:
        book, terminal = base.seeded_book(record['seed'])
        assert terminal == record['terminal_state'] and base.sha(bytes(book)) == record['B_bytes_sha256']
        books[record['id']] = book
    assert len(books) == 1176
    compressed = args.maps.resolve().read_bytes(); content = gzip.decompress(compressed)
    assert base.sha(content) == MAP_CONTENT_PIN and len(content) == 604572
    if args.maps.resolve() == MAPS:
        assert base.sha(compressed) == MAP_STORED_PIN
    inputs.append({'path': args.maps.resolve().relative_to(ROOT).as_posix(), 'bytes': len(compressed),
        'SHA256': base.sha(compressed), 'uncompressed_bytes': len(content), 'uncompressed_SHA256': base.sha(content)})
    maps = [json.loads(line) for line in content.splitlines()]
    assert len(maps) == len({r['id'] for r in maps}) == 2164
    assert all(not r['complete_key'] and len(r['assignments']) == r['identified'] for r in maps)
    started = time.monotonic(); compatible = collections.defaultdict(list); book_matches = collections.Counter(); map_matches = 0
    with (out / 'MAP_ROWS.jsonl').open('w', encoding='ascii', newline='\n') as stream:
        for row, matches, empty_at in filter_maps(maps, books, forbidden):
            for bid in matches:
                compatible[bid, row['inventory'], row['v']].append(row['id']); book_matches[bid] += 1
            map_matches += len(matches)
            base.emit(stream, {'old_map_id': row['id'], 'inventory': row['inventory'], 'v': row['v'],
                'identified': row['identified'], 'old_status_provenance_only': row.get('status'),
                'matched_books': matches, 'first_empty_intersection_assignment': empty_at})
    with (out / 'BOOK_ROWS.jsonl').open('w', encoding='ascii', newline='\n') as stream:
        for record in registry:
            bid = record['id']; excluded = books[bid][0] in forbidden
            base.emit(stream, {'id': bid, 'word': record['word'], 'B_SHA256': record['B_bytes_sha256'],
                'initial_head': books[bid][0], 'head_precluded': excluded, 'matched_map_count': book_matches[bid],
                'status': 'HEAD_PRECLUDED' if excluded else 'COMPATIBLE_MAP' if book_matches[bid] else 'NO_STORED_CRIB_MAP_MATCH'})
    key_rows, packet, valid = [], [], []; canonical_accesses = 0
    if compatible:
        # No new key filling: each accepted literal B/v is already complete.
        canonical_accesses = 1
        data = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
        wire = {name: data[name]['values'][1:] for name in base.NAMES}
        single_path = ROOT / (OLD + 'generated/SINGLES.jsonl.gz'); single_content = gzip.decompress(single_path.read_bytes())
        assert base.sha(single_content) == old_result['generated_pins']['generated/SINGLES.jsonl.gz']['uncompressed_sha256']
        inputs.append({'path': single_path.relative_to(ROOT).as_posix(), 'uncompressed_bytes': len(single_content), 'uncompressed_SHA256': base.sha(single_content)})
        singles = [json.loads(line) for line in single_content.splitlines()]; sources = {r['id']: r for r in base.crib_rows(inputs)}
        origins = collections.defaultdict(list)
        for number, ((bid, aid, v), map_ids) in enumerate(sorted(compatible.items()), 1):
            case = f'K{number:05d}'; alpha = base.ALPHABETS[aid]; selected = [sources[s['crib']] for s in singles if s['partial_map_id'] in map_ids]
            decoded, failures = {}, {}
            for name in base.NAMES:
                decoded[name], failures[name] = decode(wire[name], alpha, v, books[bid], data[name]['values'][0])
            invalid = any(f is not None for f in failures.values())
            group_checks = {group: len({decoded[name][:length] for name in names}) == 1 and all(len(decoded[name]) >= length for name in names)
                for group, (length, names) in {'G24': (24, ('east1', 'west1', 'east2')), 'G20': (20, ('east4', 'west4', 'east5'))}.items()}
            for name in base.NAMES:
                known = base.known_prefix(selected, name, wire); assert decoded[name][:len(known)] == known
                text = decoded[name][len(known):]
                if text:
                    origins[text].append({'case': case, 'message': name, 'canonical_start': len(known) + 1, 'candidate_known_invalid': invalid})
            entry = {'case': case, 'book': bid, 'inventory': aid, 'v': v, 'old_map_ids': map_ids,
                     'texts_before_invalid_or_end': decoded, 'failures': failures, 'shared_opening_plaintext_checks': group_checks}
            key_rows.append(entry)
            if not invalid and all(group_checks.values()):
                valid.append(entry)
        packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'all_origins_known_invalid': all(r['candidate_known_invalid'] for r in refs),
                   'origins': refs} for i, (text, refs) in enumerate(sorted(origins.items()), 1)]
    base.save(out / 'COMPLETE_KEYS.json', key_rows); base.save(out / 'READING_PACKET.json', packet); base.save(out / 'VALID_KEYS.json', valid)
    eligible_books = sum(book[0] not in forbidden for book in books.values())
    result = {'status': 'NEEDS_READING' if packet or valid else 'NOTHING', 'is_SIGNAL': False, 'time': base.now(),
        'elapsed_filter_seconds': time.monotonic() - started, 'literal_books': 1176, 'head_precluded_books': 1176 - eligible_books,
        'head_eligible_books': eligible_books, 'old_compatible_maps_loaded': len(maps),
        'old_post_crib_invalid_maps_retained': old_result['counts']['maps_with_known_contradiction'],
        'logical_eligible_book_map_pairs': eligible_books * len(maps), 'map_book_matches': map_matches,
        'distinct_complete_keys': len(compatible), 'fully_valid_nine_keys': len(valid), 'canonical_corpus_accesses': canonical_accesses,
        'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
        'old_prefix_cipher_tests_rerun': 0, 'free_entries_filled': 0,
        'limits': 'Fixed1176 literal B, exact20 actions/rank tables/all83v and518 existing sources, c0 head-swap/common-opening-plaintext premise. Old continuation failures not transferred; arbitrary B/nonce rules/other text remain open.'}
    base.save(out / 'RESULT.json', result); base.save(out / 'INPUTS.json', inputs)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': base.sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': base.sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()], 'dependencies': 'Python3.12 standard library; pinned37 registry/helper,46 result and ignored20 generated partial-map packet',
        'regeneration': 'python scripts/tier1_nonce_lore_books.py --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'map_regeneration': ['python scripts/tier1_arbitrary_inverse_deck.py --mode controls --out results/tier1_nonce_lore_books_20261016/generated/old20',
            'python scripts/tier1_arbitrary_inverse_deck.py --mode prepare --root . --out results/tier1_nonce_lore_books_20261016/generated/old20',
            'python scripts/tier1_arbitrary_inverse_deck.py --mode actual --root . --out results/tier1_nonce_lore_books_20261016/generated/old20',
            'Then pass --maps results/tier1_nonce_lore_books_20261016/generated/old20/generated/PARTIAL_MAPS.jsonl.gz; uncompressed bytes must match.'],
        'note': 'No old actual modes automatically executed. Maps are historical generated input; compressed timestamp may vary on regeneration. Bulk stays ignored.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--out', type=Path, default=OUT); parser.add_argument('--maps', type=Path, default=MAPS)
    run(parser.parse_args(), helper())
