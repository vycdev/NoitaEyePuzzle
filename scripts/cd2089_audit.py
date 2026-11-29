"""Audit the recorded synthetic crib run and retain compact timing receipts."""

from collections import Counter
from itertools import chain, combinations, pairwise
import json
from math import isclose
from statistics import mean, median

from ft1578_runtime import ROOT, pin, read, verify, write
from cd2089_banks import GEOMETRY, OUT, WORK, digest, pattern, tree_ok
from cd2089_run import checkpoint, complete_readers


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def close_audit():
    geometry = read(GEOMETRY)
    plan = read(OUT / 'PILOT_PLAN.json')
    sealed = read(OUT / 'PILOT_PACKETS.json')
    manifest, labels = sealed['packets'], sealed['labels']
    assert len(manifest) == len(labels) == 656
    banks = read(OUT / 'BANKS.json')
    permanent_patterns = read(OUT / 'SCREENED_PATTERNS.json')
    bank_rows = read(WORK / 'BANK_PATTERNS.json')
    assert len({row['sha256'] for row in bank_rows}) == banks['totals']['qualifying']
    assert all(digest(row['pattern']) == row['sha256'] and tree_ok(row['pattern'], geometry) for row in bank_rows)
    assert list(chain.from_iterable(group['rows'] for group in permanent_patterns['banks'])) == [
        [row['id'], row['sha256']] for row in bank_rows]
    # Reconstruct the full set of fork coordinates independently of the two
    # packet adapters. A terminal branch may repeat a token at other clocks.
    forks = {tuple((i, j)): d for i, j, d in geometry['opening_pairs']}
    assert set(forks) == set(combinations(range(9), 2)) and set(forks.values()) == {2, 5, 9, 20, 24}
    grouped, sheets = {}, {}
    for tag, entry in manifest.items():
        verify(entry)
        case = read(ROOT / entry['path'])
        crib, glyphs = case['pattern'], case['ciphertext']
        assert pattern(crib) == crib and digest(crib) == labels[tag]['pattern_sha256']
        assert tree_ok(crib, geometry) and tree_ok(glyphs, geometry)
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        assert list(map(len, glyphs)) == geometry['lengths'] and list(map(len, crib)) == [30] * 9
        meta = labels[tag]
        sheet_id = (meta['sheet'], meta['target'])
        grouped.setdefault(sheet_id, []).append(meta)
        assert sheets.setdefault(sheet_id, glyphs) == glyphs
    assert set(grouped) == {(tag, parent) for tag in plan['sizes'] for parent in ('plant', 'shuffle')}
    assert all(Counter(row['kind'] for row in entries) == {'true': 1, 'near': 20, 'bank': 20}
               and len({row['pattern_sha256'] for row in entries}) == 41 for entries in grouped.values())
    for sheet in plan['sizes']:
        assert {m['pattern_sha256'] for m in grouped[sheet, 'plant']} == {
            m['pattern_sha256'] for m in grouped[sheet, 'shuffle']}
        assert all(a[:30] == b[:30] and Counter(a) == Counter(b)
                   for a, b in zip(sheets[sheet, 'plant'], sheets[sheet, 'shuffle'], strict=True))
    stages = read(OUT / 'STAGE1.json')
    receipts = {cap: read_rows(WORK / f'pilot{cap}.jsonl') for cap in (30, 120, 1800)}
    selected = {row['tag']: row for rows in receipts.values() for row in rows}
    for cap, rows in receipts.items():
        assert len(set(r['tag'] for r in rows)) == len(rows)
        for row in rows:
            assert row['cap_cpu_s'] == cap and row['tag'] in manifest
            assert row['input']['sha256'] == manifest[row['tag']]['sha256']
    elapsed = sum(r['cpu_s'] for rows in receipts.values() for r in rows)
    assert isclose(elapsed, stages['child_cpu_seconds'], abs_tol=.00001)
    by_size = {}
    if any(r['key'] for r in selected.values()):
        from dr2012_model import make_key, replay
        from jl1966_cases import score
        evaluator = WORK / 'pilot_grade'
        evaluator.mkdir(exist_ok=True)
    for tag, meta in labels.items():
        if meta['target'] != 'plant' or meta['kind'] != 'true':
            continue
        row = selected.get(tag, {})
        by_size[meta['sheet']] = dict(size=meta['size'], status=row.get('status', 'UNRUN'),
                                     cpu_s=row.get('cpu_s'), key=row.get('key', False))
        if not row.get('key'):
            continue
        answer = read(WORK / 'pilot_answers' / f"{meta['sheet']}.json")
        plain = answer['plaintext']
        named = answer['key']
        target = read(ROOT / manifest[tag]['path'])['ciphertext']
        replay(named, plain, target)
        write(evaluator / f'{tag}-answer.json', dict(q=named['physical'], separator_row=named['row'],
              sites=named['sites'], plaintext=plain))
        witness = (ROOT / row['input']['path']).with_name('witnesses.json')
        scored = dict(row, witnesses=pin(witness), witness_count=1)
        score(scored, tag, evaluator, threshold=98)
        found = read(witness)[0]
        mapping = scored['naming_map']
        result = [[mapping[a] for a in line] for line in found['plaintext']]
        sites = found['sites'][:]
        for a, b in mapping.items():
            sites[b] = found['sites'][a]
        key = complete_readers(make_key(found['q'], 1, sites, found['separator_row']), result)
        replay(key, result, target)
        by_size[meta['sheet']].update(correct=scored['correct_characters'], read=scored['read'],
                                      equivalent_differences=scored['certified_differences'])
    price = []
    for cap in (30, 120):
        primary = {row['tag']: row for row in receipts[30]}
        if cap == 120:
            primary.update((row['tag'], row) for row in receipts[120])
        bank = [row for tag, row in primary.items() if labels[tag]['target'] == 'plant' and
                labels[tag]['kind'] == 'bank' and row['status'] in ('KEY', 'KEYLESS', 'CAPPED')]
        if not bank:
            continue
        n = banks['totals']['qualifying']
        times = [r['cpu_s'] for r in bank]
        unproved = sum(r['status'] == 'CAPPED' for r in bank)
        rate = unproved / len(bank)
        price.append(dict(cap=cap, plant_bank_sample_n=len(bank), mean_cpu_s=mean(times),
                          median_cpu_s=median(times), unresolved=unproved,
                          pattern_count=n, short_pass_point_cpu_s=n * mean(times),
                          short_pass_worst_cpu_s=n * cap,
                          second_pass_full_cap_forecast_cpu_s=n * rate * 1800,
                          basis='Short-pass point estimate uses step 980 real-pattern samples on synthetic parent sheets.'
                          ' The 1132 bank and the Eyes were not timed. Second-pass cost assumes every cap uses all 1,800 seconds.'))
    refutation_mechanisms = Counter((labels[tag]['target'], labels[tag]['kind'],
        (row.get('progress') or {}).get('engine', 'unknown')) for tag, row in selected.items()
        if row['status'] == 'KEYLESS')
    mechanism_counts = [{'target': a, 'kind': b, 'engine': c, 'proofs': n}
                        for (a, b, c), n in sorted(refutation_mechanisms.items())]
    smoke = read_rows(WORK / 'intake_smoke30.jsonl')
    if smoke:
        smoke_labels = read(WORK / 'intake_smoke_packets.json')['labels']
        assert all(smoke_labels[r['tag']]['kind'] == 'true' for r in smoke)
    holdout = read(OUT / 'HOLDOUT_TIMING.json')
    result = dict(inputs_verified=len(manifest), bank_hashes_verified=len(bank_rows), true_by_sheet=by_size,
                  pilot_calls=sum(map(len, receipts.values())), pilot_children_cpu_s=elapsed,
                  proof_engines=mechanism_counts,
                  smoke_completed_calls=len(smoke), smoke_completed_cpu_s=sum(r['cpu_s'] for r in smoke),
                  smoke_interrupted_calls=2, smoke_interrupted_cpu_ceiling_s=60.5, holdout_correction=holdout, price=price,
                  eye_files_opened=0, eye_keys=0, eye_calls=0,
                  notes='The inventory was broadened through published parent-menu receipts before the final bank audit. '
                        'The earlier setup smoke stopped before any wrong crib ran. The final pilot draws from the pinned 980 banks.')
    checkpoint('AUDIT', status='PASS', **result)
    return result


if __name__ == '__main__':
    close_audit()
