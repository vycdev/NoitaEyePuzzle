"""Explicitly enumerate each joint chart and coordinate correction."""

from collections import Counter, defaultdict
from functools import lru_cache
from time import process_time

from common import BULK, CPU_CAP, DIRECTIONS, HELD, P, CpuCap, charts, cpu_cap, label_domains, read_json, relabel, repair_cells, write_json
from algebra import evaluate_table
from hyperbola import lagrange_replay, read_restriction
from protocol import projections


@lru_cache(maxsize=None)
def interpolation_checks(curve):
    basis = curve[:7]
    dependencies = []
    for k, t in curve[7:]:
        coefficients = []
        for j, b in basis:
            numerator = denominator = 1
            for _, c in basis:
                if c != b:
                    numerator = numerator * (t - c) % P
                    denominator = denominator * (b - c) % P
            coefficients.append((j, numerator * pow(denominator, -1, P) * b**3 % P))
        dependencies.append((k, pow(t, 3, P), coefficients))
    return dependencies


def pack(form_repairs, held):
    predictions = set()
    rows = []
    for form, repair_groups in sorted(form_repairs.items()):
        held_values = tuple(evaluate_table(form, x, y, P) for x, y in held)
        chart_ids = set().union(*repair_groups.values())
        predictions.update(relabel(held_values, charts(P)[index]) for index in chart_ids)
        rows.append((form, [(repair, sorted(indices)) for repair, indices in sorted(repair_groups.items())]))
    return rows, label_domains(predictions, len(held))


def solve_packet(cells, labels, held, directions=DIRECTIONS):
    projected = projections(labels, P)
    grouped = defaultdict(list)
    for repair in range(1 + len(directions)*len(cells)):
        points = repair_cells(cells, repair, P, directions)
        seen = set()
        curve = []
        for i, (x, y) in enumerate(points):
            if x*y % P == 1 and x not in seen:
                curve.append((i, x))
                seen.add(x)
        assert len(curve) >= len(cells) - 2
        grouped[tuple(curve)].append((repair, points))
    forms = defaultdict(lambda: defaultdict(set))
    counts = Counter()
    legal_restrictions = set()
    for curve, variants in grouped.items():
        parity = interpolation_checks(curve)
        for word, indices in projected.items():
            n_hypotheses = len(indices) * len(variants)
            if any((word[k]*power - sum(word[j]*factor for j, factor in terms)) % P
                   for k, power, terms in parity):
                counts['curve_contradiction'] += n_hypotheses
                continue
            restriction = lagrange_replay([(t, word[i]) for i, t in curve[:7]])
            form = read_restriction(restriction)
            if form is None:
                counts['no_legal_continuation'] += n_hypotheses
                continue
            legal_restrictions.add(form)
            for repair, points in variants:
                if all(evaluate_table(form, x, y, P) == z for (x, y), z in zip(points, word)):
                    forms[form][repair].update(indices)
                    counts['accepted'] += len(indices)
                else:
                    counts['literal_contradiction'] += len(indices)
    assert sum(counts.values()) == (1 + len(directions)*len(cells)) * len(charts(P))
    assert counts['accepted'] == sum(len(indices) for groups in forms.values() for indices in groups.values())
    tables, forecasts = pack(forms, held)
    return {'tables': tables, 'forecasts': forecasts, 'counts': counts,
            'distinct_restriction_candidates': len(legal_restrictions), 'curve_layouts': len(grouped),
            'projected_words': len(projected)}


def run(public, solver):
    assert public['field'] == P and tuple(map(tuple, public['held'])) == HELD
    result = {}
    for packet in public['packets']:
        start = process_time()
        try:
            with cpu_cap(CPU_CAP):
                details = solver(tuple(map(tuple, packet['cells'])), tuple(packet['labels']), HELD)
        except CpuCap:
            details = {'capped': True}
        result[packet['id']] = {**details, 'cpu_seconds': round(process_time() - start, 6)}
    return result


def main():
    commitment = read_json(BULK / 'input_commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    report = {'input_sha256': commitment['input_sha256'], 'answers_sha256': public['answers_sha256'],
              'packets': run(public, solve_packet)}
    digest = write_json(BULK / 'fit_sealed.json', report)
    print(f'fit sealed {digest}, {len(report["packets"])} packets')


if __name__ == '__main__':
    main()
