#!/usr/bin/env python3
"""35/36: bounded generated full-length FI/EN cribs, unchanged deck actions.

Uses immutable33 adapters and complete historical single receipts. No source
variant generation, old/old campaign, free-card assignment or frontier search.
"""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = 'scripts/tier1_english_small_cribs.py'
REGISTRY = 'data/crib_hypotheses/riddle_openings_20261015.json'
PACKET = ROOT / 'results/riddle_opening_small_cribs_20261015'
PINS = {
    ADAPTER: 'bda2ed1e46c9c31a7406223f82bd4d7ce69900b4fbbcc8dfadcb03fbbe3ac22d',
    REGISTRY: '88a3dd9c363ee8e2134f3057e687dbc0a335ac24d1c52756b61686283e428e9e',
    'results/english_kalevala_small_cribs_20261015/COMPACT_PREFIXES.json': '73faaf796af2fff2b2a33dba4fce799c09aa57b391f635872278e31486d7801c',
    'results/tier1_english_prefix_20261015/MANIFEST.json': '153b8953e199610ef6cd7eeab6bc8506ec016905ab555e48e525e85cc2e1dcc8',
    'results/tier1_english_inverse_20261015/MANIFEST.json': 'e97ec5e94e839156aee83876813ffc7b69cfd2445da10afabe07e6400d725fdb',
}
LIMIT = 300


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


def emit(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=True, separators=(',', ':')) + '\n')


def pinned(path, inputs):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def adapter(inputs):
    pinned(ADAPTER, inputs)
    spec = importlib.util.spec_from_file_location('riddle_immutable_adapter', ROOT / ADAPTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source(module, inputs):
    registry = json.loads(pinned(REGISTRY, inputs))
    old = json.loads(module.load_pin(module.OLD + 'COMPACT_PREFIXES.json', inputs))['hypotheses']
    english = json.loads(pinned('results/english_kalevala_small_cribs_20261015/COMPACT_PREFIXES.json', inputs))['hypotheses']
    assert len(old) == 312 and len(english) == 158
    prior_rows, rows, aliases = old + english, [], []
    assert len(registry['rows']) == 24
    for a, b in zip(registry['rows'][::2], registry['rows'][1::2]):
        assert a['text'][:2] == b['text'][:2] and a['text'][2] != b['text'][2]
    for literal in registry['rows']:
        full = literal['text']
        assert full == unicodedata.normalize('NFC', full.upper()) and len(full) >= 28
        for group, cap in (('G24', 24), ('G20', 20)):
            text = full[:cap]
            hits = [r['id'] for r in prior_rows if r['group'] == group and
                    (text.startswith(r['text']) or r['text'].startswith(text))]
            if hits:
                aliases.append({'literal': literal['id'], 'group': group, 'prior_prefixes': hits})
                continue
            eligible = [aid for aid, chars in module.ALPHABETS.items() if set(text) <= set(chars)]
            rows.append({'id': f"RGO_{literal['id']}_{group}", 'group': group,
                         'members': list(module.GROUPS[group]), 'canonical_start': 1, 'capacity': cap,
                         'text': text, 'length': len(text), 'UTF8_sha256': sha(text.encode()),
                         'eligible_inventory_ids': eligible, 'shorter_than_group_capacity': False,
                         'unsupported_by_inventory': {a: sorted(set(text) - set(s)) for a, s in module.ALPHABETS.items()
                                                      if set(text) - set(s)},
                         'origins': [{'id': literal['id'], 'class': 'GENERATED_GUESS', 'file': REGISTRY,
                                      'language': literal['language'], 'full_UTF8_sha256': sha(full.encode()),
                                      'selection_uses_ciphertext_prefix_geometry': True}]})
    assert len(rows) == 48 and not aliases
    return rows, prior_rows, aliases


def controls(module):
    receipts = []
    texts = ('ABCDEFGHIJKLMNOPQRSTUVWX', 'ABZYXWVUTSRQPONMLKJI')
    for seed, family in enumerate(('prefix', 'inverse'), 35300):
        model, alphabet = module.Model(family), module.ALPHABETS['EN27']
        rng, book, v = random.Random(seed), list(range(83)), 56
        rng.shuffle(book)
        messages = [text + ''.join(rng.choice(alphabet) for _ in range(100)) for text in texts]
        wire = [model.encrypt(text, alphabet, v, book) for text in messages]
        maps = [model.bind(text, cipher, alphabet, v)[0] for text, cipher in zip(texts, wire)]
        assert all(m is not None for m in maps)
        merged, bad = model.merge(*maps)
        assert bad is None and all(book[i] == c for i, c in merged.items())
        decoded = []
        for expected, cipher, crib in zip(messages, wire, texts):
            trace = model.read(cipher, alphabet, v, merged)
            assert trace['status'] != 'KNOWN_INVALID_RANK'
            assert trace['text'] == expected[:len(trace['text'])] and trace['text'].startswith(crib)
            model.replay(trace['text'], cipher, alphabet, v, merged)
            decoded.append(len(trace['text']))
        incompatible, error = model.merge({0: 1}, {2: 1})
        assert incompatible is None and error
        receipts.append({'family': family, 'public_seed': seed, 'known_crib_lengths': list(map(len, texts)),
                         'bound_after_merge': len(merged), 'correct_read_prefix_lengths': decoded,
                         'free_cards_filled': 0, 'literal_replays': 2})
    return {'status': 'PASS', 'public_merged_crib_controls': receipts, 'blind_gate_credit': 0,
            'note': 'Public partial propagation/merge checks, not fitted secret-key recovery. Source adapter retains its prior control pins.'}


def seal(out, raw_source, inputs, command):
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(raw_source), 'SHA256': sha(raw_source)},
        'inputs': inputs, 'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                       for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; immutable33 adapters with their20/32 helper pins',
        'regeneration': command, 'note': 'Fresh paths; bulk ignored. gzip timestamps vary, uncapped decoded content deterministic.'})


def prepare(out):
    if out.exists():
        raise RuntimeError('Fresh path required.')
    out.mkdir(parents=True)
    inputs, raw_source = [], Path(__file__).read_bytes()
    module = adapter(inputs)
    rows, prior, aliases = source(module, inputs)
    save(out / 'COMPACT_PREFIXES.json', {'schema': 'generated_riddle_small_cribs_v1', 'hypotheses': rows})
    save(out / 'CONTROLS.json', controls(module))
    save(out / 'PREPARE_RESULT.json', {'status': 'READY_GENERATED_SOURCE_ONLY', 'time': now(), 'Eye_inputs': 0,
        'new_cipher_trials': 0, 'full_literals': 24, 'group_rows': len(rows), 'prior_rows': len(prior), 'prefix_aliases': aliases,
        'eligible_inventory_rows': {a: sum(a in r['eligible_inventory_ids'] for r in rows) for a in module.ALPHABETS},
        'selection': 'Generated guesses use known prefix geometry; not sourced developer plaintext or independent evidence.'})
    seal(out, raw_source, inputs, 'python scripts/tier1_riddle_openings.py prepare --out results/riddle_opening_small_cribs_20261015/generated/reproduction')
    print(json.dumps(json.loads((out / 'PREPARE_RESULT.json').read_bytes()), indent=2))


def prior_receipts(module, family, prior_rows, offsets, inputs):
    old_rows = [r for r in prior_rows if not r['id'].startswith('EN_')]
    result, receipt = module.historical(family, old_rows, offsets, inputs)
    manifest_path = f'results/tier1_english_{family}_20261015/MANIFEST.json'
    manifest = json.loads(pinned(manifest_path, inputs))
    entry = next(r for r in manifest['artifacts'] if r['path'] == 'generated/TRIALS.jsonl.gz')
    path = manifest_path.rsplit('/', 1)[0] + '/generated/TRIALS.jsonl.gz'
    raw = (ROOT / path).read_bytes()
    assert len(raw) == entry['bytes'] and sha(raw) == entry['SHA256']
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    english_count = 0
    for line in gzip.decompress(raw).splitlines():
        r = json.loads(line)
        assert r['kind'] == 'new_single' and r['status'] == 'CRIB_CONTRADICTION'
        key = r['source'], r['inventory'], r['offset']
        assert key not in result
        result[key] = 'PRIOR_CONTRADICTION', {}
        english_count += 1
    needed = {(r['id'], a, v) for r in prior_rows for a in r['eligible_inventory_ids'] for v in offsets[a]}
    assert needed <= result.keys()
    receipt.update(English_negative_records_checked=english_count, total_prior_source_rows=len(prior_rows),
                   total_eligible_prior_tuples=len(needed), old_old_cipher_executions=0)
    return result, receipt


def actual(family, packet, out):
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    began, raw_source, inputs = time.monotonic(), Path(__file__).read_bytes(), []
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_source)
    module = adapter(inputs)
    rows, old_rows, _ = source(module, inputs)
    prepared = json.loads((packet / 'MANIFEST.json').read_bytes())
    assert prepared['source']['SHA256'] == sha(raw_source)
    for name in ('COMPACT_PREFIXES.json', 'CONTROLS.json'):
        entry = next(r for r in prepared['artifacts'] if r['path'] == name)
        raw = (packet / name).read_bytes()
        assert len(raw) == entry['bytes'] and sha(raw) == entry['SHA256']
        inputs.append({'path': (packet / name).relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': sha(raw)})
    assert json.loads((packet / 'COMPACT_PREFIXES.json').read_bytes())['hypotheses'] == rows
    assert json.loads((packet / 'CONTROLS.json').read_bytes())['status'] == 'PASS'
    model = module.Model(family)
    offsets = {a: model.offsets(s) for a, s in module.ALPHABETS.items()}
    prior, transfer = prior_receipts(module, family, old_rows, offsets, inputs)
    save(out / 'TRANSFER.json', transfer)
    canonical = json.loads(module.load_pin('data/derived/messages.json', inputs))['messages']
    cipher = {n: canonical[n]['values'][1:] for n in module.NAMES}
    save(out / 'INPUTS.json', inputs)
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'family': family, 'source_SHA256': sha(raw_source), 'cap_seconds': LIMIT})
    streams = {n: gzip.open(generated / (n + '.jsonl.gz'), 'wt', encoding='ascii', newline='\n')
               for n in ('TRIALS', 'PARTIAL_MAPS', 'OUTPUTS', 'INVALID_FRONTIERS')}
    counts, status, origins, capped = collections.Counter(), {}, collections.defaultdict(list), False
    prefix_helper = module.module(module.S32)

    def evaluate(case, selected, aid, v, book):
        traces = {}
        for name in module.NAMES:
            traces[name] = model.read(cipher[name], module.ALPHABETS[aid], v, book)
            counts['frontier_message_checks'] += 1
            if traces[name]['status'] == 'KNOWN_INVALID_RANK':
                emit(streams['INVALID_FRONTIERS'], {'case': case, 'message': name, 'inventory': aid, 'offset': v,
                     'initial_book_entries': sorted(book.items()), 'trace': traces[name]})
                return 'KNOWN_INVALID_FRONTIER'
        counts['retained_partial_maps'] += 1
        counts['bound_cards_including_case_duplicates'] += len(book)
        counts['unbound_cards_including_case_duplicates'] += 83 - len(book)
        emit(streams['PARTIAL_MAPS'], {'case': case, 'inventory': aid, 'offset': v, 'sources': [r['id'] for r in selected],
             'initial_book_entries': sorted(book.items()), 'unbound': 83 - len(book), 'full_key_existence_proved': False})
        for name, trace in traces.items():
            known = prefix_helper.known_prefix(selected, name, cipher)
            text = trace['text']
            assert text.startswith(known)
            model.replay(text, cipher[name], module.ALPHABETS[aid], v, book)
            extra = text[len(known):]
            counts['partial_prefix_replays'] += 1
            counts['source_positions_including_duplicates'] += len(known)
            counts['uncribbed_positions_including_duplicates'] += len(extra)
            counts['unknown_positions_including_duplicates'] += trace['unread_positions']
            emit(streams['OUTPUTS'], {'case': case, 'message': name, 'prefix': text, 'inventory': aid, 'offset': v,
                 'source_prefix_length': len(known), 'uncribbed_prefix': extra, 'stopped_event': trace['event'],
                 'unread_positions': trace['unread_positions'], 'status': trace['status'], 'updates_after_unknown': 0})
            if extra:
                origins[extra].append({'case': case, 'message': name, 'canonical_start': len(known) + 1})
        return 'PARTIAL_ONLY'

    new_ids = {r['id'] for r in rows}
    groups = [[r for r in old_rows + rows if r['group'] == g] for g in ('G24', 'G20')]
    pair_totals = collections.Counter('new_new' if a['id'] in new_ids and b['id'] in new_ids else 'new_old'
        for a, b in itertools.product(*groups) if a['id'] in new_ids or b['id'] in new_ids)
    try:
        for row in rows:
            counts['new_source_rows_visited'] += 1
            for aid in row['eligible_inventory_ids']:
                counts['eligible_inventory_rows'] += 1
                for v in offsets[aid]:
                    if time.monotonic() - began > LIMIT:
                        capped = True
                        break
                    counts['single_offset_cases'] += 1
                    book, bad = None, None
                    for member in row['members']:
                        bound, detail = model.bind(row['text'], cipher[member], module.ALPHABETS[aid], v)
                        counts['shared_member_checks'] += 1
                        if bound is None:
                            bad = detail
                            break
                        if book is not None:
                            assert book == bound
                        book = bound
                    case = f"{row['id']}:{aid}:{v}"
                    if bad:
                        outcome = 'CRIB_CONTRADICTION'
                    else:
                        counts['crib_fits_before_frontier_checks'] += 1
                        outcome = evaluate(case, [row], aid, v, book)
                    status[(row['id'], aid, v)] = outcome, book if outcome == 'PARTIAL_ONLY' else {}
                    counts['single_' + outcome] += 1
                    emit(streams['TRIALS'], {'kind': 'single', 'case': case, 'source': row['id'], 'inventory': aid,
                         'offset': v, 'status': outcome, **({'contradiction': bad} if bad else {})})
                if capped:
                    break
            if capped:
                break
        for left, right in itertools.product(*groups):
            if left['id'] not in new_ids and right['id'] not in new_ids:
                continue
            if capped or time.monotonic() - began > LIMIT:
                capped = True
                break
            kind = 'new_new' if left['id'] in new_ids and right['id'] in new_ids else 'new_old'
            counts['pair_' + kind + '_source_opportunities'] += 1
            for aid in sorted(set(left['eligible_inventory_ids']) & set(right['eligible_inventory_ids'])):
                counts['pair_eligible_inventory_rows'] += 1
                for v in offsets[aid]:
                    if time.monotonic() - began > LIMIT:
                        capped = True
                        break
                    counts['pair_offset_opportunities'] += 1
                    entries = [(status if r['id'] in new_ids else prior)[(r['id'], aid, v)] for r in (left, right)]
                    if any(s != 'PARTIAL_ONLY' for s, _ in entries):
                        counts['pair_prior_single_obstruction'] += 1
                        continue
                    counts['pair_merges_executed'] += 1
                    book, bad = model.merge(entries[0][1], entries[1][1])
                    case = f"{left['id']}+{right['id']}:{aid}:{v}"
                    outcome = 'BOOK_MERGE_CONTRADICTION' if bad else evaluate(case, [left, right], aid, v, book)
                    counts['pair_' + outcome] += 1
                    emit(streams['TRIALS'], {'kind': kind, 'case': case, 'sources': [left['id'], right['id']],
                         'inventory': aid, 'offset': v, 'status': outcome, **({'contradiction': bad} if bad else {})})
                if capped:
                    break
            if capped:
                break
    finally:
        for stream in streams.values():
            stream.close()
    readings = []
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for i, (text, refs) in enumerate(sorted(origins.items()), 1):
            readings.append({'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]})
            for ref in refs:
                emit(stream, {'reading_id': i, **ref})
    save(out / 'READING_PACKET.json', readings)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if readings else 'NOTHING', 'is_SIGNAL': False,
        'family': family, 'time': now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT,
        'counts': dict(counts), 'pair_source_totals': dict(pair_totals), 'transfer': transfer,
        'new_rows': len(rows), 'inventory_orders': module.ALPHABETS, 'eligible_offsets': offsets,
        'unique_reading_items': len(readings), 'unique_reading_characters': sum(len(r['text']) for r in readings),
        'old_old_cipher_executions': 0, 'free_cards_filled': 0, 'unknown_actions_branched': 0,
        'complete_keys': 0, 'ordinary_full_message_reencryptions': 0,
        'frame': 'c0metadata/c1text/header15carry/commonreset',
        'limits': '24 generated plaintext guesses use observed prefix geometry. Partial maps stop at unknown; '
                  'neither supplied prose nor compatible partial keys prove full-message key existence.'}
    save(out / 'RESULT.json', result)
    seal(out, raw_source, inputs, f'python scripts/tier1_riddle_openings.py {family} --out {out.relative_to(ROOT).as_posix()}/generated/reproduction')
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'prefix', 'inverse'))
    parser.add_argument('--packet', type=Path, default=PACKET)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.mode == 'prepare':
        prepare(args.out or PACKET)
    else:
        actual(args.mode, args.packet, args.out or ROOT / f'results/tier1_riddle_{args.mode}_20261015')
