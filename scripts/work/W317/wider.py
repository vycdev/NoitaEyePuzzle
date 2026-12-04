"""Find exactly where larger attribution steps first permit a table alias."""

from collections import Counter
from time import process_time

from common import CPU_CAP, DIRECTIONS, FIT, P, RESULTS, CpuCap, cpu_cap, pin, read_json, repair_cells, write_json
from exhaustive import plant_coefficients
from prefix_bound import physical_alias, verify_witness
from w317_replay import literal

CAP = 300
MAX_RADIUS = 8


def first_alias(pairs, counts):
    for radius in range(1, MAX_RADIUS + 1):
        directions = tuple((dx*k, dy*k) for k in range(1, radius+1) for dx, dy in DIRECTIONS)
        for mask, a, b in pairs:
            for first, second in ((a, b), (b, a)):
                word = tuple(literal(first, x, y) for x, y in FIT)
                counts[radius] += 1
                raw = physical_alias(word, first, second, FIT, mask, directions)
                if raw:
                    return radius, mask, directions, raw
    return None


def main():
    grouped = RESULTS / 'grouped_independent.json'
    source = read_json(grouped)
    pairs = []
    for mask in source['masks']:
        recorded = mask['normalized_legal_pairs']
        assert len(recorded) == mask['counts']['punctured_legal']
        for law, b in recorded:
            pairs.append((tuple(mask['erased_positions']), plant_coefficients(law), tuple(b)))
    assert pairs
    pairs.sort()
    counts = Counter()
    start = process_time()
    capped = False
    candidate = None
    try:
        with cpu_cap(CAP):
            candidate = first_alias(pairs, counts)
    except CpuCap:
        capped = True
    result = {'source': pin(grouped), 'source_status': source['status'],
              'erasure_masks': len(source['masks']), 'legal_punctured_pairs': len(pairs),
              'literal_ordered_pair_checks_by_radius': counts, 'search_cap': CAP,
              'search_cpu_seconds': round(process_time() - start, 6), 'capped': capped, 'witness': None}
    if candidate is not None:
        radius, mask, directions, raw = candidate
        before = process_time()
        with cpu_cap(CPU_CAP):
            witness = verify_witness(raw, FIT, directions)
        witness['radius'] = radius
        witness['erasures'] = mask
        witness['actual_coordinates'] = [repair_cells(raw[-1], correction, P, directions)
                                         for correction in raw[1]]
        witness['replay_cpu_seconds'] = round(process_time() - before, 6)
        result['witness'] = witness
    digest = write_json(RESULTS / 'wider.json', result)
    print(f'{digest} {result}')


if __name__ == '__main__':
    main()
