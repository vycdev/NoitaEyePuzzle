"""Independent reverse-order feasibility verification and literal output replay."""
from datetime import datetime, timezone
from functools import lru_cache
from itertools import permutations
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
RUN = ROOT / 'results/coordinate_singleton_union_eye_v1'
AXES = list(permutations(range(3)))


def read(path):
    return json.loads(path.read_bytes())


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def mask_of(values):
    result = 0
    for value in values:
        result |= 1 << value
    return result


def main():
    menu = read(RUN / 'frozen_menu.json')
    prior = read(ROOT / menu['prior_result_metadata_path'])
    expected = prior['representation_sha256']
    assert expected == menu['representation_sha256_from_prior_result_metadata']
    protocol = read(RUN / 'STARTED.json')
    for rel, value in protocol['pins'].items():
        assert digest((ROOT / rel).read_bytes()) == value, rel
    pins = {p.relative_to(ROOT).as_posix(): digest(p.read_bytes()) for p in
            [Path(__file__), RUN / 'RESULT.json', RUN / 'FACTORS.json', RUN / 'STARTED.json']}
    save('UNION_EYE_REVIEW_STARTED.json', {
        'status': 'FROZEN_BEFORE_SAVED_REPRESENTATION_READ', 'pins': pins,
        'representation_sha256': expected, 'widths': list(range(130, 152)),
        'scope': 'Saved first-eight replay; no fresh raw/private/scratch/ninth input.',
        'method': 'Recompute every six-axis singleton mask from all global output columns. Independently search right-to-left with exact failed-state memoization (no antichain dominance) at cap30. Replay every recorded partial order/axis witness, including its full global support.',
        'verification_transition_cap_per_width': 10000000})
    save('UNION_EYE_REVIEW_EXECUTION.json', {'status': 'BEFORE_SAVED_REPRESENTATION_OPEN',
        'utc': datetime.now(timezone.utc).isoformat()})
    raw = (ROOT / menu['representation_path']).read_bytes()
    assert digest(raw) == expected
    body_rows = json.loads(raw)['body_rows']
    bodies = [row[1] for row in body_rows]
    lengths = list(map(len, bodies))
    assert lengths == menu['body_lengths'] and sum(lengths) == 914
    assert [row[0] for row in body_rows] == menu['body_names']
    streams = [[[digit[k] for value in body
                 for digit in [(value // 25, value // 5 % 5, value % 5)] for k in axis]
                for axis in AXES] for body in bodies]
    sums = [sum(lengths[b] for b in range(8) if subset >> b & 1) for subset in range(256)]
    prefixes = [set(sums[s] for s in range(256) if not s >> b & 1) for b in range(8)]
    result = read(RUN / 'RESULT.json')
    raw_factors = (RUN / 'FACTORS.json').read_bytes()
    assert digest(raw_factors) == result['factors_sha256']
    factors = json.loads(raw_factors)
    assert [r['B'] for r in result['per_width']] == factors['widths'] == list(range(130, 152))
    assert [r['B'] for r in factors['factors']] == factors['widths']
    factor_count = axis_count = 0
    reviewed = []
    for report, width_row in zip(result['per_width'], factors['factors']):
        width = report['B']
        triples = [(g+j, g+width+j, g+2*width+j)
                   for g in range(0, 914//width * 3*width, 3*width) for j in range(width)]
        table = []
        assert [r['body_index'] for r in width_row['factors_by_body']] == list(range(8))
        for b, body_row in enumerate(width_row['factors_by_body']):
            entries = body_row['prefix_factors']
            assert [f['prefix_tokens'] for f in entries] == sorted(prefixes[b])
            body_table = {}
            for f in entries:
                start = 3 * f['prefix_tokens']
                end = start + 3 * lengths[b]
                offsets = [tuple(q-start for q in triple) for triple in triples
                           if all(start <= q < end for q in triple)]
                masks = tuple(mask_of(25*stream[a]+5*stream[c]+stream[d] for a,c,d in offsets)
                              for stream in streams[b])
                assert masks == tuple(int(value,16) for value in f['axis_support_masks_hex'])
                sizes = [mask.bit_count() for mask in masks]
                assert sizes == f['axis_support_sizes']
                assert f['min_support'] == min(sizes) and f['min_axis'] == sizes.index(min(sizes))
                body_table[f['prefix_tokens']] = masks
                factor_count += 1
                axis_count += 6
            table.append(body_table)
        transitions = 0
        @lru_cache(maxsize=None)
        def feasible(remaining, union):
            nonlocal transitions
            if remaining == 0:
                return True
            for b in range(8):
                if not remaining >> b & 1:
                    continue
                left = remaining ^ (1 << b)
                prefix = sums[left]
                for support in sorted(set(table[b][prefix])):
                    transitions += 1
                    if transitions > 10000000:
                        raise RuntimeError('Independent review capped; do not claim verification')
                    combined = union | support
                    if combined.bit_count() <= 30 and feasible(left, combined):
                        return True
            return False
        fits = feasible(255, 0)
        resource = report['resource_status']
        assert resource['complete'] and resource['capped_reason'] is None
        row = {'B': width, 'reverse_order_feasible_at_cap30': fits,
               'verification_transitions': transitions, 'memo_states': feasible.cache_info().currsize}
        if fits:
            assert report['status'] == 'PARTIAL_SINGLETON_WITNESS'
            witness = report['partial_axis_and_prefix_witness']
            order = report['minimizing_or_feasible_order_zero_based']
            assert sorted(order) == list(range(8))
            assert [s['body_index'] for s in witness] == order
            flat, owners, prefix, union = [], [], 0, 0
            for step in witness:
                b, axis = step['body_index'], step['axis']
                assert step['prefix_tokens'] == prefix and 0 <= axis < 6
                support = table[b][prefix][axis]
                assert support == mask_of(step['singleton_group_symbols'])
                union |= support
                assert step['union_size_after'] == union.bit_count()
                flat.extend(streams[b][axis])
                owners.extend([b] * len(streams[b][axis]))
                prefix += lengths[b]
            assert union.bit_count() == report['singleton_group_union_size'] <= 30
            full_outputs = [25*flat[a]+5*flat[c]+flat[d] for a,c,d in triples]
            literal_singletons = [25*flat[a]+5*flat[c]+flat[d] for a,c,d in triples
                                  if owners[a] == owners[c] == owners[d]]
            assert mask_of(literal_singletons) == union
            row.update({'partial_witness_replayed': True, 'singleton_support': union.bit_count(),
                        'complete_output_count': len(full_outputs), 'full_global_support': len(set(full_outputs)),
                        'full_coordinate_witness_at_cap30': len(set(full_outputs)) <= 30})
        else:
            assert report['status'] == 'EXCLUDED_SINGLETON_UNION_OVER_CAP'
        reviewed.append(row)
    excluded = [r['B'] for r in reviewed if not r['reverse_order_feasible_at_cap30']]
    assert excluded == result['excluded_widths_at_cap30'] == [130,135,136,137,138,139]
    assert not result['capped_unknown_widths_at_cap30']
    zero_proof = read(ROOT / 'results/branch_rules_checkpoint_v1/COORDINATE_REVIEW_RESULT.json')
    zeros = [row['B'] for row in zero_proof['bounds'] if row['B'] >= 152 and row['bound'] == 0]
    assert zeros == list(range(152,204))
    save('UNION_EYE_REVIEW_RESULT.json', {'status': 'PASS', 'widths_verified': len(reviewed),
        'factors_verified': factor_count, 'axis_masks_verified': axis_count,
        'excluded_widths_at_cap30': excluded, 'results': reviewed,
        'zero_bound_skip': 'Previously verified B152..203 minmax=0 has an attaining order and a zero-support axis for each body. Union of those empty sets is empty, so this singleton-union test cannot exclude those widths at any nonnegative cap. For B>203, all factors vanish by body-length geometry.',
        'limitations': 'Excludes only the frozen forward phase-zero, omitted-marker, unknown whole-body-order and six-axis global-block model with shared injective codebook cap30. Partial singleton witnesses omit multi-body outputs. No plaintext or all-nine decoder; first eight reused and public nine-derived facts already known.'})
    print(json.dumps({'status': 'PASS', 'widths': len(reviewed), 'factors': factor_count,
                      'axis_masks': axis_count, 'excluded': excluded,
                      'full_supports_of_partial_witnesses': [r['full_global_support'] for r in reviewed if r['reverse_order_feasible_at_cap30']]}))


if __name__ == '__main__':
    main()
