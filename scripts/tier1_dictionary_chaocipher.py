#!/usr/bin/env python3
"""42: exact41 reserved-card Chaocipher, remaining public dictionary words.

Source-only prepare checks original public normalization against the already
committed37 registry. Actual uses that registry and exact41 transfer receipts;
it does not depend on the ignored public packet or repeat starter decoding.
"""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_dictionary_chaocipher_20261015'
REPORT = ROOT / 'notes/CHAOCIPHER_DICTIONARY_SOURCE_20261015.json'
LIB = 'scripts/tier1_small_chaocipher.py'
LIB_PIN = 'f8dde816c5b7026fdbe747d0dd6655c85fdd489bec768832f1828fa4276afb63'
REGISTRY = 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
REGISTRY_PIN = 'cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe'
PUBLIC = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PUBLIC_PIN = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
OLD = 'results/tier1_small_chaocipher_20261015/'
OLD_PINS = {
 'MANIFEST.json': 'e88229543a95f39b6a4921acc8a17afbe6f06eb2b8fa8822511a691d869754e9',
 'BOOKS.json': '7ab6bdaae5801ef386575bf418f92892929416d16a65ff4705c7646b05918d5b',
 'MODELS.json': '41b441e94c1e2620971f5632cd824dc91ba82067ce89e50ab35854da8d34922a',
 'TRIAL_ROWS.jsonl': '085ba0eae1dd83bf2fbcdd388e0c0e6c21a6b7befa2a0c20aa5ce54b63d2c249',
 'FIRST_CHAR_COVERAGE.json': '4b6b99f5f0e3e7b4e32a74a817a12dfe9a5491d73ae3e6ce8e72d0c3fe027bb1',
 'CONTROLS.json': 'febc7f7a5762b208828942f1c110529c41cd082e09b69b6b590b6eb053b4ca4c'}
LIMIT = 300


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def library():
    assert sha((ROOT / LIB).read_bytes()) == LIB_PIN
    spec = importlib.util.spec_from_file_location('immutable41_for42', ROOT / LIB)
    lib = importlib.util.module_from_spec(spec); spec.loader.exec_module(lib)
    return lib, lib.helper()


def anchor(left):
    offset = left.index(0)
    return tuple(left[offset:] + left[:offset]), offset


def load_source(lib, base, inputs):
    raw = base.pinned(REGISTRY, REGISTRY_PIN, inputs)
    records = [json.loads(line) for line in raw.splitlines()]
    assert len(records) == 1176 and [r['id'] for r in records] == [f'K{i:04d}' for i in range(1, 1177)]
    words = [{'id': r['id'], 'word': unicodedata.normalize('NFC', r['seed_spelling'].upper())} for r in records]
    assert [r['word'] for r in words[:8]] == list(lib.WORDS)
    assert len({r['word'] for r in words}) == 1176
    book_rows, class_rows, word_rows, pair_ids, class_ids = [], [], [], {}, {}
    for record in words:
        refs, missing = {}, {}
        for aid, alphabet in base.ALPHABETS.items():
            if not set(record['word']) <= set(alphabet):
                missing[aid] = ''.join(sorted(set(record['word']) - set(alphabet)))
                continue
            left, right = lib.books(record['word'], alphabet); canonical, offset = anchor(left)
            pair = canonical, tuple(right)
            if pair not in pair_ids:
                bid = f'B{len(pair_ids) + 1:04d}'; pair_ids[pair] = bid
                book_rows.append({'id': bid, 'representative_word': record['id'], 'left_base': list(canonical),
                    'right_base': right, 'left_bytes_SHA256': sha(bytes(canonical)), 'right_bytes_SHA256': sha(bytes(right))})
            bid = pair_ids[pair]; key = bid, aid
            if key not in class_ids:
                cid = f'C{len(class_ids) + 1:04d}'; class_ids[key] = cid
                class_rows.append({'id': cid, 'book_id': bid, 'inventory': aid, 'size': len(alphabet),
                    'representative_word': record['id'], 'members': []})
            cid = class_ids[key]; class_rows[int(cid[1:]) - 1]['members'].append(record['id'])
            refs[aid] = {'class': cid, 'literal_to_canonical_left_offset': offset}
        word_rows.append({'id': record['id'], 'normalized_UTF8_SHA256': sha(record['word'].encode('utf-8')),
            'characters': len(record['word']), 'eligible': refs, 'unsupported': missing})
    counts = collections.Counter()
    for r in word_rows[8:]:
        counts.update(r['eligible'].keys())
    assert dict(counts) == {'EN27': 444, 'FI30': 444, 'EN31': 451, 'FI34': 451}
    fresh = [r for r in class_rows if int(r['representative_word'][1:]) > 8]
    aliases = [{'id': r['id'], 'inventory': aid, 'representative': class_rows[int(ref['class'][1:]) - 1]['representative_word']}
               for r in word_rows[8:] for aid, ref in r['eligible'].items()
               if class_rows[int(ref['class'][1:]) - 1]['representative_word'] != r['id']]
    assert len(class_rows) == 1810 and len(fresh) == 1782 and sum(r['size'] for r in fresh) == 54379
    assert len(aliases) == 8 and {(r['id'], r['representative']) for r in aliases} == {('K0965', 'K0878'), ('K1174', 'K1015')}
    return words, book_rows, class_rows, word_rows, aliases


def load_old(lib, base, inputs, books, classes):
    old = {name: base.pinned(OLD + name, pin, inputs) for name, pin in OLD_PINS.items()}
    manifest = json.loads(old['MANIFEST.json']); assert manifest['source']['SHA256'] == LIB_PIN
    for name in OLD_PINS:
        if name == 'MANIFEST.json':
            continue
        entry = next(r for r in manifest['artifacts'] if r['path'] == name)
        assert entry['SHA256'] == OLD_PINS[name] and entry['bytes'] == len(old[name])
    assert json.loads(old['CONTROLS.json'])['published26_control'] is True
    old_books = {r['id']: r for r in json.loads(old['BOOKS.json'])}
    old_models = {r['id']: r for r in json.loads(old['MODELS.json'])['supported']}
    pair_to_bid = {(tuple(r['left_base']), tuple(r['right_base'])): r['id'] for r in books}
    class_by_pair = {(r['book_id'], r['inventory']): r['id'] for r in classes}
    transferred = collections.defaultdict(dict)
    for line in old['TRIAL_ROWS.jsonl'].splitlines():
        row = json.loads(line); model = old_models[row['model']]; book = old_books[row['book_id']]
        canonical, offset = anchor(book['left_base']); bid = pair_to_bid[(canonical, tuple(book['right_base']))]
        cid = class_by_pair[(bid, model['inventory'])]; rho = (row['rho'] - offset) % 83
        assert row['status'] == 'INVALID_COMPLETE_KEY' and row['failure']['message'] == 'east1'
        assert rho not in transferred[cid]
        transferred[cid][rho] = row
    assert len(transferred) == 28 and sum(len(rows) for rows in transferred.values()) == 860
    old_first = json.loads(old['FIRST_CHAR_COVERAGE.json'])
    assert sum(len(r['first_card_invalid_rotations']) for r in old_first) == 1464
    return transferred


def prepare(lib, base, args):
    inputs = []; words, books, classes, rows, aliases = load_source(lib, base, inputs)
    public_raw = base.pinned(PUBLIC, PUBLIC_PIN, inputs); assert len(public_raw) == 765762
    public = json.loads(public_raw)['keys']; assert len(public) == 1176
    for expected, actual in zip(words, public, strict=True):
        assert expected['id'] == actual['id'] and expected['word'] == actual['normalized']
        assert sha(actual['normalized'].encode('utf-8')) == actual['normalization_sha256']
        assert [ord(ch) for ch in actual['normalized']] == actual['Unicode_ordinals']
        assert [ord(ch) % 83 for ch in actual['normalized']] == actual['ordinal_mod83']
        for literal in actual['literal_aliases']:
            normalized = ' '.join(unicodedata.normalize('NFC', unicodedata.normalize('NFC', literal).upper()).split())
            assert normalized == actual['normalized']
    literal_forms = sum(len(r['literal_aliases']) for r in public); assert literal_forms == 1201
    report = {'status': 'SOURCE_ONLY_PASS', 'canonical_accesses': 0, 'original_public_input': inputs[-1],
        'committed_registry_input': inputs[0], 'normalized_word_count': len(words), 'literal_forms_including_representatives': literal_forms,
        'normalized_string_mismatches': 0, 'remaining_words': 1168, 'remaining_supported_models': 1790,
        'remaining_unsupported_models': 2882, 'remaining_unique_model_classes': 1782,
        'remaining_complete_keys_before_aliases': 54623, 'remaining_new_complete_keys': 54379,
        'internal_alias_models': aliases, 'internal_alias_complete_keys': 244,
        'old_model_transfers': 28, 'old_complete_key_transfers': 860, 'old_first_card_preclusions': 1464,
        'remaining_supported_words': sum(bool(r['eligible']) for r in rows[8:]),
        'unique_canonical_book_pairs': len(books), 'cyclic_left_aliases_beyond_recorded_exact_pairs': 0,
        'note': 'Only normalized words/card constructors; no scientific cipher run. Seed/CRC fields unused. Actual can reproduce from committed registry.'}
    assert report['remaining_supported_words'] == 451
    path = args.report.resolve()
    if path.exists():
        raise RuntimeError('Fresh source report path required.')
    base.save(path, report)
    print(json.dumps({'path': path.relative_to(ROOT).as_posix(), 'bytes': path.stat().st_size, 'SHA256': sha(path.read_bytes()),
                      'unique_books': len(books), 'new_models': 1782, 'new_complete_keys': 54379, 'source_only': True}, indent=2))


def evaluate(model, rho, wire, names, cache, book, alphabet, lib):
    segments, failure = [], None
    for name in names:
        ids = []
        for t in range(len(wire[name])):
            p, j = cache.get(model['book_id'], rho, name, t)
            if p >= model['size']:
                failure = {'message': name, 'canonical_index': t + 1, 'text_index': t, 'decoded_unused_card': p,
                    'selected_position': j, 'observed_cipher': wire[name][t],
                    'message_slots_not_evaluated_after_invalid': len(wire[name]) - t - 1,
                    'later_messages_not_evaluated': list(names[names.index(name) + 1:])}
                break
            ids.append(p)
        text = ''.join(alphabet[p] for p in ids)
        if ids:
            assert lib.encrypt_ids(ids, lib.rotate(book['left_base'], rho), book['right_base'])[0] == wire[name][:len(ids)]
        segments.append((name, text))
        if failure:
            break
    return failure, segments


def controls(lib, base, books, classes, words, inputs):
    independent = lib.oracle(base, inputs); fixtures, selected = [], set()
    by_book = {r['id']: r for r in books}; by_word = {r['id']: r['word'] for r in words}
    for seed, (aid, alphabet) in zip(range(42300, 42304), base.ALPHABETS.items()):
        model = next(r for r in classes if r['inventory'] == aid and int(r['representative_word'][1:]) > 8 and r['book_id'] not in selected)
        selected.add(model['book_id']); book = by_book[model['book_id']]; rng = random.Random(seed); rho = rng.randrange(83)
        known = alphabet[rng.randrange(len(alphabet))]
        tail = alphabet + alphabet[0] * 3 + ''.join(rng.choice(alphabet) for _ in range(197 - len(alphabet)))
        text = known + tail; ids = [alphabet.index(ch) for ch in text]
        left = lib.rotate(book['left_base'], rho)
        cipher, states = lib.encrypt_ids(ids, left, book['right_base'])
        assert (cipher, states) == lib.encrypt_ids(ids, left, book['right_base'], independent)
        assert lib.derive(book['left_base'], book['right_base'], ids[0], cipher[0]) == rho
        all_first = [lib.decode_ids(cipher[:1], lib.rotate(book['left_base'], r), book['right_base'])[0][0] for r in range(83)]
        assert set(all_first) == set(range(83))
        wire = {'east1': cipher}; cache = lib.DecoderCache(wire, [book])
        bad, parts = evaluate(model, rho, wire, ('east1',), cache, book, alphabet, lib)
        assert not bad and parts == [('east1', text)]
        first_count = cache.events
        assert evaluate(model, rho, wire, ('east1',), cache, book, alphabet, lib) == (bad, parts) and cache.events == first_count
        dummy = model['size']; invalid_wire, _ = lib.encrypt_ids([ids[0], dummy, ids[-1]], left, book['right_base'])
        invalid_cache = lib.DecoderCache({'east1': invalid_wire}, [book])
        failure, prefix = evaluate(model, rho, {'east1': invalid_wire}, ('east1',), invalid_cache, book, alphabet, lib)
        assert failure['text_index'] == 1 and failure['decoded_unused_card'] == dummy and prefix == [('east1', known)]
        assert failure['message_slots_not_evaluated_after_invalid'] == 1
        assert invalid_cache.get(model['book_id'], rho, 'east1', 2)[0] == ids[-1]
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        fixtures.append({'public_seed': seed, 'inventory': aid, 'word_id': model['representative_word'],
            'word': by_word[model['representative_word']], 'canonical_left_rho': rho, 'known_characters': 1,
            'exact_tail_characters': 200, 'full_state_oracle': True, 'cache_reuse_no_new_events': True,
            'first_invalid_receipt_and_numeric_resumption': True})
    return {'status': 'PASS', 'public_dictionary_fixtures': fixtures, 'exact_tail_characters': 800,
            'blind_recovery_gate_credit': 0, 'note': 'Four new public literal keys; old published26 fixture transferred via held41 source/control hash.'}


def actual(lib, base, args):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    assert args.report_sha, '--report-sha required for source-only receipt'
    report_raw = args.report.read_bytes(); assert sha(report_raw) == args.report_sha
    report = json.loads(report_raw); assert report['status'] == 'SOURCE_ONLY_PASS' and report['normalized_string_mismatches'] == 0
    out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    inputs = [{'path': args.report.resolve().relative_to(ROOT).as_posix(), 'bytes': len(report_raw), 'SHA256': sha(report_raw)}]
    base.pinned(LIB, LIB_PIN, inputs); base.pinned(lib.BASE, lib.BASE_PIN, inputs)
    words, books, classes, word_rows, aliases = load_source(lib, base, inputs)
    old = load_old(lib, base, inputs, books, classes)
    base.save(out / 'CONTROLS.json', controls(lib, base, books, classes, words, inputs))
    with (out / 'WORD_MODEL_ROWS.jsonl').open('w', encoding='ascii', newline='\n') as stream:
        for row in word_rows:
            base.emit(stream, row)
    with gzip.open(generated / 'BOOKS.json.gz', 'wt', encoding='ascii', newline='\n') as stream:
        json.dump(books, stream, ensure_ascii=True, separators=(',', ':'))
    book_by_id = {r['id']: r for r in books}
    began = time.monotonic(); base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': sha(source), 'cap_seconds': LIMIT,
        'scope': 'Exact41 cipher;54379 new complete keys,860 old transfer,244 internal aliases; no new key spelling/source rule'})
    canonical = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
    wire = {n: canonical[n]['values'][1:] for n in base.NAMES}; cache = lib.DecoderCache(wire, books)
    counts, summaries, origins, valid_keys = collections.Counter(), [], collections.defaultdict(list), []
    counts['old_complete_key_transfers'] = 860; counts['old_first_card_preclusions'] = 1464
    counts['internal_alias_models'] = 8; counts['internal_alias_complete_keys'] = 244
    capped = False
    with gzip.open(generated / 'TRIAL_ROWS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as trials, \
         gzip.open(generated / 'PREFIX_OUTPUTS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as outputs:
        for model in classes:
            alphabet = base.ALPHABETS[model['inventory']]; book = book_by_id[model['book_id']]
            rotations = [lib.derive(book['left_base'], book['right_base'], p, wire['east1'][0]) for p in range(model['size'])]
            assert len(set(rotations)) == model['size']
            if model['id'] in old:
                assert set(old[model['id']]) == set(rotations)
                summaries.append({**model, 'status': 'OLD_RECEIPT_TRANSFER', 'derived_key_transfers': len(rotations),
                                  'first_card_preclusions': 83 - model['size']})
                continue
            if time.monotonic() - began > LIMIT:
                capped = True; break
            counts['new_model_classes_started'] += 1
            counts['new_first_card_preclusions'] += 83 - model['size']
            local, max_valid = collections.Counter(), 0
            for first_id, rho in enumerate(rotations):
                if time.monotonic() - began > LIMIT:
                    capped = True; break
                case = model['id'] + f':rho{rho:02d}'; counts['new_complete_keys_checked'] += 1
                failure, segments = evaluate(model, rho, wire, base.NAMES, cache, book, alphabet, lib)
                assert segments[0][1][0] == alphabet[first_id]
                status = 'INVALID_COMPLETE_KEY' if failure else 'FULLY_VALID_NINE_NEEDS_READING'
                counts[status] += 1; local[status] += 1
                max_valid = max(max_valid, *(len(text) for _, text in segments))
                base.emit(trials, {'case': case, 'class': model['id'], 'book_id': model['book_id'], 'inventory': model['inventory'],
                    'representative_word': model['representative_word'], 'canonical_left_rho': rho, 'first_card_id': first_id,
                    'first_character_crib': alphabet[first_id], 'status': status, 'failure': failure,
                    'valid_prefixes': {name: text for name, text in segments}, 'free_entries_filled': 0})
                if not failure:
                    texts = dict(segments)
                    assert len({texts[n][:24] for n in ('east1', 'west1', 'east2')}) == 1
                    assert len({texts[n][:20] for n in ('east4', 'west4', 'east5')}) == 1
                    valid_keys.append({'case': case, 'model': model, 'canonical_left_rho': rho, 'texts': texts})
                for name, text in segments:
                    known = min(1, base.lcp(wire[name], wire['east1'])); uncribbed = text[known:]
                    base.emit(outputs, {'case': case, 'message': name, 'text_before_invalid_or_end': text,
                        'first_character_mask': known, 'candidate_known_invalid': failure is not None,
                        'positions_not_interpreted_for_this_inventory': len(wire[name]) - len(text)})
                    if uncribbed:
                        origins[uncribbed].append({'case': case, 'message': name, 'canonical_start': known + 1,
                                                   'candidate_known_invalid': failure is not None})
            summaries.append({**model, 'status': 'CAPPED_UNKNOWN' if capped else 'COMPLETE', 'counts': dict(local),
                'first_card_preclusions': 83 - model['size'], 'max_valid_prefix': max_valid})
            if capped:
                break
    with (out / 'CLASS_SUMMARIES.jsonl').open('w', encoding='ascii', newline='\n') as stream:
        for row in summaries:
            base.emit(stream, row)
    base.save(out / 'VALID_KEYS.json', valid_keys)
    packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'all_origins_known_invalid': all(r['candidate_known_invalid'] for r in refs),
               'sample_origins': refs[:3]} for i, (text, refs) in enumerate(sorted(origins.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in origins[row['text']]:
                base.emit(stream, {'reading_id': row['id'], **ref})
    base.save(out / 'READING_PACKET.json', packet); base.save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet or valid_keys else 'NOTHING', 'is_SIGNAL': False,
        'time': base.now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT, 'counts': dict(counts),
        'dictionary_words': 1176, 'remaining_words': 1168, 'remaining_eligible_word_inventory_models': 1790,
        'remaining_unsupported_models': 2882, 'new_unique_model_classes': 1782, 'new_complete_keys_total': 54379,
        'new_complete_keys_unvisited': 54379 - counts['new_complete_keys_checked'],
        'new_model_classes_unvisited': 1782 - counts['new_model_classes_started'],
        'fully_valid_nine_message_keys': len(valid_keys), 'unique_canonical_book_pairs': len(books),
        'unique_numeric_cipher_events_decoded': cache.events, 'unique_reading_items': len(packet),
        'unique_reading_characters': sum(len(r['text']) for r in packet), 'source_crib_files_opened': False,
        'free_key_entries_filled': 0, 'frame': 'exact41:c0metadata/c1text/header15carry/commonreset',
        'limits': 'Exact41 cipher/book/card/word rule.860 old keys and244 internal aliases transferred, not newly executed. '
                  'Seed/CRC fields unused; invalid keys stop at first unused card. No source/alphabet/frame/keyword spelling variants.'}
    base.save(out / 'RESULT.json', result)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; committed37registry, held41helpers/receipts and source-only report',
        'regeneration': 'python scripts/tier1_dictionary_chaocipher.py actual --report ' + args.report.resolve().relative_to(ROOT).as_posix()
              + ' --report-sha ' + args.report_sha + ' --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output; original ignoredPUBLICpacket only needed for optional source-only prepare; all actual inputs committed/pinned. Bulk ignored, gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--report', type=Path, default=REPORT)
    parser.add_argument('--report-sha')
    args = parser.parse_args(); lib, base = library()
    if args.mode == 'prepare':
        prepare(lib, base, args)
    elif args.mode == 'controls':
        inputs = []; words, books, classes, _, _ = load_source(lib, base, inputs)
        print(json.dumps(controls(lib, base, books, classes, words, inputs), indent=2))
    else:
        actual(lib, base, args)
