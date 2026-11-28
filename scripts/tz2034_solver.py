"""Exact step 2030 objectives, including independent null-window charts."""

from collections import Counter
from time import process_time

from ortools.sat.python import cp_model

from sc2029_model import Encoding, violations
from tr2030_model import crossing, difference_vars, glyph_pair, supports, window_pairs
from tz2034_runtime import remaining

STATS = ('A', 'C', 'cut', 'connected', 'largest', 'singletons')
CAP = 120
SMALL_SIDE = 10


def groups(nodes, neighbors):
    unseen = set(nodes)
    found = []
    while unseen:
        first = min(unseen)
        unseen.remove(first)
        group, frontier = {first}, [first]
        while frontier:
            more = neighbors[frontier.pop()] & unseen
            unseen -= more
            group |= more
            frontier.extend(sorted(more))
        found.append(group)
    return sorted(found, key=lambda group: (-len(group), sorted(group)))


def links(labels, edges):
    neighbors = {a: set() for a in labels}
    for a, b in edges:
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    return neighbors


class SheetGraph:
    def __init__(self, bodies, windows, charts=None):
        self.bodies = bodies
        self.windows = window_pairs(windows)
        self.locations = supports(self.windows)
        if charts is None:
            self.pairs = {pair: glyph_pair(bodies, pair) for pair in self.locations}
        else:
            assert list(map(len, self.windows)) == list(map(len, charts))
            # Shared coordinates count once under the original support rule.
            self.pairs = {pair: tuple(sorted(charts[w][offset]))
                          for pair, ((w, offset), *_) in self.locations.items()}
        self.labels = sorted({g for row in bodies for g in row})
        self.weights = Counter(edge for edge in self.pairs.values() if edge[0] != edge[1])
        self.neighbors = links(self.labels, self.weights)
        self.groups = groups(self.labels, self.neighbors)

    def cost(self, selected, mode):
        bad = [pair for pair, edge in self.pairs.items() if crossing(selected, edge)]
        if mode == 'A':
            return len(bad)
        return len({w for pair in bad for w, _ in self.locations[pair]})


def exact(value):
    return dict(status='EXACT', value=value)


class SheetBudget:
    def __init__(self):
        self.start = process_time()

    def solve(self, model):
        time_left = min(CAP - (process_time() - self.start), remaining())
        if time_left <= 0:
            return None, dict(status='CAPPED', reason='sheet CPU budget spent')
        solver = cp_model.CpSolver()
        solver.parameters.num_workers = 1
        solver.parameters.random_seed = 2030
        solver.parameters.max_time_in_seconds = time_left
        state = solver.solve(model)
        if state == cp_model.INFEASIBLE:
            return None, dict(status='INFEASIBLE')
        if state == cp_model.MODEL_INVALID:
            raise ValueError(solver.response_stats())
        if state != cp_model.OPTIMAL:
            return None, dict(status='CAPPED', cp_status=solver.status_name(state),
                              bound=solver.best_objective_bound,
                              incumbent=solver.objective_value if state == cp_model.FEASIBLE else None)
        assert solver.objective_value == solver.best_objective_bound
        return solver, exact(int(solver.objective_value))

    def used(self):
        return round(process_time() - self.start, 6)


def repair(graph, mode, budget):
    encoding = Encoding(graph.bodies, (), 20, True)
    model = encoding.model
    different = difference_vars(model, encoding.glyphs, graph.weights)
    if mode == 'A':
        cost = sum(graph.weights[edge] * var for edge, var in different.items())
    else:
        drops = [model.new_bool_var(f'drop[{w}]') for w in range(len(graph.windows))]
        for w, window in enumerate(graph.windows):
            edges = {graph.pairs[tuple(sorted(pair))] for pair in window}
            for edge in sorted(edges & different.keys()):
                model.add_implication(different[edge], drops[w])
        cost = sum(drops)
    model.minimize(cost)
    solver, result = budget.solve(model)
    if solver is not None:
        selected = set(encoding.projection(solver))
        assert not violations(graph.bodies, (), selected, 20, True)
        assert graph.cost(selected, mode) == result['value']
        result['class_glyphs'] = sorted(selected)
    elif result['status'] == 'INFEASIBLE':
        result['reason'] = 'no feasible class even with all ties released'
    return result


def cut(graph, budget, connected=False, floor=0):
    largest = graph.groups[0]
    if len(largest) < 2 * SMALL_SIDE:
        return dict(status='NO_ELIGIBLE_COMPONENT')
    weights = {edge: n for edge, n in graph.weights.items() if edge[0] in largest}
    model = cp_model.CpModel()
    side = {g: model.new_bool_var(f'side[{g}]') for g in sorted(largest)}
    model.add_linear_constraint(sum(side.values()), SMALL_SIDE, len(largest) // 2)
    different = difference_vars(model, side, weights)
    cost = sum(weights[edge] * var for edge, var in different.items())
    model.add(cost >= floor)
    model.minimize(cost)
    assignments = (side, {g: ~x for g, x in side.items()})

    def exclude_fragment(assignment, fragment):
        boundary = set().union(*(graph.neighbors[g] for g in fragment)) - fragment
        guarded = [assignment[g] for g in sorted(fragment)] + [~assignment[g] for g in sorted(boundary)]
        if len(fragment) < SMALL_SIDE:
            model.add_bool_or([~lit for lit in guarded])
        else:
            outside = largest - fragment - boundary
            model.add_bool_and([~assignment[g] for g in sorted(outside)]).only_enforce_if(guarded)

    if connected:
        small_fragments = [{g} for g in sorted(largest)] + [set(edge) for edge in sorted(weights)]
        for assignment in assignments:
            for fragment in small_fragments:
                exclude_fragment(assignment, fragment)
    while True:
        solver, result = budget.solve(model)
        if solver is None:
            return result
        selected = {g for g, var in side.items() if solver.value(var)}
        assert sum(n for edge, n in weights.items() if crossing(selected, edge)) == result['value']
        split = (groups(selected, graph.neighbors), groups(largest - selected, graph.neighbors))
        if not connected or all(len(group) == 1 for group in split):
            return result | dict(sides=[len(selected), len(largest - selected)],
                                 left=sorted(selected))
        if result['value'] > floor:
            floor = result['value']
            model.add(cost >= floor)
        for assignment, fragments in zip(assignments, split, strict=True):
            if len(fragments) > 1:
                for fragment in fragments:
                    exclude_fragment(assignment, fragment)


def measure(sheet, windows):
    budget = SheetBudget()
    graph = SheetGraph(sheet['ciphertext'], windows, sheet['null_charts'])
    component_sizes = list(map(len, graph.groups))
    outcomes = dict(largest=exact(component_sizes[0]), singletons=exact(component_sizes.count(1)))
    durations = {}
    # Two direct graph measures, two exact repair objectives, then connectivity.
    for name in ('cut', 'A', 'C', 'connected'):
        previous = budget.used()
        if name in ('A', 'C'):
            outcomes[name] = repair(graph, name, budget)
        else:
            outcomes[name] = cut(graph, budget, connected=name == 'connected',
                                 floor=outcomes.get('cut', {}).get('value', 0))
        durations[name] = round(budget.used() - previous, 6)
    return dict(outcomes=outcomes, component_sizes=component_sizes, cpu_s=budget.used(),
                objective_cpu_s=durations, unique_pairs=len(graph.pairs), glyph_edges=len(graph.weights),
                null_conflicting_duplicate_occurrences=sum(
                    tuple(sorted(sheet['null_charts'][w][offset])) != graph.pairs[pair]
                    for pair, occurrences in graph.locations.items() for w, offset in occurrences[1:]
                ) if sheet['null_charts'] is not None else 0)
