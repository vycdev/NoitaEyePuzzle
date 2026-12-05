"""Certify exact invisible-pair counts, optimal contact, and full column degrees."""

from hashlib import sha256
from itertools import combinations
from math import comb
from time import process_time

from model import (ARMS, BULK, DIRECTIONS, FIT, P, RESERVE, RESULTS, CpuCap, cpu_cap,
                   read_json, write_json)
from w317_replay import rename


def possible_report_points(cells):
    neighborhoods = [{(x, y)} | {((x+dx) % P, (y+dy) % P) for dx, dy in DIRECTIONS}
                     for x, y in cells]
    return set.union(*neighborhoods)


def affine_reader(axes):
    (a, b), (c, d), (e, f) = axes
    slope_x, slope_y, offset = e*a % P, e*c % P, (e*(b+d)+f) % P
    return lambda x, y: (slope_x*x+slope_y*y+offset) % P


def traded_row(x, pair):
    a, b = pair
    return b if x == a else a if x == b else x


def report_path(parent, swap, pool, probes, fit_points, ceiling_schedule):
    read = lambda x, y: rename(swap, parent(x, y))
    expected_support = set(pool)
    touch = {x for x, _ in probes} & expected_support
    n = len(pool)
    closed = comb(n-len(touch), 2)
    raw_parent_fit = tuple(read(x, y) for x, y in fit_points)
    raw_parent_path = tuple(read(x, y) for x, y in probes)
    actual = 0
    depth_histogram = {}
    witness = None
    for pair in combinations(pool, 2):
        alt = lambda x, y: read(traded_row(x, pair), y)
        assert tuple(alt(x, y) for x, y in fit_points) == raw_parent_fit
        seen = next((i for i, (x, y) in enumerate(probes, 1)
                     if alt(x, y) != raw_parent_path[i-1]), None)
        first_touch = next((i for i, (x, _) in enumerate(probes, 1) if x in pair), None)
        assert first_touch == seen
        assert len({alt(x, y) for x, y in ceiling_schedule}) > 1
        depth_histogram[str(seen)] = depth_histogram.get(str(seen), 0)+1
        if seen is None:
            actual += 1
            if witness is None:
                witness = {
                    'rows': pair, 'raw_probe_word': raw_parent_path,
                    'parent_sha256': sha256(bytes(read(x, y) for x in range(P) for y in range(P))).hexdigest(),
                    'trade_sha256': sha256(bytes(alt(x, y) for x in range(P) for y in range(P))).hexdigest(),
                }
    assert closed == actual
    return {'distinct_outside_rows': len(touch), 'indistinguishable': actual,
            'possible_first_contacts': depth_histogram, 'witness': witness}


def degree_via_differences(column):
    degree = 0
    for order in range(1, len(column)):
        column = [(y-x) % P for x, y in zip(column, column[1:])]
        if not any(column):
            return degree
        degree = order
    return degree


def main():
    time_start = process_time()
    commitment = read_json(BULK / 'commitment.json')
    public = {row['id']: row for row in read_json(BULK / 'input.json', commitment['input_sha256'])}
    answers = read_json(BULK / 'answers.json', commitment['answers_sha256'])
    comparison = read_json(RESULTS / 'comparison.json')
    assert comparison['commitment'] == commitment
    judged = {row['id']: row for row in comparison['packets']}
    degrees = {}
    groups = {}
    try:
        with cpu_cap(150):
            for name, answer in answers.items():
                pair = answer['row_pair']
                if pair:
                    affine = affine_reader(public[name]['axes'])
                    derived = [degree_via_differences([affine(traded_row(x, pair), y)
                                                      for x in range(P)]) for y in range(P)]
                    assert set(derived) == {P-2}
                    degrees[name] = len(derived)
            for group, comparison_pair in comparison['paired_paths'].items():
                name = comparison_pair['affine']
                ticket = public[name]
                parent = affine_reader(ticket['axes'])
                swap = tuple(answers[name]['swap'])
                possible = possible_report_points(ticket['cells'])
                assert set(FIT) <= possible
                assert {x for x, _ in RESERVE} <= {x for x, _ in FIT}
                fit_points = sorted(possible | set(RESERVE))
                outside = sorted(set(range(P)) - {x for x, _ in possible})
                n = len(outside)
                ceiling_schedule = [(x, next(y for y in range(P) if parent(x, y) == 0)) for x in outside[:-1]]
                assert not set(ceiling_schedule).intersection(fit_points)
                bound = comb(n-12, 2)
                assert sum(all(parent(traded_row(x, pair), y) == 0 for x, y in ceiling_schedule[:12])
                           for pair in combinations(outside, 2)) == bound
                data = {'outside_rows': n, 'invisible_pairs': comb(n, 2), 'minimum_remaining_at_12': bound,
                        'minimum_probes_for_guarantee': n-1, 'optimal_row_contact_schedule': ceiling_schedule}
                for arm in ARMS:
                    if arm not in judged[name]:
                        continue
                    probes = [divmod(point, P) for point, _ in judged[name][arm]['probes']]
                    result = report_path(parent, swap, outside, probes, fit_points, ceiling_schedule)
                    assert result['indistinguishable'] >= bound
                    data[arm] = result
                groups[group] = data
    except CpuCap:
        capped = True
    else:
        capped = False
    result = {'capped': capped, 'degree_checks': degrees, 'column_count': sum(degrees.values()),
              'groups': groups, 'cpu_seconds': process_time()-time_start}
    print('Geometry receipt', write_json(RESULTS / 'geometry.json', result), result['cpu_seconds'])


if __name__ == '__main__':
    main()
