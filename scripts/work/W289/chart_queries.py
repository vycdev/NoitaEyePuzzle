"""Prove the remaining chart and forecast query burden on fixed legal packets."""

from collections import Counter
from itertools import combinations
from time import process_time

from protocol import BULK, DOSES, FIT, HELD, P, RESULTS, charts, positions, read_json, relabel, write_json

TABOO = set(FIT + HELD)


def label_map(swap, z):
    if not swap:
        return z
    a, b = swap
    return b if z == a else a if z == b else z


def schedule(table, names, needed, complete):
    unseen = list(sorted(names))
    target = list(sorted(needed))
    choose = unseen if complete else target
    selected = choose[:max(0, min(len(choose), len(unseen) - 1))]
    queries = []
    for z in selected:
        cell = next((x, y) for x in range(P) for y in range(P) if table[x][y] == z and (x, y) not in TABOO)
        queries.append((z, cell))
    return queries


def response_tree(menu, queries, held, complete):
    """Enumerate all reply branches, stopping at first exact physical prediction."""
    stops = {}

    def visit(remaining, i):
        if complete:
            resolved = len(remaining) == 1
        else:
            resolved = len({relabel(held, swap) for swap in remaining}) == 1
        if resolved:
            for swap in remaining:
                assert swap not in stops
                stops[swap] = i
            return
        assert i < len(queries)
        parts = {}
        z, _ = queries[i]
        for swap in remaining:
            parts.setdefault(label_map(swap, z), []).append(swap)
        for group in parts.values():
            visit(group, i + 1)

    visit(menu, 0)
    assert len(stops) == len(menu)
    return stops


def examine(case, disclosed, truth, dose):
    cells = FIT[:9 * dose]
    assert len(case['survivors']) == 1
    entry = case['survivors'][0]
    table = entry['table']
    held = tuple(entry['normalized_forecast'])
    assert held == positions(table, HELD)
    menu = tuple(charts(P)[i] for i, _ in entry['chart_forecasts'])
    true = tuple(truth['swap'])
    assert true in menu
    normalized = positions(table, cells)
    reported = tuple(disclosed['labels'][:9 * dose])
    unseen = set(range(P)) - set(normalized)
    demanded = set(held) & unseen
    if reported == normalized:
        expect = {(), *combinations(sorted(unseen), 2)}
    else:
        changes = [(a, b) for a, b in zip(normalized, reported) if a != b]
        a, b = changes[0]
        expect = {tuple(sorted((a, b)))}
    assert set(menu) == expect
    if len(menu) == 1:
        steps = ([], [])
        lower = (0, 0)
    else:
        steps = (schedule(table, unseen, demanded, False), schedule(table, unseen, demanded, True))
        lower = (min(len(demanded), len(unseen) - 1), len(unseen) - 1)
    physical = response_tree(menu, steps[0], held, False)
    chart = response_tree(menu, steps[1], held, True)
    assert (max(physical.values()), max(chart.values())) == lower
    traces = []
    for task, stops in zip(steps, (physical, chart)):
        actual = []
        for expected, cell in task[:stops[true]]:
            assert expected == table[cell[0]][cell[1]]
            raw = label_map(true, expected)
            actual.append((cell, raw))
        traces.append(actual)
    return {'charts': len(menu), 'unused_names': len(unseen), 'required_unused_names': len(demanded),
            'forecast_worst': lower[0], 'chart_worst': lower[1],
            'actual_forecast_queries': physical[true], 'actual_chart_queries': chart[true],
            'trace': traces, 'branches_verified': len(menu) * 2}


def main():
    start = process_time()
    main = read_json(RESULTS / 'main.json')
    digests = {item['path'].split('/')[-1]: item['sha256'] for item in main['pins']}
    fitted = read_json(BULK / 'fitted.json', digests['fitted.json'])
    sealed = read_json(BULK / 'sealed.json', digests['sealed.json'])
    answers = read_json(BULK / 'answers.json', digests['answers.json'])
    receipt = {dose: [] for dose in DOSES}
    for ticket, reported in zip(fitted['tickets'][:24], sealed['tickets'][:24]):
        plant = ticket[0]
        for dose in DOSES:
            record = examine(reported['cases'][plant['id']][str(dose)], plant, answers[plant['id']], dose)
            receipt[dose].append({'id': plant['id'], **record})
    summary = {}
    for dose, cases in receipt.items():
        ambiguous = [entry for entry in cases if entry['charts'] > 1]
        summary[dose] = {'ambiguous_cases': len(ambiguous), 'tested_branches': sum(e['branches_verified'] for e in cases),
                         'forecast_worst_range': [min(e['forecast_worst'] for e in ambiguous),
                                                  max(e['forecast_worst'] for e in ambiguous)],
                         'chart_worst_range': [min(e['chart_worst'] for e in ambiguous),
                                               max(e['chart_worst'] for e in ambiguous)],
                         'actual_forecast_queries': Counter(e['actual_forecast_queries'] for e in ambiguous),
                         'actual_chart_queries': Counter(e['actual_chart_queries'] for e in ambiguous)}
    report = {'doses': summary, 'cases': receipt, 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'chart_queries.json', report)
    print(f'chart queries {digest}  {summary}')


if __name__ == '__main__':
    main()
