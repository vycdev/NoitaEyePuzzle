#!/usr/bin/env python3
"""English PG5186 source-only extraction and small-alphabet direct crib screens.

33: pure prefix reversal;34: inverse-J. Exact old helpers and old single receipts
are reused; no old/old execution, free book completion or frontier search.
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
PACKET = ROOT / 'results/english_kalevala_small_cribs_20261015'
OLD = 'results/grimm_small_cribs_20261012/'
KOC = 'results/kalevala_opening_cribs_20261011/'
R32 = 'results/tier1_arbitrary_prefix_reversal_20261015/'
R20 = 'results/tier1_arbitrary_inverse_deck_20261015/'
S32 = 'scripts/tier1_arbitrary_prefix_reversal.py'
S20 = 'scripts/tier1_arbitrary_inverse_deck.py'
PINS = {
    OLD + 'COMPACT_PREFIXES.json': '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
    OLD + 'ALPHABETS.json': 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08',
    KOC + 'COMPACT_PREFIXES.json': '2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
    KOC + 'SOURCE_INSTANCES.json': '9cb3b6c9d8b4da6489376d8b69c755cdac01c72879ffc0fd12db6fb085036942',
    S32: '65775c3dda10e0dac1a3f83abaea12a86142b45db30f9ed3ed9acc37459de347',
    S20: '6fccee03275dab863b25975224cf09a5b6fe087261eb62b15ca7d50844fc6a35',
    R32 + 'MANIFEST.json': 'f98aa96eb4af1b3f214af3d341820541b3e6506c4b70eb4934624cd4a0425caa',
    R20 + 'MANIFEST.json': 'dbcb5be3ebba4df8216a0dd645cbf74ec5862b88bcd52af8ced781af12890017',
    'data/derived/messages.json': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
GROUPS = {'G24': ('east1', 'west1', 'east2'), 'G20': ('east4', 'west4', 'east5')}
LIMIT = 300


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


def emit(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=True, separators=(',', ':')) + '\n')


def load_pin(path, inputs=None):
    b = (ROOT / path).read_bytes()
    assert sha(b) == PINS[path], path
    if inputs is not None:
        inputs.append({'path': path, 'bytes': len(b), 'SHA256': sha(b)})
    return b


def module(path):
    load_pin(path)
    spec = importlib.util.spec_from_file_location('english_' + Path(path).stem, ROOT / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def extraction(inputs=None):
    old = json.loads(load_pin(OLD + 'COMPACT_PREFIXES.json', inputs))['hypotheses']
    inventory = json.loads(load_pin(OLD + 'ALPHABETS.json', inputs))['inventories']
    assert {r['id']: r['characters'] for r in inventory} == ALPHABETS
    catalog = json.loads(load_pin(KOC + 'COMPACT_PREFIXES.json', inputs))
    source = json.loads(load_pin(KOC + 'SOURCE_INSTANCES.json', inputs))
    origins = {r['id']: r for r in source['source_instances'] if r['edition'] == 'english_pg5186'}
    assert len(origins) == 100 and set(origins) == {f'KOI{i:03d}' for i in range(101, 201)}
    originals = {r['runo']: r for r in origins.values() if r['case'] == 'ORIGINAL_NFC_QUOTE'}
    assert len(originals) == 50
    for r in origins.values():
        full = r['full_spelling']
        assert len(full) == r['full_length_codepoints'] and sha(full.encode()) == r['full_UTF8_sha256']
        assert unicodedata.normalize('NFC', full) == full
        if r['case'] == 'NFC_UPPERCASE_NFC_HYPOTHESIS':
            assert unicodedata.normalize('NFC', originals[r['runo']]['full_spelling'].upper()) == full
        else:
            assert r['case'] == 'ORIGINAL_NFC_QUOTE'
    old_keys, rows = {(r['group'], r['text']) for r in old}, []
    for r in catalog['cribs']:
        selected = [s for s in r['source_instance_ids'] if s in origins]
        if not selected:
            continue
        assert selected == r['source_instance_ids']
        text, group = r['text'], r['group']
        assert len(text) == r['length_codepoints'] and sha(text.encode()) == r['UTF8_sha256']
        assert [f'U+{ord(c):04X}' for c in text] == r['codepoints']
        assert (group, text) not in old_keys
        for sid in selected:
            assert origins[sid]['full_spelling'][:r['capacity']] == text
        eligible = [aid for aid, alphabet in ALPHABETS.items() if set(text) <= set(alphabet)]
        rows.append({'id': 'EN_' + r['id'], 'historical_id': r['id'], 'group': group,
                     'members': list(GROUPS[group]), 'canonical_start': 1, 'capacity': r['capacity'],
                     'text': text, 'length': len(text), 'UTF8_sha256': sha(text.encode()),
                     'case_aliases': r['case_aliases'], 'source_instance_ids': selected,
                     'origins': [{'id': s, 'edition': 'english_pg5186', 'case': origins[s]['case'],
                                  'runo': origins[s]['runo'], 'source_reference': KOC + 'SOURCE_INSTANCES.json'} for s in selected],
                     'eligible_inventory_ids': eligible,
                     'unsupported_by_inventory': {aid: sorted(set(text) - set(chars))
                         for aid, chars in ALPHABETS.items() if set(text) - set(chars)},
                     'shorter_than_group_capacity': len(text) < r['capacity']})
    assert len(rows) == 158 and len({(r['group'], r['text']) for r in rows}) == 158
    eligible_counts = {a: sum(a in r['eligible_inventory_ids'] for r in rows) for a in ALPHABETS}
    assert eligible_counts == {'EN27': 26, 'FI30': 26, 'EN31': 68, 'FI34': 68}
    origin_refs = [{'id': r['id'], 'edition': r['edition'], 'runo': r['runo'], 'case': r['case'],
                    'verse_line': r['verse_line'], 'verse_byte_offset': r['verse_byte_offset'],
                    'full_length_codepoints': r['full_length_codepoints'], 'full_UTF8_sha256': r['full_UTF8_sha256'],
                    'archive': r['edition_source'], 'source_reference': KOC + 'SOURCE_INSTANCES.json'}
                   for r in origins.values()]
    return rows, origin_refs, inventory, old


class Model:
    def __init__(self, family):
        self.family = family
        self.helper = module(S32 if family == 'prefix' else S20)

    def offsets(self, alphabet):
        return [v for v in range(83) if len(self.helper.reachable(alphabet, v)) == 83] if self.family == 'prefix' else list(range(83))

    def bind(self, text, cards, alphabet, v):
        if self.family == 'prefix':
            result, book, _ = self.helper.bind(text, cards, alphabet, v)
            return book if result['status'] == 'CRIB_FIT' else None, result
        positions, _ = self.helper.compile_positions([alphabet.index(c) for c in text], v)
        book, bad = self.helper.pattern_map(positions, cards[:len(text)])
        return book, bad

    def merge(self, left, right):
        if self.family == 'prefix':
            bad, book, _ = self.helper.merge(left, right)
            return (None, bad) if bad else (book, None)
        return self.helper.merge_maps(left, right)

    def read(self, cards, alphabet, v, book):
        if self.family == 'prefix':
            return self.helper.read(cards, alphabet, v, {c: s for s, c in book.items()})
        result = self.helper.decode_partial(cards, v, len(alphabet), book)
        return {'text': ''.join(alphabet[p] for p in result['ranks']),
                'status': {'END': 'COMPLETE_MESSAGE', 'STOP_UNKNOWN_B': 'UNKNOWN_FRONTIER', 'STOP_INVALID': 'KNOWN_INVALID_RANK'}[result['stop']],
                'event': result['stop_event'], 'unread_positions': len(cards) - len(result['ranks']),
                'updates_after_unknown': 0, 'detail': {k: val for k, val in result.items() if k not in ('F', 'ranks')}}

    def replay(self, text, cards, alphabet, v, book):
        if self.family == 'prefix':
            self.helper.replay(text, cards, alphabet, v, book)
        else:
            ranks = [alphabet.index(c) for c in text]
            assert self.helper.encode_prefix(ranks, v, book) == cards[:len(text)]
            labels, _, _ = self.helper.literal(ranks, v, [book.get(i) for i in range(83)])
            assert all(x is not None for x in labels) and labels == cards[:len(text)]

    def encrypt(self, text, alphabet, v, book):
        if self.family == 'prefix':
            return self.helper.encrypt(text, alphabet, v, book)
        return self.helper.literal([alphabet.index(c) for c in text], v, book)[0]


def controls():
    assertions, cases = 0, []
    # Whole-line uppercase precedes the prefix; unsupported characters stay literal.
    assert unicodedata.normalize('NFC', 'a\u00dfz'.upper())[:2] == 'AS'
    assert not set('A\ufffd-B') <= set(ALPHABETS['FI34'])
    assertions += 2
    for family in ('prefix', 'inverse'):
        model = Model(family)
        for seed, (aid, alphabet) in zip(range(33300, 33304), ALPHABETS.items()):
            rng, book = random.Random(seed), list(range(83))
            rng.shuffle(book)
            v = 83 - len(alphabet)
            coverage = (alphabet[(82 - v) % 83] + alphabet[(81 - v) % 83]) * 83 if family == 'prefix' else ''
            crib = coverage + ''.join(rng.choice(alphabet) for _ in range(3000 - len(coverage)))
            tail = ''.join(rng.choice(alphabet) for _ in range(80))
            cipher = model.encrypt(crib + tail, alphabet, v, book)
            partial, _ = model.bind(crib, cipher, alphabet, v)
            assert partial is not None and len(partial) == 83
            assert all(partial[i] == book[i] for i in range(83))
            decoded = model.read(cipher, alphabet, v, partial)
            assert decoded['status'] == 'COMPLETE_MESSAGE' and decoded['text'] == crib + tail
            model.replay(decoded['text'], cipher, alphabet, v, partial)
            first, _ = model.bind(crib[:1], cipher, alphabet, v)
            stopped = model.read(cipher, alphabet, v, first)
            assert stopped['status'] == 'UNKNOWN_FRONTIER' and stopped['event'] == 1
            bad, detail = model.merge({3: 7}, {4: 7})
            assert bad is None and detail
            assertions += 6
            cases.append({'family': family, 'public_seed': seed, 'inventory': aid, 'offset': v,
                          'known_characters': 3000, 'bound': 83, 'exact_tail_characters': 80,
                          'slot_and_literal_replay': True})
    return {'status': 'PASS', 'assertions': assertions, 'public_given_key_fixtures': cases,
            'exact_tail_characters': 640, 'blind_gate_credit': 0,
            'limits': 'Public long known text validates adapters. Actual short cribs may remain partial; no fitted key recovery.'}


def seal(out, source, inputs, regeneration):
    save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': sha(source)},
        'inputs': inputs,
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; exact pinned historical helpers, no old actual mode',
        'regeneration': regeneration, 'note': 'Use fresh output paths. Bulk ignored. gzip timestamps vary; uncapped content deterministic.'})


def prepare(out):
    if out.exists():
        raise RuntimeError('Use a fresh packet path.')
    out.mkdir(parents=True)
    inputs, raw_source = [], Path(__file__).read_bytes()
    rows, origins, inventory, old = extraction(inputs)
    control = controls()
    save(out / 'COMPACT_PREFIXES.json', {'schema': 'english_kalevala_small_cribs_v1', 'inventories': inventory, 'hypotheses': rows})
    save(out / 'SOURCE_ORIGINS.json', origins)
    save(out / 'CONTROLS.json', control)
    save(out / 'PREPARE_RESULT.json', {'status': 'READY_SOURCE_ONLY', 'time': now(), 'Eye_inputs': 0,
        'new_cipher_trials': 0, 'English_rows': len(rows), 'old_rows': len(old), 'exact_old_aliases': 0,
        'source_origin_aliases': len(origins), 'groups': dict(collections.Counter(r['group'] for r in rows)),
        'eligible_by_inventory': {a: sum(a in r['eligible_inventory_ids'] for r in rows) for a in ALPHABETS},
        'normalization': 'exact stored source fields; no new case conversion/repair; source full-uppercase-before-prefix validated',
        'historical_P83_inventory_use': 0})
    seal(out, raw_source, inputs, 'python scripts/tier1_english_small_cribs.py prepare --out results/english_kalevala_small_cribs_20261015/generated/reproduction')
    print(json.dumps(json.loads((out / 'PREPARE_RESULT.json').read_bytes()), indent=2))


def historical(family, old_rows, offsets, inputs):
    base = R32 if family == 'prefix' else R20
    manifest = json.loads(load_pin(base + 'MANIFEST.json', inputs))

    def lines(path):
        entry = next(r for r in manifest['artifacts'] if r['path'] == path) if family == 'prefix' else manifest['files'][path]
        raw = (ROOT / base / path).read_bytes()
        assert len(raw) == entry['bytes'] and sha(raw) == entry.get('SHA256', entry.get('sha256')), path
        inputs.append({'path': base + path, 'bytes': len(raw), 'SHA256': sha(raw)})
        return [json.loads(line) for line in gzip.decompress(raw).splitlines()]

    trials, maps = lines('generated/TRIALS.jsonl.gz'), lines('generated/PARTIAL_MAPS.jsonl.gz')
    transferred = {}
    if family == 'prefix':
        by_case = {r['case']: r for r in maps}
        for r in trials:
            assert r['kind'] == 'single'
            key = r['source'], r['inventory'], r['offset']
            assert key not in transferred
            if r['status'] == 'PARTIAL_ONLY':
                saved = by_case[r['case']]
                book = dict(saved['initial_book_entries'])
                assert saved['sources'] == [r['source']]
                transferred[key] = 'PARTIAL_ONLY', book
            else:
                assert r['status'] == 'CRIB_CONTRADICTION'
                transferred[key] = 'PRIOR_CONTRADICTION', {}
        assert len(trials) == 23467 and len(by_case) == 36
    else:
        singles = {r['id']: r for r in lines('generated/SINGLES.jsonl.gz')}
        by_id = {r['id']: r for r in maps}
        for r in trials:
            key = r['crib'], r['inventory'], r['v']
            assert key not in transferred
            if r['status'] == 'COMPATIBLE_PARTIAL':
                single = singles[r['single']]
                saved = by_id[single['partial_map_id']]
                assert single['assignments'] == saved['assignments']
                assert (single['crib'], single['inventory'], single['v']) == key
                if saved['known_allnine_contradiction']:
                    assert saved['status'] == 'KNOWN_INVALID'
                    transferred[key] = 'PRIOR_KNOWN_INVALID_FRONTIER', {}
                else:
                    assert saved['status'] == 'UNDERIDENTIFIED'
                    transferred[key] = 'PARTIAL_ONLY', dict(saved['assignments'])
            else:
                assert r['status'] in ('UNSUPPORTED', 'PATTERN_CONTRADICTION')
                transferred[key] = 'PRIOR_CONTRADICTION', {}
        assert len(trials) == 103584 and len(singles) == len(by_id) == 2164
    needed = {(r['id'], aid, v) for r in old_rows for aid in r['eligible_inventory_ids'] for v in offsets[aid]}
    assert needed <= transferred.keys()
    for _, book in transferred.values():
        assert len(book) == len(set(book.values()))
    return transferred, {'old_trial_records_checked': len(trials), 'eligible_old_tuples_covered': len(needed),
                         'old_partial_maps_transferred': sum(s == 'PARTIAL_ONLY' for s, _ in transferred.values()),
                         'old_key_or_cipher_reruns': 0}


def actual(family, packet, out):
    if out.exists():
        raise RuntimeError('Use a fresh output path.')
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    began, raw_source = time.monotonic(), Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_source)
    inputs = []
    prepared = json.loads((packet / 'MANIFEST.json').read_bytes())
    assert prepared['source']['SHA256'] == sha(raw_source)
    for name in ('COMPACT_PREFIXES.json', 'SOURCE_ORIGINS.json', 'CONTROLS.json'):
        entry = next(r for r in prepared['artifacts'] if r['path'] == name)
        raw = (packet / name).read_bytes()
        assert sha(raw) == entry['SHA256'] and len(raw) == entry['bytes']
        inputs.append({'path': str((packet / name).relative_to(ROOT)).replace('\\', '/'), 'bytes': len(raw), 'SHA256': sha(raw)})
    expected, _, inventory, old_rows = extraction(inputs)
    registry = json.loads((packet / 'COMPACT_PREFIXES.json').read_bytes())
    assert registry['hypotheses'] == expected and registry['inventories'] == inventory
    rows = registry['hypotheses']
    control = json.loads((packet / 'CONTROLS.json').read_bytes())
    assert control['status'] == 'PASS'
    save(out / 'CONTROLS.json', {'status': 'PASS', 'source_packet_receipt': str(packet.relative_to(ROOT)).replace('\\', '/'),
                               'assertions': control['assertions'], 'given_key_fixtures_transferred': 8, 'blind_gate_credit': 0})
    model = Model(family)
    offsets = {a: model.offsets(s) for a, s in ALPHABETS.items()}
    prior, transfer = historical(family, old_rows, offsets, inputs)
    save(out / 'TRANSFER.json', transfer)
    canonical = json.loads(load_pin('data/derived/messages.json', inputs))['messages']
    cipher = {n: canonical[n]['values'][1:] for n in NAMES}
    assert len(set(itertools.chain.from_iterable(cipher.values()))) == 83
    save(out / 'INPUTS.json', inputs)
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'family': family, 'cap_seconds': LIMIT, 'source_SHA256': sha(raw_source)})
    counts, status, origins = collections.Counter(), {}, collections.defaultdict(list)
    streams = {name: gzip.open(generated / (name + '.jsonl.gz'), 'wt', encoding='ascii', newline='\n')
               for name in ('TRIALS', 'PARTIAL_MAPS', 'OUTPUTS', 'INVALID_FRONTIERS')}
    capped = False
    helper32 = module(S32)  # Only lcp/known-prefix bookkeeping, no old actual execution.

    def evaluate(case, selected, aid, v, book):
        traces = {}
        for name in NAMES:
            trace = traces[name] = model.read(cipher[name], ALPHABETS[aid], v, book)
            counts['identified_frontier_messages_checked'] += 1
            if trace['status'] == 'KNOWN_INVALID_RANK':
                emit(streams['INVALID_FRONTIERS'], {'case': case, 'message': name, 'trace': trace,
                    'initial_book_entries': sorted(book.items()), 'inventory': aid, 'offset': v})
                return 'KNOWN_INVALID_FRONTIER'
        emit(streams['PARTIAL_MAPS'], {'case': case, 'sources': [r['id'] for r in selected],
             'inventory': aid, 'offset': v, 'initial_book_entries': sorted(book.items()), 'unbound': 83 - len(book),
             'all_message_key_existence_proved': False})
        counts['retained_partial_maps'] += 1
        counts['bound_cards_including_case_duplicates'] += len(book)
        counts['unbound_cards_including_case_duplicates'] += 83 - len(book)
        for name, trace in traces.items():
            known = helper32.known_prefix(selected, name, cipher)
            text = trace['text']
            assert text.startswith(known)
            model.replay(text, cipher[name], ALPHABETS[aid], v, book)
            extra = text[len(known):]
            counts['partial_prefix_replays'] += 1
            counts['known_source_positions_including_duplicates'] += len(known)
            counts['conditional_uncribbed_positions_including_duplicates'] += len(extra)
            counts['unknown_positions_including_duplicates'] += trace['unread_positions']
            emit(streams['OUTPUTS'], {'case': case, 'message': name, 'inventory': aid, 'offset': v,
                 'prefix': text, 'source_prefix_length': len(known), 'uncribbed_prefix': extra,
                 'stopped_event': trace['event'], 'status': trace['status'], 'unread_positions': trace['unread_positions'],
                 'updates_after_unknown': 0, 'full_key_existence_proved': False})
            if extra:
                origins[extra].append({'case': case, 'message': name, 'canonical_start': len(known) + 1})
        return 'PARTIAL_ONLY'

    try:
        for row in rows:
            counts['new_single_sources_visited'] += 1
            for aid, alphabet in ALPHABETS.items():
                counts['new_single_nominal_inventory_rows'] += 1
                if aid not in row['eligible_inventory_ids']:
                    counts['new_single_unsupported_inventory_rows'] += 1
                    continue
                counts['new_single_eligible_inventory_rows'] += 1
                counts['new_single_offsets_precluded_by_capacity'] += 83 - len(offsets[aid])
                for v in offsets[aid]:
                    if time.monotonic() - began > LIMIT:
                        capped = True
                        break
                    counts['new_single_offset_tuples_visited'] += 1
                    case = f"{row['id']}:{aid}:{v}"
                    book, bad = None, None
                    for member in row['members']:
                        bound, detail = model.bind(row['text'], cipher[member], alphabet, v)
                        counts['new_single_member_checks'] += 1
                        if bound is None:
                            bad = detail
                            break
                        if book is not None:
                            assert book == bound
                        book = bound
                    if bad is not None:
                        outcome = 'CRIB_CONTRADICTION'
                    else:
                        counts['new_single_fits_before_frontier_checks'] += 1
                        outcome = evaluate(case, [row], aid, v, book)
                    status[(row['id'], aid, v)] = outcome, book if outcome == 'PARTIAL_ONLY' else {}
                    counts['new_single_' + outcome] += 1
                    emit(streams['TRIALS'], {'kind': 'new_single', 'case': case, 'source': row['id'],
                         'inventory': aid, 'offset': v, 'status': outcome, **({'contradiction': bad} if bad else {})})
                if capped:
                    break
            if capped:
                break
        combined = old_rows + rows
        groups = [[r for r in combined if r['group'] == group] for group in ('G24', 'G20')]
        new_ids = {r['id'] for r in rows}
        for left, right in itertools.product(*groups):
            if left['id'] not in new_ids and right['id'] not in new_ids:
                continue
            if capped or time.monotonic() - began > LIMIT:
                capped = True
                break
            kind = 'new_new' if left['id'] in new_ids and right['id'] in new_ids else 'new_old'
            counts['pair_' + kind + '_source_opportunities_visited'] += 1
            for aid in sorted(set(left['eligible_inventory_ids']) & set(right['eligible_inventory_ids'])):
                counts['pair_' + kind + '_eligible_inventory_rows'] += 1
                for v in offsets[aid]:
                    if time.monotonic() - began > LIMIT:
                        capped = True
                        break
                    counts['pair_' + kind + '_offset_opportunities_visited'] += 1
                    entries = []
                    for row in (left, right):
                        key = row['id'], aid, v
                        entries.append(status[key] if row['id'] in new_ids else prior[key])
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
    packet_rows = []
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for i, (text, refs) in enumerate(sorted(origins.items()), 1):
            packet_rows.append({'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]})
            for ref in refs:
                emit(stream, {'reading_id': i, **ref})
    save(out / 'READING_PACKET.json', packet_rows)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet_rows else 'NOTHING',
        'is_SIGNAL': False, 'family': family, 'time': now(), 'elapsed_seconds': time.monotonic() - began,
        'cap_seconds': LIMIT, 'counts': dict(counts), 'receipt_transfer': transfer,
        'new_source_rows': len(rows), 'new_new_source_pairs': 6240, 'new_old_source_pairs': 24646,
        'old_old_cipher_executions': 0, 'unvisited_scope_if_capped': 'UNKNOWN' if capped else 'none',
        'eligible_offsets': offsets, 'inventory_orders': ALPHABETS,
        'unique_reading_items': len(packet_rows), 'unique_reading_characters': sum(len(r['text']) for r in packet_rows),
        'complete_keys': 0, 'ordinary_full_message_reencryptions': 0, 'unconstrained_initial_cards_filled': 0,
        'unknown_actions_branched': 0, 'frame': 'c0metadata/c1text/header15carry/commonreset',
        'limits': 'New exact English source cribs under unchanged small ordered inventories/actions. Partial maps stop '
                  'at unknown frontiers; surviving maps/text do not prove full-message key existence.'}
    save(out / 'RESULT.json', result)
    seal(out, raw_source, inputs, f'python scripts/tier1_english_small_cribs.py {family} --out {out.relative_to(ROOT).as_posix()}/generated/reproduction')
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'prepare', 'prefix', 'inverse'))
    parser.add_argument('--packet', type=Path, default=PACKET)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), indent=2))
    elif args.mode == 'prepare':
        prepare(args.out or PACKET)
    else:
        actual(args.mode, args.packet, args.out or ROOT / f'results/tier1_english_{args.mode}_20261015')
