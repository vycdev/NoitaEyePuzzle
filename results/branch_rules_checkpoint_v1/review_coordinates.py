"""Independent scalar replay of the saved singleton factors and order certificates."""
from datetime import datetime, timezone
from itertools import permutations
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
RUN = ROOT / 'results/coordinate_singleton_eye_v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    prior = read(ROOT / 'results/coordinate_order_eye_v1/RESULT.json')
    started = read(RUN / 'STARTED.json')
    for rel, expected in started['pins'].items():
        assert sha((ROOT / rel).read_bytes()) == expected, rel
    menu = read(RUN / 'frozen_menu.json')
    expected = prior['representation_sha256']
    assert expected == menu['representation_sha256_from_prior_result_metadata']
    pins = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in
            [Path(__file__), RUN / 'STARTED.json', RUN / 'RESULT.json', RUN / 'FACTORS.json']}
    save('COORDINATE_REVIEW_STARTED.json', {
        'status': 'FROZEN_BEFORE_SAVED_REPRESENTATION_READ', 'pins': pins,
        'expected_representation_sha256': expected,
        'widths': list(range(115, 204)), 'scope': 'independent verification; saved first-eight representation only',
        'method': 'Enumerate every complete global output column, retain three owners within one body, reconstruct all six axis counts. Prove each order minimum with strict-threshold reachability plus an attained witness.'})
    save('COORDINATE_REVIEW_EXECUTION.json', {
        'status': 'BEFORE_SAVED_REPRESENTATION_READ', 'utc': datetime.now(timezone.utc).isoformat()})
    raw = (ROOT / menu['representation_path']).read_bytes()
    assert sha(raw) == expected
    rows = json.loads(raw)['body_rows']
    bodies = [row[1] for row in rows]
    lengths = list(map(len, bodies))
    assert [row[0] for row in rows] == menu['body_names']
    assert lengths == menu['body_lengths'] and sum(lengths) == 914
    axes = list(permutations(range(3)))
    streams = [[[d[p] for value in body for d in [(value // 25, value // 5 % 5, value % 5)]
                 for p in axis] for axis in axes] for body in bodies]
    subset_sums = [sum(lengths[b] for b in range(8) if mask >> b & 1) for mask in range(256)]
    possible_prefixes = [set(subset_sums[m] for m in range(256) if not m >> b & 1) for b in range(8)]
    result = read(RUN / 'RESULT.json')
    raw_factors = (RUN / 'FACTORS.json').read_bytes()
    assert sha(raw_factors) == result['factors_sha256']
    factors = json.loads(raw_factors)
    assert result['representation_sha256'] == factors['representation_sha256'] == expected
    assert [r['B'] for r in result['bounds_and_witnesses']] == list(range(115, 204))
    assert factors['widths'] == [r['B'] for r in factors['factor_rows']] == list(range(115, 204))
    checked_factors = checked_axes = 0
    verified = []
    for reported, width_row in zip(result['bounds_and_witnesses'], factors['factor_rows']):
        width = width_row['B']
        triples = [(g + j, g + width + j, g + 2 * width + j)
                   for g in range(0, (914 // width) * 3 * width, 3 * width) for j in range(width)]
        table = []
        assert [r['body_index'] for r in width_row['bodies']] == list(range(8))
        for b, body_row in enumerate(width_row['bodies']):
            assert [r['prefix_tokens'] for r in body_row['factors']] == sorted(possible_prefixes[b])
            body_table = {}
            for f in body_row['factors']:
                start = 3 * f['prefix_tokens']
                end = start + 3 * lengths[b]
                offsets = [tuple(q - start for q in triple) for triple in triples
                           if all(start <= q < end for q in triple)]
                counts = [len({25 * stream[a] + 5 * stream[c] + stream[d]
                               for a, c, d in offsets}) for stream in streams[b]]
                assert counts == f['axis_support_counts'], (width, b, start)
                assert f['min_support'] == min(counts)
                assert f['min_axis'] == counts.index(min(counts))
                body_table[f['prefix_tokens']] = f
                checked_factors += 1
                checked_axes += 6
            table.append(body_table)
        bound = reported['order_min_bound']
        reached = {0}
        for mask in range(256):
            if mask not in reached:
                continue
            for b in range(8):
                if not mask >> b & 1 and table[b][subset_sums[mask]]['min_support'] < bound:
                    reached.add(mask | (1 << b))
        assert 255 not in reached, (width, 'strictly smaller bottleneck exists')
        order = reported['minimizing_order_zero_based']
        assert sorted(order) == list(range(8))
        prefix, attained = 0, 0
        assert len(reported['minimizing_order_witness']) == 8
        for b, witness in zip(order, reported['minimizing_order_witness']):
            f = table[b][prefix]
            assert witness == dict(f, body_index=b, digit_interval=[3 * prefix, 3 * (prefix + lengths[b])])
            attained = max(attained, f['min_support'])
            prefix += lengths[b]
        assert attained == bound
        assert reported['status_at_cap30'] == ('EXCLUDED' if bound > 30 else 'UNKNOWN')
        verified.append({'B': width, 'bound': bound, 'strictly_smaller_reachable': False,
                         'attained_witness': True})
    excluded = [r['B'] for r in verified if r['bound'] > 30]
    unknown = [r['B'] for r in verified if r['bound'] <= 30]
    assert excluded == result['excluded_widths_at_cap30'] == list(range(115, 130))
    assert unknown == result['unknown_widths_at_cap30'] == list(range(130, 204))
    save('COORDINATE_REVIEW_RESULT.json', {
        'status': 'PASS', 'widths_verified': len(verified), 'factors_verified': checked_factors,
        'axis_counts_verified': checked_axes, 'representation_sha256': expected,
        'excluded_widths_at_cap30': excluded, 'unknown_widths_at_cap30': unknown,
        'min_excluded_bound': min(r['bound'] for r in verified if r['B'] in excluded),
        'max_excluded_bound': max(r['bound'] for r in verified if r['B'] in excluded),
        'bounds': verified,
        'limitations': 'Forward global phase zero, whole-body permutations, six independent digit-slot axes per body, omitted markers, shared injective codebook cap30, only final incomplete block ignored. Singleton necessary bound only; no key or plaintext. Saved first eight reused; public nine-derived facts already known. No raw ninth read.'})
    print(json.dumps({'status': 'PASS', 'widths': len(verified), 'factors': checked_factors,
                      'axis_counts': checked_axes, 'new_excluded_widths': excluded}))


if __name__ == '__main__':
    main()
