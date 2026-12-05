"""Certify minimum subsets of the focused mixed probe schedules."""

from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from time import process_time

from settings384 import BULK, CHARTS, DEPTH, FIT, FIT_ROWS, NOTE, P, RESERVE, RESULTS
from audit335 import explicit_projections
from catalogue384 import images, make_word
from focus384 import sealed_inputs
from model import CpuCap, cpu_cap, pin, read_json, write_json
from probe335 import ChartHistogram
from replay384 import legal_places
from screen import make_table
from w317_replay import literal
from w335 import iter_bits, popcount
from w352_replay import repair_sequences

FULL = (1 << DEPTH)-1
CASE_CPU = 12
TOTAL_CPU = 360


def separation_menus(trade_words, cube_words):
    """Direct disagreement hits, checked by downward closure of agreements."""
    disagreement = set()
    agreement = set()
    for a in trade_words:
        for b in cube_words:
            disagreement.add(sum(1 << i for i, (x, y) in enumerate(zip(a, b)) if x != y))
            agreement.add(sum(1 << i for i in range(DEPTH) if a[i] == b[i]))
    assert 0 not in disagreement
    maximal = []
    for mask in sorted(agreement, key=lambda a: (-popcount(a), a)):
        if not any(mask & parent == mask for parent in maximal):
            maximal.append(mask)
    minimal_differences = []
    for mask in sorted(disagreement, key=lambda a: (popcount(a), a)):
        if not any(mask & child == child for child in minimal_differences):
            minimal_differences.append(mask)
    assert set(maximal) == {FULL ^ diff for diff in minimal_differences}
    direct = [all(mask & diff for diff in minimal_differences) for mask in range(FULL+1)]
    bad = [i in agreement for i in range(FULL+1)]
    for bit in (1 << i for i in range(DEPTH)):
        for subset in range(FULL+1):
            if not subset & bit:
                bad[subset] |= bad[subset | bit]
    assert direct == [not fails for fails in bad]
    return direct, len(minimal_differences)


def reserve_menus(probe_word, target_word, affine_mask, histogram):
    adjacency = [0]*P
    for j in iter_bits(affine_mask & ~1):
        x, y = CHARTS[j]
        adjacency[x] |= 1 << y
        adjacency[y] |= 1 << x
    query_names = [0]*(FULL+1)
    widths = {}
    counts = []
    for mask in range(FULL+1):
        if mask:
            bit = mask & -mask
            query_names[mask] = query_names[mask ^ bit] | (1 << probe_word[bit.bit_length()-1])
        queried = query_names[mask]
        if queried not in widths:
            unresolved = ~queried
            worst = sum(not (unresolved & (1 << z) and unresolved & adjacency[z]) for z in target_word)
            chart_mask = affine_mask
            for name in iter_bits(queried):
                chart_mask &= histogram.replies[name][name]
            candidate = sum(not (chart_mask & ~histogram.replies[z][z]) for z in target_word)
            assert chart_mask & 1 and candidate == worst
            widths[queried] = worst
        counts.append(widths[queried])
    return counts, len(widths)


def literal_reserves(places, grid, charts, target_word, im):
    normalized = bytes(grid[i//P][i%P] for i in places)
    raw_domains = defaultdict(list)
    for j in charts:
        raw_domains[normalized.translate(im[j])].append(target_word.translate(im[j]))
    return min(sum(len(set(column)) == 1 for column in zip(*words)) for words in raw_domains.values())


def blind_count(places, grid, outside):
    coordinates = [divmod(point, P) for point in places]
    baseline = bytes(grid[x][y] for x, y in coordinates)
    literal_matches = sum(make_word(grid, coordinates, pair) == baseline for pair in combinations(outside, 2))
    unseen = set(outside)-{x for x, _ in coordinates}
    assert literal_matches == comb(len(unseen), 2)
    return literal_matches


def one(packet, record, catalogue, histogram, maps):
    plan = record['plan']
    initial = plan['points']['mixed']
    assert len(initial) == DEPTH
    form, groups = record['fit_cubics'][0]
    menu_ids = {j for _, menu in groups for j in menu}
    assert 0 in menu_ids
    affine_mask = sum(1 << i for i in menu_ids)
    raw = tuple(packet['labels'])
    cells = tuple(map(tuple, packet['cells']))
    variants = tuple(repair_sequences(cells))
    genuine = variants.index(FIT)
    assert all(r not in (0, genuine) for r, _ in groups)
    grid = make_table('linear_sum', packet['axes'], None, P)
    assert all(literal(form, x, y) == grid[x][y] for x in range(P) for y in range(P))
    coordinates = [divmod(point, P) for point in initial]
    normalized_probe = bytes(grid[x][y] for x, y in coordinates)
    reserve_word = bytes(grid[x][y] for x, y in RESERVE)
    cube_words = {normalized_probe.translate(maps[j]) for j in menu_ids}
    projected = explicit_projections(raw, P)
    rejected_words = set()
    fitted_count = shared_count = 0
    for pair in combinations(FIT_ROWS, 2):
        mask = projected.get(tuple(make_word(grid, FIT, pair)), 0) & ~affine_mask
        fitted_count += popcount(mask)
        probe_word = make_word(grid, coordinates, pair)
        for j in iter_bits(mask):
            word = probe_word.translate(maps[j])
            if word in cube_words:
                shared_count += 1
            else:
                rejected_words.add(word)
    prior = catalogue['mixed']['groups']['hard']
    assert fitted_count == prior['fitted_worlds'] and shared_count == prior['shared_worlds']
    separates, constraints = separation_menus(rejected_words, cube_words)
    reserves, named_sets = reserve_menus(normalized_probe, reserve_word, affine_mask, histogram)
    assert separates[FULL] and reserves[FULL] >= 8
    valid = [separates[mask] and reserves[mask] >= 8 for mask in range(FULL+1)]
    optimum = next(indices for length in range(DEPTH+1) for indices in combinations(range(DEPTH), length)
                   if valid[sum(1 << i for i in indices)])
    best_prefix = next(length for length in range(DEPTH+1) if valid[(1 << length)-1])
    selected = [initial[i] for i in optimum]
    assert literal_reserves(selected, grid, menu_ids, reserve_word, maps) == reserves[sum(1 << i for i in optimum)]
    literal_cubic = {bytes(word[i] for i in optimum) for word in cube_words}
    assert all(bytes(word[i] for i in optimum) not in literal_cubic for word in rejected_words)
    inside = {x for variant in variants for x, _ in variant}
    outside = sorted(set(range(P))-inside)
    new_rows = sorted(set(outside)-{point//P for point in selected})[:DEPTH-len(selected)]
    legal = legal_places(cells)
    added = [next(point for point in legal if point//P == row) for row in new_rows]
    augmented = selected+added
    assert len(augmented) == DEPTH and len(set(augmented)) == DEPTH
    old_blind = blind_count(initial, grid, outside)
    new_blind = blind_count(augmented, grid, outside)
    assert new_blind <= old_blind
    assert literal_reserves(augmented, grid, menu_ids, reserve_word, maps) >= 8
    return {'status': 'verified', 'minimum_subset': optimum, 'minimum_count': len(optimum),
            'minimum_prefix': best_prefix, 'feasible_subsets': sum(valid), 'fitted_hard_worlds': fitted_count,
            'full_shared_hard_worlds': shared_count, 'minimal_disagreement_constraints': constraints,
            'different_queried_name_sets': named_sets, 'added_outside_coordinates': added,
            'original_blind_pairs': old_blind, 'augmented_blind_pairs': new_blind}


def run():
    assert not (RESULTS / 'subsets.json').exists()
    start = process_time()
    frozen = BULK / 'subsets_frozen.md'
    frozen.write_bytes(NOTE.read_bytes())
    assert '### Follow-up D' in frozen.read_text()
    _, public, seal, sealed, _ = sealed_inputs()
    comparison = read_json(RESULTS / 'focus_comparison.json')
    catalogue = read_json(RESULTS / 'catalogue.json')
    assert comparison['sealed_sha256'] == seal == catalogue['source_seals']['focus']
    grades = {row['id']: row for row in comparison['tickets']}
    histogram = ChartHistogram(P)
    maps = images()
    output = {}
    for packet in public:
        name = packet['id']
        grade = grades[name]
        if grade['kind'] != 'hard':
            continue
        prior = catalogue['inputs'].get(f'focus/{name}', {})
        began = process_time()
        remaining = min(CASE_CPU, TOTAL_CPU-(began-start))
        if 'mixed' not in grade or 'mixed' not in prior or grade.get('mixed_failure'):
            result = {'status': 'unverified_input'}
        else:
            try:
                if remaining <= 0:
                    raise CpuCap()
                with cpu_cap(remaining):
                    result = one(packet, sealed['records'][name], prior, histogram, maps)
            except CpuCap:
                result = {'status': 'capped'}
        output[name] = {**result, 'cpu_seconds': process_time()-began}
    kept = [row for row in output.values() if row['status'] == 'verified']
    totals = {'statuses': Counter(row['status'] for row in output.values()),
              'subset_counts': Counter(row['minimum_count'] for row in kept),
              'prefix_counts': Counter(row['minimum_prefix'] for row in kept),
              'improvement_in_blind_pairs': sum(row['original_blind_pairs']-row['augmented_blind_pairs'] for row in kept)}
    result = {'source': pin(Path(__file__).resolve()), 'protocol': pin(frozen),
              'seal': seal, 'catalogue': pin(RESULTS / 'catalogue.json'), 'totals': totals,
              'cpu_seconds': process_time()-start, 'tickets': output}
    print('Minimum subsets SHA-256', write_json(RESULTS / 'subsets.json', result), totals, flush=True)


if __name__ == '__main__':
    run()
