"""Exhaust the fitted row-trade catalogue on both sealed twelve-probe plans."""

from collections import Counter, defaultdict
from pathlib import Path
from time import process_time

from settings384 import ARMS, BULK, CHARTS, FIT, FIT_ROWS, NOTE, PAIRS, P, RESULTS
from audit335 import explicit_projections
from focus384 import OUT as FOCUS, sealed_inputs as focused_inputs
from model import CpuCap, RowCatalogue, cpu_cap, pin, read_json, write_json
from probe335 import ChartHistogram
from replay384 import transcript_inputs
from screen import make_table
from w317_replay import literal
from w335 import iter_bits, popcount
from w352_replay import fit_rows_literal, repair_sequences

PER_INPUT_CPU = 20
TOTAL_CPU = 1200


def images():
    result = []
    for chart in CHARTS:
        symbols = bytearray(range(256))
        if chart:
            a, b = chart
            symbols[a], symbols[b] = symbols[b], symbols[a]
        result.append(bytes(symbols))
    return result


def equalities(word):
    first = {}
    return tuple(first.setdefault(z, i) for i, z in enumerate(word))


def make_word(grid, coordinates, pair):
    a, b = pair
    return bytes(grid[b if x == a else a if x == b else x][y] for x, y in coordinates)


def arm_overlap(points, form, affine_mask, row_masks, hard_masks, visible, grid, histogram, maps):
    coordinates = [divmod(point, P) for point in points]
    parent_word = bytes(literal(form, x, y) for x, y in coordinates)
    cubic_words = {parent_word.translate(maps[j]) for j in iter_bits(affine_mask)}
    expected_pattern = equalities(parent_word)
    inverse = [histogram.word_filter(raw) for raw in sorted(cubic_words)]
    forward_cache, inverse_cache = {}, {}
    overlap = []
    counters = defaultdict(Counter)
    for i, (pair, row_mask) in enumerate(zip(PAIRS, row_masks)):
        if not row_mask:
            overlap.append(0)
            continue
        word = make_word(grid, coordinates, pair)
        has_equalities = equalities(word) == expected_pattern
        cache_key = word, row_mask
        if cache_key not in forward_cache:
            forward_cache[cache_key] = sum(1 << j for j in iter_bits(row_mask)
                                           if word.translate(maps[j]) in cubic_words)
        forward = forward_cache[cache_key]
        if word not in inverse_cache:
            joined = 0
            if has_equalities:
                for check in inverse:
                    joined |= check(word)
            inverse_cache[word] = joined
        assert forward == inverse_cache[word] & row_mask
        overlap.append(forward)
        left = 'visible' if visible[i] else 'invisible'
        groups = [(left, row_mask)]
        if hard_masks[i]:
            groups.append(('hard', hard_masks[i]))
        for kind, allowed in groups:
            retained = forward & allowed
            counters[kind]['fitted_pairs'] += 1
            counters[kind]['fitted_worlds'] += popcount(allowed)
            counters[kind]['shared_pairs'] += bool(retained)
            counters[kind]['shared_worlds'] += popcount(retained)
            counters[kind]['rejected_by_equality_pairs'] += not has_equalities
            counters[kind]['extra_chart_separated_pairs'] += has_equalities and not retained
    return counters, overlap, len(cubic_words), len(forward_cache)


def one(packet, record, grade, histogram, maps):
    form, groups = record['fit_cubics'][0]
    cells = tuple(map(tuple, packet['cells']))
    labels = tuple(packet['labels'])
    grid = make_table('linear_sum', packet['axes'], None, P)
    parent = bytes(z for row in grid for z in row)
    assert all(literal(form, *divmod(i, P)) == z for i, z in enumerate(parent))
    affine_mask = sum(1 << j for j in {j for _, menu in groups for j in menu})
    direct, digest = RowCatalogue(parent, histogram).fit(cells, labels)
    _, literal_masks, literal_digest = fit_rows_literal(parent, cells, labels, P)
    assert direct == literal_masks and digest == literal_digest == record['plan']['row_repairs']
    inside = {x for variant in repair_sequences(cells) for x, _ in variant}
    visible = [bool(inside.intersection(pair)) for pair in PAIRS]
    true_repair = list(repair_sequences(cells)).index(FIT)
    fixed_coordinates_fit = any(r in (0, true_repair) for r, _ in groups)
    chart_words = explicit_projections(labels, P)
    hard = [0 if fixed_coordinates_fit or any(x not in FIT_ROWS for x in pair) else
            chart_words.get(tuple(make_word(grid, FIT, pair)), 0) & ~affine_mask for pair in PAIRS]
    assert all(h & a == h for h, a in zip(hard, direct))
    planted_pair, planted_bit = None, 0
    if grade['kind'] == 'hard':
        planted_pair = PAIRS.index(tuple(grade['pair']))
        planted_bit = 1 << CHARTS.index(tuple(grade['planted_chart']))
        assert hard[planted_pair] & planted_bit
    result = {'kind': grade['kind'], 'fixed_coordinates_fit': fixed_coordinates_fit,
              'mixed_failure': grade.get('mixed_failure')}
    for arm in ARMS:
        if arm not in grade:
            continue
        points = record['plan']['points'][arm]
        counts, mask, cube_words, profiles = arm_overlap(points, form, affine_mask, direct, hard,
                                                         visible, grid, histogram, maps)
        if planted_pair is not None:
            assert bool(mask[planted_pair] & planted_bit) == grade[arm]['accepted']
        result[arm] = {'groups': counts, 'cubic_reply_words': cube_words, 'distinct_row_mask_words': profiles}
    return result


def run():
    assert not (RESULTS / 'catalogue.json').exists()
    start = process_time()
    protocol = BULK / 'catalogue_frozen.md'
    protocol.write_bytes(NOTE.read_bytes())
    assert '### Follow-up B' in protocol.read_text()
    inputs = [('primary', transcript_inputs, RESULTS / 'comparison.json'),
              ('focus', focused_inputs, RESULTS / 'focus_comparison.json')]
    histogram = ChartHistogram(P)
    maps = images()
    receipts, source_seals = {}, {}
    for cohort, load, path in inputs:
        _, public, seal, sealed, _ = load()
        source_seals[cohort] = seal
        graded = read_json(path)
        assert graded['sealed_sha256'] == seal
        grades = {row['id']: row for row in graded['tickets']}
        for packet in public:
            name = packet['id']
            grade = grades[name]
            record = sealed['records'][name]
            if grade.get('plan_status') != 'affine_cubic' or grade['kind'] == 'alias':
                continue
            began = process_time()
            remaining = min(PER_INPUT_CPU, TOTAL_CPU-(began-start))
            try:
                if remaining <= 0:
                    raise CpuCap()
                with cpu_cap(remaining):
                    result = one(packet, record, grade, histogram, maps)
            except CpuCap:
                result = {'kind': grade['kind'], 'capped': True}
            receipts[cohort, name] = {**result, 'cpu_seconds': process_time()-began}
    aggregate = defaultdict(Counter)
    for (cohort, _), result in receipts.items():
        if result.get('capped'):
            aggregate[cohort, 'capped', result['kind']]['inputs'] += 1
            continue
        for arm in ARMS:
            if arm in result:
                for support, counts in result[arm]['groups'].items():
                    aggregate[cohort, arm, support].update(counts)
                    aggregate[cohort, arm, support]['inputs'] += 1
                    aggregate[cohort, arm, support]['all_separated_inputs'] += counts['shared_pairs'] == 0
    result = {'source': pin(Path(__file__).resolve()), 'protocol': pin(protocol),
              'source_seals': source_seals, 'cpu_seconds': process_time()-start,
              'aggregate': {'/'.join(key): value for key, value in aggregate.items()},
              'inputs': {'/'.join(key): row for key, row in receipts.items()}}
    print('Exact catalogue SHA-256', write_json(RESULTS / 'catalogue.json', result), result['aggregate'])


if __name__ == '__main__':
    run()
