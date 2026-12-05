"""Enroll two-contact affine confounders and publish opaque synthetic tickets."""

from collections import Counter
from itertools import combinations
from random import Random
from time import process_time

from settings384 import (BULK, CHARTS, DIRECTIONS, FIT, FIT_ROWS, GROUPS, LAWS, NOTE, P,
                         PROPOSALS, RESERVE, RESULTS, SEED, UNIFORM_PROPOSALS, sources)
from common import shifted
from geometry import affine_reader, possible_report_points, traded_row
from model import pin, read_json, repair_cells, write_json
from probe335 import ChartHistogram
from w317_replay import rename
from w352_replay import independent_grid, permitted


def affine_check(points, words):
    """Solve affine coefficients from one noncollinear triple for each chart word."""
    for i, j, k in combinations(range(len(points)), 3):
        x, y = points[i]
        dx1, dy1 = (points[j][0]-x), (points[j][1]-y)
        dx2, dy2 = (points[k][0]-x), (points[k][1]-y)
        determinant = (dx1*dy2 - dx2*dy1) % P
        if determinant:
            break
    else:
        raise AssertionError('The F83 repair stencil must contain a noncollinear triple')
    reciprocal = pow(determinant, -1, P)
    for word in words:
        dz1, dz2 = word[j]-word[i], word[k]-word[i]
        a = (dz1*dy2-dz2*dy1)*reciprocal % P
        b = (dx1*dz2-dx2*dz1)*reciprocal % P
        if a and b and all((a*(u-x)+b*(v-y)+word[i]) % P == z
                           for (u, v), z in zip(points, word)):
            return True
    return False


def proposal(rng, index, shift, histogram):
    axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
    chart = tuple(sorted(rng.sample(range(P), 2)))
    site = rng.randrange(len(FIT))
    cells = FIT[:site] + (shifted(FIT[site], DIRECTIONS[shift], P),) + FIT[site+1:]
    true_repair = 1+4*site+(shift ^ 1)
    if index <= UNIFORM_PROPOSALS:
        pair = tuple(sorted(rng.sample(FIT_ROWS, 2)))
    else:
        x, _ = FIT[site]
        other = rng.choice([r for r in FIT_ROWS if r != x])
        pair = tuple(sorted((x, other)))
        sx, sy = DIRECTIONS[shift]
        dx, dy = rng.choice([(dx, dy) for dx, dy in DIRECTIONS if sy+dy])
        (a, b), (_, d), output = axes
        c = a*(other-x-sx-dx)*pow((sy+dy) % P, -1, P) % P
        if not c:
            return 'zero_constructed_scale', None
        axes = (a, b), (c, d), output

    parent = affine_reader(axes)
    uncharted = tuple(parent(traded_row(x, pair), y) for x, y in FIT)
    assert sum(value != parent(*cell) for cell, value in zip(FIT, uncharted)) == 2
    raw = tuple(rename(chart, z) for z in uncharted)
    variants = [repair_cells(cells, r, P) for r in range(1+len(DIRECTIONS)*len(cells))]
    assert variants[true_repair] == FIT
    compatible = histogram.word_filter(raw)
    masks = tuple(compatible(tuple(parent(*point) for point in variant)) for variant in variants)
    if not any(masks):
        return 'no_joint_parent', None
    truth_bit = 1 << histogram.indices[chart]
    if any(mask & truth_bit for mask in masks):
        return 'parent_with_fixed_chart', None
    if masks[true_repair]:
        return 'parent_with_true_repair', None
    if masks[0]:
        return 'parent_without_report_repair', None
    if any(affine_check(points, (uncharted,)) for points in variants):
        return 'other_affine_with_fixed_chart', None
    inverse_words = {tuple(rename(candidate, z) for z in raw) for candidate in CHARTS}
    if affine_check(FIT, inverse_words):
        return 'other_affine_with_true_repair', None
    if affine_check(cells, inverse_words):
        return 'other_affine_without_report_repair', None
    witness = [(r, mask.bit_length()-1) for r, mask in enumerate(masks) if mask]
    record = (axes, cells, chart, true_repair, pair, witness)
    return 'enrolled', record


def generate():
    start = process_time()
    assert not (BULK / 'commitment.json').exists()
    preflight = pin(RESULTS / 'f5_preflight.json')
    assert read_json(RESULTS / 'f5_preflight.json')['fit_packets'] == 1625
    source_pins = sources()
    frozen = BULK / 'protocol_frozen.md'
    frozen.write_bytes(NOTE.read_bytes())
    rng = Random(SEED)
    histogram = ChartHistogram(P)
    entries, enrollment = [], []
    for group in range(GROUPS):
        counts = Counter()
        for index in range(1, PROPOSALS+1):
            reason, candidate = proposal(rng, index, group % len(DIRECTIONS), histogram)
            counts[reason] += 1
            if candidate:
                break
        enrollment.append({'group': group, 'attempts': index, 'outcomes': counts,
                           'type': ('uniform' if index <= UNIFORM_PROPOSALS else 'constructed') if candidate else None})
        if not candidate:
            continue
        axes, cells, chart, repair, row_pair, witness = candidate
        possible_rows = {x for x, _ in possible_report_points(cells)}
        invisible_pair = rng.choice(list(combinations(sorted(set(range(P))-possible_rows), 2)))
        for kind, law, pair in (('hard', 'linear_sum', row_pair), ('strict', LAWS[group//8], None),
                                ('invisible', 'linear_sum', invisible_pair)):
            grid = independent_grid(axes, law, pair)
            charted = bytes(rename(chart, z) for row in grid for z in row)
            public = {'axes': axes, 'cells': cells, 'labels': [charted[x*P+y] for x, y in FIT]}
            secret = {'group': group, 'kind': kind, 'law': law, 'pair': pair, 'chart': chart, 'repair': repair,
                      'reserve': [charted[x*P+y] for x, y in RESERVE],
                      'witness': witness if kind == 'hard' else None}
            eligible = set(permitted(cells))
            oracle = bytes(z if cell in eligible else 255 for cell, z in enumerate(charted))
            entries.append((public, secret, oracle.hex()))
    rng.shuffle(entries)
    packets, truth, oracle = [], {}, {}
    for index, (public, secret, image) in enumerate(entries, 1):
        name = f'w384-{index:02d}'
        packets.append({'id': name, **public})
        truth[name], oracle[name] = secret, image
    commitment = {'seed': SEED, 'groups_target': GROUPS, 'groups_enrolled': len(entries)//3,
                  'enrollment_sha256': write_json(BULK / 'enrollment.json', enrollment),
                  'input_sha256': write_json(BULK / 'input.json', packets),
                  'answers_sha256': write_json(BULK / 'answers.json', truth),
                  'oracle_sha256': write_json(BULK / 'oracle.json', oracle),
                  'sources': source_pins, 'protocol': pin(frozen), 'preflight': preflight,
                  'generation_cpu_seconds': process_time()-start}
    digest = write_json(BULK / 'commitment.json', commitment)
    print(f'Committed {len(entries)} opaque tickets, SHA-256 {digest}', flush=True)


if __name__ == '__main__':
    generate()
