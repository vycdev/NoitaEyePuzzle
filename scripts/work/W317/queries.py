"""Optimize certified raw-forecast queries after a unique table fit."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from time import process_time

from common import BULK, FIT, HELD, P, RESULTS, charts, label_domains, pin, read_json, write_json
from w317_replay import rename
from w317_reveal import table_grid

DISJOINT = tuple(cell for cell in HELD if cell not in FIT)
GOALS = {'8_of_12': (HELD, 8), '12_of_12': (HELD, 12),
         '8_of_9': (DISJOINT, 8), '9_of_9': (DISJOINT, 9)}
TINY_TARGET = (0, 0, 1, 2, 2, 3)


def fixed_graph(menu, weights, goal, p):
    adjacency = [set() for _ in range(p)]
    for edge in menu:
        if edge:
            a, b = edge
            adjacency[a].add(b)
            adjacency[b].add(a)
    wanted = tuple(sorted(weights, key=lambda z: (-weights[z], z)))
    best = None
    for width in range(len(wanted)+1):
        for free in combinations(wanted, width):
            remaining = set(free)
            required = set().union(*(adjacency[z] for z in free))
            if required & remaining:
                continue
            fixed_weight = sum(weights[z] for z in wanted if z in required or z in remaining)
            if fixed_weight < goal:
                for z in wanted:
                    if z not in required and z not in remaining:
                        required.add(z)
                        fixed_weight += weights[z]
                        if fixed_weight >= goal:
                            break
            plan = tuple(sorted(required))
            if best is None or (len(plan), plan) < (len(best), best):
                best = plan
    return best


def edge_graph(menu, weights, goal, p):
    incidence = [0] * p
    for j, edge in enumerate(menu):
        for z in edge:
            incidence[z] |= 1 << j

    @lru_cache(maxsize=None)
    def best(edges):
        if not edges or edges & (edges-1) == 0:
            return ()
        if sum(n for z, n in weights.items() if not incidence[z] & edges) >= goal:
            return ()
        candidates = [(z, *best(edges & ~touching)) for z, touching in enumerate(incidence) if touching & edges]
        return min(candidates, key=lambda seq: (len(seq), seq))

    return best((1 << len(menu)) - 1)


def optimum(menu, target, goal, p):
    weights = Counter(target)
    return fixed_graph(menu, weights, goal, p) if () in menu else edge_graph(menu, weights, goal, p)


def clear_count(menu, held):
    return sum(len({rename(swap, z) for swap in menu}) == 1 for z in held)


def branch_replay(menu, query, held, goal):
    result = {}

    def visit(remaining, i):
        if clear_count(remaining, held) >= goal:
            for swap in remaining:
                assert swap not in result
                result[swap] = i
            return
        assert i < len(query)
        parts = defaultdict(list)
        for swap in remaining:
            parts[rename(swap, query[i])].append(swap)
        for branch in parts.values():
            visit(branch, i + 1)

    visit(menu, 0)
    assert len(result) == len(menu) and max(result.values()) == len(query)
    return result


@lru_cache(maxsize=None)
def exact_tiny(menu, threshold):
    if clear_count(menu, TINY_TARGET) >= threshold:
        return 0
    best = float('inf')
    for z in range(5):
        parts = defaultdict(list)
        for chart in menu:
            parts[rename(chart, z)].append(chart)
        if len(parts) < 2:
            continue
        best = min(best, 1 + max(exact_tiny(tuple(branch), threshold) for branch in parts.values()))
    return best


def tiny_exhaust():
    start = process_time()
    catalogue = charts(5)
    options = 0
    for count in range(1, len(catalogue)+1):
        for menu in combinations(catalogue, count):
            for threshold in range(1, len(TINY_TARGET)+1):
                planned = optimum(menu, TINY_TARGET, threshold, 5)
                assert len(planned) == exact_tiny(menu, threshold)
                branch_replay(menu, planned, TINY_TARGET, threshold)
                options += 1
    assert options == ((1 << len(catalogue))-1)*len(TINY_TARGET)
    return {'menu_count': (1 << len(catalogue))-1, 'positive_thresholds': len(TINY_TARGET),
            'checked_optima': options, 'cpu_seconds': round(process_time() - start, 6)}


def schedule(table, names, avoid):
    first = {}
    needed = set(names)
    for x, row in enumerate(table):
        for y, z in enumerate(row):
            if z in needed and (x, y) not in avoid:
                first[z] = (x, y)
                needed.remove(z)
                if not needed:
                    return [first[z] for z in names]
    assert not names
    return []


def make_plans():
    start = process_time()
    commitment = read_json(BULK / 'input_commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    sealed = read_json(BULK / 'fit_sealed.json')
    assert sealed['input_sha256'] == commitment['input_sha256']
    assert public['answers_sha256'] == sealed['answers_sha256']
    plans = {}
    checks = tiny_exhaust()
    for packet in public['packets']:
        name = packet['id']
        fitted = sealed['packets'][name]
        if len(fitted.get('tables', ())) != 1:
            continue
        form, repairs = fitted['tables'][0]
        table = table_grid(form)
        menu = tuple(charts(P)[i] for i in sorted(set().union(*(ids for _, ids in repairs))))
        avoid = set(FIT) | set(HELD) | set(map(tuple, packet['cells']))
        choices = {}
        for goal_name, (points, threshold) in GOALS.items():
            wanted = tuple(table[x][y] for x, y in points)
            plan = optimum(menu, wanted, threshold, P)
            replies = branch_replay(menu, plan, wanted, threshold)
            cells = schedule(table, plan, avoid)
            assert all(table[x][y] == z for (x, y), z in zip(cells, plan))
            choices[goal_name] = {'entered_singletons': clear_count(menu, wanted), 'minimum': len(plan),
                                  'sequence': list(zip(plan, cells)), 'branches': len(replies)}
        plans[name] = {'form': form, 'charts': menu, 'goals': choices}
    result = {'input_sha256': commitment['input_sha256'], 'answers_sha256': sealed['answers_sha256'],
              'fit_pin': pin(BULK / 'fit_sealed.json'), 'plans': plans, 'tiny': checks,
              'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(BULK / 'query_plan_sealed.json', result)
    print(f'{len(plans)} query plans sealed {digest}, {checks["checked_optima"]} tiny optima')


def score_plans():
    start = process_time()
    pin_plan = pin(BULK / 'query_plan_sealed.json')
    planned = read_json(BULK / 'query_plan_sealed.json', pin_plan['sha256'])
    read_json(BULK / 'fit_sealed.json', planned['fit_pin']['sha256'])
    truth = read_json(BULK / 'answers.json', planned['answers_sha256'])
    counts = defaultdict(Counter)
    receipt = {}
    for packet, entry in planned['plans'].items():
        answer = truth[packet]
        arm = answer['arm']
        grid = table_grid(entry['form'])
        plant = answer['table']
        true_chart = tuple(answer['swap'])
        menu = tuple(map(tuple, entry['charts']))
        details = {}
        for name, (points, threshold) in GOALS.items():
            goal = entry['goals'][name]
            actual = tuple(rename(true_chart, plant[x][y]) for x, y in points)
            forecast = tuple(grid[x][y] for x, y in points)
            remaining = list(menu)
            trace = []
            for expected, (x, y) in goal['sequence']:
                if clear_count(remaining, forecast) >= threshold:
                    break
                assert grid[x][y] == expected
                z = rename(true_chart, plant[x][y])
                trace.append(((x, y), z))
                remaining = [swap for swap in remaining if rename(swap, expected) == z]
                if not remaining:
                    break
            possible = label_domains((tuple(rename(swap, z) for z in forecast) for swap in remaining), len(points))
            correct = sum(domain == [z] for domain, z in zip(possible, actual))
            wrong = sum(len(domain) == 1 and domain != [z] for domain, z in zip(possible, actual))
            if remaining:
                assert clear_count(remaining, forecast) >= threshold
            assert arm == 'trade' or (true_chart in remaining and correct >= threshold and not wrong)
            status = counts[arm, name]
            status['packets'] += 1
            status['rejected_by_probes'] += not remaining
            status['wrong_singletons'] += wrong
            status['all_actual_in_domains_with_survivor'] += bool(remaining) and all(z in d for z, d in zip(actual, possible))
            status[f'planned_{goal["minimum"]}'] += 1
            status[f'observed_{len(trace)}'] += 1
            details[name] = {'planned': goal['minimum'], 'branch_checks': goal['branches'], 'trace': trace,
                             'charts_left': len(remaining), 'correct_singletons': correct, 'wrong_singletons': wrong}
        receipt[packet] = {'arm': arm, 'goals': details}
    data = {'pin': pin_plan, 'tiny': planned['tiny'], 'plan_cpu_seconds': planned['cpu_seconds'],
            'replay_cpu_seconds': round(process_time() - start, 6),
            'summary': {f'{a}_{g}': v for (a, g), v in sorted(counts.items())}, 'packets': receipt}
    digest = write_json(RESULTS / 'queries.json', data)
    print(f'{digest} verified {len(receipt)} packet plans')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('plan', 'reveal'))
    args = parser.parse_args()
    make_plans() if args.stage == 'plan' else score_plans()
