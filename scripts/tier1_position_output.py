#!/usr/bin/env python3
"""40: ciphertext is card position, small plaintext names card identities.

All initial books absorbed by the unknown letter/initial-slot table. Fixed
algebraic Q families, no seed/word recipes, no unassigned identity completion.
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

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_position_output_20261015'
HELPER = 'scripts/tier1_seeded_shuffle.py'
HELPER_PIN = 'f0f7fdf2919e5d84c0f5320a39244a23465edc602b4d03b9eb3d9afb58b15c05'
LIMIT = 300


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def helpers():
    assert sha((ROOT / HELPER).read_bytes()) == HELPER_PIN
    spec = importlib.util.spec_from_file_location('immutable39_transport_for40', ROOT / HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, module.helper()


def menu():
    rows, seen = [], set()
    for kind in ('MULTIPLY', 'SCALED_INVERSE'):
        for a in range(1, 83):
            q = tuple(a * (i if kind == 'MULTIPLY' else pow(i, -1, 83) if i else 0) % 83 for i in range(83))
            assert q[0] == 0 and set(q) == set(range(83)) and q not in seen
            seen.add(q)
            involutive = all(q[q[i]] == i for i in range(83))
            assert involutive == (kind == 'SCALED_INVERSE' or a in (1, 82))
            rows.append((f'{kind}:{a}', kind, a, q, involutive))
    assert len(rows) == 164 and sum(r[-1] for r in rows) == 84
    return rows


def literal_identities(identities, q):
    deck, wire = list(range(83)), []
    for identity in identities:
        j = deck.index(identity); wire.append(j)
        deck[0], deck[j] = deck[j], deck[0]
        deck = [deck[i] for i in q]
    return wire, deck


def phase_set(wire, q):
    power, visited = list(range(83)), set()
    for j in wire:
        if power[j]:
            visited.add(power[j])
        power = [power[q[i]] for i in range(83)]
    return visited


def controls(transport, base):
    choices = [r for r in menu() if r[0] in ('MULTIPLY:3', 'MULTIPLY:2', 'MULTIPLY:82', 'SCALED_INVERSE:1')]
    receipts = []
    for seed, (aid, alphabet), row in zip(range(40300, 40304), base.ALPHABETS.items(), choices, strict=True):
        rng = random.Random(seed); q = row[3]
        slots = [0] + rng.sample(list(range(1, 83)), len(alphabet) - 1)
        identitybook = dict(zip(alphabet, slots))
        known = alphabet * 3 + ''.join(rng.choice(alphabet) for _ in range(150))
        tail = ''.join(rng.choice(alphabet) for _ in range(200)); text = known + tail
        identities = [identitybook[ch] for ch in text]
        wire, end = literal_identities(identities, q)
        observed, transported_end = transport.encode(wire, q)
        assert observed == identities and transported_end == end
        assert transport.trace(identities, q) == (wire, end)
        assert set(observed) - {0} == phase_set(wire, q)
        if row[-1]:
            assert len(set(wire) - {0}) <= 2 * len(set(observed) - {0})
        mapping, bad = base.learn(known, observed)
        assert not bad and len(mapping) == len(alphabet)
        decoded = [mapping.get(x) for x in observed]
        assert ''.join(decoded) == text
        del mapping[slots[1]]
        nullable = [mapping.get(x) for x in observed]
        assert any(x is None for x in nullable)
        assert all(ch is None or ch == text[t] for t, ch in enumerate(nullable))
        assert any(nullable[t] is None and nullable[t + 1] is not None for t in range(len(nullable) - 1))
        receipts.append({'public_seed': seed, 'inventory': aid, 'Q': row[0],
                         'known_characters': len(known), 'exact_tail_characters': 200,
                         'literal_positions_and_end_state_exact': True, 'phase_nonzero_identity_set_exact': True,
                         'unknown_meanings_keep_state': True, 'initial_slot0_used': True})
    q = menu()[2][3]
    triple, _ = literal_identities([7, 7, 7], q)
    assert triple == [7, 0, 0]
    assert base.learn('AB', [4, 4])[0] is None and base.learn('AA', [4, 5])[0] is None
    excess_wire, _ = literal_identities(list(range(35)), q)
    assert transport.encode(excess_wire, q)[0] == list(range(35))
    assert len(set(transport.encode(excess_wire, q)[0])) == 35
    return {'status': 'PASS', 'public_given_key_fixtures': receipts,
            'exact_tail_characters': 800, 'blind_recovery_gate_credit': 0,
            'adjacent_repeat_counterexample': {'plaintext_identities': [7, 7, 7], 'wire_positions': triple},
            'note': 'No universal no-repeat/isomorph claim; observed text still needs exact replay.'}


def actual(args, transport, base):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    raw_source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(raw_source)
    base.save(out / 'CONTROLS.json', controls(transport, base))
    began = time.monotonic(); inputs = []
    base.pinned(HELPER, HELPER_PIN, inputs); base.pinned(transport.BASE, transport.BASE_PIN, inputs)
    base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': sha(raw_source), 'cap_seconds': LIMIT})
    canonical = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
    wire = {n: canonical[n]['values'][1:] for n in base.NAMES}
    nonzero_wire = set().union(*(set(v) - {0} for v in wire.values()))
    lower_bound = (len(nonzero_wire) + 1) // 2
    counts, hist, summaries, survivors = collections.Counter(), collections.Counter(), [], []
    capped = False
    with gzip.open(generated / 'IDENTITY_TRACES.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for label, kind, a, q, involutive in menu():
            if time.monotonic() - began > LIMIT:
                capped = True; break
            summary = {'Q_id': label, 'family': kind, 'a': a, 'Q_bytes_SHA256': sha(bytes(q)), 'involutive': involutive}
            if involutive and lower_bound > 34:
                counts['analytic_involution_obstructions'] += 1
                summaries.append({**summary, 'status': 'INVOLUTION_IDENTITY_LOWER_BOUND', 'minimum_identities': lower_bound})
                continue
            identities, end = transport.encode(wire['east1'], q)
            assert transport.trace(identities, q) == (wire['east1'], end)
            assert set(identities) - {0} == phase_set(wire['east1'], q)
            counts['E1_trajectories'] += 1; counts['position_trace_roundtrips'] += 1
            counts['cipher_events_processed'] += len(identities)
            support = len(set(identities)); hist[support] += 1
            base.emit(stream, {'Q_id': label, 'message': 'east1', 'initial_slot_identities': identities})
            all_ids, union = {'east1': identities}, set(identities)
            status = 'E1_IDENTITY_SUPPORT_OBSTRUCTION'
            if support <= 34:
                for name in base.NAMES[1:]:
                    all_ids[name], end = transport.encode(wire[name], q)
                    assert transport.trace(all_ids[name], q) == (wire[name], end)
                    counts['other_message_trajectories'] += 1; counts['position_trace_roundtrips'] += 1
                    counts['cipher_events_processed'] += len(all_ids[name]); union.update(all_ids[name])
                    base.emit(stream, {'Q_id': label, 'message': name, 'initial_slot_identities': all_ids[name]})
                status = 'UNION_IDENTITY_SUPPORT_OBSTRUCTION' if len(union) > 34 else 'SUPPORT_PASS_ONLY'
                if status == 'SUPPORT_PASS_ONLY':
                    survivors.append((label, q, all_ids, union))
            counts[status] += 1
            summaries.append({**summary, 'status': status, 'E1_identity_support': support,
                              'union_support_if_checked': len(union) if support <= 34 else None})
    base.save(out / 'SHUFFLE_ROWS.json', summaries)
    rows = base.crib_rows(inputs) if survivors and not capped else []
    readings = collections.defaultdict(list)
    with gzip.open(generated / 'CRIB_TRIALS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as trials, \
         gzip.open(generated / 'OUTPUTS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as output, \
         gzip.open(generated / 'IDENTITY_MAPS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as maps:
        def evaluate(case, selected, q, all_ids, mapping, eligible):
            counts['partial_identity_maps'] += 1
            base.emit(maps, {'case': case, 'inventory_ids': eligible, 'identity_to_letter': sorted(mapping.items()), 'free_entries_filled': 0})
            inverse = {ch: x for x, ch in mapping.items()}
            for name in base.NAMES:
                known = base.known_prefix(selected, name, wire)
                symbols = [mapping.get(x) for x in all_ids[name]]
                assert symbols[:len(known)] == list(known)
                parts = base.spans(symbols, len(known)); counts['nullable_message_arrays'] += 1
                if None not in symbols:
                    assert transport.trace([inverse[ch] for ch in symbols], q)[0] == wire[name]
                    counts['ordinary_full_message_reencryptions'] += 1
                base.emit(output, {'case': case, 'message': name, 'symbols': symbols,
                    'source_prefix_length': len(known), 'uncribbed_spans': parts, 'free_entries_filled': 0})
                for t, text in parts:
                    readings[text].append({'case': case, 'message': name, 'canonical_start': t + 1})
        for label, q, all_ids, union in survivors:
            singles = {}
            for row in rows:
                if time.monotonic() - began > LIMIT:
                    capped = True; break
                eligible = [a for a in row['eligible_inventory_ids'] if len(base.ALPHABETS[a]) >= len(union)]
                if not eligible:
                    continue
                mapping, bad = None, None; counts['single_sources_checked'] += 1
                for member in row['members']:
                    mapping, bad = base.learn(row['text'], all_ids[member], mapping)
                    counts['shared_member_checks'] += 1
                    if bad:
                        break
                case = label + ':' + row['id']
                if bad:
                    counts['single_contradictions'] += 1
                    base.emit(trials, {'case': case, 'detail': bad})
                else:
                    singles[row['id']] = mapping, eligible
                    evaluate(case, [row], q, all_ids, mapping, eligible)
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
                mapping, bad = base.learn(right['text'], all_ids[right['members'][0]], singles[left['id']][0])
                case = label + ':' + left['id'] + '+' + right['id']
                if bad:
                    counts['pair_contradictions'] += 1; base.emit(trials, {'case': case, 'detail': bad})
                else:
                    evaluate(case, [left, right], q, all_ids, mapping, eligible)
            if capped:
                break
    packet = [{'id': i, 'text': text, 'origin_count': len(refs), 'sample_origins': refs[:3]}
              for i, (text, refs) in enumerate(sorted(readings.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in readings[row['text']]:
                base.emit(stream, {'reading_id': row['id'], **ref})
    base.save(out / 'READING_PACKET.json', packet); base.save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet else 'NOTHING', 'is_SIGNAL': False,
        'time': base.now(), 'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT,
        'counts': dict(counts), 'E1_identity_support_histogram': dict(sorted(hist.items())),
        'nonzero_wire_positions_in_c0_stripped_corpus': len(nonzero_wire), 'involutive_Q_identity_lower_bound': lower_bound,
        'Q_total': 164, 'Q_unvisited': 164 - len(summaries), 'crib_source_files_opened': bool(rows),
        'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
        'free_entries_filled': 0, 'initial_books_fitted': 0, 'frame': 'c0metadata/c1text/header15carry/commonreset',
        'model': 'Plaintext names <=34 fixed cards; output their position j; swap0/j and pull Q; arbitrary common initial card-name assignment',
        'limits': 'All Q=a*i or a*J(i),a1..82 only. No universal no-repeat/isomorph guarantee. '
                  'Does not cover normal-read GAK, other Q, different resets or multiple cards per plaintext letter.'}
    base.save(out / 'RESULT.json', result)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(raw_source), 'SHA256': sha(raw_source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; immutable39 transport and37 crib helpers only',
        'regeneration': 'python scripts/tier1_position_output.py actual --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output path; exact scientific pins enforced; bulk ignored, gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args(); transport, base = helpers()
    if args.mode == 'controls':
        print(json.dumps(controls(transport, base), indent=2))
    else:
        actual(args, transport, base)
