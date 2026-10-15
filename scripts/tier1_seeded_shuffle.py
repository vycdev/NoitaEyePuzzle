#!/usr/bin/env python3
"""39: literal seeded common shuffle, fixed-hold GAK, unknown small cut table.

Reuses37's immutable public book registry and exact crib helpers, not its actual
mode. Identity initial deck; Q=[0]+sampled book with0 removed; no recipe menu.
"""
import argparse
import ast
import collections
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_seeded_shuffle_20261015'
BASE = 'scripts/tier1_lore_prefix_cuts.py'
BASE_PIN = 'fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44'
REGISTRY = 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
REGISTRY_PIN = 'cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe'
MENU = 'scripts/rotation_shuffle_aba_probe.py'
MENU_PIN = '7250ce153c9e5eea3325ea391065b9e6fad667e9edcb4bd9bc3074dff94977de'
LIMIT = 300


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def helper():
    assert sha((ROOT / BASE).read_bytes()) == BASE_PIN
    spec = importlib.util.spec_from_file_location('immutable37_math_for39', ROOT / BASE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prior_menu(inputs, base):
    raw = base.pinned(MENU, MENU_PIN, inputs)
    tree = ast.parse(raw.decode('utf-8-sig'))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('inverse', 'fixed_shuffles')]
    assert {n.name for n in nodes} == {'inverse', 'fixed_shuffles'}
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for top in nodes for n in ast.walk(top))
    forbidden = {'open', 'exec', 'eval', '__import__', 'read_bytes', 'read_text'}
    for top in nodes:
        for n in ast.walk(top):
            if isinstance(n, ast.Call):
                assert not (isinstance(n.func, ast.Name) and n.func.id in forbidden)
                assert not (isinstance(n.func, ast.Attribute) and n.func.attr in forbidden)
    env = {'SIZE': 83}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), MENU + ':pure-menu', 'exec'), env)
    menu = env['fixed_shuffles']()
    assert len(menu) == 337
    return {tuple(q) for q in menu.values()}


def trace(cipher, q):
    deck, cuts = list(range(83)), []
    for card in cipher:
        j = deck.index(card); cuts.append(j)
        deck[0], deck[j] = deck[j], deck[0]
        deck = [deck[i] for i in q]
        assert deck[0] == card
    return cuts, deck


def encode(cuts, q):
    # Independent scatter old positions through swap then inverse-Q.
    inverse = [None] * 83
    for new, old in enumerate(q):
        inverse[old] = new
    deck, cipher = list(range(83)), []
    for j in cuts:
        cipher.append(deck[j]); target = [None] * 83
        for old, card in enumerate(deck):
            swapped = j if old == 0 else 0 if old == j else old
            target[inverse[swapped]] = card
        deck = target
    return cipher, deck


def controls(base):
    receipts = []
    for seed, (aid, alphabet) in zip(range(39300, 39304), base.ALPHABETS.items()):
        rng = random.Random(seed); cycle = list(range(1, 83)); rng.shuffle(cycle)
        q = [0] * 83
        for old, new in zip(cycle, cycle[1:] + cycle[:1]):
            q[old] = new
        ranks = [81, 82] + rng.sample(list(range(1, 81)), len(alphabet) - 2)
        rankbook = dict(zip(alphabet, ranks))
        known = alphabet * 3 + ''.join(rng.choice(alphabet) for _ in range(160))
        tail = ''.join(rng.choice(alphabet) for _ in range(200))
        text = known + tail; wanted = [rankbook[ch] for ch in text]
        cipher, end = encode(wanted, q)
        actual, traced_end = trace(cipher, q)
        assert actual == wanted and end == traced_end
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        mapping, bad = base.learn(known, actual)
        assert not bad and len(mapping) == len(alphabet)
        decoded = [mapping.get(j) for j in actual]
        assert ''.join(decoded) == text
        assert encode([rankbook[ch] for ch in decoded], q) == (cipher, end)
        del mapping[ranks[0]]
        nullable = [mapping.get(j) for j in actual]
        assert any(ch is None for ch in nullable)
        assert any(nullable[t] is None and nullable[t + 1] is not None for t in range(len(nullable) - 1))
        assert all(ch is None or ch == text[t] for t, ch in enumerate(nullable))
        receipts.append({'public_seed': seed, 'inventory': aid, 'known_characters': len(known),
            'exact_tail_characters': len(tail), 'sparse_cut_support': len(set(actual)),
            'literal_scatter_vs_gather_states': True, 'unknown_meanings_keep_state': True})
    q = [0] + list(range(2, 83)) + [1]
    assert trace(encode([0, 3, 4], q)[0], q)[0] == [0, 3, 4]
    assert len(set(trace(encode(list(range(1, 36)), q)[0], q)[0])) == 35
    assert base.learn('AB', [4, 4])[0] is None and base.learn('AA', [4, 5])[0] is None
    # Distinct full permutations can become aliases after stable-zero-front.
    a, b = list(range(83)), list(range(1, 20)) + [0] + list(range(20, 83))
    assert a != b and [0] + [x for x in a if x] == [0] + [x for x in b if x]
    return {'status': 'PASS', 'public_given_key_fixtures': receipts,
            'exact_tail_characters': 800, 'blind_recovery_gate_credit': 0,
            'note': 'Given Q and supplied cribs; no unknown-Q or unknown-initial-book fitting.'}


def actual(args, base):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    raw_source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_source)
    base.save(out / 'CONTROLS.json', controls(base))
    began = time.monotonic(); inputs = []
    base.pinned(BASE, BASE_PIN, inputs)
    old337 = prior_menu(inputs, base)
    records, _ = base.books(SimpleNamespace(keys=ROOT / REGISTRY, keys_sha=REGISTRY_PIN), inputs)
    old_columnar = set()
    for r in records:
        word = r['seed_spelling']
        for spelling in (word, word.upper()):
            old_columnar.add(tuple([0] + sorted(range(1, 83), key=lambda i: (ord(spelling[(i - 1) % len(spelling)]), i))))
    classes, qs, aliases = {}, [], {}
    for r in records:
        q = tuple([0] + [x for x in r['B'] if x != 0])
        assert q[0] == 0 and set(q) == set(range(83))
        representative = classes.setdefault(q, r['id'])
        aliases[r['id']] = representative
        if representative == r['id']:
            qs.append((r, q))
    coverage = {'literal_words': len(records), 'unique_Q': len(qs),
        'Q_aliases': len(records) - len(qs), 'old337_Q_aliases': sum(q in old337 for _, q in qs),
        'prior_columnar_Q_aliases': sum(q in old_columnar for _, q in qs),
        'note': 'Q equality only; old action/rank/frame negatives require exact scope before transfer.'}
    base.save(out / 'Q_COVERAGE.json', coverage)
    base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': sha(raw_source), 'cap_seconds': LIMIT})
    canonical = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
    cipher = {n: canonical[n]['values'][1:] for n in base.NAMES}
    counts, hist, survivors, capped = collections.Counter(), collections.Counter(), [], False
    summaries = {}
    with gzip.open(generated / 'CUT_TRACES.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for record, q in qs:
            if time.monotonic() - began > LIMIT:
                capped = True; break
            cuts, end = trace(cipher['east1'], q)
            assert encode(cuts, q) == (cipher['east1'], end)
            counts['E1_trajectories'] += 1; counts['cut_trace_roundtrips'] += 1
            counts['cipher_events_processed'] += len(cuts)
            support = len(set(cuts)); hist[support] += 1
            base.emit(stream, {'key': record['id'], 'message': 'east1', 'cuts': cuts})
            union, all_cuts = set(cuts), {'east1': cuts}
            status = 'ZERO_CUT_OBSTRUCTION' if 0 in union else 'E1_SUPPORT_OBSTRUCTION' if support > 34 else 'E1_PASS'
            if status == 'E1_PASS':
                for name in base.NAMES[1:]:
                    all_cuts[name], end = trace(cipher[name], q)
                    assert encode(all_cuts[name], q) == (cipher[name], end)
                    union.update(all_cuts[name]); counts['other_message_trajectories'] += 1
                    counts['cut_trace_roundtrips'] += 1; counts['cipher_events_processed'] += len(all_cuts[name])
                    base.emit(stream, {'key': record['id'], 'message': name, 'cuts': all_cuts[name]})
                status = 'ZERO_CUT_OBSTRUCTION' if 0 in union else 'UNION_SUPPORT_OBSTRUCTION' if len(union) > 34 else 'SUPPORT_PASS_ONLY'
                if status == 'SUPPORT_PASS_ONLY':
                    survivors.append((record, q, all_cuts, union))
            counts[status] += 1
            summaries[record['id']] = {'E1_cut_support': support, 'union_cut_support_if_checked': len(union) if support <= 34 else None,
                'Q_bytes_sha256': sha(bytes(q)), 'status': status}
    with (out / 'KEY_TRIAL_ROWS.jsonl').open('w', encoding='ascii', newline='\n') as stream:
        for record in records:
            representative = aliases[record['id']]
            base.emit(stream, {'id': record['id'], 'word': record['word'], 'Q_representative': representative,
                'recorded_seed': record['seed'], **summaries.get(representative, {'status': 'UNVISITED_UNKNOWN'})})
    rows = base.crib_rows(inputs) if survivors and not capped else []
    reading = collections.defaultdict(list)
    with gzip.open(generated / 'CRIB_TRIALS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as trials, \
         gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as output, \
         gzip.open(generated / 'LETTER_MAPS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as maps:
        def evaluate(case, selected, record, q, all_cuts, mapping, eligible):
            counts['partial_letter_maps'] += 1
            base.emit(maps, {'case': case, 'inventory_ids': eligible, 'cut_to_letter': sorted(mapping.items()), 'free_entries_filled': 0})
            reverse = {ch: j for j, ch in mapping.items()}
            for name in base.NAMES:
                known = base.known_prefix(selected, name, cipher)
                symbols = [mapping.get(j) for j in all_cuts[name]]
                assert symbols[:len(known)] == list(known)
                parts = base.spans(symbols, len(known))
                counts['nullable_message_arrays'] += 1
                if None not in symbols:
                    assert encode([reverse[ch] for ch in symbols], q)[0] == cipher[name]
                    counts['ordinary_full_message_reencryptions'] += 1
                base.emit(output, {'case': case, 'message': name, 'symbols': symbols, 'source_prefix_length': len(known),
                                  'uncribbed_spans': parts, 'free_entries_filled': 0})
                for t, text in parts:
                    reading[text].append({'case': case, 'message': name, 'canonical_start': t + 1})
        for record, q, all_cuts, union in survivors:
            singles = {}
            for row in rows:
                if time.monotonic() - began > LIMIT:
                    capped = True; break
                eligible = [a for a in row['eligible_inventory_ids'] if len(base.ALPHABETS[a]) >= len(union)]
                if not eligible:
                    continue
                counts['single_sources_checked'] += 1; mapping, bad = None, None
                for member in row['members']:
                    mapping, bad = base.learn(row['text'], all_cuts[member], mapping)
                    counts['shared_member_checks'] += 1
                    if bad:
                        break
                case = record['id'] + ':' + row['id']
                if bad:
                    counts['single_contradictions'] += 1
                    base.emit(trials, {'case': case, 'status': 'CRIB_CONTRADICTION', 'detail': bad})
                else:
                    singles[row['id']] = mapping, eligible
                    evaluate(case, [row], record, q, all_cuts, mapping, eligible)
            if capped:
                break
            groups = [[r for r in rows if r['group'] == g and r['id'] in singles] for g in ('G24', 'G20')]
            for left, right in itertools.product(*groups):
                if time.monotonic() - began > LIMIT:
                    capped = True; break
                eligible = sorted(set(singles[left['id']][1]) & set(singles[right['id']][1]))
                if not eligible:
                    continue
                counts['paired_merges'] += 1
                mapping, bad = base.learn(right['text'], all_cuts[right['members'][0]], singles[left['id']][0])
                case = record['id'] + ':' + left['id'] + '+' + right['id']
                if bad:
                    counts['pair_contradictions'] += 1
                    base.emit(trials, {'case': case, 'status': 'PAIR_CONTRADICTION', 'detail': bad})
                else:
                    evaluate(case, [left, right], record, q, all_cuts, mapping, eligible)
            if capped:
                break
    packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]}
              for i, (text, refs) in enumerate(sorted(reading.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in reading[row['text']]:
                base.emit(stream, {'reading_id': row['id'], **ref})
    base.save(out / 'READING_PACKET.json', packet); base.save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet else 'NOTHING', 'is_SIGNAL': False,
        'time': base.now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT,
        'counts': dict(counts), 'E1_support_histogram': dict(sorted(hist.items())), **coverage,
        'Q_classes_unvisited': len(qs) - len(summaries), 'crib_source_files_opened': bool(rows),
        'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
        'free_entries_filled': 0, 'frame': 'c0metadata/c1text/header15carry/commonreset',
        'model': 'D0 identity; emit D[j], swap0/j, pull Q; Q=[0]+recorded seeded permutation without0; arbitrary injective nonzero letter cuts',
        'limits': 'Exact word/seed/Q recipe only. No alternative initial books, Q inverses, seed rules or frames. '
                  'One literal shuffle word plus unlearned letter-cut key material; support pass is not plaintext.'}
    base.save(out / 'RESULT.json', result)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(raw_source), 'SHA256': sha(raw_source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; immutable37 helper/committed seed registry and old pure337-menu source',
        'regeneration': 'python scripts/tier1_seeded_shuffle.py actual --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'No ignored key cache/download required; all inputs pinned. Fresh output, gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args(); base = helper()
    if args.mode == 'controls':
        print(json.dumps(controls(base), indent=2))
    else:
        actual(args, base)
