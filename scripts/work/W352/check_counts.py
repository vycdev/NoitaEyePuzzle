"""Verify exact modal-mask packing on full sparse and row catalogues."""

from itertools import combinations
from time import process_time

from model import P, RESULTS, read_edits, write_json
from audit335 import chart_masks, forward_grids
from w335 import charts
from w352_replay import DIGIT_BITS, DIGIT_MASK, LiteralTrade, relation_profile

AXES = ((5, 11), (7, 0), (1, 0))


def uncompressed(parent, patches, masks, profile):
    baseline = [0]*P
    for mask in masks:
        if mask:
            baseline = [a+b for a, b in zip(baseline, profile(mask))]
    result = [baseline[z] for z in parent]
    for patch, mask in zip(patches, masks):
        if mask:
            packed = profile(mask)
            for point, label in patch.items():
                result[point] += packed[label]-packed[parent[point]]
    return result


def run():
    total = 0
    relation = chart_masks(P)
    profile = relation_profile(relation)
    parent, sparse = forward_grids(AXES, read_edits(), P)
    rows = [{a*P+y: parent[b*P+y] for y in range(P)} | {b*P+y: parent[a*P+y] for y in range(P)}
            for a, b in combinations(range(P), 2)]
    full = (1 << len(charts(P)))-1
    first, second = 1 | (1 << 10) | (1 << 2500), (1 << 5) | (1 << 2500)
    for patches in (sparse, rows):
        model = LiteralTrade(parent, patches, relation, profile)
        trials = [[0]*len(patches), [full]*len(patches),
                  [full if i % 13 else [0, first, second][i % 3] for i in range(len(patches))],
                  [first if i % 7 else full if i % 13 else 0 for i in range(len(patches))],
                  [[full, first, second, 0, 0][i % 5] for i in range(len(patches))]]
        for masks in trials:
            compressed = model.all_counts(masks)
            assert compressed == uncompressed(parent, patches, masks, profile)
            for point in (0, 221, 1000, P*P-1):
                counts, _ = model.at(masks, point, 0)
                assert counts == [compressed[point] >> (z*DIGIT_BITS) & DIGIT_MASK for z in range(P)]
            total += len(parent)
    return total


if __name__ == '__main__':
    start = process_time()
    result = {'packed_profiles_checked': run(), 'cpu_seconds': process_time()-start}
    print(result, write_json(RESULTS / 'count_replay_control.json', result))
